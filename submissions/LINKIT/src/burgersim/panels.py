"""Persona panels: groups of simulated citizens, loaded from JSON files.

A panel file has a `meta` object with a `naam` and a `personas` list. Each persona
needs a `naam`; every other field is free-form and goes into the TinyTroupe
persona as is, because TinyTroupe puts the whole persona into the agent's prompt.
Optionally, `rollen.persona_agents.reactie_per_persona` lists the questions each
persona answers; without it the troupe asks its default reading-test questions.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from tinytroupe.agent import TinyPerson

from burgersim.agents import CitizenPerson


class PanelFormatError(Exception):
    """Raised when a panel file does not have the expected structure."""


@dataclass(frozen=True)
class Persona:
    BASE_DEFINITIONS = {
        "nationality": "Nederlands",
        "country_of_residence": "Nederland",
        "taal": "Denkt, spreekt en schrijft uitsluitend in het Nederlands.",
    }

    name: str
    definitions: dict[str, Any]

    def to_tiny_person(self) -> TinyPerson:
        person = CitizenPerson(self.name)
        person.include_persona_definitions(self.BASE_DEFINITIONS | self.definitions)
        return person


@dataclass(frozen=True)
class Panel:
    name: str
    personas: list[Persona]
    # Empty means: use the troupe's default questions.
    questions: list[str]

    @property
    def label(self) -> str:
        return f"{self.name} ({len(self.personas)} burgers)"


class PanelLoader:
    # Fields that describe how a persona was designed, not who the persona is.
    # They would only distract the simulated citizen.
    DESIGN_FIELDS = {
        "id",
        "naam",
        "onderbouwing",
        "bronnen",
        "samenvoeging_van",
        "risico",
        "scores_toelichting",
    }
    RENAMED_FIELDS = {"signalen_in_de_brief_beoordeling": "let_bij_het_lezen_op"}
    SCORES_FIELD = "scores"
    DESCRIBED_SCORES_FIELD = "leesvoorkeuren"

    def load(self, path: Path) -> Panel:
        data = json.loads(path.read_text(encoding="utf-8"))
        name = data.get("meta", {}).get("naam")
        if not name:
            raise PanelFormatError(f"{path}: meta.naam ontbreekt.")
        entries = data.get("personas")
        if not isinstance(entries, list) or not entries:
            raise PanelFormatError(f"{path}: personas ontbreekt of is leeg.")
        axes = data.get("assen", {})
        personas = [self._persona(path, entry, axes) for entry in entries]
        self._check_unique_names(path, personas)
        return Panel(name=name, personas=personas, questions=self._questions(path, data))

    def _questions(self, path: Path, data: dict[str, Any]) -> list[str]:
        questions = (
            data.get("rollen", {}).get("persona_agents", {}).get("reactie_per_persona")
        )
        if questions is None:
            return []
        if not isinstance(questions, list) or not all(
            isinstance(question, str) and question.strip() for question in questions
        ):
            raise PanelFormatError(
                f"{path}: reactie_per_persona moet een lijst met vragen zijn."
            )
        return [question.strip() for question in questions]

    def _persona(self, path: Path, entry: dict[str, Any], axes: dict) -> Persona:
        name = entry.get("naam")
        if not name:
            raise PanelFormatError(f"{path}: een persona heeft geen naam.")
        definitions: dict[str, Any] = {}
        for key, value in entry.items():
            if key in self.DESIGN_FIELDS:
                continue
            if key == self.SCORES_FIELD:
                definitions[self.DESCRIBED_SCORES_FIELD] = self._describe_scores(
                    value, axes
                )
                continue
            definitions[self.RENAMED_FIELDS.get(key, key)] = value
        return Persona(name=name, definitions=definitions)

    def _describe_scores(self, scores: dict[str, int], axes: dict) -> dict[str, str]:
        # A bare 1-5 score means nothing to the model without the axis it is on.
        described = {}
        for axis, score in scores.items():
            ends = axes.get(axis)
            if isinstance(ends, dict) and "1" in ends and "5" in ends:
                described[axis] = (
                    f"{score} op een schaal van 1 ({ends['1']}) tot 5 ({ends['5']})"
                )
            else:
                described[axis] = f"{score} op een schaal van 1 tot 5"
        return described

    def _check_unique_names(self, path: Path, personas: list[Persona]):
        # TinyTroupe registers every agent by name and refuses duplicates.
        names = [persona.name for persona in personas]
        duplicates = {name for name in names if names.count(name) > 1}
        if duplicates:
            raise PanelFormatError(
                f"{path}: dubbele personanamen: {', '.join(sorted(duplicates))}."
            )


class Panels:
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    # The first panel is the app's default selection.
    FILES = (
        PROJECT_ROOT / "panels" / "persona_panel_menselijke_toelichting_v0.3.json",
        PROJECT_ROOT / "panels" / "jan_en_piet.json",
    )

    @classmethod
    def load_all(cls) -> list[Panel]:
        loader = PanelLoader()
        return [loader.load(path) for path in cls.FILES]
