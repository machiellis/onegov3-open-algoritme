"""Feedback round: case switching, house styles, alignment, cursor, banner, studio hints, sizes."""

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui


def box(loc):
    return loc.bounding_box()


def test_switching_case_starts_at_the_first_step(view):
    p = view()
    p.get_by_label("Zaak", exact=True).select_option("DAK-LHT-2026-001")
    p.wait_for_url("**/DAK-LHT-2026-001/**")
    p.wait_for_selector("[data-klaar='1']")
    assert "fase=fase_0_vergunningcheck" in p.url
    p.get_by_label("Inwoner", exact=True).select_option("henk_de_wit")
    p.wait_for_url("**/henk_de_wit**")
    p.wait_for_selector("[data-klaar='1']")
    assert "fase=fase_1_aanvraag_en_vergunning" in p.url


def test_each_case_type_has_its_own_house_style(view):
    expect(view().locator("[data-huisstijl='rijksdienst'] .merk")).to_be_visible()
    dak = view(scenario="DAK-LHT-2026-001", burger="joost_en_sanne_bakker", fase="fase_1_aanvraag_en_vergunning")
    expect(dak.locator("[data-huisstijl='lindenhout'] .merk")).to_be_visible()
    woz = view(scenario="WOZ-MSD-2026-001", burger="inge_verhoeven", fase="fase_1_beschikking")
    expect(woz.locator("[data-huisstijl='maasdelta'] .merk")).to_be_visible()


def test_header_is_white(view):
    p = view()
    assert p.locator(".merk").evaluate("m => getComputedStyle(m).backgroundColor") == "rgb(255, 255, 255)"


def test_tab_dots_are_vertically_centred(view):
    p = view()
    for i in range(p.get_by_role("tab").count()):
        tab = p.get_by_role("tab").nth(i)
        t, d = box(tab), box(tab.locator(".dot"))
        assert abs((t["y"] + t["height"] / 2) - (d["y"] + d["height"] / 2)) <= 1.5


def test_sender_text_is_readable(view):
    p = view()
    size = p.locator(".brand strong").evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
    sub = p.locator(".brand small").evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
    assert size >= 19 and sub >= 15


def test_everything_clickable_shows_a_pointer(view):
    p = view()
    p.get_by_role("tab", name="Hulp & status").click()
    wrong = p.evaluate(
        "() => [...document.querySelectorAll('button:not([disabled]), summary, select, [role=tab], "
        "input[type=checkbox], input[type=radio], label.check')]"
        ".filter(e => getComputedStyle(e).cursor !== 'pointer').map(e => e.outerHTML.slice(0, 60))"
    )
    assert wrong == []


def test_simulation_banner_sits_below_the_header(view):
    p = view(extra="&sim=1")
    p.wait_for_selector(".sim-label")
    assert box(p.locator(".sim-label"))["y"] >= box(p.locator(".merk"))["y"] + box(p.locator(".merk"))["height"]


def test_studio_says_where_a_function_lives(view):
    p = view()
    expect(p.locator(".functie:has(#st-f-machtigen)")).to_contain_text("Hulp & status")
    expect(p.locator(".functie:has(#st-f-papier)")).to_contain_text("Hulp & status")


def test_text_size_is_a_segmented_control(view):
    p = view()
    seg = p.get_by_role("group", name="Tekstgrootte")
    expect(seg.locator("[data-a=size]")).to_have_count(2)


def test_containers_are_less_rounded(view):
    p = view()
    for sel in [".head", ".card"]:
        r = p.locator(sel).first.evaluate("e => parseFloat(getComputedStyle(e).borderTopLeftRadius)")
        assert r <= 6, sel
