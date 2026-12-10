import pytest
from fastapi.testclient import TestClient

from besluitstudio.api.app import app
from besluitstudio.ledger.merkle import Ledger, seal
from besluitstudio.render.letter import render_letter, render_message


@pytest.fixture
def rec(build):
    return seal(build(), Ledger())


def test_letter_contains_kernzin_and_code(rec):
    html = render_letter(rec)
    assert "Lotte Jansen" in html and rec.controlecode[:4] in html


def test_letter_lang_attribute_en(build):
    assert '<html lang="en"' in render_letter(seal(build(taal="en"), Ledger()))


def test_letter_has_no_internal_doc_text(rec, scenarios):
    note = scenarios["GZG-LHT-2026-001"].fase("fase_1_aanvraag_en_besluit").communicatie[0]
    assert note.intern and note.tekst.splitlines()[1][:40] not in render_letter(rec)


def test_letter_mentions_computer_and_deadline(rec):
    html = render_letter(rec)
    assert "computer" in html.lower() and "9 juni 2026" in html


def test_message_length_and_mock_label(rec):
    msg = render_message(rec)
    assert msg.startswith("[Voorbeeld – geen echt bericht]") and len(msg) <= 300
    assert "/burger/GZG-LHT-2026-001/ruben_pietersen" in msg


def test_brief_endpoint_html(monkeypatch):
    monkeypatch.setenv("BESLUITSTUDIO_VANDAAG", "2026-05-01")
    c = TestClient(app)
    url = "/v1/scenarios/GZG-LHT-2026-001/burgers/ruben_pietersen/brief?fase=fase_1_aanvraag_en_besluit"
    r = c.get(url, headers={"Accept": "text/html"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    j = c.get(url).json()
    assert "html" in j and j["bericht"].startswith("[Voorbeeld")


def test_every_phase_has_a_name_in_every_locale():
    import re

    from besluitstudio.api.state import get_state
    from besluitstudio.render.locales import available, strings

    names = {
        re.sub(r"^fase_\d+_", "", f.id).removesuffix("_SIM") for s in get_state().scenarios.values() for f in s.fases
    }
    for taal in available():
        own = strings(taal)
        assert not [n for n in names if f"fase.{n}" not in own], taal
