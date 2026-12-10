"""Grows a persona panel into a larger panel of individual citizens.

A supplied panel holds a handful of reader types. Comparing two letters with a
statistical test needs more independent readers than that, so this module lets
TinyTroupe's TinyPersonFactory generate several distinct citizens per reader type.
The reader type stays as written in the supplied panel; the factory adds who the
person is (age, work, household, way of speaking), drawn from a sampling plan so
the variety does not depend on the model's habits.

The result is two panel files that PanelLoader reads like any other: one to select
letters with and a hold-out for the final check, holding different citizens of the
same reader types. A third file records everything the factory produced.
"""

import argparse
import json
from dataclasses import dataclass
from datetime import date
from functools import partial
from pathlib import Path
from typing import Any

from tinytroupe.agent import TinyPerson
from tinytroupe.factory import TinyPersonFactory

from burgersim.panels import Panel, PanelLoader, Panels, Persona
from burgersim.parallel import DaemonThreadPool
from burgersim.providers import Provider, Providers
from burgersim.runlog import RunLog, logger
from burgersim.tinytroupe_fixes import TinyTroupeFixes

TinyTroupeFixes.install()


class PanelGenerationError(Exception):
    """Raised when the factory cannot deliver the citizens that were asked for."""


@dataclass(frozen=True)
class PanelGrowth:
    """How many citizens to generate for each reader type of the supplied panel."""

    selection_per_type: int
    holdout_per_type: int

    @property
    def per_type(self) -> int:
        return self.selection_per_type + self.holdout_per_type


@dataclass(frozen=True)
class GeneratedCitizen:
    reader_type: Persona
    # The persona exactly as the factory generated it.
    specification: dict[str, Any]

    @property
    def name(self) -> str:
        return self.specification["name"]


@dataclass(frozen=True)
class FactoryOutput:
    # One list per reader type, in the order of the supplied panel.
    citizens_per_type: list[list[GeneratedCitizen]]
    sampling_dimensions: Any
    sampling_plan: Any


class CitizenFactory:
    """Generates citizens for every reader type of a panel with TinyPersonFactory."""

    CONTEXT = (
        "Een leesonderzoek onder inwoners van Nederland die een brief van de overheid "
        "krijgen. Elke persoon is een gewone, geloofwaardige inwoner van Nederland. "
        "Schrijf alle velden in het Nederlands en geef de persoon een naam die past "
        "bij een inwoner van Nederland."
    )
    SAMPLING_SPACE = (
        "Volwassen inwoners van Nederland (18 tot 90 jaar) die post van de gemeente of "
        "het Rijk krijgen. Spreid over leeftijd, geslacht, opleidingsniveau, werk en "
        "inkomen, huishouden, stad of platteland, moedertaal en eerdere ervaringen met "
        "de overheid. Leg per steekproefregel één geslacht vast, zodat mannen en "
        "vrouwen ongeveer even vaak voorkomen."
    )
    PARTICULARITIES = (
        "Deze persoon leest brieven van de overheid op de manier van dit lezerstype. "
        "Dit leesprofiel gaat voor op alle andere kenmerken:\n{profile}"
    )
    READER_TYPE_KEY = "lezerstype"
    # The model does not always make the quantities in its sampling plan add up
    # to the number asked for; a few extra samples absorb a plan that falls short.
    SPARE_SAMPLES = 6

    def generate(self, panel: Panel, growth: PanelGrowth) -> FactoryOutput:
        needed = growth.per_type * len(panel.personas)
        factory = TinyPersonFactory(
            sampling_space_description=self.SAMPLING_SPACE,
            total_population_size=needed + self.SPARE_SAMPLES,
            context=self.CONTEXT,
        )
        logger.info("Steekproefplan maken voor %d burgers.", needed)
        factory.initialize_sampling_plan()
        self._check_sampling_pool(factory, needed)
        # Reader types run side by side and the factory generates each type's
        # citizens in parallel; TinyTroupe's client caps the concurrent model calls.
        pool = DaemonThreadPool(
            max_workers=len(panel.personas), thread_name_prefix="lezerstype"
        )
        citizens_per_type = pool.run(
            [
                partial(self._generate_type, factory, reader_type, growth.per_type)
                for reader_type in panel.personas
            ]
        )
        # The factory registers every generated agent by name; the specifications
        # are all that is kept, so the names are released again.
        TinyPerson.clear_agents()
        return FactoryOutput(
            citizens_per_type=citizens_per_type,
            sampling_dimensions=factory.sampling_dimensions,
            sampling_plan=factory.sampling_plan,
        )

    def _check_sampling_pool(self, factory: TinyPersonFactory, needed: int):
        available = len(factory.remaining_characteristics_sample)
        if available < needed:
            raise PanelGenerationError(
                f"Het steekproefplan bevat {available} burgers, maar er zijn er "
                f"{needed} nodig. Start de generatie opnieuw."
            )

    def _generate_type(
        self, factory: TinyPersonFactory, reader_type: Persona, count: int
    ) -> list[GeneratedCitizen]:
        people = factory.generate_people(
            count, agent_particularities=self._particularities(reader_type)
        )
        logger.info(
            "%s: %d van %d burgers gegenereerd.", reader_type.name, len(people), count
        )
        # TinyPerson has no public accessor for the whole persona.
        return [
            GeneratedCitizen(reader_type, dict(person._persona)) for person in people
        ]

    def _particularities(self, reader_type: Persona) -> str:
        profile = json.dumps(
            {self.READER_TYPE_KEY: reader_type.name} | reader_type.definitions,
            ensure_ascii=False,
            indent=2,
        )
        return self.PARTICULARITIES.format(profile=profile)


