"""Deterministic scoring of a simulated reader's answers against the ExplanationRecord. The LLM never grades itself."""

from __future__ import annotations

import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, ValidationInfo, field_validator

from besluitstudio.engine.record import ExplanationRecord

from .contract import Score


def context_for(record: ExplanationRecord) -> dict:
    return {
        "feit_ids": {f.id for f in record.doorslaggevend + record.overige_gegevens},
        "actie_ids": {a.id for a in record.acties} | {"corrigeren"},
    }


class PersonaAnswers(BaseModel):
    besluit: str = Field(description="Wat is er besloten? In eigen woorden.")
    doorslaggevend_feit_id: str | None = Field(None, description="Id van het gegeven dat de doorslag gaf")
    wat_doen: str = Field(description="Wat kunt u nu doen?")
    uiterlijk: date | None = Field(None, description="Tot wanneer kunt u reageren? (datum)")
    contact: str = Field(description="Met wie neemt u contact op?")
    fout_herstellen_actie: str | None = Field(None, description="Id van de actie om een fout gegeven te herstellen")
    bezwaar: Literal["ja", "nee", "weet_niet"]
    vertrouwen: int = Field(ge=1, le=5)
    laatst_gelezen_sectie: str = Field(description="Sectie-id waar u het laatst las voordat u vastliep")

    @field_validator("doorslaggevend_feit_id")
    @classmethod
    def _known_fact(cls, v: str | None, info: ValidationInfo) -> str | None:
        ids = (info.context or {}).get("feit_ids")
        if v is not None and ids is not None and v not in ids:
            raise ValueError(f"onbekend feit {v!r}; kies uit {sorted(ids)} of null")
        return v

    @field_validator("fout_herstellen_actie")
    @classmethod
    def _known_action(cls, v: str | None, info: ValidationInfo) -> str | None:
        ids = (info.context or {}).get("actie_ids")
        if v is not None and ids is not None and v not in ids:
            raise ValueError(f"onbekende actie {v!r}; kies uit {sorted(ids)} of null")
        return v


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"\w+", text.lower()) if len(w) >= 4}


def score(answers: PersonaAnswers, record: ExplanationRecord) -> Score:
    decisive = {f.id for f in record.doorslaggevend}
    fact_ok = 1.0 if (answers.doorslaggevend_feit_id in decisive or not decisive) else 0.0
    key = _words(record.kernzin or "")
    overlap = len(key & _words(answers.besluit)) / len(key) if key else 1.0
    begrijpen = (fact_ok + (1.0 if overlap >= 0.5 else 0.0)) / 2

    if record.termijn:
        deadline_ok = 1.0 if answers.uiterlijk == record.termijn.einddatum else 0.0
    else:
        deadline_ok = 1.0 if answers.uiterlijk is None else 0.5
    can_correct = any("corrigeren" in f.acties for f in record.doorslaggevend + record.overige_gegevens)
    expected = "corrigeren" if can_correct else None
    correct_ok = 1.0 if answers.fout_herstellen_actie == expected else 0.0
    handelen = (deadline_ok + correct_ok) / 2

    said = answers.contact.lower()
    steun = 1.0 if any(w in said for c in record.contact for w in _words(c.wie) if len(w) >= 5) else 0.0
    return Score(begrijpen=begrijpen, vertrouwen=(answers.vertrouwen - 1) / 4, handelen=handelen, steun=steun)
