"""python -m besluitstudio.sim.cli --engine basis|tinytroupe --scenario <id> [--llm provider[:model]] [--personas 5]"""

from __future__ import annotations

import argparse
import importlib
import sys

from besluitstudio.llm.config import LlmConfig

from .basis import BasisSimulator
from .contract import results_dir
from .export import build_input
from .personas import load_personas


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--engine", choices=["basis", "tinytroupe"], default="basis")
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--llm", default=None, help="provider of provider:model (anders llm.toml / BESLUITSTUDIO_LLM)")
    ap.add_argument("--personas", type=int, default=5)
    ap.add_argument("--burger", help="alleen deze burger")
    ap.add_argument("--fase", help="alleen deze fase")
    ap.add_argument("--variant", choices=["origineel", "profiel"], default="profiel")
    a = ap.parse_args()

    inputs = build_input(a.scenario)
    inputs.uitleg = [
        r for r in inputs.uitleg if (not a.burger or r.burger_id == a.burger) and (not a.fase or r.fase_id == a.fase)
    ]
    personas = load_personas()[: a.personas]
    cfg = LlmConfig.load(override=a.llm) if a.llm else LlmConfig.load()
    if a.engine == "tinytroupe":
        try:
            sim = importlib.import_module("besluitstudio_tinytroupe").TinyTroupeSimulator()
        except ImportError:
            sys.exit("TinyTroupe-adapter niet geïnstalleerd")
    else:
        sim = BasisSimulator(variant=a.variant)
    result = sim.run(inputs, personas, cfg)
    d = results_dir()
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{result.run.id}.json"
    path.write_text(result.model_dump_json(indent=2), encoding="utf-8")
    print(path, f"{len(result.bevindingen)} bevindingen")


if __name__ == "__main__":
    main()