@dataclass(frozen=True)
class GeneratedPanelFiles:
    """Where the panels generated from one supplied panel file are kept."""

    selection: Path
    holdout: Path
    record: Path

    @classmethod
    def beside(cls, source: Path) -> GeneratedPanelFiles:
        return cls(
            selection=source.with_name(f"{source.stem}_burgers_selectie.json"),
            holdout=source.with_name(f"{source.stem}_burgers_holdout.json"),
            record=source.with_name(f"{source.stem}_burgers_factory.json"),
        )

    def check_absent(self):
        existing = [path for path in (self.selection, self.holdout) if path.exists()]
        if existing:
            names = ", ".join(path.name for path in existing)
            raise PanelGenerationError(
                f"Er is al een gegenereerd panel: {names}. Verwijder het om opnieuw "
                "te genereren."
            )


class GeneratedPanelWriter:
    """Writes the generated citizens as panel files that PanelLoader can read."""

    SELECTION_ROLE = "selectiepanel"
    HOLDOUT_ROLE = "hold-outpanel"
    NAME_FIELD = "naam"
    READER_TYPE_FIELD = "lezerstype"
    # The factory writes long lists of beliefs, preferences and life facts. A
    # citizen's whole persona goes into every model call of a reading test, so
    # the panel keeps only what shapes how someone reads a letter. The record
    # file keeps the full persona.
    OMITTED_FIELDS = frozenset(
        {
            "name",
            "long_term_goals",
            "preferences",
            "beliefs",
            "skills",
            "health",
            "relationships",
            "other_facts",
        }
    )

    def write(
        self,
        source: Panel,
        output: FactoryOutput,
        growth: PanelGrowth,
        provider: Provider,
        files: GeneratedPanelFiles,
    ):
        # The record goes first: it is the costly part and must survive a short batch.
        self._write_json(files.record, self._record(source, output, provider))
        self._check_complete(output, growth)
        split = growth.selection_per_type
        selection = [citizens[:split] for citizens in output.citizens_per_type]
        holdout = [citizens[split:] for citizens in output.citizens_per_type]
        self._write_json(
            files.selection,
            self._panel(source, self.SELECTION_ROLE, selection, provider),
        )
        self._write_json(
            files.holdout, self._panel(source, self.HOLDOUT_ROLE, holdout, provider)
        )

    def _check_complete(self, output: FactoryOutput, growth: PanelGrowth):
        short = [
            f"{citizens[0].reader_type.name if citizens else 'onbekend lezerstype'}: "
            f"{len(citizens)} van {growth.per_type}"
            for citizens in output.citizens_per_type
            if len(citizens) != growth.per_type
        ]
        if short:
            raise PanelGenerationError(
                "De factory leverde niet alle burgers (" + "; ".join(short) + "). "
                "Wat wel is gegenereerd staat in het factory-bestand; "
                "TinyTroupe's log noemt de oorzaak."
            )

    def _panel(
        self,
        source: Panel,
        role: str,
        citizens_per_type: list[list[GeneratedCitizen]],
        provider: Provider,
    ) -> dict[str, Any]:
        panel: dict[str, Any] = {
            "meta": self._meta(source, provider)
            | {"naam": f"{source.name} · {role}", "rol": role},
            "personas": [
                self._entry(citizen)
                for citizens in citizens_per_type
                for citizen in citizens
            ],
        }
        if source.questions:
            panel["rollen"] = {
                "persona_agents": {"reactie_per_persona": source.questions}
            }
        return panel

    def _entry(self, citizen: GeneratedCitizen) -> dict[str, Any]:
        entry: dict[str, Any] = {
            self.NAME_FIELD: citizen.name,
            self.READER_TYPE_FIELD: citizen.reader_type.name,
        }
        entry |= {
            key: value
            for key, value in citizen.specification.items()
            if key not in self.OMITTED_FIELDS and key not in entry
        }
        # Last, so the reader type stays exactly as the supplied panel wrote it.
        return entry | citizen.reader_type.definitions

    def _record(
        self, source: Panel, output: FactoryOutput, provider: Provider
    ) -> dict[str, Any]:
        return {
            "meta": self._meta(source, provider),
            "steekproefdimensies": output.sampling_dimensions,
            "steekproefplan": output.sampling_plan,
            "burgers": [
                {
                    self.READER_TYPE_FIELD: citizen.reader_type.name,
                    "persona": citizen.specification,
                }
                for citizens in output.citizens_per_type
                for citizen in citizens
            ],
        }

    def _meta(self, source: Panel, provider: Provider) -> dict[str, Any]:
        return {
            "gegenereerd_uit": source.name,
            "gegenereerd_met": f"TinyTroupe TinyPersonFactory, {provider.label}",
            "datum": date.today().isoformat(),
            "status": "gesimuleerde burgers; geen echte personen",
        }

    def _write_json(self, path: Path, content: dict[str, Any]):
        path.write_text(
            json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


class PanelFactoryCli:
    """Command line entry: generate the selection and hold-out panel for one panel file."""

    DEFAULT_SELECTION_PER_TYPE = 6
    DEFAULT_HOLDOUT_PER_TYPE = 4

    def run(self):
        arguments = self._parser().parse_args()
        RunLog.install()
        provider = Providers.by_key(arguments.provider)
        growth = PanelGrowth(arguments.selection, arguments.holdout)
        files = GeneratedPanelFiles.beside(arguments.panel)
        files.check_absent()
        source = PanelLoader().load(arguments.panel)
        provider.activate()
        logger.info(
            "Panel %s uitbreiden met %s: %d burgers per lezerstype.",
            source.name,
            provider.label,
            growth.per_type,
        )
        output = CitizenFactory().generate(source, growth)
        GeneratedPanelWriter().write(source, output, growth, provider, files)
        loader = PanelLoader()
        for path in (files.selection, files.holdout):
            print(f"{path}: {loader.load(path).label}")
        print(f"{files.record}: volledige uitvoer van de factory")

    def _parser(self) -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(
            description="Genereer een groter panel van burgers uit een persona-panel."
        )
        parser.add_argument(
            "--panel",
            type=Path,
            default=Panels.FILES[0],
            help="het persona-panel dat als basis dient",
        )
        parser.add_argument(
            "--provider",
            required=True,
            choices=[provider.key for provider in Providers.ALL],
            help="het model dat de burgers genereert",
        )
        parser.add_argument(
            "--selection",
            type=int,
            default=self.DEFAULT_SELECTION_PER_TYPE,
            help="burgers per lezerstype in het selectiepanel",
        )
        parser.add_argument(
            "--holdout",
            type=int,
            default=self.DEFAULT_HOLDOUT_PER_TYPE,
            help="burgers per lezerstype in het hold-outpanel",
        )
        return parser


def main():
    PanelFactoryCli().run()
