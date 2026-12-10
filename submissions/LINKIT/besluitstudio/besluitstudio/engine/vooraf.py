"""Non-binding pre-check: compare a resident's answers with curated reference cases. Nothing is stored."""

from __future__ import annotations

from datetime import date
from typing import Any, Literal

from pydantic import BaseModel

from besluitstudio.profile.i18n import resolve
from besluitstudio.profile.schema import Besluitprofiel, VraagProfiel
from besluitstudio.scenario.model import Scenario

from .values import MISSING, lookup_any

VraagAntwoorden = dict[str, str]
GEEN_VOORSPELLING = {
    "nl": "Dit kunnen we met deze vragen niet voorspellen. Neem contact op.",
    "en": "We cannot predict this with these questions. Please contact us.",
}
GEEN_BESLUIT = {
    "nl": "Dit is geen besluit. Het is een voorspelling op basis van uw antwoorden.",
    "en": "This is not a decision. It is a prediction based on your answers.",
}


class PrecheckResult(BaseModel):
    match: str | None
    kernzin: str | None
    wat_regelen: list[str]
    bindend: Literal[False] = False
    uitleg: str


def _antwoord(vraag: VraagProfiel, waarde: Any) -> str:
    if waarde is MISSING or waarde in (None, "", [], {}):
        return "nee"
    if vraag.ja_als == "voor" and vraag.grens is not None:
        try:
            return "ja" if date.fromisoformat(str(waarde)[:10]) < vraag.grens else "nee"
        except ValueError:
            return "nee"
    return "ja"


def precheck(
    profile: Besluitprofiel, scenarios: list[Scenario], antwoorden: VraagAntwoorden, taal: str = "nl"
) -> PrecheckResult:
    def t(text) -> str:
        return resolve(text, taal).tekst

    geen = PrecheckResult(match=None, kernzin=None, wat_regelen=[], uitleg=t(GEEN_VOORSPELLING))
    if not profile.vooraf or not profile.vooraf.vragen:
        return geen
    vragen, gegevens = profile.vooraf.vragen, {g.id: g for g in profile.gegevens}
    by_id = {s.id: s for s in scenarios}
    for ref in profile.vooraf.referenties:
        s = by_id.get(ref.scenario)
        if s is None:
            continue
        verwacht = {v.id: _antwoord(v, lookup_any(s.raw, gegevens[v.gegeven_id].pad)) for v in vragen}
        if all(antwoorden.get(v.id) == verwacht[v.id] for v in vragen):
            regelen = [t(g.wat_als) for g in profile.gegevens if g.doorslaggevend and g.wat_als]
            return PrecheckResult(match=s.id, kernzin=t(ref.uitkomst), wat_regelen=regelen, uitleg=t(GEEN_BESLUIT))
    return geen
