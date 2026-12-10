"""Improves a letter step by step, keeping a rewrite only when a panel reads it better.

A climb starts with the panel reading the original letter. Each round rewrites the
best letter so far, once by default, each time with a different focus and based on
what the panel ran into, and the same panel reads the rewrite. A rewrite replaces
the best letter only when a Mann-Whitney test says the panel scored it significantly
better on at least one measure and worse on none.

The fact check is off by default. When it is on, a rewrite that lost a fact of the
original, or added one that is in neither the original nor a source passage, is
dropped before the panel reads it. Without it nothing guards the content of a
rewrite: citizens cannot tell an invented deadline from a real one.

Because the best letter is picked on the selection panel, its scores there flatter
it. A climb therefore ends with other citizens, the hold-out panel, reading the
original and the best letter; that comparison is the result to trust.
"""

import argparse
import difflib
import html
import json
import math
import re
import threading
import time
import warnings
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any, ClassVar

import numpy
from scipy.stats import DegenerateDataWarning
from tinytroupe.agent.memory import SemanticMemory
from tinytroupe.enrichment.tiny_styler import TinyStyler
from tinytroupe.experimentation.statistical_tests import StatisticalTester
from tinytroupe.utils import config as tinytroupe_config
from tinytroupe.utils.llm import LLMChat

from burgersim.example import ExampleInput
from burgersim.helpdesk import HelpdeskEmployee
from burgersim.knowledge import KnowledgeBase, KnowledgeBaseBuilder, SourceFile
from burgersim.panels import Panel, PanelLoader
from burgersim.providers import Provider, Providers
from burgersim.runlog import RunLog, RunTimings, logger
from burgersim.troupe import FindingGroups, PersonaReaction, Troupe
from burgersim.usage import TokenUsage, UsageText, UsageWindow


class ClimbSettingsError(Exception):
    """Raised when a climb is started with settings it cannot run with."""


class ScoreParseError(Exception):
    """Raised when a finding cannot be turned into a score."""


class RewriteError(Exception):
    """Raised when the rewriter does not return a new letter."""


class FactCheckError(Exception):
    """Raised when the facts of a letter cannot be extracted or checked."""


class VersionNotReadError(Exception):
    """Raised when the reading of a version is asked for that no panel read."""


class SourceLookupError(Exception):
    """Raised when a passage from the sources cannot be read."""


class ModelCallLog:
    """Where to look when TinyTroupe swallowed the error behind a failed model call.

    TinyTroupe's LLMChat catches every exception, logs it and returns None, so
    the cause of a failed call is only in TinyTroupe's own log file.
    """

    @staticmethod
    def hint() -> str:
        return f"De oorzaak staat in TinyTroupe's log: {tinytroupe_config.get_log_file_path()}"


@dataclass(frozen=True)
class Metric:
    key: str
    label: str
    scale: str


class Metrics:
    """The measures a letter is scored on. For every one of them, lower is better."""

    SEVERITY = Metric("ernst", "Ernst van de problemen", "0 geen, 3 hoog")
    PURPOSE = Metric("doel", "Doel niet begrepen", "0 begrepen, 2 niet begrepen")
    UNCLEAR = Metric("onduidelijk", "Onduidelijke passages", "aantal per burger")
    MISSING = Metric("ontbrekend", "Ontbrekende informatie", "aantal per burger")
    UNKNOWN = Metric(
        "actie_termijn_onbekend", "Actie of termijn onbekend", "0, 1 of 2 per burger"
    )
    ALL = (SEVERITY, PURPOSE, UNCLEAR, MISSING, UNKNOWN)

    @classmethod
    def label(cls, key: str) -> str:
        return next(metric.label for metric in cls.ALL if metric.key == key)


@dataclass(frozen=True)
class PersonaScore:
    name: str
    values: dict[str, float]


class LetterScorer:
    """Turns one citizen's findings about a letter into scores."""

    SEVERITY_LEVELS: ClassVar[dict[str, float]] = {
        "geen": 0.0,
        "laag": 1.0,
        "midden": 2.0,
        "hoog": 3.0,
    }
    PURPOSE_LEVELS: ClassVar[dict[str, float]] = {"ja": 0.0, "deels": 1.0, "nee": 2.0}
    UNKNOWN = "onbekend"
    _FIRST_WORD = re.compile(r"[^\W\d_]+")

    def score(self, reaction: PersonaReaction) -> PersonaScore:
        findings = reaction.findings
        if findings.purpose_understood is None:
            raise ScoreParseError(
                f"{reaction.name}: zonder doel van de brief is er geen score voor 'doel begrepen'."
            )
        unknown = [findings.understood_action, findings.understood_deadline]
        return PersonaScore(
            name=reaction.name,
            values={
                Metrics.SEVERITY.key: self._level(
                    reaction.name, "ernst", findings.severity, self.SEVERITY_LEVELS
                ),
                Metrics.PURPOSE.key: self._level(
                    reaction.name,
                    "doel begrepen",
                    findings.purpose_understood,
                    self.PURPOSE_LEVELS,
                ),
                Metrics.UNCLEAR.key: float(len(findings.unclear_passages)),
                Metrics.MISSING.key: float(len(findings.missing_information)),
                Metrics.UNKNOWN.key: float(
                    sum(1 for text in unknown if self._first_word(text) == self.UNKNOWN)
                ),
            },
        )

    def _level(
        self, name: str, finding: str, text: str, levels: dict[str, float]
    ) -> float:
        word = self._first_word(text)
        if word not in levels:
            raise ScoreParseError(
                f"{name}: '{text}' is geen bruikbare waarde voor {finding}; "
                f"verwacht {', '.join(levels)}."
            )
        return levels[word]

    def _first_word(self, text: str) -> str:
        match = self._FIRST_WORD.search(text.lower())
        return match.group(0) if match else ""


@dataclass(frozen=True)
class LetterEvaluation:
    """How one panel read one letter."""

    panel: str
    reactions: list[PersonaReaction]
    scores: list[PersonaScore]

    def metrics(self) -> dict[str, list[float]]:
        return {
            metric.key: [score.values[metric.key] for score in self.scores]
            for metric in Metrics.ALL
        }

    def means(self) -> dict[str, float]:
        return {
            key: sum(values) / len(values) for key, values in self.metrics().items()
        }


class PanelEvaluator:
    """Lets a panel read a letter once and scores every citizen's findings.

    The model-call cache stays off: no letter is read twice, so it would save
    nothing, and TinyTroupe rewrites the whole cache file after every new call.
    The citizens do not call the helpdesk, which keeps an evaluation cheap.
    """

    def __init__(self, provider: Provider, purpose: str):
        self._provider = provider
        self._purpose = purpose
        self._scorer = LetterScorer()

    def evaluate(
        self, letter: str, panel: Panel, timings: RunTimings
    ) -> LetterEvaluation:
        try:
            reactions = Troupe(timings).activate(
                letter,
                self._purpose,
                self._provider,
                panel,
                KnowledgeBase.empty(),
                use_cache=False,
            )
        finally:
            timings.log_summary()
        return LetterEvaluation(
            panel=panel.name,
            reactions=reactions,
            scores=[self._scorer.score(reaction) for reaction in reactions],
        )


