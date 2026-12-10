from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from functools import partial
from threading import Lock

from tinytroupe.agent import TinyPerson
from tinytroupe.agent.memory import SemanticMemory
from tinytroupe.extraction import ResultsExtractor

from burgersim.helpdesk import (
    CallFindingsExtractor,
    HelpdeskCall,
    HelpdeskEmployee,
    PhoneCall,
)
from burgersim.knowledge import KnowledgeBase
from burgersim.panels import Panel, Persona
from burgersim.parallel import DaemonThreadPool
from burgersim.providers import Provider
from burgersim.runlog import RunTimings
from burgersim.text import UnicodeEscapeDecoder
from burgersim.tinytroupe_fixes import ApiCache, TinyTroupeFixes

TinyTroupeFixes.install()


class FindingsExtractionError(Exception):
    """Raised when the findings extractor does not return a usable result."""


@dataclass(frozen=True)
class ReadingQuestion:
    title: str
    prompt: str


@dataclass(frozen=True)
class ReadingAnswer:
    question: ReadingQuestion
    statements: list[str]
    thoughts: list[str]


@dataclass(frozen=True)
class LetterFindings:
    unclear_passages: list[str]
    understood_action: str
    understood_deadline: str
    missing_information: list[str]
    tone: str
    purpose_understood: str | None
    severity: str


class FindingGroups:
    """Merges the same finding from several citizens into one entry."""

    @staticmethod
    def by_item(items_by_name: dict[str, list[str]]) -> dict[str, list[str]]:
        grouped: dict[str, list[str]] = {}
        for name, items in items_by_name.items():
            for item in items:
                grouped.setdefault(item, []).append(name)
        return grouped


@dataclass(frozen=True)
class PersonaReaction:
    name: str
    answers: list[ReadingAnswer]
    findings: LetterFindings
    # None when there was no knowledge base for the helpdesk to answer from.
    call: HelpdeskCall | None


class ReadingTest:
    """Walks a citizen through a letter the way a usability test would.

    The questions ask how the letter came across, not what the citizen thinks
    of the decision in it, so the answers point at problems in the letter.
    """

    LETTER_PLACEHOLDER = "{letter}"
    INTRODUCTION = (
        "Je doet mee aan een leesonderzoek over een brief van de overheid. "
        "Het gaat niet om de vraag of je het eens bent met de inhoud, maar om "
        "hoe de brief bij jou overkomt. Doe alsof deze brief echt bij jou op "
        "de mat is gevallen."
    )
    LETTER_BLOCK = "--- BEGIN BRIEF ---\n{letter}\n--- EINDE BRIEF ---"
    PANEL_OPENING = "Lees hem en beantwoord daarna vanuit jezelf deze vraag: {question}"
    PANEL_FOLLOW_UP = "Beantwoord vanuit jezelf deze vraag over de brief: {question}"

    QUESTIONS = (
        ReadingQuestion(
            title="Hardop lezen",
            prompt=(
                f"{INTRODUCTION} Lees hem en zeg hardop wat er door je heen gaat "
                f"terwijl je leest.\n\n{LETTER_BLOCK}"
            ),
        ),
        ReadingQuestion(
            title="Actie en termijn",
            prompt=(
                "Wat moet je nu doen naar aanleiding van deze brief, en vóór wanneer? "
                "Zeg het in je eigen woorden. Als je het niet weet, zeg dat dan."
            ),
        ),
        ReadingQuestion(
            title="Onduidelijkheden",
            prompt=(
                "Welke woorden of zinnen in de brief snapte je niet, of moest je twee "
                "keer lezen? Citeer ze letterlijk uit de brief."
            ),
        ),
        ReadingQuestion(
            title="Wat ontbreekt",
            prompt=(
                "Welke informatie mis je om te kunnen doen wat er van je gevraagd "
                "wordt? Waar zou je nu naartoe bellen of zoeken?"
            ),
        ),
        ReadingQuestion(
            title="Gevoel",
            prompt=(
                "Hoe voel je je na het lezen van deze brief, en welke zinnen in de "
                "brief zorgen daarvoor?"
            ),
        ),
    )

    def __init__(self):
        self._decoder = UnicodeEscapeDecoder()

    def questions_for(self, panel: Panel) -> tuple[ReadingQuestion, ...]:
        if not panel.questions:
            return self.QUESTIONS
        first, *rest = panel.questions
        # The first question also hands over the letter; the rest follow up on it.
        opening = ReadingQuestion(
            title=first,
            prompt=(
                f"{self.INTRODUCTION} {self.PANEL_OPENING.format(question=first)}"
                f"\n\n{self.LETTER_BLOCK}"
            ),
        )
        follow_ups = tuple(
            ReadingQuestion(
                title=question, prompt=self.PANEL_FOLLOW_UP.format(question=question)
            )
            for question in rest
        )
        return (opening, *follow_ups)

    def run(
        self, person: TinyPerson, letter: str, questions: tuple[ReadingQuestion, ...]
    ) -> list[ReadingAnswer]:
        return [self._ask(person, question, letter) for question in questions]

    def _ask(
        self, person: TinyPerson, question: ReadingQuestion, letter: str
    ) -> ReadingAnswer:
        # replace, not str.format: panel questions may contain braces.
        prompt = question.prompt.replace(self.LETTER_PLACEHOLDER, letter)
        actions = person.listen_and_act(prompt, return_actions=True)
        return ReadingAnswer(
            question=question,
            statements=self._contents_of(actions, "TALK"),
            thoughts=self._contents_of(actions, "THINK"),
        )

    def _contents_of(self, actions: list[dict], action_type: str) -> list[str]:
        return [
            self._decoder.decode(entry["action"]["content"])
            for entry in actions
            if entry["action"]["type"] == action_type
        ]


