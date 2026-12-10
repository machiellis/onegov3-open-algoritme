from pathlib import Path

import pytest

from besluitstudio.scenario.loader import load_all

ROOT = Path(__file__).resolve().parents[1]
SCENARIO_DIR = ROOT / "data" / "onegov3-scenarios"


@pytest.fixture(scope="session")
def scenarios():
    return load_all(SCENARIO_DIR)


@pytest.fixture(scope="session")
def gezag_profile():
    from besluitstudio.profile.loader import load_profile

    return load_profile("reisdocument-minderjarige")


@pytest.fixture
def build(scenarios, gezag_profile, monkeypatch):
    from besluitstudio.engine.record import build_record

    def _build(
        burger="ruben_pietersen",
        fase="fase_1_aanvraag_en_besluit",
        taal="nl",
        vandaag="2026-05-01",
        scenario="GZG-LHT-2026-001",
        profile=None,
    ):
        monkeypatch.setenv("BESLUITSTUDIO_VANDAAG", vandaag)
        return build_record(scenarios[scenario], profile or gezag_profile, burger, fase, taal)

    return _build