@dataclass(frozen=True)
class PanelFindings:
    """What a panel ran into, merged over its citizens, as input for a rewrite."""

    MAX_ITEMS = 25

    # Finding -> number of citizens who named it, most named first.
    unclear_passages: dict[str, int]
    missing_information: dict[str, int]
    tones: list[str]
    understood_actions: list[str]
    understood_deadlines: list[str]

    @classmethod
    def of(cls, reactions: list[PersonaReaction]) -> PanelFindings:
        return cls(
            unclear_passages=cls._counted(
                {r.name: r.findings.unclear_passages for r in reactions}
            ),
            missing_information=cls._counted(
                {r.name: r.findings.missing_information for r in reactions}
            ),
            tones=[r.findings.tone for r in reactions][: cls.MAX_ITEMS],
            understood_actions=[r.findings.understood_action for r in reactions][
                : cls.MAX_ITEMS
            ],
            understood_deadlines=[r.findings.understood_deadline for r in reactions][
                : cls.MAX_ITEMS
            ],
        )

    @classmethod
    def _counted(cls, items_by_name: dict[str, list[str]]) -> dict[str, int]:
        grouped = FindingGroups.by_item(items_by_name)
        ranked = sorted(grouped.items(), key=lambda entry: len(entry[1]), reverse=True)
        return {item: len(names) for item, names in ranked[: cls.MAX_ITEMS]}


@dataclass(frozen=True)
class SourcePassage:
    source: str
    text: str


class SourceLibrary:
    """Looks up passages in the uploaded sources that can fill a gap in the letter.

    Uses the same index the helpdesk employee answers from: TinyTroupe's semantic
    memory over the knowledge base. Only the passages that match a gap go to the
    rewriter, never the whole source set.
    """

    PASSAGES_PER_GAP = 2
    MAX_PASSAGES = 6
    # The layout TinyTroupe's grounding connector returns each passage in.
    _RETRIEVED = re.compile(
        r"SOURCE: (?P<source>.*?)\nSIMILARITY SCORE:(?P<score>.*?)\nRELEVANT CONTENT:(?P<text>.*)",
        re.DOTALL,
    )

    def __init__(self, index: SemanticMemory | None):
        self._index = index

    @classmethod
    def build(cls, knowledge: KnowledgeBase) -> SourceLibrary:
        if knowledge.is_empty():
            return cls(index=None)
        return cls(index=HelpdeskEmployee().index(knowledge))

    def is_empty(self) -> bool:
        return self._index is None

    def passages_for(self, gaps: list[str]) -> list[SourcePassage]:
        """The passages that match the most gaps, best matches first."""
        if self._index is None:
            return []
        hits: dict[SourcePassage, list[float]] = {}
        for gap in gaps:
            for retrieved in self._index.retrieve_relevant(
                gap, top_k=self.PASSAGES_PER_GAP
            ):
                passage, score = self._parse(retrieved)
                hits.setdefault(passage, []).append(score)
        ranked = sorted(
            hits,
            key=lambda passage: (len(hits[passage]), max(hits[passage])),
            reverse=True,
        )
        return ranked[: self.MAX_PASSAGES]

    def _parse(self, retrieved: str) -> tuple[SourcePassage, float]:
        match = self._RETRIEVED.fullmatch(retrieved)
        if match is None:
            raise SourceLookupError(
                f"Onverwachte vorm van een bronpassage uit TinyTroupe: {retrieved[:120]!r}"
            )
        passage = SourcePassage(
            source=match["source"].strip(), text=match["text"].strip()
        )
        return passage, float(match["score"])


class PassageBlock:
    """Writes source passages the same way for the rewriter and the fact checker."""

    @staticmethod
    def of(passages: list[SourcePassage]) -> str:
        return "\n\n".join(
            f"[{passage.source}]\n{passage.text}" for passage in passages
        )


@dataclass(frozen=True)
class AddedFact:
    fact: str
    source: str


@dataclass(frozen=True)
class FactCheck:
    lost: list[str]
    invented: list[str]
    from_sources: list[AddedFact]

    def passed(self) -> bool:
        return not self.lost and not self.invented

    def rejection(self) -> str:
        parts = []
        if self.lost:
            parts.append("verdwenen feiten: " + "; ".join(self.lost))
        if self.invented:
            parts.append("toegevoegd zonder bron: " + "; ".join(self.invented))
        return "Feitencontrole: " + " | ".join(parts)


class FactCheckLabel:
    """Says in one word what the fact check made of a version."""

    @staticmethod
    def of(check: FactCheck | None) -> str:
        if check is None:
            return "niet gecontroleerd"
        return "behouden" if check.passed() else "afgekeurd"