class FindingsExtractor:
    """Turns a reading-test transcript into findings about the letter itself."""

    OBJECTIVE = (
        "Bepaal welke problemen de brief zelf heeft, uitsluitend af te leiden uit "
        "hoe deze burger de brief las en begreep. Beoordeel niet of de burger het "
        "eens is met het besluit. Neem alleen problemen op waar de burger zelf "
        "tegenaan liep; bedenk geen eigen kritiek op de brief. Antwoord in het "
        "Nederlands."
    )
    FIELD_HINTS = {
        "onduidelijke_passages": (
            "lijst van letterlijke citaten uit de brief die de burger niet begreep of "
            "opnieuw moest lezen; lege lijst als er geen waren"
        ),
        "begrepen_actie": (
            "wat de burger denkt te moeten doen, in één zin; 'onbekend' als de burger "
            "het niet weet"
        ),
        "begrepen_termijn": (
            "de termijn die de burger noemt; 'onbekend' als de burger er geen noemt"
        ),
        "ontbrekende_informatie": (
            "lijst van informatie die de burger miste om te kunnen handelen; lege lijst "
            "als er niets ontbrak"
        ),
        "toon": "hoe de toon van de brief overkwam en waardoor, in één zin",
        "ernst": (
            "hoe ernstig de problemen met de brief zijn voor deze burger: geen, laag, "
            "midden of hoog"
        ),
    }
    PURPOSE_FIELD = "doel_begrepen"
    PURPOSE_HINT = (
        "vergelijk wat de burger denkt te moeten doen en vóór wanneer met het doel van "
        "de brief: ja, deels of nee, gevolgd door een korte uitleg"
    )

    def __init__(self):
        self._decoder = UnicodeEscapeDecoder()

    def extract(self, person: TinyPerson, purpose: str | None) -> LetterFindings:
        hints = dict(self.FIELD_HINTS)
        if purpose:
            hints[self.PURPOSE_FIELD] = self.PURPOSE_HINT
        result = ResultsExtractor().extract_results_from_agent(
            person,
            extraction_objective=self.OBJECTIVE,
            situation=self._situation(purpose),
            fields=list(hints),
            fields_hints=hints,
        )
        if not isinstance(result, dict):
            raise FindingsExtractionError(
                f"Geen bruikbare bevindingen voor {person.name}: {result!r}"
            )
        return LetterFindings(
            unclear_passages=self._as_list(result.get("onduidelijke_passages")),
            understood_action=self._as_text(result.get("begrepen_actie")),
            understood_deadline=self._as_text(result.get("begrepen_termijn")),
            missing_information=self._as_list(result.get("ontbrekende_informatie")),
            tone=self._as_text(result.get("toon")),
            purpose_understood=(
                self._as_text(result.get(self.PURPOSE_FIELD)) if purpose else None
            ),
            severity=self._as_text(result.get("ernst")),
        )

    def _situation(self, purpose: str | None) -> str:
        situation = (
            "De burger heeft in een leesonderzoek een brief van de overheid gelezen en "
            "vragen beantwoord over hoe de brief bij hem overkwam."
        )
        if purpose:
            situation += f"\n\nHet doel van de brief volgens de afzender: {purpose}"
        return situation

    def _as_list(self, value: object) -> list[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [
                self._decoder.decode(str(item).strip())
                for item in value
                if str(item).strip()
            ]
        text = self._decoder.decode(str(value).strip())
        return [text] if text else []

    def _as_text(self, value: object) -> str:
        if value is None:
            return "onbekend"
        if isinstance(value, list):
            return self._decoder.decode("; ".join(str(item) for item in value))
        return self._decoder.decode(str(value).strip()) or "onbekend"


class Troupe:
    """Lets every citizen of a panel read the letter and call the helpdesk.

    Citizens are independent of each other, so they run in parallel threads.
    The cap keeps the burst of requests within what the providers allow;
    TinyTroupe retries rate-limited requests with backoff.
    """

    MAX_PARALLEL_CITIZENS = 18
    READING = "leestest"
    LETTER_FINDINGS = "bevindingen brief"
    CALL = "telefoongesprek"
    CALL_FINDINGS = "bevindingen gesprek"
    HELPDESK_SUBJECT = "gemeente"
    INDEXING = "kennisbank indexeren"
    # TinyTroupe keeps every agent in one process-wide registry keyed by name,
    # so concurrent sessions must not build the troupe at the same time.
    _registry_lock = Lock()

    def __init__(self, timings: RunTimings):
        self._timings = timings
        self._reading_test = ReadingTest()
        self._findings_extractor = FindingsExtractor()
        self._helpdesk_employee = HelpdeskEmployee()
        self._phone_call = PhoneCall()
        self._call_findings_extractor = CallFindingsExtractor()

    @classmethod
    def phases(cls, with_call: bool) -> tuple[str, ...]:
        """The phases each citizen goes through, in order."""
        if with_call:
            return (cls.READING, cls.LETTER_FINDINGS, cls.CALL, cls.CALL_FINDINGS)
        return (cls.READING, cls.LETTER_FINDINGS)

    @classmethod
    @contextmanager
    def model_session(cls, provider: Provider, use_cache: bool = True) -> Generator[None]:
        """Holds the process-wide model settings for one piece of work.

        The provider sets environment and TinyTroupe config that every session
        shares, and the API cache is one switch for the whole process. Any model
        call made outside this block could go to another session's provider, or
        to TinyTroupe's default model when no provider was activated yet.
        """
        with cls._registry_lock:
            provider.activate()
            if not use_cache:
                ApiCache.pause()
            try:
                yield
            finally:
                if not use_cache:
                    ApiCache.install()

    def activate(
        self,
        letter: str,
        purpose: str | None,
        provider: Provider,
        panel: Panel,
        knowledge: KnowledgeBase,
        use_cache: bool = True,
    ) -> list[PersonaReaction]:
        with self.model_session(provider, use_cache):
            TinyPerson.clear_agents()
            questions = self._reading_test.questions_for(panel)
            index = self._index(knowledge)
            return self._react_in_parallel(panel, letter, purpose, questions, index)

    def _index(self, knowledge: KnowledgeBase) -> SemanticMemory | None:
        """Embeds the knowledge base once; each call gets a new employee using it."""
        if knowledge.is_empty():
            return None
        with self._timings.measure(self.HELPDESK_SUBJECT, self.INDEXING):
            return self._helpdesk_employee.index(knowledge)

    def _react_in_parallel(
        self,
        panel: Panel,
        letter: str,
        purpose: str | None,
        questions: tuple[ReadingQuestion, ...],
        index: SemanticMemory | None,
    ) -> list[PersonaReaction]:
        workers = min(self.MAX_PARALLEL_CITIZENS, len(panel.personas))
        pool = DaemonThreadPool(max_workers=workers, thread_name_prefix="burger")
        return pool.run(
            [
                partial(self._react, persona, line, letter, purpose, questions, index)
                for line, persona in enumerate(panel.personas, start=1)
            ]
        )

    def _react(
        self,
        persona: Persona,
        line: int,
        letter: str,
        purpose: str | None,
        questions: tuple[ReadingQuestion, ...],
        index: SemanticMemory | None,
    ) -> PersonaReaction:
        person = persona.to_tiny_person()
        with self._timings.measure(persona.name, self.READING):
            answers = self._reading_test.run(person, letter, questions)
        # Extract the letter findings before the call, so what the helpdesk
        # explains does not count as something the letter made clear.
        with self._timings.measure(persona.name, self.LETTER_FINDINGS):
            findings = self._findings_extractor.extract(person, purpose)
        return PersonaReaction(
            name=persona.name,
            answers=answers,
            findings=findings,
            call=self._call(persona.name, person, line, index) if index is not None else None,
        )

    def _call(
        self, name: str, citizen: TinyPerson, line: int, index: SemanticMemory
    ) -> HelpdeskCall:
        with (
            self._timings.measure(name, self.CALL),
            self._helpdesk_employee.on_duty(index, line=f"lijn {line}") as helpdesk,
        ):
            turns = self._phone_call.run(citizen, helpdesk)
        with self._timings.measure(name, self.CALL_FINDINGS):
            findings = self._call_findings_extractor.extract(citizen)
        return HelpdeskCall(turns=turns, findings=findings)
