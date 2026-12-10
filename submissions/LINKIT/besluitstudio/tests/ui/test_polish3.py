"""Third polish round: CTA opens the form, black CTA, full-width header, data-use buttons follow 'Klopt niet'."""

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui


def test_objection_cta_opens_the_form(view):
    p = view()
    p.locator(".head").get_by_role("button", name="Ik ben het niet eens").click()
    form = p.locator("[data-sectie='act.bezwaar'] textarea")
    expect(form).to_be_visible()
    expect(form).to_be_focused()


@pytest.mark.parametrize("stijl", ["neutraal", "lindenhout", "maasdelta", "rijksdienst"])
def test_primary_button_is_black_in_every_style(view, stijl):
    p = view(extra=f"&huisstijl={stijl}")
    p.wait_for_function("(() => { const l = document.getElementById('huisstijl-css'); return l && l.sheet })()")
    kleur = p.locator(".head .btn.primary").first.evaluate("b => getComputedStyle(b).backgroundColor")
    assert kleur == "rgb(27, 31, 36)"


def test_header_spans_the_width_and_aligns_with_content(view):
    p = view()
    merk, preview, head = p.locator(".merk"), p.locator(".preview"), p.locator(".head")
    mb, pb = merk.bounding_box(), preview.bounding_box()
    assert abs(mb["x"] - pb["x"]) <= 1 and abs(mb["width"] - pb["width"]) <= 1
    # the header's inner box has the same width and side padding as the content column
    binnen, wrap = p.locator(".merk-binnen").bounding_box(), p.locator(".wrap").bounding_box()
    assert abs(binnen["x"] - wrap["x"]) <= 1 and abs(binnen["width"] - wrap["width"]) <= 1
    logo, hb = p.locator(".merk-lint, .merk img").filter(visible=True).first.bounding_box(), head.bounding_box()
    assert logo["x"] >= hb["x"] - 1


def test_data_use_buttons_follow_the_correction_switch(view):
    p = view(extra="&verberg=klopt_niet")
    p.get_by_role("tab", name="Controleren").click()
    expect(p.locator("[data-sectie='trust.inzage']")).to_be_visible()
    expect(p.locator("[data-sectie='trust.inzage'] [data-a=unknown]")).to_have_count(0)
    p = view()
    p.get_by_role("tab", name="Controleren").click()
    assert p.locator("[data-sectie='trust.inzage'] [data-a=unknown]").count() > 0
