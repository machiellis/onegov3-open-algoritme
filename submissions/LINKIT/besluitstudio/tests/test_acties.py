import pytest
from fastapi.testclient import TestClient

from besluitstudio.api.app import app

GZG = "GZG-LHT-2026-001"
RUBEN = "ruben_pietersen"


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def _today(monkeypatch):
    monkeypatch.setenv("BESLUITSTUDIO_VANDAAG", "2026-05-01")


def test_correction_receipt(client):
    r = client.post(
        "/v1/correctieverzoeken",
        json={
            "scenarioId": GZG,
            "burgerId": RUBEN,
            "faseId": "fase_1_aanvraag_en_besluit",
            "feitId": "huwelijk_ouders",
            "toelichting": "Wij waren getrouwd.",
        },
    )
    assert r.status_code == 201 and r.headers["Location"].startswith("/v1/correctieverzoeken/")
    body = r.json()
    assert body["mock"] is True and body["standaard"] == "Terugmelding" and body["termijn_stopt"] is False


def test_correction_on_non_actionable_fact_422(client):
    r = client.post(
        "/v1/correctieverzoeken",
        json={
            "scenarioId": GZG,
            "burgerId": RUBEN,
            "faseId": "fase_2_bezwaar",
            "feitId": "huwelijk_ouders",
            "toelichting": "x",
        },
    )
    assert r.status_code == 422 and r.headers["content-type"].startswith("application/problem+json")


def test_aanvulling_receipt(client):
    r = client.post(
        "/v1/aanvullingen",
        json={
            "scenarioId": GZG,
            "burgerId": RUBEN,
            "faseId": "fase_1_aanvraag_en_besluit",
            "soort": "uittreksel_gezagsregister",
            "toelichting": "",
        },
    )
    assert r.status_code == 201


def test_aanvulling_wrong_type_422(client):
    r = client.post(
        "/v1/aanvullingen",
        json={
            "scenarioId": GZG,
            "burgerId": RUBEN,
            "faseId": "fase_1_aanvraag_en_besluit",
            "soort": "foto",
            "toelichting": "",
        },
    )
    assert r.status_code == 422


def test_objection_prefilled(client):
    r = client.post(
        "/v1/bezwaren",
        json={
            "scenarioId": GZG,
            "burgerId": RUBEN,
            "faseId": "fase_1_aanvraag_en_besluit",
            "gronden": "Ik ben ook ouder.",
        },
    )
    assert r.status_code == 201
    v = r.json()["vooringevuld"]
    assert v["naam"] == "Ruben Pietersen" and v["besluit"] == "Besluit op aanvraag" and v["datum"] == "2026-04-28"
    assert r.json().get("waarschuwing") is None


def test_late_objection_warns(client, monkeypatch):
    monkeypatch.setenv("BESLUITSTUDIO_VANDAAG", "2026-12-10")
    r = client.post(
        "/v1/bezwaren",
        json={"scenarioId": GZG, "burgerId": RUBEN, "faseId": "fase_1_aanvraag_en_besluit", "gronden": "x"},
    )
    assert r.status_code == 201 and "verlopen" in r.json()["waarschuwing"]


def test_callback_receipt(client):
    r = client.post(
        "/v1/terugbelverzoeken",
        json={"scenarioId": GZG, "burgerId": RUBEN, "dagdeel": "ochtend", "telefoon": "0612345678"},
    )
    assert r.status_code == 201 and r.json()["termijn_stopt"] is False


def test_callback_bad_daypart_422(client):
    r = client.post(
        "/v1/terugbelverzoeken",
        json={"scenarioId": GZG, "burgerId": RUBEN, "dagdeel": "nacht", "telefoon": "0612345678"},
    )
    assert r.status_code == 422


def _bezwaar(client, scenario, burger, fase):
    body = {"scenarioId": scenario, "burgerId": burger, "faseId": fase, "gronden": "Ik ben het niet eens."}
    r = client.post("/v1/bezwaren", json=body)
    assert r.status_code == 201, r.text
    return r.json()["vooringevuld"]["besluit"]


def test_objection_names_the_decision_document(client):
    assert _bezwaar(client, "WOZ-MSD-2026-001", "inge_verhoeven", "fase_1_beschikking") == (
        "Aanslagbiljet en WOZ-beschikking"
    )
    assert _bezwaar(client, "DAK-LHT-2026-001", "henk_de_wit", "fase_1_aanvraag_en_vergunning") == "Vergunningsbesluit"