class RequiredFacts:
    """The facts of the original letter that every rewrite must keep.

    The rewriter is asked to keep them; this checks that it did, and that it
    added nothing that is in neither the original letter nor the source
    passages it was given. Citizens cannot tell an invented deadline or phone
    number from a real one, so the panel would reward exactly that.
    """

    EXTRACT_SYSTEM = (
        "Je controleert brieven van de overheid aan burgers. Je haalt uit een brief "
        "de feiten die bij het herschrijven behouden moeten blijven: wat er is "
        "besloten, voor wie en waarover, de wettelijke grondslag, termijnen en data, "
        "bedragen, kenmerken en zaaknummers, wat de burger kan of moet doen en hoe "
        "(bezwaar, aanvraag, contact), en contactgegevens. Schrijf elk feit als één "
        "korte, zelfstandige zin in het Nederlands, met de exacte waarden uit de "
        "brief. Neem geen toon, beleefdheidszinnen of opmaak op."
    )
    EXTRACT_USER = "Geef de lijst van feiten uit deze brief.\n\n--- BRIEF ---\n{letter}\n--- EINDE BRIEF ---"
    CHECK_SYSTEM = (
        "Je vergelijkt een herschreven brief van de overheid met de oorspronkelijke "
        "brief. Een feit is concrete, controleerbare informatie: een besluit, een "
        "datum of termijn, een bedrag, een naam, een adres, een telefoonnummer, een "
        "website, een wetsartikel, een voorwaarde of een stap in een procedure. Een "
        "andere formulering, een uitleg in gewone woorden van iets dat al in de "
        "oorspronkelijke brief staat, een samenvatting, een tussenkopje of een "
        "vriendelijke zin is géén nieuw feit.\n\n"
        "Antwoord met een JSON-object met precies deze drie lijsten:\n"
        '- "verdwenen": de vereiste feiten die niet meer, of niet meer juist, in de '
        "herschreven brief staan (letterlijk uit de lijst van vereiste feiten);\n"
        '- "uit_bronnen": nieuwe feiten in de herschreven brief die niet in de '
        "oorspronkelijke brief staan maar wel in een bronpassage, elk als object "
        'met "feit" en "bron" (de naam tussen blokhaken boven de passage);\n'
        '- "verzonnen": nieuwe feiten in de herschreven brief die in de '
        "oorspronkelijke brief noch in een bronpassage staan.\n"
        "Gebruik lege lijsten als er niets is."
    )
    CHECK_USER = (
        "--- VEREISTE FEITEN ---\n{facts}\n\n"
        "--- OORSPRONKELIJKE BRIEF ---\n{original}\n\n"
        "--- BRONPASSAGES ---\n{passages}\n\n"
        "--- HERSCHREVEN BRIEF ---\n{candidate}"
    )
    NO_PASSAGES = "(geen)"
    # How the knowledge base names an uploaded file; shown without it.
    SOURCE_PREFIX = "bron: "
    LOST = "verdwenen"
    FROM_SOURCES = "uit_bronnen"
    INVENTED = "verzonnen"

    def __init__(self, facts: list[str]):
        self.facts = facts

    @classmethod
    def extract(cls, letter: str) -> RequiredFacts:
        facts = LLMChat(
            system_prompt=cls.EXTRACT_SYSTEM,
            user_prompt=cls.EXTRACT_USER.format(letter=letter),
            output_type=list,
        ).call()
        if not isinstance(facts, list) or not facts:
            raise FactCheckError(
                "De feiten van de oorspronkelijke brief konden niet worden bepaald "
                f"(antwoord: {facts!r}). {ModelCallLog.hint()}"
            )
        return cls([str(fact).strip() for fact in facts if str(fact).strip()])

    def check(
        self, original: str, candidate: str, passages: list[SourcePassage]
    ) -> FactCheck:
        result = LLMChat(
            system_prompt=self.CHECK_SYSTEM,
            user_prompt=self.CHECK_USER.format(
                facts="\n".join(f"- {fact}" for fact in self.facts),
                original=original,
                passages=PassageBlock.of(passages) or self.NO_PASSAGES,
                candidate=candidate,
            ),
            output_type=dict,
        ).call()
        if not isinstance(result, dict):
            raise FactCheckError(
                f"De feitencontrole gaf geen bruikbaar antwoord ({result!r}). "
                f"{ModelCallLog.hint()}"
            )
        return FactCheck(
            lost=self._texts(result, self.LOST),
            invented=self._texts(result, self.INVENTED),
            from_sources=[
                self._added_fact(entry)
                for entry in self._entries(result, self.FROM_SOURCES)
            ],
        )

    def _entries(self, result: dict[str, Any], key: str) -> list[Any]:
        entries = result.get(key)
        if not isinstance(entries, list):
            raise FactCheckError(
                f"De feitencontrole gaf geen lijst voor '{key}': {result!r}"
            )
        return entries

    def _texts(self, result: dict[str, Any], key: str) -> list[str]:
        return [
            str(entry).strip()
            for entry in self._entries(result, key)
            if str(entry).strip()
        ]

    def _added_fact(self, entry: Any) -> AddedFact:
        if not isinstance(entry, dict) or "feit" not in entry or "bron" not in entry:
            raise FactCheckError(
                f"De feitencontrole gaf een toegevoegd feit zonder feit of bron: {entry!r}"
            )
        return AddedFact(
            fact=str(entry["feit"]).strip(),
            source=str(entry["bron"]).strip().removeprefix(self.SOURCE_PREFIX),
        )


@dataclass(frozen=True)
class RewriteFocus:
    key: str
    label: str
    instruction: str


class RewriteFocuses:
    """What a rewrite concentrates on, so the candidates of a round differ."""

    ACTION = RewriteFocus(
        "actie_termijn",
        "actie en termijn",
        "Zet bovenaan wat de burger moet of kan doen en vóór wanneer, in één of twee "
        "zinnen. Maak elke stap concreet.",
    )
    UNCLEAR = RewriteFocus(
        "onduidelijk",
        "onduidelijke passages",
        "Herschrijf de passages die burgers niet begrepen in gewone woorden. Leg een "
        "vakterm die moet blijven staan één keer kort uit.",
    )
    TONE = RewriteFocus(
        "toon",
        "toon",
        "Maak de toon rustig, respectvol en persoonlijk, zonder de inhoud af te "
        "zwakken. Haal dreigende of afstandelijke formuleringen weg.",
    )
    MISSING = RewriteFocus(
        "ontbrekend",
        "ontbrekende informatie",
        "Vul de informatie aan die burgers misten, uitsluitend met wat letterlijk in "
        "de bronpassages hieronder staat. Staat het antwoord niet in de "
        "bronpassages, laat het dan weg en verzin niets.",
    )
    WITHOUT_SOURCES = (ACTION, UNCLEAR, TONE)
    # Missing information can only be filled in from sources.
    WITH_SOURCES = (ACTION, UNCLEAR, MISSING, TONE)

    @classmethod
    def for_round(
        cls, round_number: int, candidates: int, with_sources: bool
    ) -> list[RewriteFocus]:
        """Continues where the previous round stopped, so every focus gets its turn
        also when a round has fewer candidates than there are focuses."""
        available = cls.WITH_SOURCES if with_sources else cls.WITHOUT_SOURCES
        first = (round_number - 1) * candidates
        return [
            available[number % len(available)]
            for number in range(first, first + candidates)
        ]


