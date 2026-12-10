import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui


def test_case_sets_the_house_style(view):
    p = view()
    expect(p.locator("[data-huisstijl='rijksdienst'] .merk")).to_contain_text("Rijksdienst voor Burgerzaken")
    p = view(scenario="WOZ-MSD-2026-001", burger="inge_verhoeven", fase="fase_1_beschikking")
    expect(p.locator("[data-huisstijl='maasdelta'] .merk")).to_contain_text("Gemeente Maasdelta")


def test_studio_switches_the_house_style(view):
    p = view()
    p.locator("details#st-weergave summary").click()
    p.get_by_label("Huisstijl", exact=True).select_option("lindenhout")
    p.wait_for_url("**huisstijl=lindenhout**")
    p.wait_for_selector("[data-klaar='1']")
    expect(p.locator("[data-huisstijl='lindenhout'] .merk")).to_contain_text("Gemeente Lindenhout")


def test_resident_only_view_keeps_the_house_style(view):
    p = view(extra="&studio=0")
    expect(p.locator("[data-huisstijl='rijksdienst'] .merk-lint")).to_be_visible()


@pytest.mark.slow
@pytest.mark.parametrize("stijl", ["neutraal", "lindenhout", "maasdelta", "rijksdienst"])
def test_every_house_style_passes_axe(view, stijl):
    from tests.ui.test_view import AXE

    p = view(extra=f"&huisstijl={stijl}")
    # Wait until the theme stylesheet has replaced the default brand colour.
    p.wait_for_function("(() => { const l = document.getElementById('huisstijl-css'); return l && l.sheet })()")
    p.add_script_tag(url=AXE)
    result = p.evaluate(
        "async () => (await axe.run()).violations"
        ".filter(v => ['serious','critical'].includes(v.impact))"
        ".map(v => v.id + ': ' + v.nodes.length)"
    )
    assert result == []
