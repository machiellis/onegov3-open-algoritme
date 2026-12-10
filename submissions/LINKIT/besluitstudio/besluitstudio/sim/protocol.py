"""The simulator plug-in interface (design spec §6.1)."""

from __future__ import annotations

from typing import Protocol

from besluitstudio.llm.config import LlmConfig

from .contract import SimInput, SimResult
from .personas import Persona


class Simulator(Protocol):
    name: str

    def run(self, inputs: SimInput, personas: list[Persona], llm: LlmConfig | None) -> SimResult: ...
