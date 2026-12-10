"""Load case scenarios from JSON files."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from .model import Document, Fase, Scenario

AUDIT_KEYS = ("proces_audit_trail", "proces_audit_trail_SIM", "heroverweging_audit_trail")
KNOWN_KEYS = {"uitkomst", "communicatie", "datum", *AUDIT_KEYS}


def _date(value) -> date | None:
    if isinstance(value, str):
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return None
    return None


def _fase(fase_id: str, block: dict) -> Fase:
    uitkomst = block.get("uitkomst") if isinstance(block.get("uitkomst"), dict) else None
    datum = _date((uitkomst or {}).get("datum")) or _date(block.get("datum"))
    trail = next((block[k] for k in AUDIT_KEYS if isinstance(block.get(k), list)), [])
    return Fase(
        id=fase_id,
        datum=datum,
        uitkomst=uitkomst,
        communicatie=[Document.model_validate(c) for c in block.get("communicatie", [])],
        audit_trail=trail,
        data={k: v for k, v in block.items() if k not in KNOWN_KEYS},
    )


def load_scenario(path: Path) -> Scenario:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    fases = [_fase(k, v) for k, v in sorted(raw.items()) if k.startswith("fase") and isinstance(v, dict)]
    return Scenario(
        id=raw["scenario_id"],
        titel=raw.get("titel", ""),
        domein=raw.get("domein", ""),
        legenda=raw.get("legenda", {}),
        betrokkenen=raw.get("betrokkenen", {}),
        wettelijk_kader=raw.get("wettelijk_kader", []),
        algoritme=raw.get("algoritme") or raw.get("algoritme_SIM") or {},
        fases=fases,
        burgers=raw.get("burgercontext", {}).get("burgers", {}),
        raw=raw,
    )


def load_all(directory: Path) -> dict[str, Scenario]:
    out: dict[str, Scenario] = {}
    for path in sorted(Path(directory).glob("scenario_*.json")):
        s = load_scenario(path)
        out[s.id] = s
    return out
