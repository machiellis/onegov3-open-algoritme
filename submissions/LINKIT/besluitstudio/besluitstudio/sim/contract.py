"""Pydantic models for simulator input and output (design spec §6). One source of truth; see sim.schema.json."""

from __future__ import annotations

import os
import re
from datetime import datetime
from functools import cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, field_validator, model_validator

from besluitstudio.engine.record import ExplanationRecord
from besluitstudio.profile.loader import PROFILES, versions
from besluitstudio.scenario.model import Document

ROOT = Path(__file__).resolve().parents[2]
SECTIONS_FILE = ROOT / "besluitstudio" / "web" / "sections.txt"
Bump = Literal["jargon", "doodlopend", "termijn_gemist", "feit_gemist", "route_onduidelijk"]


def results_dir() -> Path:
    return Path(os.environ.get("BESLUITSTUDIO_SIM_RESULTS", ROOT / "sim-results"))


@cache
def sections() -> frozenset[str]:
    lines = SECTIONS_FILE.read_text(encoding="utf-8").splitlines()
    return frozenset(x.strip() for x in lines if x.strip() and not x.startswith("#"))


@cache
def _raw_profile(profiel_id: str, versie: int) -> dict:
    return yaml.safe_load((PROFILES / profiel_id / f"v{versie}.yaml").read_text(encoding="utf-8"))


_SEGMENT = re.compile(r"([A-Za-z_][\w]*)(?:\[([\w-]+)\])?")
_LANG = re.compile(r"[a-z]{2}")


def pad_bestaat(profiel_id: str, versie: int, pad: str) -> bool:
    """True if `pad` (e.g. `gegevens[erkenning].wat_als.nl`) names a field in the profile.

    A trailing language code may name a translation that does not exist yet, as long as its parent is a text."""
    node: object = _raw_profile(profiel_id, versie)
    parts = pad.split(".")
    for i, part in enumerate(parts):
        m = _SEGMENT.fullmatch(part)
        if not m:
            return False
        key, item = m.groups()
        last = i == len(parts) - 1
        if last and item is None and _LANG.fullmatch(key) and (isinstance(node, str) or _is_ltext(node)):
            return True
        if not isinstance(node, dict) or key not in node:
            return False
        node = node[key]
        if item is not None:
            if isinstance(node, dict):
                node = node.get(item)
            elif isinstance(node, list):
                node = next((x for x in node if isinstance(x, dict) and str(x.get("id")) == item), None)
            if node is None:
                return False
    return True


def _is_ltext(node: object) -> bool:
    return (
        isinstance(node, dict)
        and bool(node)
        and all(_LANG.fullmatch(k) and isinstance(v, str) for k, v in node.items())
    )


class Run(BaseModel):
    id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    engine: str = "onbekend"
    provider: str
    model: str
    profielId: str = Field(pattern=r"^[a-z0-9-]{1,64}$")  # noqa: N815
    profielVersie: int  # noqa: N815
    variant: Literal["origineel", "profiel"]
    gestart: datetime


class Score(BaseModel):
    begrijpen: float = Field(ge=0, le=1)
    vertrouwen: float = Field(ge=0, le=1)
    handelen: float = Field(ge=0, le=1)
    steun: float = Field(ge=0, le=1)


class Suggestie(BaseModel):
    pad: str
    nieuw: str


class Bevinding(BaseModel):
    scenarioId: str  # noqa: N815
    burgerId: str  # noqa: N815
    fase: str
    persona: str
    sectie: str
    zin: str = ""
    vraag: str = ""
    antwoord: str = ""
    score: Score
    bump: Bump | None = None
    suggestie: Suggestie | None = None

    @field_validator("sectie")
    @classmethod
    def _known_section(cls, v: str) -> str:
        if v not in sections():
            raise ValueError(f"onbekende sectie {v!r}; zie docs/sections.md")
        return v


class SimResult(BaseModel):
    run: Run
    bevindingen: list[Bevinding]

    @model_validator(mode="after")
    def _paths_resolve(self) -> SimResult:
        if self.run.profielVersie not in versions(self.run.profielId):
            raise ValueError(f"profiel {self.run.profielId} v{self.run.profielVersie} bestaat niet")
        for b in self.bevindingen:
            if b.suggestie and not pad_bestaat(self.run.profielId, self.run.profielVersie, b.suggestie.pad):
                raise ValueError(f"suggestie.pad {b.suggestie.pad!r} bestaat niet in het profiel")
        return self


class SimInput(BaseModel):
    scenario: dict
    burgers: dict
    uitleg: list[ExplanationRecord]
    origineel: list[Document]
