import re
from pathlib import Path

import pytest

from besluitstudio.api.state import State
from besluitstudio.engine.record import build_record
from besluitstudio.ledger.merkle import Ledger, seal
from besluitstudio.profile.loader import load_profile

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.slow
def test_all_recipients_all_phases_build(scenarios, monkeypatch):
    monkeypatch.setenv("BESLUITSTUDIO_VANDAAG", "2026-05-01")
    ledger, n, st = Ledger(), 0, State()
    for sid, s in scenarios.items():
        profile = st.profile_for(sid)
        for burger, ctx in s.burgers.items():
            for f in s.fases:
                if f.id not in ctx.get("fases", {}):
                    continue
                for taal in ("nl", "en"):
                    rec = seal(build_record(s, profile, burger, f.id, taal), ledger)
                    assert rec.controlecode and rec.kernzin is not None
                    n += 1
    assert n > 10


def test_neighbour_and_applicant_differ(build):
    dak = load_profile("omgevingsvergunning-dakkapel")
    fase = "fase_1_aanvraag_en_vergunning"
    henk = build(burger="henk_de_wit", fase=fase, scenario="DAK-LHT-2026-001", profile=dak)
    bakker = build(burger="joost_en_sanne_bakker", fase=fase, scenario="DAK-LHT-2026-001", profile=dak)
    assert {a.id for a in henk.acties} == {"bezwaar", "contact"}
    assert {a.id for a in bakker.acties} == {"corrigeren", "contact", "status"}


def test_woz_inhoud_document_in_record(build):
    woz = load_profile("woz-beschikking")
    rec = build(burger="inge_verhoeven", fase="fase_1_beschikking", scenario="WOZ-MSD-2026-001", profile=woz)
    tax = next(d for d in rec.documenten if d.document == "Taxatieverslag")
    assert tax.tekst is None and tax.inhoud


def test_no_domain_words_in_code():
    hits = [
        f"{p.relative_to(ROOT)}:{i}"
        for p in (ROOT / "besluitstudio").rglob("*.py")
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
        if re.search(r"gezag|woz|dakkapel|paspoort", line, re.I)
    ]
    assert hits == []