class LetterRewriter:
    """Rewrites a letter with TinyTroupe's TinyStyler, which keeps the facts.

    The styler's own prompt tells the model to change the style and to preserve
    all factual information. Findings and source passages go into the style
    text: the styler's context_info argument never reaches its prompt template.
    """

    CONTENT_TYPE = "brief van de overheid aan een burger"
    # The value TinyTroupe's person factory uses; reasoning models accept no other.
    TEMPERATURE = 1.0
    _OPENING_FENCE = re.compile(r"\A\s*```[\w-]*[ \t]*\n?")
    _CLOSING_FENCE = re.compile(r"\n?```\s*\Z")

    def rewrite(
        self,
        letter: str,
        purpose: str,
        focus: RewriteFocus,
        findings: PanelFindings,
        passages: list[SourcePassage],
    ) -> str:
        styled = TinyStyler().apply_style(
            content=letter,
            style=self._style(purpose, focus, findings, passages),
            content_type=self.CONTENT_TYPE,
            temperature=self.TEMPERATURE,
        )
        return self._letter_from(styled, letter)

    def _style(
        self,
        purpose: str,
        focus: RewriteFocus,
        findings: PanelFindings,
        passages: list[SourcePassage],
    ) -> str:
        lines = [
            "Herschrijf de brief zodat burgers hem beter begrijpen.",
            (
                "- Schrijf in het Nederlands op taalniveau B1: korte zinnen, gewone "
                "woorden, actieve vorm."
            ),
            f"- Doel van de brief: {purpose}",
            f"- Nadruk in deze versie: {focus.instruction}",
            (
                "- Behoud alle feiten: het besluit, de wettelijke grondslag, termijnen en "
                "data, bedragen, namen, kenmerken en contactgegevens."
            ),
            "- Voeg geen feiten toe die niet in de brief"
            + (" of in de bronpassages" if passages else "")
            + " staan.",
            "- Het blijft een brief: behoud aanhef, afzender en ondertekening.",
            "- Geef alleen de brief terug, zonder toelichting.",
            "",
            "Dit liepen burgers tegen in de huidige brief (tussen haakjes: aantal burgers).",
            *self._counted("Onduidelijke passages", findings.unclear_passages),
            *self._counted("Ontbrekende informatie", findings.missing_information),
            *self._listed(
                "Wat burgers dachten te moeten doen", findings.understood_actions
            ),
            *self._listed(
                "Welke termijn burgers begrepen", findings.understood_deadlines
            ),
            *self._listed("Hoe de toon overkwam", findings.tones),
        ]
        if passages:
            lines += ["", "Bronpassages:", PassageBlock.of(passages)]
        return "\n".join(lines)

    def _counted(self, title: str, items: dict[str, int]) -> list[str]:
        if not items:
            return [f"{title}: geen."]
        return [
            f"{title}:",
            *(f"  - {item} ({count})" for item, count in items.items()),
        ]

    def _listed(self, title: str, items: list[str]) -> list[str]:
        if not items:
            return [f"{title}: geen."]
        return [f"{title}:", *(f"  - {item}" for item in items)]

    def _letter_from(self, styled: object, original: str) -> str:
        if not isinstance(styled, str) or not styled.strip():
            raise RewriteError(
                f"De herschrijver gaf geen tekst terug ({styled!r}). {ModelCallLog.hint()}"
            )
        # The styler's template wraps the letter in a code fence and its
        # extract_code_block keeps the fences of a fenced reply. The template
        # also HTML-escapes the letter, so quotes can come back as entities.
        letter = self._OPENING_FENCE.sub("", styled)
        letter = self._CLOSING_FENCE.sub("", letter)
        letter = html.unescape(letter).strip()
        if letter == original.strip():
            # The styler returns its input when the model call failed.
            raise RewriteError(
                "De herschrijver gaf de brief ongewijzigd terug; de modelaanroep is "
                f"waarschijnlijk mislukt. {ModelCallLog.hint()}"
            )
        return letter


@dataclass(frozen=True)
class MetricComparison:
    """One measure of a letter against the same measure of the letter it should beat."""

    BETTER = "beter"
    WORSE = "slechter"
    SAME = "geen verschil"

    metric: str
    control_mean: float
    treatment_mean: float
    # None when the measure had one and the same value for every reader of both letters.
    p_value: float | None
    significant: bool
    # Share of reader pairs in which the new letter scores better, ties counted
    # as half: 0.5 means no difference, 1.0 means better for every pair.
    effect: float

    @property
    def improved(self) -> bool:
        return self.significant and self.treatment_mean < self.control_mean

    @property
    def worsened(self) -> bool:
        return self.significant and self.treatment_mean > self.control_mean

    @property
    def verdict(self) -> str:
        if self.improved:
            return self.BETTER
        if self.worsened:
            return self.WORSE
        return self.SAME


class AcceptanceTest:
    """Compares letters with TinyTroupe's StatisticalTester (Mann-Whitney U).

    The test is two-sided and reports medians, which can be equal on a
    significant result, so the direction comes from the means. Of the tester's
    output only the p-value and the significance are used: on tied scores its
    effect size and confidence interval are not meaningful.
    """

    TEST = "mann_whitney"
    CONTROL = "controle"

    def __init__(self, alpha: float, comparisons: int):
        # Bonferroni: every candidate and every measure is a chance of a false alarm.
        self._alpha_per_test = alpha / comparisons

    def compare(
        self,
        control: dict[str, list[float]],
        treatments: dict[str, dict[str, list[float]]],
    ) -> dict[str, list[MetricComparison]]:
        # The tester's annotation says a list per experiment; its code reads a
        # dict of metric -> values per experiment.
        tester = StatisticalTester(
            {self.CONTROL: control},  # ty: ignore[invalid-argument-type]
            treatments,
        )
        with warnings.catch_warnings():
            # The tester also bootstraps a confidence interval, which is not used
            # here; on tied or constant scores scipy warns that it cannot.
            warnings.simplefilter("ignore", DegenerateDataWarning)
            warnings.simplefilter("ignore", RuntimeWarning)
            results = tester.run_test(test_type=self.TEST, alpha=self._alpha_per_test)
        return {
            treatment: [
                self._comparison(
                    metric, control[metric], values[metric], results[treatment][metric]
                )
                for metric in control
            ]
            for treatment, values in treatments.items()
        }

    def _comparison(
        self,
        metric: str,
        control: list[float],
        treatment: list[float],
        result: dict[str, Any],
    ) -> MetricComparison:
        p_value = result["p_value"]
        return MetricComparison(
            metric=metric,
            control_mean=sum(control) / len(control),
            treatment_mean=sum(treatment) / len(treatment),
            p_value=None if math.isnan(p_value) else p_value,
            significant=bool(result["significant"]),
            effect=self._effect(control, treatment),
        )

    def _effect(self, control: list[float], treatment: list[float]) -> float:
        differences = numpy.subtract.outer(numpy.array(control), numpy.array(treatment))
        better = numpy.count_nonzero(differences > 0)
        ties = numpy.count_nonzero(differences == 0)
        return float((better + ties / 2) / differences.size)


@dataclass(frozen=True)
class LetterVersion:
    ORIGINAL_ROUND = 0

    round: int
    candidate: int
    focus: str | None
    letter: str
    fact_check: FactCheck | None = None
    # None when the fact check rejected the version before the panel read it.
    evaluation: LetterEvaluation | None = None
    # Against the best letter at the time, on the selection panel.
    comparisons: tuple[MetricComparison, ...] = ()
    accepted: bool = False
    rejection: str | None = None

    @property
    def is_original(self) -> bool:
        return self.round == self.ORIGINAL_ROUND

    @property
    def label(self) -> str:
        if self.is_original:
            return "Oorspronkelijke brief"
        return f"Ronde {self.round}, kandidaat {self.candidate}"

    @property
    def file_name(self) -> str:
        if self.is_original:
            return "origineel.md"
        return f"ronde-{self.round}-kandidaat-{self.candidate}.md"

    def reading(self) -> LetterEvaluation:
        """How the selection panel read this version."""
        if self.evaluation is None:
            raise VersionNotReadError(f"{self.label} is niet door het panel gelezen.")
        return self.evaluation


