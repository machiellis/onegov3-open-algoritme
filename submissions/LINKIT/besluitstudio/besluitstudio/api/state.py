"""Loaded scenarios and profiles, plus the seeded ledger."""

from __future__ import annotations

from functools import cache
from pathlib import Path

from besluitstudio.engine.record import ExplanationRecord, NotARecipient, build_record, canonical_facts
from besluitstudio.ledger.merkle import Ledger, check_code, leaf_hash
from besluitstudio.profile.loader import all_profiles, load_profile
from besluitstudio.profile.schema import Besluitprofiel
from besluitstudio.scenario.loader import load_all
from besluitstudio.scenario.model import Scenario

ROOT = Path(__file__).resolve().parents[2]
SCENARIO_DIR = ROOT / "data" / "onegov3-scenarios"


class State:
    def __init__(self, scenario_dir: Path = SCENARIO_DIR) -> None:
        self.scenarios: dict[str, Scenario] = load_all(scenario_dir)
        self.profiles: list[Besluitprofiel] = all_profiles()
        self.ledger = Ledger()
        self.codes: dict[str, dict] = {}
        self._seed()

    def profile_for(self, scenario_id: str, versie: int | None = None) -> Besluitprofiel:
        for p in self.profiles:
            if scenario_id in p.scenarios:
                if versie in (None, p.versie):
                    return p
                try:
                    return load_profile(p.id, versie)
                except FileNotFoundError:
                    raise KeyError(f"profiel {p.id} versie {versie}") from None
        raise KeyError(f"geen besluitprofiel voor {scenario_id}")

    def scenario(self, scenario_id: str) -> Scenario:
        if scenario_id not in self.scenarios:
            raise KeyError(f"scenario {scenario_id}")
        return self.scenarios[scenario_id]

    def recipients(self, scenario: Scenario) -> dict[str, list[str]]:
        out = {}
        for burger, ctx in scenario.burgers.items():
            fases = [f.id for f in scenario.fases if f.id in ctx.get("fases", {})]
            if fases:
                out[burger] = fases
        return out

    def record(
        self, scenario_id: str, burger_id: str, fase_id: str | None, taal: str, versie: int | None = None
    ) -> ExplanationRecord:
        s = self.scenario(scenario_id)
        mine = self.recipients(s).get(burger_id)
        if mine is None:
            if burger_id in s.burgers:
                raise NotARecipient(burger_id)
            raise KeyError(f"persoon {burger_id}")
        r = build_record(s, self.profile_for(scenario_id, versie), burger_id, fase_id or mine[-1], taal)
        leaf = self.ledger.append(canonical_facts(r))
        self.codes.setdefault(check_code(leaf), {"scenarioId": s.id, "burgerId": burger_id, "faseId": r.fase_id})
        return r.model_copy(update={"controlecode": check_code(leaf)})

    def _seed(self) -> None:
        for s in self.scenarios.values():
            try:
                self.profile_for(s.id)
            except KeyError:
                continue
            for burger, fases in self.recipients(s).items():
                for f in fases:
                    self.record(s.id, burger, f, "nl")

    def leaf_for(self, code: str) -> str | None:
        return self.ledger.find(code)


@cache
def get_state() -> State:
    return State()


__all__ = ["State", "get_state", "leaf_hash"]
