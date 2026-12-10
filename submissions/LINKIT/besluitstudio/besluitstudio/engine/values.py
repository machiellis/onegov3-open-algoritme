"""Placeholder values and display formatting of scenario values."""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from besluitstudio.profile.schema import Besluitprofiel
from besluitstudio.scenario.model import Scenario

MISSING = object()
MAANDEN = {
    "nl": [
        "januari",
        "februari",
        "maart",
        "april",
        "mei",
        "juni",
        "juli",
        "augustus",
        "september",
        "oktober",
        "november",
        "december",
    ],
    "en": [
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ],
}
LEEG = {"nl": "geen", "en": "none"}
JA_NEE = {"nl": ("ja", "nee"), "en": ("yes", "no")}


def lookup(raw: dict, path: str) -> Any:
    """Dotted path into the scenario JSON; MISSING if a step doesn't exist."""
    node: Any = raw
    for part in path.split(".") if path else []:
        if isinstance(node, dict) and part in node:
            node = node[part]
        elif isinstance(node, list) and part.isdigit() and int(part) < len(node):
            node = node[int(part)]
        else:
            return MISSING
    return node


def format_date(d: date, taal: str) -> str:
    return f"{d.day} {MAANDEN.get(taal, MAANDEN['nl'])[d.month - 1]} {d.year}"


def resolve_any(raw: dict, pad: str | list[str]) -> tuple[str, Any]:
    """First path in `pad` that exists in `raw`, with its value; (first path, MISSING) if none does."""
    paths = [pad] if isinstance(pad, str) else pad
    for path in paths:
        value = lookup(raw, path)
        if value is not MISSING:
            return path, value
    return (paths[0] if paths else ""), MISSING


def lookup_any(raw: dict, pad: str | list[str]) -> Any:
    return resolve_any(raw, pad)[1]


def format_waarde(value: Any, taal: str) -> str:
    if value is MISSING or value in (None, "", [], {}):
        return LEEG.get(taal, LEEG["nl"])
    if isinstance(value, bool):
        return JA_NEE.get(taal, JA_NEE["nl"])[0 if value else 1]
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return format_date(date.fromisoformat(value), taal)
    if isinstance(value, list):
        return ", ".join(format_waarde(v, taal) for v in value)
    if isinstance(value, dict):
        return ", ".join(f"{k}: {format_waarde(v, taal)}" for k, v in value.items())
    if isinstance(value, int) and abs(value) >= 10000:
        return f"{value:,}".replace(",", "." if taal == "nl" else ",")
    if isinstance(value, float):
        text = f"{value:g}"
        return text.replace(".", ",") if taal == "nl" else text
    return str(value)


def values_for(scenario: Scenario, profile: Besluitprofiel, taal: str = "nl") -> dict[str, str]:
    out: dict[str, str] = {}
    for key, path in profile.waarden.items():
        v = lookup_any(scenario.raw, path)
        if v is not MISSING and v is not None:
            out[key] = format_waarde(v, taal)
    return out
