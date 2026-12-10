import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui
AXE = "https://cdn.jsdelivr.net/npm/axe-core@4.10.2/axe.min.js"


def test_decision_above_fold(view):
    p = view()
    box = p.locator('[data-sectie="understand.kernzin"]').bounding_box()
    assert box and box["y"] + box["height"] <= 720
    assert "Lotte Jansen" in p.locator('[data-sectie="understand.kernzin"]').inner_text()


def test_every_actionable_fact_has_button(view):
    p = view()
    facts = p.locator('[data-sectie="understand.waarom"] > .fact')
    assert facts.count() == 3
    for i in range(facts.count()):
        assert facts.nth(i).get_by_role("button", name="Klopt niet", exact=True).count() == 1


def test_countdown_shows_39_days(view):
    assert "nog 39 dagen" in view().locator('[data-sectie="understand.termijn"]').inner_text()


def test_switch_to_english(view):
    p = view()
    p.get_by_role("combobox", name="Taal", exact=True).select_option("en")
    p.wait_for_selector("html[lang='en'][data-klaar='1']")
    assert "You cannot get a passport" in p.locator('[data-sectie="understand.kernzin"]').inner_text()


def test_lotte_phase1_shows_no_documents_message(view):
    p = view(burger="lotte_jansen")
    assert "geen brieven" in p.locator('[data-sectie="understand.documenten"]').inner_text()


def test_phase_switch_from_studio(view):
    p = view()
    p.get_by_label("Fase", exact=True).select_option("fase_3_beslissing_op_bezwaar")
    p.wait_for_url("**fase=fase_3_beslissing_op_bezwaar**")
    p.wait_for_selector("[data-klaar='1']")
    assert "opnieuw gekeken" in p.locator('[data-sectie="understand.kernzin"]').inner_text()


def test_check_code_verifies_and_tamper_fails(view):
    p = view()
    p.get_by_role("tab", name="Controleren").click()
    p.get_by_role("button", name="Neem over").click()
    p.get_by_role("button", name="Controleer").click()
    assert "De code klopt" in p.locator('[data-sectie="trust.controlecode"]').inner_text()
    p.locator("summary", has_text="Hoe werkt dit").click()
    p.get_by_label("Demo: doe alsof iemand achteraf een feit verandert").check()
    p.get_by_role("button", name="Controleer").click()
    assert "past niet" in p.locator('[data-sectie="trust.controlecode"]').inner_text()


def test_correction_submit_shows_mock_receipt(view):
    p = view()
    p.locator('[data-sectie="understand.waarom"] .fact').first.get_by_role(
        "button", name="Klopt niet", exact=True
    ).click()
    p.get_by_label("Wat klopt er niet?").fill("Wij waren getrouwd.")
    p.get_by_role("button", name="Verstuur").first.click()
    expect(p.locator('[data-sectie="understand.waarom"] [role=status]')).to_contain_text("Ontvangen")
    expect(p.locator('[data-sectie="understand.waarom"] [role=status]')).not_to_contain_text("niets verstuurd")


def test_original_letter_toggle(view):
    p = view()
    p.locator('[data-sectie="understand.documenten"] summary').last.click()
    assert "Geachte heer Pietersen" in p.locator('[data-sectie="understand.documenten"]').inner_text()


def test_unknown_language_shows_fallback_notice(view):
    p = view(taal="ar")
    assert p.locator("[data-sectie='taal.fallback']").is_visible()


def test_axe_no_serious_violations(view):
    p = view()
    p.add_script_tag(url=AXE)
    result = p.evaluate(
        "async () => (await axe.run()).violations"
        ".filter(v => ['serious','critical'].includes(v.impact))"
        ".map(v => v.id + ': ' + v.nodes.length)"
    )
    assert result == []


RECIPIENTS = [
    ("GZG-LHT-2026-001", "ruben_pietersen"),
    ("GZG-LHT-2026-001", "lotte_jansen"),
    ("DAK-LHT-2026-001", "joost_en_sanne_bakker"),
    ("DAK-LHT-2026-001", "henk_de_wit"),
    ("WOZ-MSD-2026-001", "inge_verhoeven"),
    ("GZG-LHT-2026-002", "eva_de_vries"),
    ("GZG-LHT-2026-003", "daan_bos"),
    ("GZG-LHT-2026-004", "yusuf_haddad"),
]


@pytest.mark.parametrize(("scenario", "burger"), RECIPIENTS)
def test_every_recipient_view_opens(page, server, scenario, burger):
    page.goto(f"{server}/burger/{scenario}/{burger}?weergave=besluit")
    page.wait_for_selector("[data-klaar='1']")
    expect(page.locator('[data-sectie="understand.kernzin"]')).not_to_be_empty()
    assert page.locator(".err").count() == 0


def test_non_recipient_sees_friendly_message(page, server):
    page.goto(f"{server}/burger/GZG-LHT-2026-001/noor_jansen")
    page.wait_for_selector("[data-klaar='1']")
    expect(page.locator(".err")).to_contain_text("ontvangt geen documenten")


def test_code_from_other_phase_is_recognised(view, server):
    import json
    import urllib.request

    url = f"{server}/v1/scenarios/GZG-LHT-2026-001/burgers/ruben_pietersen/uitleg?fase=fase_3_beslissing_op_bezwaar"
    code = json.load(urllib.request.urlopen(url))["controlecode"]
    p = view()
    p.get_by_role("tab", name="Controleren").click()
    p.get_by_label("Code").fill(code)
    p.get_by_role("button", name="Controleer").click()
    status = p.locator('[data-sectie="trust.controlecode"] [role=status]')
    expect(status).to_contain_text("andere fase")
    expect(status).not_to_contain_text("past niet")


def test_english_timeline_has_no_dutch_phase_names(view):
    p = view(taal="en", fase="fase_3_beslissing_op_bezwaar")
    text = p.locator('[data-sectie="tijdlijn"]').inner_text().lower()
    assert "aanvraag" not in text and "bezwaar" not in text, text
