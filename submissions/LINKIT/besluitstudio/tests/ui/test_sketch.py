"""Layout from the refined Figma sketch (proposal part A)."""

import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui
WEEKDAG = re.compile(r"(maandag|dinsdag|woensdag|donderdag|vrijdag|zaterdag|zondag) \d{1,2} \w+ \d{4}")


def test_meta_has_date_left_and_case_right(view):
    p = view(scenario="GZG-LHT-2026-003", burger="daan_bos", fase="fase_2_correctie_brp")
    expect(p.locator(".head .meta .meta-datum")).to_have_text("Datum: 6 mei 2026")
    expect(p.locator(".head .meta .meta-zaak")).to_have_text("Zaak: GZG-LHT-2026-003")


def test_deadline_sits_next_to_the_buttons_with_weekday(view):
    p = view()
    pill = p.locator(".head [data-sectie='understand.termijn']")
    expect(pill).to_contain_text("Reageer uiterlijk op")
    expect(pill).to_contain_text(WEEKDAG)
    expect(pill).to_contain_text("nog 39 dagen")
    expect(p.locator(".wrap > [data-sectie='understand.termijn']")).to_have_count(0)


def test_deadline_explanation_moved_to_reageren(view):
    p = view()
    p.get_by_role("tab", name="Reageren").click()
    expect(p.locator("[data-sectie='act.termijn']")).to_contain_text("Bellen of mailen stopt de termijn niet")


def test_why_counts_the_facts(view):
    p = view()
    waarom = p.locator("[data-sectie='understand.waarom']")
    expect(waarom).to_contain_text("Deze 3 feiten gaven de doorslag.")
    expect(waarom.get_by_role("button", name="Klopt niet", exact=True)).to_have_count(3)


def test_computer_summary_answers_directly(view):
    p = view()
    expect(p.locator("[data-sectie='understand.computer'] summary")).to_contain_text(
        "Ja, om het gezag te bepalen. De burgemeester besliste."
    )
