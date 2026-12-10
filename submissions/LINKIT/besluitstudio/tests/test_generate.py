from besluitstudio.generate.build_profile import draft_profile
from besluitstudio.profile.loader import load_profile
from besluitstudio.profile.schema import Besluitprofiel


def test_draft_has_all_phases(scenarios):
    s = scenarios["GZG-LHT-2026-001"]
    assert set(draft_profile(s, "x")["fases"]) == {f.id for f in s.fases}


def test_draft_excludes_internal_documents(scenarios):
    d = draft_profile(scenarios["GZG-LHT-2026-001"], "x")
    assert all("Notitie baliemedewerker" not in f["documenten"] for f in d["fases"].values())


def test_draft_validates_as_concept(scenarios):
    for s in scenarios.values():
        p = Besluitprofiel.model_validate(draft_profile(s, "x"))
        assert p.status == "concept"


def test_draft_sets_objection_term_on_decision_phase(scenarios):
    d = draft_profile(scenarios["GZG-LHT-2026-001"], "x")
    assert d["fases"]["fase_1_aanvraag_en_besluit"]["termijn"]["weken"] == 6


def test_curated_v1_loads_and_is_approved():
    p = load_profile("reisdocument-minderjarige")
    assert p.status == "goedgekeurd"
    assert {"erkenning", "gezagsaantekening", "huwelijk_ouders"} <= {g.id for g in p.gegevens}
    assert p.fases["fase_1_aanvraag_en_besluit"].acties == ["aanvullen", "corrigeren", "bezwaar", "contact"]
