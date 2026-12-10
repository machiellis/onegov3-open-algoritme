"""BasisSimulator: our own thin fallback engine (design spec §6.1). One prompt per persona × record × variant."""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from typing import Literal

from besluitstudio.engine.record import ExplanationRecord
from besluitstudio.llm.client import structured
from besluitstudio.llm.config import LlmConfig
from besluitstudio.render.letter import render_letter

from .checks import rule_checks
from .contract import Bevinding, Run, SimInput, SimResult, sections
from .personas import Persona
from .score import PersonaAnswers, context_for, score

WEAK = 0.5
BUMP = {"begrijpen": "feit_gemist", "handelen": "route_onduidelijk", "steun": "route_onduidelijk", "vertrouwen": None}
VRAAG = {
    "begrijpen": "Wat is er besloten, en waarom?",
    "handelen": "Wat kunt u doen, en tot wanneer?",
    "steun": "Met wie neemt u contact op?",
    "vertrouwen": "Vertrouwt u dit besluit?",
}


def _plain(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def _text(record: ExplanationRecord, variant: str) -> str:
    if variant == "origineel":
        return (
            "\n\n".join(d.tekst or json.dumps(d.inhoud, ensure_ascii=False) for d in record.documenten)
            or "(geen brief)"
        )
    return _plain(render_letter(record))


def _messages(persona: Persona, context: dict, record: ExplanationRecord, text: str) -> list[dict]:
    feiten = [f"{f.id}: {f.tekst}" for f in record.doorslaggevend + record.overige_gegevens]
    acties = [f"{a.id}: {a.label}" for a in record.acties] + ["corrigeren: een fout gegeven laten verbeteren"]
    return [
        {
            "role": "system",
            "content": f"Je bent {persona.naam}, een verzonnen inwoner. Situatie: {persona.situation}. "
            f"Leesniveau {persona.reading_level}, taal: {persona.language}, digitaal: {persona.digital_access}, "
            f"kanaal: {persona.channel}. Je rol in deze zaak: {json.dumps(context, ensure_ascii=False)}. "
            "Lees alleen wat je krijgt en antwoord zoals deze persoon. Weet je iets niet, zeg dat dan.",
        },
        {
            "role": "user",
            "content": f"Je krijgt dit bericht:\n\n{text}\n\nBeantwoord de vragen. Gebruik voor het doorslaggevende "
            f"gegeven één van deze ids (of null): {feiten}. Gebruik voor het herstellen van een fout één van deze "
            f"actie-ids (of null): {acties}. Sectie-ids: {sorted(sections())}.",
        },
    ]


class BasisSimulator:
    name = "basis"

    def __init__(self, variant: Literal["origineel", "profiel"] = "profiel") -> None:
        self.variant = variant

    def run(self, inputs: SimInput, personas: list[Persona], llm: LlmConfig | None) -> SimResult:
        cfg = llm or LlmConfig.load()
        provider, model = cfg.target("persona")
        first = inputs.uitleg[0]
        started = datetime.now(UTC)
        run = Run(
            id=f"basis-{first.scenario_id}-{self.variant}-{started:%Y%m%d%H%M%S}",
            engine=self.name,
            provider=provider.name,
            model=model,
            profielId=first.profiel_id,
            profielVersie=first.profiel_versie,
            variant=self.variant,
            gestart=started,
        )
        found: list[Bevinding] = []
        for persona in personas:
            for record in inputs.uitleg:
                found += rule_checks(record, persona)
                found += self._ask(persona, record, inputs, cfg)
        return SimResult(run=run, bevindingen=found)

    def _ask(self, persona: Persona, record: ExplanationRecord, inputs: SimInput, cfg: LlmConfig) -> list[Bevinding]:
        ctx = inputs.burgers.get(record.burger_id, {}).get("fases", {}).get(record.fase_id, {})
        msgs = _messages(persona, ctx, record, _text(record, self.variant))
        answers = structured("persona", PersonaAnswers, msgs, config=cfg, context=context_for(record))
        base = {"scenarioId": record.scenario_id, "burgerId": record.burger_id, "fase": record.fase_id}
        if answers is None:
            zero = {"begrijpen": 0, "vertrouwen": 0, "handelen": 0, "steun": 0}
            return [
                Bevinding(
                    **base, persona=persona.naam, sectie="understand.kernzin", antwoord="(niet gescoord)", score=zero
                )
            ]
        s = score(answers, record)
        sectie = answers.laatst_gelezen_sectie if answers.laatst_gelezen_sectie in sections() else "understand.kernzin"
        out = []
        for dim, value in s.model_dump().items():
            if value < WEAK:
                bump = BUMP[dim]
                if dim == "handelen" and record.termijn and answers.uiterlijk != record.termijn.einddatum:
                    bump = "termijn_gemist"
                antwoord = {
                    "begrijpen": answers.besluit,
                    "handelen": f"{answers.wat_doen} (uiterlijk: {answers.uiterlijk or 'weet ik niet'})",
                    "steun": answers.contact,
                    "vertrouwen": f"vertrouwen {answers.vertrouwen}/5",
                }[dim]
                out.append(
                    Bevinding(
                        **base,
                        persona=persona.naam,
                        sectie=sectie,
                        vraag=VRAAG[dim],
                        antwoord=antwoord,
                        score=s,
                        bump=bump,
                        zin=record.kernzin or "",
                    )
                )
        return out