class RoundJudge:
    """Decides which candidate of a round, if any, replaces the best letter."""

    NOT_BETTER = "Niet significant beter dan de beste brief tot nu toe."
    WORSE = "Significant slechter op: {metrics}."
    OUTSCORED = "Wel beter, maar een andere kandidaat van deze ronde scoorde beter."

    def __init__(self, test: AcceptanceTest):
        self._test = test

    def judge(
        self, best: LetterEvaluation, candidates: list[LetterVersion]
    ) -> list[LetterVersion]:
        """Returns the candidates with their comparisons and whether they were accepted."""
        read = {
            version.label: version
            for version in candidates
            if version.evaluation is not None
        }
        if not read:
            return candidates
        comparisons = self._test.compare(
            best.metrics(),
            {label: version.reading().metrics() for label, version in read.items()},
        )
        winner = self._winner(comparisons)
        return [
            self._judged(version, comparisons[version.label], winner)
            if version.label in read
            else version
            for version in candidates
        ]

    def _winner(self, comparisons: dict[str, list[MetricComparison]]) -> str | None:
        passed = [
            label
            for label, results in comparisons.items()
            if any(result.improved for result in results)
            and not any(result.worsened for result in results)
        ]
        if not passed:
            return None
        return min(
            passed,
            key=lambda label: sum(
                result.treatment_mean for result in comparisons[label]
            ),
        )

    def _judged(
        self,
        version: LetterVersion,
        results: list[MetricComparison],
        winner: str | None,
    ) -> LetterVersion:
        accepted = version.label == winner
        return replace(
            version,
            comparisons=tuple(results),
            accepted=accepted,
            rejection=None if accepted else self._rejection(results),
        )

    def _rejection(self, results: list[MetricComparison]) -> str:
        worsened = [
            Metrics.label(result.metric) for result in results if result.worsened
        ]
        if worsened:
            return self.WORSE.format(metrics=", ".join(worsened))
        if any(result.improved for result in results):
            return self.OUTSCORED
        return self.NOT_BETTER


@dataclass(frozen=True)
class ClimbSettings:
    letter: str
    purpose: str
    panel: Panel
    holdout: Panel
    provider: Provider
    # Sources for the "missing information" rewrite; may be empty.
    knowledge: KnowledgeBase
    rounds: int = 4
    candidates: int = 1
    alpha: float = 0.05
    patience: int = 2
    # Off: a rewrite goes to the panel whatever it lost or added.
    fact_check: bool = False

    def __post_init__(self):
        if not self.letter.strip():
            raise ClimbSettingsError("Er is geen brief om te verbeteren.")
        if not self.purpose.strip():
            raise ClimbSettingsError(
                "Het doel van de brief is nodig: zonder doel is er geen score voor "
                "'doel begrepen'."
            )
        if self.rounds < 1 or self.candidates < 1 or self.patience < 1:
            raise ClimbSettingsError(
                "Rondes, kandidaten en geduld moeten minstens 1 zijn."
            )
        if not 0 < self.alpha < 1:
            raise ClimbSettingsError("Alpha moet tussen 0 en 1 liggen.")

    @property
    def independent_holdout(self) -> bool:
        """Whether the final test is read by citizens who took no part in the selection."""
        selection = {persona.name for persona in self.panel.personas}
        return selection.isdisjoint(persona.name for persona in self.holdout.personas)


class ClimbCost:
    """A rough count of the reading tests a climb can take, shown before it starts."""

    CALLS_PER_READING_TEST = 6
    # Measured once on GPT-6.2 Astra with short personas; other models differ.
    SECONDS_PER_READING_TEST = 80

    def __init__(self, settings: ClimbSettings):
        self._settings = settings

    def minutes(self) -> int:
        seconds = self.reading_tests() * self.SECONDS_PER_READING_TEST
        return round(seconds / Troupe.MAX_PARALLEL_CITIZENS / 60)

    def reading_tests(self) -> int:
        selection = len(self._settings.panel.personas)
        holdout = len(self._settings.holdout.personas)
        per_round = self._settings.candidates * selection
        return selection + self._settings.rounds * per_round + 2 * holdout

    def text(self) -> str:
        settings = self._settings
        selection = len(settings.panel.personas)
        tests = self.reading_tests()
        return (
            f"Hooguit {tests} leestests: de nulmeting ({selection} burgers), "
            f"{settings.rounds} × {settings.candidates} herschrijvingen door {selection} "
            f"burgers gelezen, en de eindtoets (2 × {len(settings.holdout.personas)} burgers). "
            f"Dat zijn ongeveer {tests * self.CALLS_PER_READING_TEST} modelaanroepen "
            f"en ruwweg {self.minutes()} minuten; een climb stopt eerder als rondes "
            "niets opleveren."
        )


@dataclass(frozen=True)
class RoundScore:
    """The best letter's mean scores on the selection panel after a round."""

    round: int
    means: dict[str, float]


@dataclass(frozen=True)
class HoldoutResult:
    """The original against the best letter, read by citizens who took no part in the selection."""

    panel: Panel
    original: LetterEvaluation
    best: LetterEvaluation
    comparisons: tuple[MetricComparison, ...]

    def improved(self) -> list[str]:
        """The measures on which the best letter is significantly better."""
        return [Metrics.label(c.metric) for c in self.comparisons if c.improved]

    def worsened(self) -> list[str]:
        return [Metrics.label(c.metric) for c in self.comparisons if c.worsened]


@dataclass(frozen=True)
class ClimbResult:
    run_id: str
    started_at: datetime
    elapsed_seconds: float
    settings: ClimbSettings
    required_facts: list[str]
    original: LetterVersion
    # Every candidate of every round, in order.
    versions: list[LetterVersion]
    best: LetterVersion
    trajectory: list[RoundScore]
    # None when no rewrite beat the original, so there was nothing to confirm.
    holdout: HoldoutResult | None
    folder: Path
    # Model calls and tokens of this process during the climb.
    usage: TokenUsage

    @property
    def improved(self) -> bool:
        return not self.best.is_original

    def diff(self) -> str:
        return "\n".join(
            difflib.unified_diff(
                self.original.letter.splitlines(),
                self.best.letter.splitlines(),
                fromfile="oorspronkelijke brief",
                tofile="beste brief",
                lineterm="",
            )
        )


@dataclass(frozen=True)
class ProgressSnapshot:
    round: int
    rounds: int
    phase: str
    # Set while a panel is reading, so the app can show progress per citizen.
    timings: RunTimings | None
    panel: Panel | None
    versions_read: int


class ClimbProgress:
    """Where a running climb is; written by the climber's thread, read by the app."""

    def __init__(self, rounds: int):
        self._rounds = rounds
        self._lock = threading.Lock()
        self._round = 0
        self._phase = "voorbereiden"
        self._timings: RunTimings | None = None
        self._panel: Panel | None = None
        self._versions_read = 0

    def phase(
        self,
        round_number: int,
        phase: str,
        timings: RunTimings | None = None,
        panel: Panel | None = None,
    ):
        with self._lock:
            self._round = round_number
            self._phase = phase
            self._timings = timings
            self._panel = panel
        logger.info("Climb, ronde %d: %s", round_number, phase)

    def version_read(self):
        with self._lock:
            self._versions_read += 1

    def snapshot(self) -> ProgressSnapshot:
        with self._lock:
            return ProgressSnapshot(
                round=self._round,
                rounds=self._rounds,
                phase=self._phase,
                timings=self._timings,
                panel=self._panel,
                versions_read=self._versions_read,
            )


