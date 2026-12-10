import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui


def test_whatif_tab_shows_result_and_disclaimer(view):
    p = view()
    p.get_by_role("tab", name="Wat als").click()
    q = p.locator('[data-sectie="whatif.vooraf"]')
    q.get_by_role("group", name="getrouwd", exact=False).first.get_by_label("Nee").check()
    q.locator("fieldset").nth(1).get_by_label("Ja").check()
    q.locator("fieldset").nth(2).get_by_label("Nee").check()
    q.get_by_role("button", name="Bekijk de uitkomst").click()
    expect(q.locator("[role=status]")).to_contain_text("Dit is geen besluit")
    expect(q.locator("[role=status]")).to_contain_text("moeder")
