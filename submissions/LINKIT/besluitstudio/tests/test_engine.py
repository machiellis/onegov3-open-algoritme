from datetime import date

import pytest

from besluitstudio.engine.record import NotARecipient, canonical_facts
from besluitstudio.engine.values import format_waarde


def test_kernzin_filled(build):
    r = build()
    assert "Noor Jansen" in r.kernzin and "Lotte Jansen" in r.kernzin


def test_kernzin_english(build):
    r = build(taal="en")
    assert r.kernzin.startswith("You cannot get a passport") and not r.fallback


def test_unknown_language_falls_back(build):
    r = build(taal="ar")
    assert r.fallback and r.kernzin.startswith("U kunt nu geen paspoort")


def test_deadline(build):
    assert build().termijn.einddatum == date(2026, 6, 9)


def test_deadline_running(build):
    t = build(vandaag="2026-05-01").termijn
    assert t.dagen_over == 39 and not t.verlopen


def test_deadline_expired_not_negative(build):
    t = build(vandaag="2026-12-10").termijn
    assert t.verlopen and t.dagen_over == 0


def test_decisive_facts_max_four(build):
    assert 1 <= len(build().doorslaggevend) <= 4


def test_fact_value_formatted(build):
    erk = next(f for f in build().doorslaggevend if f.id == "erkenning")
    assert erk.waarde == "2019-03-11" and erk.weergave == "11 maart 2019"


def test_fact_actions_limited_to_phase(build):
    f2 = build(fase="fase_2_bezwaar")
    assert all("corrigeren" not in f.acties for f in f2.doorslaggevend)


def test_lotte_phase1_empty_docs(build):
    r = build(burger="lotte_jansen")
    assert r.documenten == [] and any(s.fase_id == "fase_1_aanvraag_en_besluit" for s in r.tijdlijn)


def test_timeline_status(build):
    assert [s.status for s in build(fase="fase_2_bezwaar").tijdlijn] == ["klaar", "nu", "later"]


def test_child_not_recipient(build):
    with pytest.raises(NotARecipient):
        build(burger="noor_jansen")


def test_unknown_phase_for_citizen(build):
    with pytest.raises(KeyError):
        build(fase="fase_9")


def test_every_sentence_has_source(build):
    r = build()
    zinnen = {b.zin for b in r.verantwoording}
    assert r.kernzin in zinnen and all(f.tekst in zinnen for f in r.doorslaggevend)


def test_inzage_from_audit_trail_is_mock(build):
    r = build()
    assert r.inzage and all(i.mock for i in r.inzage)


def test_facts_language_independent(build):
    assert canonical_facts(build(taal="nl")) == canonical_facts(build(taal="en"))


def test_deterministic(build):
    assert build() == build()


def test_format_empty_values():
    assert format_waarde(None, "nl") == "geen" and format_waarde([], "en") == "none"


def test_numbers_and_dates_are_formatted_per_language():
    from besluitstudio.engine.values import format_waarde

    assert format_waarde(324000, "nl") == "324.000"
    assert format_waarde(324000, "en") == "324,000"
    assert format_waarde(1981, "nl") == "1981"  # years stay as they are
    assert format_waarde(2.8, "nl") == "2,8"
    assert format_waarde(2.8, "en") == "2.8"


def test_placeholders_in_kernzin_are_formatted(build):
    from besluitstudio.profile.loader import load_profile

    woz = load_profile("woz-beschikking")
    rec = build(burger="inge_verhoeven", fase="fase_1_beschikking", scenario="WOZ-MSD-2026-001", profile=woz)
    assert "€ 324.000" in rec.kernzin and "1 januari 2025" in rec.kernzin


def test_algorithm_has_a_one_line_answer(build):
    assert build().algoritme.kort.startswith("Ja")
    assert build(taal="en").algoritme.kort.startswith("Yes")
