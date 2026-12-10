"""Fictional resident personas (exported from the board table resident_personas.csv)."""

from __future__ import annotations

import csv
from pathlib import Path

from pydantic import BaseModel

DEFAULT = Path(__file__).resolve().parents[2] / "data" / "resident_personas.csv"


class Persona(BaseModel):
    persona: str
    situation: str
    reading_level: str
    language: str
    digital_access: str
    channel: str
    what_we_test: str
    likely_bump: str

    @property
    def naam(self) -> str:
        return self.persona.replace("(fictional)", "").strip()


def load_personas(path: Path = DEFAULT) -> list[Persona]:
    with path.open(encoding="utf-8", newline="") as f:
        return [Persona(**row) for row in csv.DictReader(f)]
