"""Rule-based checks without an LLM; they run for every simulator engine."""

from __future__ import annotations

import re

from besluitstudio.engine.record import ExplanationRecord
from besluitstudio.generate.draft_texts import MAX_WORDS, jargon

from .contract import Bevinding, Score, sections
from .personas import Persona

OFFLINE = {"telefoon", "balie", "papier", "post", "terugbelverzoek", "brief"}
REACT = {
    "corrigeren": "understand.waarom",
    "aanvullen": "act.aanvullen",
    "bezwaar": "act.bezwaar",
    "beroep": "act.beroep",
}


def _texts(r: ExplanationRecord) -> list[tuple[str, str]]:
    out = [("understand.kernzin", r.kernzin or "")]
    out += [("understand.waarom", f"{f.tekst}. {f.wat_als or ''}") for f in r.doorslaggevend]
    out += [("understand.documenten", d.tekst) for d in r.documenten if d.tekst]
    return out


def _finding(r: ExplanationRecord, persona: Persona | None, sectie: str, zin: str, bump: str, **score) -> Bevinding:
    s = {"begrijpen": 1.0, "vertrouwen": 1.0, "handelen": 1.0, "steun": 1.0, **score}
    return Bevinding(
        scenarioId=r.scenario_id,
        burgerId=r.burger_id,
        fase=r.fase_id,
        persona=persona.naam if persona else "regelcheck",
        sectie=sectie if sectie in sections() else "understand.kernzin",
        zin=zin[:300],
        vraag="(regelcheck)",
        antwoord="",
        score=Score(**s),
        bump=bump,
    )


def rule_checks(record: ExplanationRecord, persona: Persona | None) -> list[Bevinding]:
    found: list[Bevinding] = []
    words = jargon()
    for sectie, text in _texts(record):
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", text):
            low = sentence.lower()
            hits = [w for w in words if re.search(rf"\b{re.escape(w)}\b", low)]
            if hits:
                found.append(_finding(record, persona, sectie, sentence.strip(), "jargon", begrijpen=0.5))
            elif len(sentence.split()) > MAX_WORDS:
                found.append(_finding(record, persona, sectie, sentence.strip(), "jargon", begrijpen=0.7))
    ids = {a.id for a in record.acties}
    if ids & {"bezwaar", "beroep"} and record.termijn is None:
        found.append(
            _finding(record, persona, "understand.termijn", "geen termijn genoemd", "termijn_gemist", handelen=0.0)
        )
    if persona and "no digid" in persona.digital_access.lower():
        for a in record.acties:
            if a.id in REACT and not (OFFLINE & {k.lower() for k in a.kanalen}):
                zin = f"{a.label}: alleen online ({', '.join(a.kanalen) or 'geen kanaal genoemd'})"
                found.append(_finding(record, persona, REACT[a.id], zin, "doodlopend", handelen=0.0, steun=0.0))
    return found
