import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from besluitstudio.api.app import app
from besluitstudio.sim import contract
from besluitstudio.sim.contract import SimResult
from besluitstudio.sim.export import export_inputs

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "sim-results" / "example.json"


def example() -> dict:
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def test_example_results_validate():
    r = SimResult.model_validate(example())
    assert r.run.provider == "voorbeeld" and len(r.bevindingen) == 3
    assert {b.burgerId for b in r.bevindingen} == {"ruben_pietersen"}


def test_unknown_section_rejected():
    data = example()
    data["bevindingen"][0]["sectie"] = "understand.bestaat_niet"
    with pytest.raises(ValidationError, match="sectie"):
        SimResult.model_validate(data)


def test_bad_suggestion_path_rejected():
    data = example()
    data["bevindingen"][0]["suggestie"] = {"pad": "gegevens[bestaat_niet].wat_als.nl", "nieuw": "x"}
    with pytest.raises(ValidationError, match="pad"):
        SimResult.model_validate(data)


def test_good_suggestion_paths_resolve():
    for pad in (
        "gegevens[erkenning].wat_als.nl",
        "gegevens[huwelijk_ouders].wat_als.de",
        "fases.fase_2_bezwaar.kernzin",
    ):
        assert contract.pad_bestaat("reisdocument-minderjarige", 1, pad), pad


def test_run_id_cannot_escape_results_dir():
    data = example()
    data["run"]["id"] = "../../evil"
    with pytest.raises(ValidationError):
        SimResult.model_validate(data)


def test_post_and_get_results(tmp_path, monkeypatch):
    monkeypatch.setenv("BESLUITSTUDIO_SIM_RESULTS", str(tmp_path))
    client = TestClient(app)
    data = example()
    data["run"]["id"] = "test-run-1"
    r = client.post("/v1/simulatieresultaten", json=data)
    assert r.status_code == 201 and r.headers["location"].endswith("test-run-1")
    assert (tmp_path / "test-run-1.json").exists()
    got = client.get("/v1/simulatieresultaten", params={"scenarioId": "GZG-LHT-2026-001", "profielVersie": 2}).json()
    assert [x["run"]["id"] for x in got] == ["test-run-1"]
    assert client.get("/v1/simulatieresultaten", params={"scenarioId": "WOZ-MSD-2026-001"}).json() == []
    bad = client.post(
        "/v1/simulatieresultaten", json={**data, "bevindingen": [{**data["bevindingen"][0], "sectie": "x"}]}
    )
    assert bad.status_code == 422 and bad.headers["content-type"].startswith("application/problem+json")


def test_export_inputs_has_no_internal_docs(tmp_path):
    out = export_inputs("GZG-LHT-2026-001", tmp_path)
    data = json.loads(out.read_text(encoding="utf-8"))
    assert '"intern": true' not in out.read_text(encoding="utf-8")
    assert data["uitleg"] and data["origineel"] and "ruben_pietersen" in data["burgers"]
    assert all(not d.get("intern") for d in data["origineel"])


def test_profile_id_cannot_escape_profiles_dir():
    data = example()
    data["run"]["profielId"] = "../../etc"
    with pytest.raises(ValidationError, match="profielId"):
        SimResult.model_validate(data)


def test_post_refuses_to_overwrite_a_run(tmp_path, monkeypatch):
    monkeypatch.setenv("BESLUITSTUDIO_SIM_RESULTS", str(tmp_path))
    client = TestClient(app)
    data = example()
    assert client.post("/v1/simulatieresultaten", json=data).status_code == 201
    r = client.post("/v1/simulatieresultaten", json=data)
    assert r.status_code == 409 and r.headers["content-type"].startswith("application/problem+json")


def test_post_requires_token_when_configured(tmp_path, monkeypatch):
    monkeypatch.setenv("BESLUITSTUDIO_SIM_RESULTS", str(tmp_path))
    monkeypatch.setenv("BESLUITSTUDIO_SIM_TOKEN", "geheim")
    client = TestClient(app)
    assert client.post("/v1/simulatieresultaten", json=example()).status_code == 401
    ok = client.post("/v1/simulatieresultaten", json=example(), headers={"Authorization": "Bearer geheim"})
    assert ok.status_code == 201
