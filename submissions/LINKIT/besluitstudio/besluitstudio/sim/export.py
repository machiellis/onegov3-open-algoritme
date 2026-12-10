"""Export simulator input files: `python -m besluitstudio.sim.export --scenario <id> --out sim-input/`."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from besluitstudio.api.routers.scenarios import _public
from besluitstudio.api.state import get_state
from besluitstudio.sim.contract import SimInput


def build_input(scenario_id: str, taal: str = "nl") -> SimInput:
    st = get_state()
    s = st.scenario(scenario_id)
    uitleg = [st.record(s.id, b, f, taal, None) for b, fases in st.recipients(s).items() for f in fases]
    origineel = [d for f in s.fases for d in f.communicatie if not d.intern]
    return SimInput(scenario=_public(s.raw), burgers=s.burgers, uitleg=uitleg, origineel=origineel)


def export_inputs(scenario_id: str, out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{scenario_id}.json"
    path.write_text(json.dumps(build_input(scenario_id).model_dump(mode="json"), ensure_ascii=False, indent=2), "utf-8")
    return path


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scenario", required=True)
    p.add_argument("--out", type=Path, default=Path("sim-input"))
    a = p.parse_args()
    print(export_inputs(a.scenario, a.out))


if __name__ == "__main__":
    main()
