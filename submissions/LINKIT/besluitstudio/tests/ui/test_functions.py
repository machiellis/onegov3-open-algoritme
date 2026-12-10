import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui


def test_studio_hides_letter_check(view):
    p = view()
    p.get_by_role("tab", name="Controleren").click()
    expect(p.locator("[data-sectie='trust.controlecode']")).to_be_visible()
    p.locator("details#st-functies summary").click()
    p.get_by_label("Brief controleren", exact=True).uncheck()
    expect(p.locator("[data-sectie='trust.controlecode']")).to_have_count(0)
    assert "verberg=controleren" in p.url
    expect(p.locator("[data-sectie='trust.inzage']")).to_be_visible()


def test_hidden_functions_survive_reload(view):
    p = view(extra="&verberg=controleren")
    expect(p.get_by_label("Brief controleren", exact=True)).not_to_be_checked()
    p.get_by_role("tab", name="Mijn gegevens").click()
    expect(p.locator("[data-sectie='trust.controlecode']")).to_have_count(0)


def test_hide_this_is_wrong(view):
    p = view(extra="&verberg=klopt_niet")
    expect(p.get_by_role("button", name="Klopt niet", exact=True)).to_have_count(0)
    expect(p.locator("[data-sectie='understand.wat_nu']")).not_to_contain_text("Dit klopt niet")
    expect(p.locator("[data-sectie='understand.waarom']")).not_to_contain_text("Klopt niet")


def test_tab_disappears_when_all_its_functions_are_hidden(view):
    p = view(extra="&verberg=controleren,inzage")
    expect(p.get_by_role("tab", name="Controleren")).to_have_count(0)
    p = view(extra="&verberg=aanvullen,bezwaar")
    expect(p.get_by_role("tab", name="Reageren")).to_have_count(0)
    expect(p.locator(".head .btn.primary")).to_have_count(0)


def test_resident_only_view_respects_hidden_functions(view):
    p = view(extra="&studio=0&verberg=klopt_niet,voorlezen,wat_als")
    expect(p.get_by_role("button", name="Klopt niet", exact=True)).to_have_count(0)
    expect(p.get_by_role("button", name="Voorlezen")).to_have_count(0)
    expect(p.get_by_role("tab", name="Wat als")).to_have_count(0)


def test_unknown_function_names_are_ignored(view):
    p = view(extra="&verberg=bestaat_niet")
    expect(p.get_by_role("tab")).to_have_count(5)


def test_trust_tab_is_renamed_without_letter_check(view):
    p = view(extra="&verberg=controleren")
    expect(p.get_by_role("tab", name="Controleren")).to_have_count(0)
    expect(p.get_by_role("tab", name="Mijn gegevens")).to_be_visible()
    p = view(taal="en", extra="&verberg=controleren")
    expect(p.get_by_role("tab", name="My information")).to_be_visible()


HENK = dict(scenario="DAK-LHT-2026-001", burger="henk_de_wit", fase="fase_1_aanvraag_en_vergunning")


def test_empty_data_use_list_is_hidden(view):
    p = view(**HENK)
    p.get_by_role("tab", name="Controleren").click()
    expect(p.locator("[data-sectie='trust.controlecode']")).to_be_visible()
    expect(p.locator("[data-sectie='trust.inzage']")).to_have_count(0)
    expect(p.locator("label:has(#st-f-inzage)")).to_contain_text("niet in deze fase")


def test_tab_hidden_when_nothing_left_to_check(view):
    p = view(**HENK, extra="&verberg=controleren")
    expect(p.get_by_role("tab", name="Mijn gegevens")).to_have_count(0)
    expect(p.get_by_role("tab", name="Controleren")).to_have_count(0)
