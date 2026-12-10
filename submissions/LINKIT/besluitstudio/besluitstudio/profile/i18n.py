"""Language maps for resident-facing texts."""

from __future__ import annotations

import string
from collections.abc import Mapping

from pydantic import BaseModel

LText = str | dict[str, str]
DEFAULT_TAAL = "nl"


class Resolved(BaseModel):
    tekst: str
    taal: str
    fallback: bool


def resolve(text: LText, taal: str) -> Resolved:
    """Pick the text for `taal`; fall back to Dutch. A plain string counts as Dutch."""
    variants = {DEFAULT_TAAL: text} if isinstance(text, str) else text
    if taal in variants:
        return Resolved(tekst=variants[taal], taal=taal, fallback=False)
    return Resolved(tekst=variants.get(DEFAULT_TAAL, ""), taal=DEFAULT_TAAL, fallback=True)


def fill(template: str, values: Mapping[str, str]) -> str:
    """Replace {placeholders}; a missing value raises KeyError naming the placeholder."""
    names = [f for _, f, _, _ in string.Formatter().parse(template) if f]
    for name in names:
        if name not in values:
            raise KeyError(name)
    return template.format_map(values)
