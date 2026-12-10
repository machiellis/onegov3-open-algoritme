import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui
DAK = dict(scenario="DAK-LHT-2026-001", burger="joost_en_sanne_bakker", fase="fase_1_aanvraag_en_vergunning")
DAK3 = {**DAK, "fase": "fase_3_beslissing_op_bezwaar"}  # a phase without corrections


def test_fact_shows_rule_line(view):
    p = view(scenario="DAK-LHT-2026-001", burger="joost_en_sanne_bakker", fase="fase_1_aanvraag_en_vergunning")
    waarom = p.locator("[data-sectie='understand.waarom']")
    ok = waarom.locator(".regel-ok")
    expect(ok.filter(has_text="min. 0,75 m aan beide kanten")).to_have_count(1)
    expect(ok.first).to_contain_text("Voldoet aan de regel")
    expect(waarom.locator(".regel-niet")).to_have_count(0)


def test_procedure_rule_is_neutral(view):
    p = view(**DAK)
    regel = p.locator("[data-sectie='understand.waarom'] .regel-procedure")
    expect(regel).to_contain_text("vergunning")
    expect(regel).to_contain_text("achterdakvlak of niet-openbaar zijdakvlak")
    expect(regel).not_to_contain_text("Voldoet niet")
    expect(regel).not_to_contain_text("ℹ")


def test_other_facts_sit_in_the_why_box(view):
    p = view(**DAK)
    waarom = p.locator(".card[data-sectie='understand.waarom']")
    summary = waarom.locator("[data-sectie='understand.gegevens'] summary")
    expect(summary).to_contain_text("Andere gegevens die we gebruikten")
    expect(p.locator(".card[data-sectie='understand.gegevens']")).to_have_count(0)


def test_intro_does_not_mention_correction_when_phase_has_none(view):
    p = view(**DAK3)
    expect(p.locator("[data-sectie='understand.waarom']")).not_to_contain_text("Klopt niet")
    expect(p.get_by_role("button", name="Klopt niet", exact=True)).to_have_count(0)


def test_studio_marks_functions_this_phase_does_not_offer(view):
    p = view(**DAK3)
    expect(p.locator("label:has(#st-f-klopt_niet)")).to_contain_text("niet in deze fase")
    p = view()
    expect(p.locator("label:has(#st-f-klopt_niet)")).not_to_contain_text("niet in deze fase")


def test_applicant_can_report_a_wrong_fact(view):
    p = view(**DAK)
    expect(
        p.locator("[data-sectie='understand.waarom'] > .fact").first.get_by_role(
            "button", name="Klopt niet", exact=True
        )
    ).to_be_visible()


def test_fact_row_layout(view):
    p = view(**DAK)
    fact = p.locator("[data-sectie='understand.waarom'] > .fact").nth(1)
    expect(fact.locator(":scope > .key")).to_have_text("beslissend")
    expect(fact.locator(".src")).to_have_text("Bron: bouwtekening bij de aanvraag, beheerder: aanvragers")
    # order: fact line, then the rule, then the source
    assert fact.locator(".regel").evaluate(
        "(r) => !!(r.compareDocumentPosition(r.parentElement.querySelector('.src')) & 4)"
    )
    assert fact.locator(".feit").evaluate(
        "(f) => !!(f.compareDocumentPosition(f.parentElement.querySelector('.regel')) & 4)"
    )


def test_other_facts_have_no_empty_badge_column(view):
    p = view(**DAK)
    p.locator("#meer summary").click()
    other = p.locator("[data-sectie='understand.gegevens'] .fact").first
    expect(other.locator(".key")).to_have_count(0)
    expect(other.locator(".src")).not_to_contain_text("·")
