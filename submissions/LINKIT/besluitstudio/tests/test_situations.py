import pytest

from besluitstudio.api.state import State
from besluitstudio.engine.record import build_record
from besluitstudio.engine.values import MISSING, lookup_any
from besluitstudio.ledger.merkle import Ledger, seal

NEW = {
    "GZG-LHT-2026-002": "niet te bepalen",
    "GZG-LHT-2026-003": "gegevens onjuist",
    "GZG-LHT-2026-004": "gezamenlijk gezag",
}


def test_lookup_any_takes_first_path_that_resolves():
    raw = {"a": {"x": 1}, "b": {"y": 2}}
    assert lookup_any(raw, ["a.y", "b.y"]) == 2
    assert lookup_any(raw, "a.x") == 1
    assert lookup_any(raw, ["c", "d"]) is MISSING


@pytest.mark.slow
def test_new_situations_render(scenarios, monkeypatch):
    monkeypatch.setenv("BESLUITSTUDIO_VANDAAG", "2026-05-01")
    st, ledger = State(), Ledger()
    for sid in NEW:
        s = scenarios[sid]
        profile = st.profile_for(sid)
        assert profile.id == "reisdocument-minderjarige" and profile.versie >= 2
        for burger, fases in st.recipients(s).items():
            for f in fases:
                for taal in ("nl", "en"):
                    rec = seal(build_record(s, profile, burger, f, taal), ledger)
                    assert rec.kernzin and not rec.fallback, (sid, burger, f, taal)
    onjuist = scenarios["GZG-LHT-2026-003"]
    first = onjuist.fases[0].id
    burger = next(iter(st.recipients(onjuist)))
    rec = build_record(onjuist, st.profile_for("GZG-LHT-2026-003"), burger, first, "nl")
    assert any("corrigeren" in f.acties for f in rec.doorslaggevend)


def test_original_case_still_uses_its_facts(build):
    from besluitstudio.profile.loader import load_profile

    rec = build(profile=load_profile("reisdocument-minderjarige", 2))
    erk = next(f for f in rec.doorslaggevend if f.id == "erkenning")
    assert "2019" in erk.weergave
