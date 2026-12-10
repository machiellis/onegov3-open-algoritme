from pathlib import Path

import pytest

from besluitstudio.sim import basis
from besluitstudio.sim.basis import BasisSimulator
from besluitstudio.sim.contract import SimResult
from besluitstudio.sim.export import build_input
from besluitstudio.sim.personas import load_personas

ROOT = Path(__file__).resolve().parents[1]


def test_basis_with_fake_llm_produces_valid_simresult(monkeypatch):
    def fake(role, response_model, messages, max_retries=2, config=None, context=None):
        return response_model.model_validate(
            {
                "besluit": "geen idee",
                "doorslaggevend_feit_id": None,
                "wat_doen": "niets",
                "uiterlijk": None,
                "contact": "weet ik niet",
                "fout_herstellen_actie": None,
                "bezwaar": "weet_niet",
                "vertrouwen": 2,
                "laatst_gelezen_sectie": "understand.kernzin",
            },
            context=context,
        )

    monkeypatch.setattr(basis, "structured", fake)
    inputs = build_input("GZG-LHT-2026-001")
    personas = load_personas(ROOT / "data" / "resident_personas.csv")[:2]
    result = BasisSimulator(variant="profiel").run(inputs, personas, None)
    SimResult.model_validate(result.model_dump(mode="json"))
    assert result.run.engine == "basis" and result.bevindingen
    assert {b.persona for b in result.bevindingen} <= {p.naam for p in personas}


@pytest.mark.llm
def test_basis_one_persona():
    inputs = build_input("GZG-LHT-2026-001")
    inputs.uitleg = [r for r in inputs.uitleg if r.burger_id == "ruben_pietersen"][:1]
    persona = load_personas(ROOT / "data" / "resident_personas.csv")[:1]
    result = BasisSimulator(variant="profiel").run(inputs, persona, None)
    assert result.bevindingen
