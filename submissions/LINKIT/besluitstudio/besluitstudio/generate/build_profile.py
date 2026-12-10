"""Step 1 (offline): draft a decision profile from a case scenario.

Only deterministic parts are filled here. Texts for residents are curated by a person
(or drafted by an LLM in generate.draft_texts) and approved before use.
"""

from __future__ import annotations

import argparse
import hashlib
import re
from datetime import UTC, datetime
from pathlib import Path

import yaml

from besluitstudio.scenario.loader import load_scenario
from besluitstudio.scenario.model import Scenario

ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "docs" / "generation-log.md"


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:40]


def _gegeven(entry) -> dict:
    naam, bron = (entry.get("gegeven", ""), entry.get("bron", "")) if isinstance(entry, dict) else (str(entry), "")
    return {
        "id": _slug(naam),
        "label": {"nl": naam},
        "pad": "",
        "bron": {"omschrijving": bron} if bron else {},
        "doorslaggevend": False,
        "acties": [],
        "herkomst": {"bron": "algoritme.gebruikte_gegevens", "gegenereerd": False, "gecureerd": False},
    }


def draft_profile(scenario: Scenario, profiel_id: str) -> dict:
    fases: dict[str, dict] = {}
    ids = [f.id for f in scenario.fases]
    for i, f in enumerate(scenario.fases):
        acties = ["contact"]
        termijn = None
        next_id = ids[i + 1] if i + 1 < len(ids) else ""
        if f.uitkomst and "rechtsmiddel" in f.uitkomst:
            termijn = {"soort": "beroep", "weken": 6, "vanaf": "uitkomst.datum", "wet": "Awb 6:7"}
            acties.append("beroep")
        elif f.uitkomst and "bezwaar" in next_id:
            termijn = {"soort": "bezwaar", "weken": 6, "vanaf": "uitkomst.datum", "wet": "Awb 6:7"}
            acties.append("bezwaar")
        fases[f.id] = {
            "documenten": [d.document for d in f.communicatie if not d.intern],
            "kernzin": None,
            "acties": acties,
            "termijn": termijn,
        }
    alg = scenario.algoritme
    return {
        "schema": "besluitprofiel/1",
        "id": profiel_id,
        "versie": 1,
        "status": "concept",
        "domein": scenario.domein,
        "scenarios": [scenario.id],
        "bestuursorgaan": scenario.betrokkenen.get("bestuursorgaan", ""),
        "algoritme": {k: alg[k] for k in ("naam", "eigenaar", "registratie", "type", "rol_in_besluit") if k in alg},
        "verantwoordelijk": [],
        "fases": fases,
        "gegevens": [_gegeven(e) for e in alg.get("gebruikte_gegevens", [])],
        "acties": {
            "contact": {"label": {"nl": "Ik wil iemand spreken"}, "kanalen": ["telefoon", "terugbelverzoek"]},
            "bezwaar": {"label": {"nl": "Ik ben het niet eens"}, "vooringevuld": True},
            "beroep": {"label": {"nl": "Naar de rechter"}, "route": "rechtbank"},
        },
        "geschiedenis": {"grootboek": "merkle", "controlecode": True},
        "contact": {"niveaus": [{"niveau": 1, "wie": "behandelaar"}], "hulp": [], "machtigen": True},
        "presentatie": {"talen": ["nl"], "niveau": "B1", "vormen": ["web", "papier"]},
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scenario", type=Path, required=True)
    ap.add_argument("--profiel", required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    draft = draft_profile(load_scenario(a.scenario), a.profiel)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(yaml.safe_dump(draft, allow_unicode=True, sort_keys=False), encoding="utf-8")
    digest = hashlib.sha256(a.scenario.read_bytes()).hexdigest()
    with LOG.open("a", encoding="utf-8") as log:
        log.write(
            f"- {datetime.now(UTC).isoformat(timespec='seconds')} · draft_profile · input `{a.scenario.name}` "
            f"sha256 `{digest[:16]}` → `{a.out.resolve().relative_to(ROOT)}` (deterministic, no LLM)\n"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
