from pathlib import Path

from besluitstudio.profile.loader import load_profile
from besluitstudio.sim.checks import rule_checks
from besluitstudio.sim.contract import SimResult
from besluitstudio.sim.personas import load_personas

ROOT = Path(__file__).resolve().parents[1]


def personas():
    return {p.persona.split()[0]: p for p in load_personas(ROOT / "data" / "resident_personas.csv")}


def test_personas_load():
    assert {"Sara", "Ria", "Tom"} <= set(personas())


def test_jargon_detected_in_original_letter(build):
    woz = load_profile("woz-beschikking")
    rec = build(burger="inge_verhoeven", fase="fase_1_beschikking", scenario="WOZ-MSD-2026-001", profile=woz)
    found = rule_checks(rec, None)
    assert any(b.bump == "jargon" and b.sectie == "understand.documenten" and "beschikking" in b.zin for b in found)


def test_dead_end_for_no_digid_persona(build):
    rec = build()
    ria = rule_checks(rec, personas()["Ria"])
    tom = rule_checks(rec, personas()["Tom"])
    assert any(b.bump == "doodlopend" for b in ria)
    assert not any(b.bump == "doodlopend" for b in tom)


def test_rule_findings_fit_the_contract(build):
    rec = build()
    found = rule_checks(rec, personas()["Ria"])
    run = {
        "id": "t",
        "engine": "regels",
        "provider": "geen",
        "model": "geen",
        "profielId": rec.profiel_id,
        "profielVersie": rec.profiel_versie,
        "variant": "profiel",
        "gestart": "2026-12-09T12:00:00Z",
    }
    SimResult.model_validate({"run": run, "bevindingen": [b.model_dump() for b in found]})
