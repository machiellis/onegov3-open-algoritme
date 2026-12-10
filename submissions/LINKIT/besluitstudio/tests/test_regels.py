import pytest

from besluitstudio.engine.record import canonical_facts
from besluitstudio.engine.regels import toetsing
from besluitstudio.profile.loader import load_profile

DAK = "DAK-LHT-2026-001"


@pytest.fixture
def dak(build):
    prof = load_profile("omgevingsvergunning-dakkapel")
    return lambda fase="fase_1_aanvraag_en_vergunning": build(
        burger="joost_en_sanne_bakker", fase=fase, scenario=DAK, profile=prof
    )


def feit(record, fid):
    return next(f for f in [*record.doorslaggevend, *record.overige_gegevens] if f.id == fid)


def test_fact_shows_the_rule_and_result(dak):
    [r] = feit(dak(), "afstand_zijkant").regels
    assert r.regel == "OP-3.4.1-e"
    assert r.eis == "min. 0,75 m aan beide kanten"
    assert r.voldoet is True
    assert r.bron == "Omgevingsplan Lindenhout-Noord (SIM) art. 3.4.1 e"


def test_unmet_rule_is_reported(dak):
    [r] = feit(dak(), "dakvlak").regels
    assert r.regel == "BBL-2.29b-0" and r.voldoet is False  # still logged as not met; shown as a procedure rule


def test_latest_result_wins(dak):
    [r] = feit(dak(), "kozijnkleur").regels
    assert r.voldoet is True  # first rejected, met after the adjustment


def test_rule_not_yet_checked_has_no_result(scenarios):
    [r] = toetsing(scenarios[DAK].raw, "fase_0_vergunningcheck", ["OP-3.4.1-e"])
    assert r.eis == "min. 0,75 m aan beide kanten" and r.voldoet is None


def test_idem_source_is_expanded(scenarios):
    [r] = toetsing(scenarios[DAK].raw, "fase_1_aanvraag_en_vergunning", ["UIT-2.2"])
    assert r.bron.startswith("Omgevingsplan (SIM), regels uiterlijk bouwwerken") and r.bron.endswith("criterium 2.2")


def test_unknown_rule_is_skipped(scenarios):
    assert toetsing(scenarios[DAK].raw, "fase_1_aanvraag_en_vergunning", ["BESTAAT-NIET"]) == []


def test_rules_do_not_change_the_ledger(dak):
    assert "regels" not in str(canonical_facts(dak()))


def test_cases_without_rules_show_none(build):
    assert all(f.regels == [] for f in build().doorslaggevend)


def test_procedure_rule_explains_the_route(dak):
    [r] = feit(dak(), "dakvlak").regels
    assert r.soort == "procedure"
    assert "vergunning" in r.uitleg


def test_requirement_is_the_default_kind(dak):
    [r] = feit(dak(), "breedte").regels
    assert r.soort == "eis" and r.uitleg is None
