"""Each party in the dormer case sees its own message, actions, deadline and processing log."""

import pytest

from besluitstudio.profile.loader import load_profile

DAK = "DAK-LHT-2026-001"
F1, F3 = "fase_1_aanvraag_en_vergunning", "fase_3_beslissing_op_bezwaar"
AANVRAGERS, BUURMAN = "joost_en_sanne_bakker", "henk_de_wit"


@pytest.fixture
def rec(build):
    prof = load_profile("omgevingsvergunning-dakkapel")
    return lambda burger, fase: build(burger=burger, fase=fase, scenario=DAK, profile=prof)


def ids(r):
    return [a.id for a in r.acties]


def stappen(r):
    return [i.actie for i in r.inzage]


def test_applicant_can_report_wrong_facts_but_has_no_objection_deadline(rec):
    r = rec(AANVRAGERS, F1)
    assert "corrigeren" in ids(r) and "bezwaar" not in ids(r)
    assert r.termijn is None
    assert any("corrigeren" in f.acties for f in r.doorslaggevend)


def test_neighbour_gets_objection_and_deadline(rec):
    r = rec(BUURMAN, F1)
    assert "bezwaar" in ids(r) and r.termijn.soort == "bezwaar"
    assert "bezwaar maken" in r.kernzin


def test_neighbour_does_not_see_the_application_processing(rec):
    assert stappen(rec(BUURMAN, F1)) == []
    log = stappen(rec(BUURMAN, F3))
    assert "Gegevens ophalen" not in log and "Aanvraag aangepast door aanvrager" not in log
    assert "Hoorzitting" in log


def test_applicant_sees_own_processing_and_only_being_informed_of_the_objection(rec):
    log = stappen(rec(AANVRAGERS, F3))
    assert "Gegevens ophalen" in log
    assert "Hoorzitting" not in log and "Ontvankelijkheid" not in log
    assert any("vergunninghouder geïnformeerd" in s for s in log)


def test_decision_on_objection_is_worded_per_party(rec):
    assert "uw bezwaar" in rec(BUURMAN, F3).kernzin.lower()
    assert "uw vergunning" in rec(AANVRAGERS, F3).kernzin.lower()


def test_only_the_objector_can_appeal(rec):
    buur, aanvr = rec(BUURMAN, F3), rec(AANVRAGERS, F3)
    assert "beroep" in ids(buur) and buur.termijn.soort == "beroep"
    assert "beroep" not in ids(aanvr) and aanvr.termijn is None
