"""The paper letter comes first on a person's first step; the QR code and the studio switch lead to Mijn besluit."""

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui

BRIEF = "&weergave="  # an empty value: let the app decide (letter on the first step)
DAK, BAKKER = "DAK-LHT-2026-001", "joost_en_sanne_bakker"


def test_first_step_opens_with_the_letter(view):
    p = view(extra=BRIEF)
    expect(p.locator(".papier")).to_be_visible()
    expect(p.locator(".papier")).to_contain_text("Beukenlaan 7")
    expect(p.locator(".tabs")).to_have_count(0)


def test_every_page_has_the_fold_gradient(view):
    p = view(extra=BRIEF)
    bgs = p.locator(".papier .pagina").evaluate_all("ps => ps.map(e => getComputedStyle(e).backgroundImage)")
    assert bgs and all("linear-gradient" in bg for bg in bgs)


A4 = "ps => ps.map(e => e.getBoundingClientRect()).map(r => r.height / r.width)"
OVERLOOP = "xs => xs.filter(e => e.scrollHeight > e.clientHeight + 1).length"


@pytest.mark.parametrize("breedte", [1280, 1000])
def test_pages_are_a4_and_nothing_is_cut_off(view, breedte):
    p = view(extra=BRIEF)
    p.set_viewport_size({"width": breedte, "height": 800})
    p.wait_for_timeout(100)
    verhoudingen = p.locator(".papier .pagina").evaluate_all(A4)
    assert verhoudingen and all(abs(v - 297 / 210) < 0.01 for v in verhoudingen)
    assert p.locator(".papier .pagina-inhoud").evaluate_all(OVERLOOP) == 0


def test_long_letter_continues_on_a_second_page(view):
    p = view(extra=BRIEF)
    expect(p.locator(".papier .pagina")).to_have_count(2)
    expect(p.locator(".papier .paginanummer").first).to_have_text("Pagina 1 van 2")
    # the letter ends on the last page
    expect(p.locator(".papier .pagina").last).to_contain_text("Met vriendelijke groet")


def test_heading_is_never_last_on_a_page(view):
    p = view(extra=BRIEF)
    laatste = p.locator(".papier .pagina-inhoud").evaluate_all("xs => xs.map(x => x.lastElementChild.tagName)")
    assert not [t for t in laatste if t in ("H1", "H2")]


def test_stand_alone_letter_page_is_paginated_too(page, server):
    page.set_viewport_size({"width": 1280, "height": 800})
    page.goto(f"{server}/v1/scenarios/GZG-LHT-2026-001/burgers/ruben_pietersen/brief?fase=fase_1_aanvraag_en_besluit")
    expect(page.locator(".papier .pagina")).to_have_count(2)
    assert page.locator(".papier .pagina-inhoud").evaluate_all(OVERLOOP) == 0


def test_letter_uses_house_style(view):
    p = view(extra=BRIEF)
    expect(p.locator(".papier")).to_have_attribute("data-huisstijl", "rijksdienst")
    expect(p.locator(".papier .merk-lint")).to_be_visible()


def test_clicking_the_qr_code_opens_mijn_besluit(view):
    p = view(extra=BRIEF)
    p.locator(".papier a.qr").click()
    expect(p.locator(".tabs")).to_be_visible()
    expect(p.locator(".papier")).to_have_count(0)
    assert "weergave=besluit" in p.url


def test_studio_switch_toggles_letter_and_page(view):
    p = view(extra=BRIEF)
    seg = p.get_by_role("group", name="Weergave voor de inwoner")
    expect(seg.get_by_role("button", name="Brief")).to_have_attribute("aria-pressed", "true")
    seg.get_by_role("button", name="Mijn besluit").click()
    expect(p.locator(".tabs")).to_be_visible()
    expect(seg.get_by_role("button", name="Mijn besluit")).to_have_attribute("aria-pressed", "true")
    seg.get_by_role("button", name="Brief").click()
    expect(p.locator(".papier")).to_be_visible()


def test_switch_sits_after_phase_and_next_step(view):
    p = view(scenario=DAK, burger=BAKKER, fase="fase_0_vergunningcheck", extra=BRIEF)
    order = p.evaluate(
        "() => [...document.querySelectorAll('#st-fase, .studio-volgende, .studio-weergave')]"
        ".map(e => e.className || e.id)"
    )
    assert order == ["st-fase", "studio-volgende", "segment studio-weergave"]


def test_later_step_has_no_letter_and_no_switch(view):
    p = view(scenario=DAK, burger=BAKKER, fase="fase_1_aanvraag_en_vergunning", extra=BRIEF)
    expect(p.locator(".papier")).to_have_count(0)
    expect(p.locator(".studio-weergave")).to_have_count(0)
    expect(p.locator(".tabs")).to_be_visible()


def test_resident_view_without_studio_shows_letter_first(view):
    p = view(extra=BRIEF + "&studio=0")
    expect(p.locator(".papier")).to_be_visible()
    expect(p.locator(".studio")).to_have_count(0)


