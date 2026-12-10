"""A municipal helpdesk employee that citizens call after reading the letter.

The employee answers from a knowledge base of uploaded sources and the
government codebase. The call shows which questions the letter leaves open, and
whether those answers exist in the sources but not in the letter.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from tinytroupe.agent import TinyPerson
from tinytroupe.agent.memory import SemanticMemory
from tinytroupe.agent.mental_faculty import RecallFaculty
from tinytroupe.extraction import ResultsExtractor

from burgersim.agents import KnowledgeBoundPerson
from burgersim.knowledge import KnowledgeBase
from burgersim.text import UnicodeEscapeDecoder


class CallFindingsExtractionError(Exception):
    """Raised when the call extractor does not return a usable result."""


class HelpdeskSetupError(Exception):
    """Raised when the helpdesk agent cannot be given its knowledge base."""


class HelpdeskEmployee:
    NAME = "Medewerker Klantcontactcentrum"
    DEFINITIONS = {
        "nationality": "Nederlands",
        "country_of_residence": "Nederland",
        "occupation": "Medewerker van het Klantcontactcentrum (KCC) van de gemeente",
        "taal": "Denkt, spreekt en schrijft uitsluitend in het Nederlands.",
        "werkwijze": (
            "Neemt de telefoon op voor vragen van inwoners over brieven en besluiten. "
            "Beantwoordt vragen uitsluitend op basis van de kennisbank: de "
            "achtergronddocumenten en de regels in de codebase van het systeem "
            "waarmee de brief is gemaakt. Legt dat uit in gewone taal, zonder "
            "technische termen of verwijzingen naar code. Verzint niets: als het "
            "antwoord niet in de kennisbank staat, zegt de medewerker dat eerlijk en "
            "vertelt waar de inwoner dan wel terecht kan, als dat bekend is. Kan het "
            "persoonlijke dossier van de beller niet inzien."
        ),
        "persoonlijkheid": "Vriendelijk, geduldig en zakelijk. Vat aan het eind samen.",
    }

    def index(self, knowledge: KnowledgeBase) -> SemanticMemory:
        """Embeds the knowledge base once, for every employee who takes a call."""
        memory = SemanticMemory()
        # TinyPerson.read_documents_from_folder calls a SemanticMemory method that
        # this TinyTroupe version lacks, so the documents go to the index directly.
        connector = memory.semantic_grounding_connector
        if connector is None:
            raise HelpdeskSetupError("De semantische geheugenindex van de medewerker ontbreekt.")
        connector.add_documents(knowledge.documents)
        return memory

    @contextmanager
    def on_duty(self, index: SemanticMemory, line: str) -> Iterator[TinyPerson]:
        """Yields an employee who remembers nothing of earlier calls.

        Each call gets a new agent, so no earlier conversation sits in its
        episodic memory. The agents share the index, which stays read-only
        because they never consolidate into it.

        Calls run in parallel, and TinyTroupe refuses two agents with the same
        name. Each employee therefore registers under a name with its line, and
        then takes the common name the caller hears.
        """
        person = KnowledgeBoundPerson(f"{self.NAME} ({line})", semantic_memory=index)
        registered_name = person.name
        try:
            person._rename(self.NAME)
            person.include_persona_definitions(self.DEFINITIONS)
            person.add_mental_faculty(RecallFaculty())
            yield person
        finally:
            del TinyPerson.all_agents[registered_name]


@dataclass(frozen=True)
class CallTurn:
    speaker: str
    text: str


@dataclass(frozen=True)
class CallQuestion:
    question: str
    answered: str
    answer: str
    cause: str


@dataclass(frozen=True)
class CallFindings:
    questions: list[CallQuestion]
    resolved: str


@dataclass(frozen=True)
class HelpdeskCall:
    turns: list[CallTurn]
    findings: CallFindings


class PhoneCall:
    """Lets a citizen who just read the letter call the helpdesk.

    The citizen speaks first and the two take turns until the citizen has no
    more to say or the turn limit is reached.
    """

    MAX_EXCHANGES = 4
    OPENING = (
        "Je hebt na het lezen van de brief besloten de gemeente te bellen. Je hebt nu "
        "een medewerker van het Klantcontactcentrum aan de lijn. Stel de vragen die "
        "je over de brief hebt, één of twee tegelijk, zoals je dat in een echt "
        "telefoongesprek zou doen. Heb je geen vragen meer, bedank de medewerker dan "
        "en hang op."
    )

    def __init__(self):
        self._decoder = UnicodeEscapeDecoder()

    def run(self, citizen: TinyPerson, helpdesk: TinyPerson) -> list[CallTurn]:
        turns: list[CallTurn] = []
        citizen_name = str(citizen.name)
        helpdesk_name = str(helpdesk.name)
        citizen_says = self._say(citizen.listen_and_act(self.OPENING, return_actions=True))
        for _ in range(self.MAX_EXCHANGES):
            if not citizen_says:
                break
            turns.append(CallTurn(citizen_name, citizen_says))
            helpdesk.listen(citizen_says, source=citizen)
            helpdesk_says = self._say(helpdesk.act(return_actions=True))
            if not helpdesk_says:
                break
            turns.append(CallTurn(helpdesk_name, helpdesk_says))
            citizen.listen(helpdesk_says, source=helpdesk)
            citizen_says = self._say(citizen.act(return_actions=True))
        return turns

    def _say(self, actions: list[dict]) -> str:
        return "\n\n".join(
            self._decoder.decode(entry["action"]["content"])
            for entry in actions
            if entry["action"]["type"] == "TALK" and entry["action"]["content"]
        )


class CallFindingsExtractor:
    OBJECTIVE = (
        "Bepaal welke vragen deze burger aan de medewerker van het "
        "Klantcontactcentrum stelde over de brief, of die beantwoord werden, en "
        "waarom de burger de vraag moest stellen. Kijk alleen naar het "
        "telefoongesprek, niet naar het leesonderzoek ervoor. Antwoord in het "
        "Nederlands."
    )
    FIELD_HINTS = {
        "vragen": (
            "lijst van objecten, één per vraag van de burger, met de sleutels "
            "'vraag' (kort, in de woorden van de burger), 'beantwoord' (ja, deels of "
            "nee), 'antwoord' (kort wat de medewerker zei; leeg als er geen antwoord "
            "was) en 'oorzaak' (één van: 'ontbreekt in de brief', 'staat in de brief "
            "maar is onduidelijk', 'gaat niet over de brief')"
        ),
        "opgelost": (
            "weet de burger na het gesprek wat hij of zij moet doen: ja, deels of nee, "
            "gevolgd door een korte uitleg"
        ),
    }

    def __init__(self):
        self._decoder = UnicodeEscapeDecoder()

    def extract(self, citizen: TinyPerson) -> CallFindings:
        result = ResultsExtractor().extract_results_from_agent(
            citizen,
            extraction_objective=self.OBJECTIVE,
            situation=(
                "De burger las eerst een brief van de overheid in een leesonderzoek "
                "en belde daarna het Klantcontactcentrum van de gemeente."
            ),
            fields=list(self.FIELD_HINTS),
            fields_hints=self.FIELD_HINTS,
        )
        if not isinstance(result, dict):
            raise CallFindingsExtractionError(
                f"Geen bruikbare gespreksbevindingen voor {citizen.name}: {result!r}"
            )
        questions = result.get("vragen") or []
        if not isinstance(questions, list):
            raise CallFindingsExtractionError(
                f"Vragen van {citizen.name} zijn geen lijst: {questions!r}"
            )
        return CallFindings(
            questions=[self._question(item) for item in questions if isinstance(item, dict)],
            resolved=self._text(result.get("opgelost")),
        )

    def _question(self, item: dict) -> CallQuestion:
        return CallQuestion(
            question=self._text(item.get("vraag")),
            answered=self._text(item.get("beantwoord")),
            answer=self._text(item.get("antwoord"), empty=""),
            cause=self._text(item.get("oorzaak")),
        )

    def _text(self, value: object, empty: str = "onbekend") -> str:
        if value is None:
            return empty
        return self._decoder.decode(str(value).strip()) or empty
