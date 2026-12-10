from datetime import date


def test_loads_three_scenarios(scenarios):
    assert {"GZG-LHT-2026-001", "DAK-LHT-2026-001", "WOZ-MSD-2026-001"} <= set(scenarios)


def test_phases_in_order(scenarios):
    ids = [f.id for f in scenarios["DAK-LHT-2026-001"].fases]
    assert ids == [
        "fase_0_vergunningcheck",
        "fase_1_aanvraag_en_vergunning",
        "fase_2_bezwaar",
        "fase_3_beslissing_op_bezwaar",
    ]


def test_documents_for_ruben_phase1(scenarios):
    docs = scenarios["GZG-LHT-2026-001"].documenten_voor("ruben_pietersen", "fase_1_aanvraag_en_besluit")
    assert [d.document for d in docs] == ["Verzoek aanvullen aanvraag", "Besluit op aanvraag"]


def test_internal_never_returned(scenarios):
    s = scenarios["GZG-LHT-2026-001"]
    for b in s.burgers:
        for f in s.fases:
            assert all(not d.intern for d in s.documenten_voor(b, f.id))


def test_lotte_has_no_docs_in_phase1(scenarios):
    assert scenarios["GZG-LHT-2026-001"].documenten_voor("lotte_jansen", "fase_1_aanvraag_en_besluit") == []


def test_document_with_inhoud_loads(scenarios):
    docs = scenarios["WOZ-MSD-2026-001"].documenten_voor("inge_verhoeven", "fase_1_beschikking")
    tax = next(d for d in docs if d.document == "Taxatieverslag")
    assert tax.tekst is None and tax.inhoud


def test_decision_date(scenarios):
    assert scenarios["GZG-LHT-2026-001"].fase("fase_1_aanvraag_en_besluit").datum == date(2026, 4, 28)


def test_unknown_phase_raises(scenarios):
    import pytest

    with pytest.raises(KeyError):
        scenarios["GZG-LHT-2026-001"].fase("fase_9")


def test_display_name(scenarios):
    assert scenarios["GZG-LHT-2026-001"].naam_van("ruben_pietersen") == "Ruben Pietersen"
    assert scenarios["DAK-LHT-2026-001"].naam_van("onbekend_iemand") == "Onbekend Iemand"
