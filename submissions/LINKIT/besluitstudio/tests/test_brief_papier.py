"""The plain-language letter as a paper letter: house style, addresses and a (decorative) QR code."""

from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

from besluitstudio.api.app import app
from besluitstudio.ledger.merkle import Ledger, seal
from besluitstudio.render.letter import qr_svg, render_letter


@pytest.fixture
def rec(build):
    return seal(build(), Ledger())


def test_record_has_recipient_name_address_and_house_style(rec):
    assert rec.ontvanger == "Ruben Pietersen"
    assert rec.adres == ["Beukenlaan 7", "1234 CD Lindenhout"]
    assert rec.huisstijl == "rijksdienst"


def test_letter_has_sender_and_address_window(rec):
    html = render_letter(rec)
    assert 'class="papier"' in html and 'data-huisstijl="rijksdienst"' in html
    assert "Rijksdienst voor Burgerzaken" in html and "Postbus 9999" in html
    assert "Ruben Pietersen" in html and "Beukenlaan 7" in html and "1234 CD Lindenhout" in html


def test_letter_has_date_and_case_number(rec):
    html = render_letter(rec)
    assert "GZG-LHT-2026-001" in html and "2026" in html


def test_letter_qr_links_to_mijn_besluit(rec):
    html = render_letter(rec)
    assert 'class="qr"' in html and "weergave=besluit" in html and "<svg" in html


def test_qr_is_deterministic_and_has_finder_patterns():
    a, b = qr_svg("ABCDEF123456"), qr_svg("ABCDEF123456")
    assert a == b and a != qr_svg("000000000000")
    assert a.count('class="vinder"') == 3


def test_house_style_override(rec):
    assert 'data-huisstijl="lindenhout"' in render_letter(rec, huisstijl="lindenhout")


def test_unknown_house_style_falls_back_to_neutral(rec):
    assert 'data-huisstijl="neutraal"' in render_letter(rec, huisstijl="bestaat-niet")


def test_dakkapel_objector_gets_own_address(scenarios):
    from besluitstudio.api.state import get_state

    r = get_state().record("DAK-LHT-2026-001", "henk_de_wit", None, "nl")
    assert r.adres == ["Lindenlaan 16", "1234 AB Lindenhout"] and r.huisstijl == "lindenhout"


def test_brief_endpoint_accepts_house_style(monkeypatch):
    monkeypatch.setenv("BESLUITSTUDIO_VANDAAG", "2026-05-01")
    url = (
        "/v1/scenarios/GZG-LHT-2026-001/burgers/ruben_pietersen/brief"
        "?fase=fase_1_aanvraag_en_besluit&huisstijl=maasdelta"
    )
    assert 'data-huisstijl="maasdelta"' in TestClient(app).get(url).json()["html"]


@pytest.mark.parametrize(
    ("scenario", "burger"),
    [
        ("GZG-LHT-2026-001", "ruben_pietersen"),
        ("DAK-LHT-2026-001", "henk_de_wit"),
        ("WOZ-MSD-2026-001", "inge_verhoeven"),
    ],
)
def test_contact_is_not_repeated_under_what_you_can_do(scenario, burger):
    from besluitstudio.api.state import get_state

    r = get_state().record(scenario, burger, None, "nl")
    contact = next(a.label for a in r.acties if a.id == "contact")
    html = render_letter(r)
    wat_doen = html.split("Wat kunt u doen?")[1].split("<h2>")[0]
    assert contact not in wat_doen
    assert "Wilt u iemand spreken?" in html


def _alle_brieven():
    from besluitstudio.api.state import get_state

    st = get_state()
    for zaak, s in st.scenarios.items():
        try:
            st.profile_for(zaak)
        except KeyError:
            continue
        for burger, fases in st.recipients(s).items():
            for fase in fases:
                yield zaak, burger, fase


@pytest.mark.parametrize(("scenario", "burger", "fase"), list(_alle_brieven()))
def test_letters_use_sentences_not_button_labels(scenario, burger, fase):
    from besluitstudio.api.state import get_state
    from besluitstudio.render.locales import strings

    r = get_state().record(scenario, burger, fase, "nl")
    wat_doen = render_letter(r).split("Wat kunt u doen?")[1].split("<h2>")[0]
    for a in r.acties:
        assert a.label not in wat_doen, a.id
        if a.id != "contact":
            assert strings("nl")[f"brief.actie.{a.id}"] in wat_doen, a.id


def test_letter_sentences_in_english(build):
    r = seal(build(taal="en"), Ledger())
    assert "Is any information in this letter not correct?" in render_letter(r)


def test_profile_can_override_the_letter_sentence(rec):
    acties = [
        a.model_copy(update={"brief": "Eigen zin voor de brief."}) if a.id == "bezwaar" else a for a in rec.acties
    ]
    html = render_letter(rec.model_copy(update={"acties": acties}))
    assert "Eigen zin voor de brief." in html


def test_profile_action_accepts_a_letter_text():
    from besluitstudio.profile.schema import Actie

    assert Actie(label="x", brief={"nl": "Zin"}).brief == {"nl": "Zin"}


def _teksten(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _teksten(v)
    elif isinstance(node, list):
        for v in node:
            yield from _teksten(v)


@pytest.mark.parametrize("pad", sorted(Path("profiles").glob("*/v*.yaml")), ids=str)
def test_no_profile_text_points_at_a_button(pad):
    """Profile texts appear in the paper letter too, so they must not refer to a button by its label."""
    profiel = yaml.safe_load(pad.read_text(encoding="utf-8"))
    acties = profiel.get("acties", {})
    labels = {lbl for a in acties.values() for lbl in _teksten(a.get("label"))}
    rest = {k: v for k, v in profiel.items() if k != "acties"}
    rest["acties"] = {k: {**a, "label": None} for k, a in acties.items()}
    gevonden = [(lbl, t[:60]) for t in _teksten(rest) for lbl in labels if f"'{lbl}'" in t or f"‘{lbl}’" in t]
    assert gevonden == []