class JsonSafe:
    """Makes values strict-JSON: NaN and infinity have no JSON spelling."""

    @classmethod
    def of(cls, value: Any) -> Any:
        if isinstance(value, float) and not math.isfinite(value):
            return None
        if isinstance(value, dict):
            return {key: cls.of(item) for key, item in value.items()}
        if isinstance(value, (list, tuple)):
            return [cls.of(item) for item in value]
        return value


class ClimbSummary:
    """Writes the result of a climb as a Markdown report."""

    READER_TYPE_FIELD = "lezerstype"
    NOT_CHECKED = (
        "Niet gecontroleerd: de feitencontrole stond uit. Een herschrijving kan "
        "feiten zijn kwijtgeraakt of hebben toegevoegd. Controleer de brief voordat "
        "u hem gebruikt."
    )
    SHARED_READERS = (
        "Let op: het hold-outpanel deelt burgers met het selectiepanel, dus de "
        "eindtoets is geen onafhankelijke bevestiging."
    )

    def __init__(self, result: ClimbResult):
        self._result = result

    def text(self) -> str:
        result = self._result
        settings = result.settings
        usage = UsageText(result.usage, settings.provider.prices)
        sections = [
            f"# Climb {result.run_id}",
            "\n".join(
                [
                    (
                        f"- Gestart: {result.started_at:%Y-%m-%d %H:%M}, "
                        f"doorlooptijd {result.elapsed_seconds / 60:.0f} minuten"
                    ),
                    f"- Taalmodel: {settings.provider.label}",
                    f"- Selectiepanel: {settings.panel.label}",
                    f"- Hold-outpanel: {settings.holdout.label}",
                    f"- Bronnen: {settings.knowledge.describe()}",
                    f"- Feitencontrole: {'aan' if settings.fact_check else 'uit'}",
                    f"- Doel van de brief: {settings.purpose}",
                    (
                        f"- Rondes: {settings.rounds}, kandidaten per ronde: "
                        f"{settings.candidates}, alpha: {settings.alpha}"
                    ),
                    f"- Modelgebruik: {usage.text()} ({usage.breakdown()})",
                ]
            ),
            "## Uitkomst",
            self._outcome(),
            "## Score van de beste brief per ronde (selectiepanel, lager is beter)",
            self._trajectory(),
            "## Alle versies",
            self._versions(),
            "## Eindtoets op het hold-outpanel",
            self._holdout(),
            "## Toegevoegde feiten uit bronnen (controleer deze)",
            self._added_facts(),
            "## Verschil tussen de oorspronkelijke en de beste brief",
            f"```diff\n{result.diff()}\n```"
            if result.improved
            else "Geen: de brief is niet gewijzigd.",
        ]
        return "\n\n".join(sections) + "\n"

    def _outcome(self) -> str:
        result = self._result
        if result.holdout is None:
            return (
                "Geen herschrijving was significant beter dan de oorspronkelijke brief. "
                "De oorspronkelijke brief blijft de beste."
            )
        confirmed = result.holdout.improved()
        worse = result.holdout.worsened()
        lines = [f"Beste brief: {result.best.label} ({result.best.file_name})."]
        lines.append(
            "Op het hold-outpanel significant beter op: "
            + (", ".join(confirmed) if confirmed else "geen enkele maat")
            + "."
        )
        if worse:
            lines.append(
                "Op het hold-outpanel significant slechter op: "
                + ", ".join(worse)
                + "."
            )
        if not result.settings.independent_holdout:
            lines.append(self.SHARED_READERS)
        if not result.settings.fact_check:
            lines.append(self.NOT_CHECKED)
        return " ".join(lines)

    def _trajectory(self) -> str:
        header = ["Ronde", *(metric.label for metric in Metrics.ALL)]
        rows = [
            [
                str(score.round),
                *(f"{score.means[metric.key]:.2f}" for metric in Metrics.ALL),
            ]
            for score in self._result.trajectory
        ]
        return self._table(header, rows)

    def _versions(self) -> str:
        header = [
            "Versie",
            "Nadruk",
            "Feiten",
            "Uitkomst",
            *(m.key for m in Metrics.ALL),
        ]
        rows = [self._version_row(version) for version in self._result.versions]
        return self._table(header, rows) if rows else "Er zijn geen kandidaten gemaakt."

    def _version_row(self, version: LetterVersion) -> list[str]:
        facts = FactCheckLabel.of(version.fact_check)
        outcome = "aangenomen" if version.accepted else (version.rejection or "")
        by_metric = {
            comparison.metric: comparison for comparison in version.comparisons
        }
        cells = [
            self._comparison_cell(by_metric[metric.key])
            if metric.key in by_metric
            else "–"
            for metric in Metrics.ALL
        ]
        return [version.label, version.focus or "", facts, outcome, *cells]

    def _comparison_cell(self, comparison: MetricComparison) -> str:
        p_value = "–" if comparison.p_value is None else f"{comparison.p_value:.4f}"
        return (
            f"{comparison.control_mean:.2f} → {comparison.treatment_mean:.2f} "
            f"(p {p_value}, {comparison.verdict})"
        )

    def _holdout(self) -> str:
        holdout = self._result.holdout
        if holdout is None:
            return "Niet uitgevoerd: er was geen betere brief om te bevestigen."
        header = ["Maat", "Oorspronkelijk", "Beste", "p-waarde", "Effect", "Uitkomst"]
        rows = [
            [
                Metrics.label(comparison.metric),
                f"{comparison.control_mean:.2f}",
                f"{comparison.treatment_mean:.2f}",
                "–" if comparison.p_value is None else f"{comparison.p_value:.4f}",
                f"{comparison.effect:.2f}",
                comparison.verdict,
            ]
            for comparison in holdout.comparisons
        ]
        text = self._table(header, rows)
        text += (
            "\n\nEffect: het aandeel paren van lezers waarin de beste brief beter "
            "scoort; 0,50 betekent geen verschil."
        )
        by_type = self._reader_types(holdout)
        return text + (f"\n\n### Per lezerstype\n\n{by_type}" if by_type else "")

    def _reader_types(self, holdout: HoldoutResult) -> str:
        types = {
            persona.name: persona.definitions.get(self.READER_TYPE_FIELD)
            for persona in holdout.panel.personas
        }
        if not all(types.values()):
            return ""
        header = ["Lezerstype", *(metric.key for metric in Metrics.ALL)]
        rows = []
        for reader_type in dict.fromkeys(types.values()):
            names = {name for name, own in types.items() if own == reader_type}
            original = self._means_of(holdout.original, names)
            best = self._means_of(holdout.best, names)
            rows.append(
                [
                    str(reader_type),
                    *(
                        f"{original[m.key]:.2f} → {best[m.key]:.2f}"
                        for m in Metrics.ALL
                    ),
                ]
            )
        return self._table(header, rows)

    def _means_of(
        self, evaluation: LetterEvaluation, names: set[str]
    ) -> dict[str, float]:
        scores = [score for score in evaluation.scores if score.name in names]
        return {
            metric.key: sum(score.values[metric.key] for score in scores) / len(scores)
            for metric in Metrics.ALL
        }

    def _added_facts(self) -> str:
        if not self._result.settings.fact_check:
            return self.NOT_CHECKED
        check = self._result.best.fact_check
        if check is None or not check.from_sources:
            return "Geen."
        return "\n".join(
            f"- {added.fact} (bron: {added.source})" for added in check.from_sources
        )

    def _table(self, header: list[str], rows: list[list[str]]) -> str:
        lines = [
            "| " + " | ".join(header) + " |",
            "| " + " | ".join("---" for _ in header) + " |",
            *(
                "| " + " | ".join(cell.replace("|", "/") for cell in row) + " |"
                for row in rows
            ),
        ]
        return "\n".join(lines)


