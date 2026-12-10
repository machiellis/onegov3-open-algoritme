import pytest
from fastapi.testclient import TestClient

from besluitstudio.api.app import app

UITLEG = "/v1/scenarios/GZG-LHT-2026-001/burgers/ruben_pietersen/uitleg"


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def _today(monkeypatch):
    monkeypatch.setenv("BESLUITSTUDIO_VANDAAG", "2026-05-01")


def test_list_scenarios(client):
    r = client.get("/v1/scenarios")
    assert r.status_code == 200
    assert "GZG-LHT-2026-001" in {s["id"] for s in r.json()}


def test_uitleg_ruben_phase1(client):
    r = client.get(UITLEG, params={"fase": "fase_1_aanvraag_en_besluit"})
    assert r.status_code == 200
    body = r.json()
    assert len(body["controlecode"]) == 12 and body["feiten_canoniek"]["scenario_id"] == "GZG-LHT-2026-001"


def test_uitleg_default_phase_is_last(client):
    assert client.get(UITLEG).json()["fase_id"] == "fase_3_beslissing_op_bezwaar"


def test_uitleg_en(client):
    r = client.get(UITLEG, headers={"Accept-Language": "en-GB,en;q=0.9"})
    assert r.headers["Content-Language"] == "en" and not r.json()["fallback"]


def test_unknown_language_falls_back(client):
    r = client.get(UITLEG, headers={"Accept-Language": "ar"})
    assert r.headers["Content-Language"] == "nl" and r.json()["fallback"]


def test_child_404_problem_json(client):
    r = client.get("/v1/scenarios/GZG-LHT-2026-001/burgers/noor_jansen/uitleg")
    assert r.status_code == 404
    assert r.headers["content-type"].startswith("application/problem+json")
    assert r.json()["detail"] == "Deze persoon ontvangt geen documenten in deze zaak"


def test_unknown_scenario_404(client):
    r = client.get("/v1/scenarios/BESTAAT-NIET")
    assert r.status_code == 404 and r.json()["status"] == 404


def test_internal_doc_not_in_scenario_response(client):
    assert "Notitie baliemedewerker" not in client.get("/v1/scenarios/GZG-LHT-2026-001").text


def test_controlecode_roundtrip(client):
    code = client.get(UITLEG, params={"fase": "fase_1_aanvraag_en_besluit"}).json()["controlecode"]
    r = client.get(f"/v1/controlecodes/{code}")
    assert r.status_code == 200
    body = r.json()
    assert body["geldig"] and body["burgerId"] == "ruben_pietersen" and body["proof"] is not None


def test_controlecode_unknown_404(client):
    assert client.get("/v1/controlecodes/000000000000").status_code == 404


def test_profile_read(client):
    r = client.get("/v1/besluitprofielen/reisdocument-minderjarige/versies/1")
    assert r.status_code == 200 and r.json()["status"] == "goedgekeurd"


def test_adr_headers_present(client):
    h = client.get("/v1/scenarios").headers
    assert h["API-Version"] == "0.1.0"
    for name in (
        "Cache-Control",
        "Content-Security-Policy",
        "X-Content-Type-Options",
        "X-Frame-Options",
        "Strict-Transport-Security",
    ):
        assert name in h


def test_openapi_json_has_cors(client):
    r = client.get("/v1/openapi.json")
    assert r.status_code == 200 and r.headers["access-control-allow-origin"] == "*"
    assert r.json()["openapi"].startswith("3.0")


def test_uitleg_lists_profile_languages(client):
    r = client.get(UITLEG, params={"fase": "fase_1_aanvraag_en_besluit"})
    assert r.json()["talen"] == ["nl", "en"]


def test_burger_page_and_static_assets_are_served(client):
    page = client.get("/burger/GZG-LHT-2026-001/ruben_pietersen")
    assert page.status_code == 200 and "app.js" in page.text
    assert client.get("/static/locales/en.json").json()["feit.klopt_niet"]


def test_unknown_profile_version_is_problem_json(client):
    for v in (99, 0, -1):
        r = client.get(UITLEG, params={"profielVersie": v})
        assert r.status_code == 404 and r.headers["content-type"].startswith("application/problem+json"), v


def test_uitleg_names_the_house_style_of_the_case(client):
    assert client.get(UITLEG).json()["huisstijl"] == "rijksdienst"
    woz = client.get("/v1/scenarios/WOZ-MSD-2026-001/burgers/inge_verhoeven/uitleg").json()
    assert woz["huisstijl"] == "maasdelta"


def test_every_theme_has_css_and_emblem():
    import json
    from pathlib import Path

    web = Path(__file__).resolve().parents[1] / "besluitstudio" / "web" / "themes"
    themes = json.loads((web / "themes.json").read_text(encoding="utf-8"))
    assert {t["id"] for t in themes} == {"neutraal", "lindenhout", "maasdelta", "rijksdienst"}
    for t in themes:
        assert (web / f"{t['id']}.css").exists() and (web / f"{t['id']}.svg").exists()
