import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui
STUDIO = "aside[aria-label='Besluitstudio-instellingen']"


def test_studio_panel_is_separate_from_resident_view(view):
    p = view()
    expect(p.locator(STUDIO)).to_be_visible()
    p.locator("details#st-weergave summary").click()
    for label in ("Zaak", "Inwoner", "Fase", "Profielversie", "Toon simulatie", "Toon demo-meldingen"):
        expect(p.locator(STUDIO).get_by_label(label, exact=True)).to_be_visible()
    resident = p.locator("main#app .preview")
    assert resident.get_by_label("Zaak", exact=True).count() == 0
    assert resident.get_by_label("Toon simulatie", exact=True).count() == 0


def test_resident_only_view_without_studio(view):
    p = view(extra="&studio=0")
    assert p.locator(STUDIO).count() == 0
    expect(p.locator('[data-sectie="understand.kernzin"]')).to_be_visible()


def test_resident_history_is_display_only(view):
    p = view(fase="fase_3_beslissing_op_bezwaar")
    tl = p.locator('[data-sectie="tijdlijn"]')
    expect(tl).to_contain_text("Bezwaar")
    assert tl.get_by_role("button").count() == 0 and tl.get_by_role("link").count() == 0


def test_switch_resident_from_studio(view):
    p = view()
    p.get_by_label("Inwoner", exact=True).select_option("lotte_jansen")
    p.wait_for_url("**/lotte_jansen**")
    p.wait_for_selector("[data-klaar='1']")
    expect(p.get_by_label("Inwoner", exact=True)).to_have_value("lotte_jansen")


def test_switch_case_from_studio(view):
    p = view()
    p.get_by_label("Zaak", exact=True).select_option("WOZ-MSD-2026-001")
    p.wait_for_url("**/WOZ-MSD-2026-001/inge_verhoeven**")
    p.wait_for_selector("[data-klaar='1']")
    # A new case starts with the letter, in the new body's house style.
    expect(p.locator(".papier .kern")).to_contain_text("WOZ-waarde")
    expect(p.locator(".papier")).to_have_attribute("data-huisstijl", "maasdelta")


def test_profile_version_from_studio(view):
    p = view()
    p.locator("details#st-weergave summary").click()
    p.get_by_label("Profielversie", exact=True).select_option("1")
    p.wait_for_url("**versie=1**")
    p.wait_for_selector("[data-klaar='1']")
    expect(p.get_by_label("Profielversie", exact=True)).to_have_value("1")


def test_demo_notices_off_by_default_and_toggle(view):
    p = view()
    assert p.locator(".banner").count() == 0
    assert p.locator(".label-sim").count() == 0
    resident = p.locator(".preview").inner_text().lower()
    assert "fictief" not in resident and "verzonnen" not in resident and "demo" not in resident
    p.locator("details#st-weergave summary").click()
    p.get_by_label("Toon demo-meldingen", exact=True).check()
    expect(p.locator(".banner")).to_be_visible()
    p.locator('[data-sectie="understand.waarom"] .fact').first.get_by_role(
        "button", name="Klopt niet", exact=True
    ).click()
    p.get_by_label("Wat klopt er niet?").fill("Test")
    p.get_by_role("button", name="Verstuur").first.click()
    expect(p.locator('[data-sectie="understand.waarom"] [role=status]')).to_contain_text("niets verstuurd")


def test_next_step_link_advances_the_phase(view):
    p = view()
    p.get_by_role("button", name="Volgende stap").click()
    p.wait_for_url("**fase=fase_2_bezwaar**")
    p.wait_for_selector("[data-klaar='1']")
    expect(p.get_by_label("Fase", exact=True)).to_have_value("fase_2_bezwaar")


def test_no_next_step_on_the_last_phase(view):
    p = view(fase="fase_3_beslissing_op_bezwaar")
    expect(p.get_by_role("button", name="Volgende stap")).to_have_count(0)


def test_last_step_offers_start_again(view):
    p = view(fase="fase_3_beslissing_op_bezwaar")
    link = p.locator(".studio-volgende")
    expect(link).to_have_text("↻ Opnieuw")
    expect(p.get_by_role("button", name="Opnieuw")).to_be_visible()
    link.click()
    p.wait_for_url("**fase=fase_1_aanvraag_en_besluit**")
    p.wait_for_selector("[data-klaar='1']")
    expect(p.get_by_label("Fase", exact=True)).to_have_value("fase_1_aanvraag_en_besluit")
    # back at the first step: the letter again
    expect(p.locator(".papier")).to_be_visible()


def test_single_step_flow_has_no_start_again(view):
    p = view(scenario="GZG-LHT-2026-002", burger="eva_de_vries", fase="fase_1_gezag_niet_te_bepalen")
    expect(p.locator(".studio-volgende")).to_have_count(0)