class ClimbArchive:
    """Keeps every letter and score of a climb in its own folder.

    Scores are written again after every version, so a climb that fails halfway
    keeps what it had.
    """

    ROOT = Path(__file__).resolve().parents[2] / "climbs"
    SCORES = "scores.json"
    SUMMARY = "summary.md"

    def __init__(self, run_id: str):
        self.folder = self.ROOT / run_id
        self.folder.mkdir(parents=True)
        self._versions: dict[str, LetterVersion] = {}
        self._holdout: HoldoutResult | None = None

    def record(self, version: LetterVersion):
        (self.folder / version.file_name).write_text(
            version.letter + "\n", encoding="utf-8"
        )
        self._versions[version.label] = version
        self._write_scores()

    def record_holdout(self, holdout: HoldoutResult):
        self._holdout = holdout
        self._write_scores()

    def finish(self, result: ClimbResult):
        (self.folder / self.SUMMARY).write_text(
            ClimbSummary(result).text(), encoding="utf-8"
        )

    def _write_scores(self):
        content = {
            "versies": [self._version(version) for version in self._versions.values()],
            "holdout": self._holdout_scores(),
        }
        (self.folder / self.SCORES).write_text(
            json.dumps(
                JsonSafe.of(content), ensure_ascii=False, indent=2, allow_nan=False
            )
            + "\n",
            encoding="utf-8",
        )

    def _version(self, version: LetterVersion) -> dict[str, Any]:
        check = version.fact_check
        return {
            "versie": version.label,
            "bestand": version.file_name,
            "nadruk": version.focus,
            "aangenomen": version.accepted,
            "afgewezen_omdat": version.rejection,
            "feitencontrole": None
            if check is None
            else {
                "verdwenen": check.lost,
                "verzonnen": check.invented,
                "uit_bronnen": [
                    {"feit": added.fact, "bron": added.source}
                    for added in check.from_sources
                ],
            },
            "scores": self._evaluation(version.evaluation),
            "toets": [
                self._comparison(comparison) for comparison in version.comparisons
            ],
        }

    def _evaluation(self, evaluation: LetterEvaluation | None) -> dict[str, Any] | None:
        if evaluation is None:
            return None
        return {
            "panel": evaluation.panel,
            "gemiddelden": evaluation.means(),
            "per_burger": {score.name: score.values for score in evaluation.scores},
        }

    def _comparison(self, comparison: MetricComparison) -> dict[str, Any]:
        return {
            "maat": comparison.metric,
            "gemiddelde_controle": comparison.control_mean,
            "gemiddelde_nieuw": comparison.treatment_mean,
            "p_waarde": comparison.p_value,
            "significant": comparison.significant,
            "effect": comparison.effect,
            "uitkomst": comparison.verdict,
        }

    def _holdout_scores(self) -> dict[str, Any] | None:
        if self._holdout is None:
            return None
        return {
            "oorspronkelijk": self._evaluation(self._holdout.original),
            "beste": self._evaluation(self._holdout.best),
            "toets": [self._comparison(c) for c in self._holdout.comparisons],
        }


