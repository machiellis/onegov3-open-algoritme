"""Second polish round: snug header, Rijks look, sans serif, spacing, panel corners, studio defaults."""

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui
DAK = dict(scenario="DAK-LHT-2026-001", burger="joost_en_sanne_bakker", fase="fase_1_aanvraag_en_vergunning")


def css(loc, prop, pseudo="null"):
    return loc.evaluate(f"e => getComputedStyle(e, {pseudo}).{prop}")


def wait_theme(p):
    p.wait_for_function("(() => { const l = document.getElementById('huisstijl-css'); return l && l.sheet })()")


@pytest.mark.parametrize("stijl", ["neutraal", "lindenhout", "maasdelta", "rijksdienst"])
def test_header_is_snug_to_the_top_without_a_stroke(view, stijl):
    p = view(extra=f"&studio=0&huisstijl={stijl}")
    wait_theme(p)
    merk = p.locator(".merk")
    assert merk.bounding_box()["y"] <= 1
    assert css(merk, "borderTopWidth") == "0px"


def test_rijks_header_has_a_centred_band_and_sans_name(view):
    p = view(extra="&studio=0")
    wait_theme(p)
    lint, merk = p.locator(".merk-lint"), p.locator(".merk")
    expect(lint).to_be_visible()
    assert css(lint, "backgroundColor") == "rgb(21, 66, 115)"
    lb, mb = lint.bounding_box(), merk.bounding_box()
    assert abs((lb["x"] + lb["width"] / 2) - (mb["x"] + mb["width"] / 2)) <= 2
    expect(p.locator(".merk img")).to_be_hidden()
    assert "Georgia" not in css(p.locator(".merk-naam"), "fontFamily")


def test_other_styles_have_no_band(view):
    p = view(**DAK)
    wait_theme(p)
    expect(p.locator(".merk-lint")).to_be_hidden()


def test_no_serif_headings(view):
    p = view()
    wait_theme(p)
    assert "Georgia" not in css(p.locator(".burger h2").first, "fontFamily")


def test_rule_lines_have_breathing_room(view):
    p = view(**DAK)
    procedure = p.locator(".regel-procedure").first
    assert float(css(procedure.locator(".muted"), "marginTop").rstrip("px")) >= 6
    assert float(css(p.locator(".regel").first, "marginTop").rstrip("px")) >= 8


def test_highlight_panels_have_small_corners(view):
    p = view()
    assert float(css(p.locator(".deadline"), "borderTopLeftRadius").rstrip("px")) <= 3
    p = view(scenario="GZG-LHT-2026-003", burger="daan_bos", fase="fase_2_correctie_brp")
    assert float(css(p.locator(".niets"), "borderTopLeftRadius").rstrip("px")) <= 3


def test_function_switches_start_collapsed(view):
    p = view()
    functies = p.locator("details#st-functies")
    expect(functies).not_to_have_attribute("open", "")
    functies.locator("summary").click()
    expect(p.get_by_label("Voorlezen", exact=True)).to_be_visible()


def test_default_functions(view):
    p = view(alles=False)
    p.locator("details#st-functies summary").click()
    for f in ["inzage", "klopt_niet"]:
        expect(p.locator(f"#st-f-{f}")).to_be_checked()
    for f in ["controleren", "papier", "machtigen", "voorlezen", "wat_als"]:
        expect(p.locator(f"#st-f-{f}")).not_to_be_checked()
    expect(p.get_by_role("button", name="Voorlezen")).to_have_count(0)
    expect(p.get_by_role("tab", name="Wat als…?")).to_have_count(0)


def test_display_settings_collapsed_after_functions(view):
    p = view()
    weergave = p.locator("details#st-weergave")
    expect(weergave).not_to_have_attribute("open", "")
    volgorde = p.evaluate(
        "() => !!(document.querySelector('#st-functies')"
        ".compareDocumentPosition(document.querySelector('#st-weergave')) & 4)"
    )
    assert volgorde
    weergave.locator("summary").click()
    expect(p.get_by_label("Huisstijl", exact=True)).to_be_visible()
