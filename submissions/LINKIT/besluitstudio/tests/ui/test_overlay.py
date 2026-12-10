import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui


def test_overlay_hidden_for_residents(view):
    p = view(extra="&studio=0")
    assert p.get_by_label("Toon simulatie").count() == 0
    assert p.locator(".sim-marker").count() == 0


def test_overlay_marks_sections(view):
    p = view(extra="&officier=1")
    p.locator("details#st-weergave summary").click()
    p.get_by_label("Toon simulatie").check()
    marker = p.locator('[data-sectie="understand.waarom"] .sim-marker')
    expect(marker).to_be_visible()
    expect(p.get_by_text("Voorspelling met gesimuleerde lezers, geen test met inwoners")).to_be_visible()
    marker.locator("summary").click()
    expect(marker).to_contain_text("Tom")