class HillClimber:
    """Runs a climb: baseline, rounds of rewrites, and the final test on the hold-out panel."""

    BEST_CANDIDATE = "beste brief"

    def __init__(self, settings: ClimbSettings, progress: ClimbProgress | None = None):
        self._settings = settings
        self._progress = progress or ClimbProgress(settings.rounds)
        self._run_id = RunLog.new_run_id()
        self._evaluator = PanelEvaluator(settings.provider, settings.purpose)
        self._rewriter = LetterRewriter()
        self._judge = RoundJudge(
            AcceptanceTest(settings.alpha, settings.candidates * len(Metrics.ALL))
        )

    def run(self) -> ClimbResult:
        settings = self._settings
        started_at = datetime.now()
        started = time.monotonic()
        usage = UsageWindow()
        archive = ClimbArchive(self._run_id)
        logger.info(
            "[%s] Climb gestart: panel %s, hold-out %s, %s, %d rondes, %d kandidaten. %s",
            self._run_id,
            settings.panel.label,
            settings.holdout.label,
            settings.provider.label,
            settings.rounds,
            settings.candidates,
            ClimbCost(settings).text(),
        )
        facts, sources = self._prepare()
        original = LetterVersion(
            round=LetterVersion.ORIGINAL_ROUND,
            candidate=0,
            focus=None,
            letter=settings.letter,
            evaluation=self._read(0, "nulmeting", settings.letter, settings.panel),
            accepted=True,
        )
        archive.record(original)
        best = original
        versions: list[LetterVersion] = []
        trajectory = [RoundScore(0, original.reading().means())]
        misses = 0
        for round_number in range(1, settings.rounds + 1):
            candidates = self._round(round_number, best, facts, sources, archive)
            versions += candidates
            winner = next((version for version in candidates if version.accepted), None)
            if winner is None:
                misses += 1
            else:
                best = winner
                misses = 0
            trajectory.append(RoundScore(round_number, best.reading().means()))
            logger.info(
                "[%s] Ronde %d: %s",
                self._run_id,
                round_number,
                f"{winner.label} aangenomen" if winner else "geen kandidaat aangenomen",
            )
            if misses >= settings.patience:
                break
        holdout = self._holdout(original, best, archive)
        result = ClimbResult(
            run_id=self._run_id,
            started_at=started_at,
            elapsed_seconds=time.monotonic() - started,
            settings=settings,
            required_facts=facts.facts if facts is not None else [],
            original=original,
            versions=versions,
            best=best,
            trajectory=trajectory,
            holdout=holdout,
            folder=archive.folder,
            usage=usage.so_far(),
        )
        archive.finish(result)
        logger.info(
            "[%s] Climb klaar: %s · %s",
            self._run_id,
            UsageText(result.usage, settings.provider.prices).text(),
            archive.folder,
        )
        return result

    def _prepare(self) -> tuple[RequiredFacts | None, SourceLibrary]:
        """The facts to keep, or None when the fact check is off, and the sources."""
        settings = self._settings
        facts = None
        with Troupe.model_session(settings.provider, use_cache=False):
            if settings.fact_check:
                self._progress.phase(0, "feiten van de oorspronkelijke brief bepalen")
                facts = RequiredFacts.extract(settings.letter)
                logger.info("[%s] %d vereiste feiten.", self._run_id, len(facts.facts))
            if not settings.knowledge.is_empty():
                self._progress.phase(0, "bronnen indexeren")
            sources = SourceLibrary.build(settings.knowledge)
        return facts, sources

    def _read(
        self, round_number: int, what: str, letter: str, panel: Panel
    ) -> LetterEvaluation:
        timings = RunTimings(f"{self._run_id}-{what.replace(' ', '-')}")
        self._progress.phase(round_number, f"panel leest: {what}", timings, panel)
        evaluation = self._evaluator.evaluate(letter, panel, timings)
        self._progress.version_read()
        return evaluation

    def _round(
        self,
        round_number: int,
        best: LetterVersion,
        facts: RequiredFacts | None,
        sources: SourceLibrary,
        archive: ClimbArchive,
    ) -> list[LetterVersion]:
        settings = self._settings
        findings = PanelFindings.of(best.reading().reactions)
        focuses = RewriteFocuses.for_round(
            round_number, settings.candidates, not sources.is_empty()
        )
        candidates = []
        for number, focus in enumerate(focuses, start=1):
            letter, check = self._rewrite(
                round_number, number, focus, best.letter, findings, facts, sources
            )
            rejected = check is not None and not check.passed()
            version = LetterVersion(
                round=round_number,
                candidate=number,
                focus=focus.label,
                letter=letter,
                fact_check=check,
                rejection=check.rejection() if rejected else None,
            )
            # Before the panel reads, so the letter is kept when the reading fails.
            archive.record(version)
            if not rejected:
                evaluation = self._read(
                    round_number, f"kandidaat {number}", letter, settings.panel
                )
                version = replace(version, evaluation=evaluation)
                archive.record(version)
            candidates.append(version)
        self._progress.phase(round_number, "toetsen")
        judged = self._judge.judge(best.reading(), candidates)
        for version in judged:
            archive.record(version)
        return judged

    def _rewrite(
        self,
        round_number: int,
        number: int,
        focus: RewriteFocus,
        best_letter: str,
        findings: PanelFindings,
        facts: RequiredFacts | None,
        sources: SourceLibrary,
    ) -> tuple[str, FactCheck | None]:
        """A rewrite of the best letter and, when facts are checked, what the check found."""
        settings = self._settings
        step = "herschrijven" if facts is None else "herschrijven en feiten controleren"
        self._progress.phase(
            round_number, f"{step}: kandidaat {number} ({focus.label})"
        )
        with Troupe.model_session(settings.provider, use_cache=False):
            passages = (
                sources.passages_for(list(findings.missing_information))
                if focus is RewriteFocuses.MISSING
                else []
            )
            letter = self._rewriter.rewrite(
                best_letter, settings.purpose, focus, findings, passages
            )
            check = (
                facts.check(settings.letter, letter, passages)
                if facts is not None
                else None
            )
        return letter, check

    def _holdout(
        self, original: LetterVersion, best: LetterVersion, archive: ClimbArchive
    ) -> HoldoutResult | None:
        if best.is_original:
            return None
        settings = self._settings
        final_round = settings.rounds
        original_read = self._read(
            final_round,
            "eindtoets oorspronkelijke brief",
            original.letter,
            settings.holdout,
        )
        best_read = self._read(
            final_round, "eindtoets beste brief", best.letter, settings.holdout
        )
        self._progress.phase(final_round, "eindtoets toetsen")
        # One letter against one letter: only the measures multiply the chance of a false alarm.
        test = AcceptanceTest(settings.alpha, len(Metrics.ALL))
        comparisons = test.compare(
            original_read.metrics(), {self.BEST_CANDIDATE: best_read.metrics()}
        )[self.BEST_CANDIDATE]
        holdout = HoldoutResult(
            panel=settings.holdout,
            original=original_read,
            best=best_read,
            comparisons=tuple(comparisons),
        )
        archive.record_holdout(holdout)
        return holdout


class ClimbCli:
    """Command line entry, for long climbs without the browser."""

    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    GENERATED = "persona_panel_menselijke_toelichting_v0.3_burgers_{role}.json"
    DEFAULT_PANEL = PROJECT_ROOT / "panels" / GENERATED.format(role="selectie")
    DEFAULT_HOLDOUT = PROJECT_ROOT / "panels" / GENERATED.format(role="holdout")
    SOURCE_SUFFIXES = (".pdf", ".docx", ".txt", ".md")

    def run(self):
        arguments = self._parser().parse_args()
        RunLog.install()
        loader = PanelLoader()
        settings = ClimbSettings(
            letter=arguments.letter.read_text(encoding="utf-8"),
            purpose=arguments.purpose,
            panel=loader.load(arguments.panel),
            holdout=loader.load(arguments.holdout),
            provider=Providers.by_key(arguments.provider),
            knowledge=KnowledgeBaseBuilder().build(
                self._sources(arguments.sources), None
            ),
            rounds=arguments.rounds,
            candidates=arguments.candidates,
            alpha=arguments.alpha,
            patience=arguments.patience,
            fact_check=arguments.fact_check,
        )
        print(ClimbCost(settings).text())
        result = HillClimber(settings).run()
        print(ClimbSummary(result).text())
        print(f"Alles staat in {result.folder}")

    def _sources(self, paths: list[Path]) -> list[SourceFile]:
        """Files as given; a folder contributes the readable files directly in it."""
        files = []
        for path in paths:
            if path.is_dir():
                files += sorted(
                    child
                    for child in path.iterdir()
                    if child.is_file() and child.suffix.lower() in self.SOURCE_SUFFIXES
                )
            else:
                files.append(path)
        return [SourceFile(name=file.name, content=file.read_bytes()) for file in files]

    def _parser(self) -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(
            description="Verbeter een brief stap voor stap met een panel van burgers."
        )
        parser.add_argument("--letter", type=Path, default=ExampleInput.LETTER_PATH)
        parser.add_argument("--purpose", default=ExampleInput.PURPOSE)
        parser.add_argument("--panel", type=Path, default=self.DEFAULT_PANEL)
        parser.add_argument("--holdout", type=Path, default=self.DEFAULT_HOLDOUT)
        parser.add_argument(
            "--provider",
            required=True,
            choices=[provider.key for provider in Providers.ALL],
        )
        parser.add_argument(
            "--sources",
            type=Path,
            nargs="*",
            default=[],
            help="bronbestanden of mappen daarmee, voor ontbrekende informatie",
        )
        parser.add_argument("--rounds", type=int, default=4)
        parser.add_argument("--candidates", type=int, default=1)
        parser.add_argument("--alpha", type=float, default=0.05)
        parser.add_argument("--patience", type=int, default=2)
        parser.add_argument(
            "--fact-check",
            action="store_true",
            help="keur een herschrijving af die feiten kwijtraakt of zonder bron toevoegt",
        )
        return parser


def main():
    ClimbCli().run()
