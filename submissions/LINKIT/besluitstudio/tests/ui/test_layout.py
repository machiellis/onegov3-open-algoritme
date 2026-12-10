import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui
FASE3 = "fase_3_beslissing_op_bezwaar"


def test_tools_sit_in_the_brand_bar(view):
    p = view()
    bar = p.locator(".burger .merk")
    expect(bar).to_contain_text("Taal:")
    expect(bar.get_by_role("combobox", name="Taal")).to_be_visible()
    expect(bar.get_by_role("button", name="Voorlezen")).to_be_visible()
    expect(bar.locator("[data-a=size]")).to_have_count(2)


def test_meta_shows_date_then_case_without_phase(view):
    p = view(scenario="GZG-LHT-2026-003", burger="daan_bos", fase="fase_2_correctie_brp")
    meta = p.locator(".head .meta")
    expect(meta).to_contain_text("Datum: 6 mei 2026")
    expect(meta).not_to_contain_text("Gegevens verbeterd")


def test_message_has_short_headline_and_body(view):
    p = view(scenario="GZG-LHT-2026-003", burger="daan_bos", fase="fase_2_correctie_brp")
    expect(p.locator(".headline")).to_have_text("U had gelijk: de BRP klopte niet.")
    body = p.locator(".kern-rest p")
    expect(body).to_have_count(3)
    expect(body.first).to_have_text("Wij hebben het verbeterd.")


def test_no_timeline_above_the_message_and_no_future_phases(view):
    p = view()
    resident = p.locator(".burger")
    expect(resident.locator(".tijdlijn")).to_have_count(0)
    assert "Beslissing op bezwaar" not in resident.inner_text()
    p.get_by_role("tab", name="Hulp & status").click()
    assert "Beslissing op bezwaar" not in resident.inner_text()


def test_previous_messages_are_listed_below_the_message(view):
    p = view(fase=FASE3)
    hist = p.locator("[data-sectie='tijdlijn']")
    expect(hist).to_contain_text("Eerdere berichten")
    expect(hist).to_contain_text("Aanvraag en besluit")
    expect(hist).to_contain_text("Bezwaar")
    assert hist.evaluate("h => !!(document.querySelector('.head').compareDocumentPosition(h) & 4)")


def test_buttons_name_the_real_actions(view):
    p = view()
    head = p.locator(".head")
    expect(head.get_by_role("button", name="Ik ben het niet eens")).to_be_visible()
    expect(head.get_by_role("button", name="Ik heb meer informatie")).to_be_visible()
    expect(p.get_by_role("button", name="Ik wil reageren")).to_have_count(0)


def test_action_button_opens_its_card(view):
    p = view()
    p.locator(".head").get_by_role("button", name="Ik ben het niet eens").click()
    expect(p.locator("#panel [data-sectie='act.bezwaar']")).to_be_visible()


def test_appeal_phase_shows_only_the_appeal(view):
    p = view(fase=FASE3)
    p.locator(".head").get_by_role("button", name="Naar de rechter").click()
    expect(p.locator("#panel [data-sectie='act.beroep']")).to_be_visible()
    expect(p.locator("#panel [data-sectie='act.aanvullen']")).to_have_count(0)
    expect(p.locator("#panel")).not_to_contain_text("Dit kan niet in deze fase")


def test_nothing_to_do_says_so(view):
    p = view(scenario="GZG-LHT-2026-003", burger="daan_bos", fase="fase_2_correctie_brp")
    expect(p.get_by_role("tab", name="Reageren")).to_have_count(0)
    expect(p.locator(".head")).to_contain_text("U hoeft nu niets te doen.")
    expect(p.locator(".head .btn.primary")).to_have_count(0)


def test_studio_switch_hides_reageren(view):
    p = view()
    p.locator("details#st-functies summary").click()
    p.get_by_label("Reageren (tab en knop)", exact=True).uncheck()
    expect(p.get_by_role("tab", name="Reageren")).to_have_count(0)
    expect(p.locator(".head").get_by_role("button", name="Ik ben het niet eens")).to_have_count(0)
    assert "verberg=reageren" in p.url


def test_what_now_list_opens_the_matching_card(view):
    p = view(fase=FASE3)
    p.locator("[data-sectie='understand.wat_nu']").get_by_role("button", name="Naar de rechter").click()
    expect(p.locator("#panel [data-sectie='act.beroep']")).to_be_visible()