def test_switching_resident_starts_with_the_letter(view):
    p = view(extra="&weergave=besluit")
    expect(p.locator(".tabs")).to_be_visible()
    p.select_option("#st-inwoner", "lotte_jansen")
    p.wait_for_selector("[data-klaar='1']")
    expect(p.locator(".papier")).to_be_visible()
    assert "weergave=" not in p.url


def test_letter_passes_axe(view):
    from tests.ui.test_view import AXE

    p = view(extra=BRIEF)
    p.add_script_tag(url=AXE)
    result = p.evaluate(
        "async () => (await axe.run()).violations"
        ".filter(v => ['serious','critical'].includes(v.impact))"
        ".map(v => v.id + ': ' + v.nodes.map(n => n.target).join(' '))"
    )
    assert result == []


EERSTE_STAPPEN = [
    ("GZG-LHT-2026-001", "ruben_pietersen", "fase_1_aanvraag_en_besluit"),
    ("GZG-LHT-2026-001", "lotte_jansen", "fase_1_aanvraag_en_besluit"),
    ("GZG-LHT-2026-002", "eva_de_vries", "fase_1_gezag_niet_te_bepalen"),
    ("GZG-LHT-2026-003", "daan_bos", "fase_1_aanvraag_gegevens_onjuist"),
    ("GZG-LHT-2026-004", "yusuf_haddad", "fase_1_aanvraag_gezamenlijk_gezag"),
    ("DAK-LHT-2026-001", "joost_en_sanne_bakker", "fase_0_vergunningcheck"),
    ("DAK-LHT-2026-001", "henk_de_wit", "fase_1_aanvraag_en_vergunning"),
    ("WOZ-MSD-2026-001", "inge_verhoeven", "fase_1_beschikking"),
]


@pytest.mark.parametrize("breedte", [1400, 1000])
@pytest.mark.parametrize(("scenario", "burger", "fase"), EERSTE_STAPPEN)
def test_qr_code_is_on_the_first_page(view, scenario, burger, fase, breedte):
    p = view(scenario=scenario, burger=burger, fase=fase, extra=BRIEF)
    p.set_viewport_size({"width": breedte, "height": 800})
    p.wait_for_timeout(100)
    expect(p.locator(".papier .pagina").first.locator(".qr-blok")).to_have_count(1)
    assert p.locator(".papier .pagina-inhoud").evaluate_all(OVERLOOP) == 0
    # the sheet fits the preview: it is scaled, never cut off at the side
    papier, bureau = p.locator(".papier").bounding_box(), p.locator(".bureau").bounding_box()
    assert papier["x"] >= bureau["x"] and papier["x"] + papier["width"] <= bureau["x"] + bureau["width"] + 1


def test_fold_shade_is_very_light(view):
    p = view(extra=BRIEF)
    bg = p.locator(".papier .pagina").first.evaluate("e => getComputedStyle(e).backgroundImage")
    assert "rgb(248, 248, 248)" in bg


@pytest.mark.parametrize(("scenario", "burger", "fase"), EERSTE_STAPPEN)
def test_split_lists_are_joined_again_on_one_page(view, scenario, burger, fase):
    p = view(scenario=scenario, burger=burger, fase=fase, extra=BRIEF)
    # a continued list may only open a page, never sit right after another list
    dubbel = p.locator(".papier ul + ul[data-vervolg], .papier ol + ol[data-vervolg]")
    expect(dubbel).to_have_count(0)


def test_qr_block_has_no_background(view):
    p = view(extra=BRIEF)
    kleur = p.locator(".papier .qr-blok").evaluate("e => getComputedStyle(e).backgroundColor")
    assert kleur == "rgba(0, 0, 0, 0)"


VERHOUDING = "(el) => el.getBoundingClientRect().width / el.closest('.pagina').getBoundingClientRect().width"


def test_emblem_grows_with_the_sheet(view):
    p = view(scenario=DAK, burger="henk_de_wit", fase="fase_1_aanvraag_en_vergunning", extra=BRIEF)
    # same share of the sheet width as a 48px emblem on a 794px A4 sheet
    assert abs(p.locator(".papier .merk img").evaluate(VERHOUDING) - 48 / 794) < 0.002


def test_rijks_band_grows_with_the_sheet(view):
    p = view(extra=BRIEF)
    assert abs(p.locator(".papier .merk-lint").evaluate(VERHOUDING) - 44 / 794) < 0.002
    fs = p.locator(".papier .merk-naam").evaluate(
        "el => parseFloat(getComputedStyle(el).fontSize) / el.closest('.pagina').offsetWidth"
    )
    assert abs(fs - 16.8 / 794) < 0.0005


def test_salutation_has_room_above_it(view):
    p = view(extra=BRIEF)
    p.set_viewport_size({"width": 1400, "height": 900})
    p.wait_for_timeout(100)
    gat = p.evaluate(
        "() => document.querySelector('.papier .aanhef').getBoundingClientRect().top"
        " - document.querySelector('.papier .kenmerken').getBoundingClientRect().bottom"
    )
    assert gat >= 55
