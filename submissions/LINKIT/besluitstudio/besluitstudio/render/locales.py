"""UI strings per language (besluitstudio/web/locales/<lang>.json), Dutch fallback."""

import json
from functools import cache
from pathlib import Path

LOCALES = Path(__file__).resolve().parents[1] / "web" / "locales"


@cache
def strings(taal: str) -> dict[str, str]:
    nl = json.loads((LOCALES / "nl.json").read_text(encoding="utf-8"))
    path = LOCALES / f"{taal}.json"
    return nl | (json.loads(path.read_text(encoding="utf-8")) if path.exists() and taal != "nl" else {})


def available() -> list[str]:
    return sorted(p.stem for p in LOCALES.glob("*.json"))
