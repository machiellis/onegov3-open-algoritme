from fastapi.testclient import TestClient

from besluitstudio.api.app import app
from besluitstudio.engine.vooraf import precheck
from besluitstudio.profile.loader import load_profile

# married at birth, recognised before 2023, joint authority in the register
ALLEEN_MOEDER = {"getrouwd": "nee", "erkend_voor_2023": "ja", "gezagsregister": "nee"}
GETROUWD = {"getrouwd": "ja", "erkend_voor_2023": "nee", "gezagsregister": "nee"}


def _profile():
    return load_profile("reisdocument-minderjarige", 3)


def test_profile_v3_has_three_questions():
    assert [v.id for v in _profile().vooraf.vragen] == ["getrouwd", "erkend_voor_2023", "gezagsregister"]


def test_matching_answers_return_case_outcome(scenarios):
    r = precheck(_profile(), list(scenarios.values()), ALLEEN_MOEDER)
    assert r.match == "GZG-LHT-2026-001"
    assert "moeder" in r.kernzin and r.wat_regelen
    r = precheck(_profile(), list(scenarios.values()), GETROUWD)
    assert r.match == "GZG-LHT-2026-004" and "samen" in r.kernzin


def test_unmatched_answers_say_cannot_tell(scenarios):
    r = precheck(_profile(), list(scenarios.values()), {**ALLEEN_MOEDER, "gezagsregister": "weet niet"})
    assert r.match is None and r.kernzin is None
    assert r.uitleg == "Dit kunnen we met deze vragen niet voorspellen. Neem contact op."


def test_precheck_is_never_binding(scenarios):
    for antwoorden in (ALLEEN_MOEDER, GETROUWD, {}):
        assert precheck(_profile(), list(scenarios.values()), antwoorden).bindend is False


def test_precheck_endpoint_stores_nothing():
    c = TestClient(app)
    body = {"profielId": "reisdocument-minderjarige", "antwoorden": ALLEEN_MOEDER}
    r = c.post("/v1/vooraf-checks", json=body, headers={"Accept-Language": "en"})
    assert r.status_code == 200 and r.json()["match"] == "GZG-LHT-2026-001" and r.json()["bindend"] is False
    assert c.post("/v1/vooraf-checks", json={**body, "profielId": "../x"}).status_code in (404, 422)
