"""Scenario + profile + citizen + phase -> ExplanationRecord (deterministic, no LLM)."""

from __future__ import annotations

from datetime import date, timedelta
from types import SimpleNamespace
from typing import Any, Literal

from pydantic import BaseModel, Field

from besluitstudio.profile.i18n import LText, fill, resolve
from besluitstudio.profile.schema import Besluitprofiel
from besluitstudio.scenario.model import Document, Scenario

from .clock import today
from .regels import RegelToets, toetsing
from .values import MISSING, format_waarde, resolve_any, values_for

MAX_DOORSLAGGEVEND = 4


class NotARecipient(LookupError):
    """The person receives no documents in this case (e.g. the child)."""


class FeitRegel(BaseModel):
    id: str
    tekst: str
    waarde: Any = None
    weergave: str
    bron: dict = Field(default_factory=dict)
    acties: list[str] = Field(default_factory=list)
    wat_als: str | None = None
    regels: list[RegelToets] = Field(default_factory=list)


class ActieRegel(BaseModel):
    id: str
    label: str
    brief: str | None = None
    route: str | None = None
    standaard: str | None = None
    termijn_stopt: bool = False
    kanalen: list[str] = Field(default_factory=list)
    accepteert: list[str] = Field(default_factory=list)
    vooringevuld: bool = False


class TermijnRegel(BaseModel):
    soort: str
    einddatum: date
    dagen_over: int
    verlopen: bool
    wet: str | None = None


class TijdlijnStap(BaseModel):
    fase_id: str
    status: Literal["klaar", "nu", "later"]
    datum: date | None = None
    documenten: list[str] = Field(default_factory=list)


class ContactRegel(BaseModel):
    niveau: int
    wie: str
    kanalen: list[str] = Field(default_factory=list)
    wanneer: str | None = None


class InzageRegel(BaseModel):
    datum: str | None = None
    actie: str
    resultaat_kort: str
    mock: bool = True


class AlgoritmeRegel(BaseModel):
    naam: str | None = None
    kort: str | None = None  # one-line answer to 'did a computer help?'
    eigenaar: str | None = None
    rol: str | None = None
    type: str | None = None
    register_url: str | None = None
    regels_url: str | None = None
    echt_of_sim: str | None = None


class Bron(BaseModel):
    zin: str
    soort: Literal["feit", "regel", "sjabloon"]
    ref: str


class ExplanationRecord(BaseModel):
    scenario_id: str
    burger_id: str
    fase_id: str
    profiel_id: str
    profiel_versie: int
    taal: str
    fallback: bool = False
    bestuursorgaan: str = ""
    kernzin: str | None = None
    uitkomst: dict | None = None
    doorslaggevend: list[FeitRegel] = Field(default_factory=list)
    overige_gegevens: list[FeitRegel] = Field(default_factory=list)
    documenten: list[Document] = Field(default_factory=list)
    acties: list[ActieRegel] = Field(default_factory=list)
    termijn: TermijnRegel | None = None
    tijdlijn: list[TijdlijnStap] = Field(default_factory=list)
    contact: list[ContactRegel] = Field(default_factory=list)
    hulp: list[str] = Field(default_factory=list)
    machtigen: bool = False
    inzage: list[InzageRegel] = Field(default_factory=list)
    algoritme: AlgoritmeRegel = Field(default_factory=AlgoritmeRegel)
    verantwoording: list[Bron] = Field(default_factory=list)
    labels: dict[str, str] = Field(default_factory=dict)
    controlecode: str | None = None
    ontvanger: str = ""
    adres: list[str] = Field(default_factory=list)
    huisstijl: str = "neutraal"


class _Texts:
    """Resolves and fills language maps, remembering fallbacks and sources."""

    def __init__(self, taal: str, values: dict[str, str], ref: str):
        self.taal, self.values, self.ref = taal, values, ref
        self.fallback = False
        self.bronnen: list[Bron] = []

    def __call__(
        self, text: LText | None, path: str, soort: str = "sjabloon", bron_ref: str | None = None
    ) -> str | None:
        if text is None:
            return None
        r = resolve(text, self.taal)
        self.fallback |= r.fallback
        zin = fill(r.tekst, self.values)
        self.bronnen.append(Bron(zin=zin, soort=soort, ref=bron_ref or f"{self.ref}#{path}"))
        return zin


def _citizen_phases(scenario: Scenario, burger_id: str) -> list[str]:
    fases = scenario.burgers.get(burger_id, {}).get("fases", {})
    ids = [f.id for f in scenario.fases if f.id in fases]
    if not ids:
        raise NotARecipient(burger_id)
    return ids


def _termijn(profile: Besluitprofiel, scenario: Scenario, fase_id: str) -> TermijnRegel | None:
    t = profile.fases.get(fase_id).termijn if fase_id in profile.fases else None
    datum = scenario.fase(fase_id).datum
    if t is None or datum is None:
        return None
    eind = datum + timedelta(weeks=t.weken)
    vandaag = today()
    return TermijnRegel(
        soort=t.soort, einddatum=eind, dagen_over=max(0, (eind - vandaag).days), verlopen=vandaag > eind, wet=t.wet
    )


def _kort(resultaat: Any) -> str:
    return resultaat if isinstance(resultaat, str) else "(gegevens opgevraagd)"


def build_record(
    scenario: Scenario, profile: Besluitprofiel, burger_id: str, fase_id: str, taal: str = "nl"
) -> ExplanationRecord:
    mine = _citizen_phases(scenario, burger_id)
    if fase_id not in mine:
        raise KeyError(fase_id)
    fase = scenario.fase(fase_id)
    fp = profile.fases.get(fase_id)
    rol = scenario.burgers.get(burger_id, {}).get("fases", {}).get(fase_id, {}).get("rol")
    fase_acties = fp.acties_voor(rol) if fp else []
    values = values_for(scenario, profile, taal)
    t = _Texts(taal, values, f"profiles/{profile.id}/v{profile.versie}.yaml")

    feiten: list[FeitRegel] = []
    for g in profile.gegevens:
        pad, raw = resolve_any(scenario.raw, g.pad) if g.pad else ("", MISSING)
        feiten.append(
            FeitRegel(
                id=g.id,
                tekst=t(g.label, f"gegevens[{g.id}].label", "feit", f"scenario:{scenario.id}#{pad}"),
                waarde=None if raw is MISSING else raw,
                weergave=format_waarde(raw, taal),
                bron=g.bron,
                acties=[a for a in g.acties if a in fase_acties],
                wat_als=t(g.wat_als, f"gegevens[{g.id}].wat_als"),
                regels=toetsing(
                    scenario.raw,
                    fase_id,
                    [
                        r
                        if isinstance(r, str)
                        else SimpleNamespace(
                            id=r.id, soort=r.soort, uitleg=t(r.uitleg, f"gegevens[{g.id}].regels[{r.id}].uitleg")
                        )
                        for r in g.regels
                    ],
                ),
            )
        )
    beslissend = [f for f, g in zip(feiten, profile.gegevens, strict=True) if g.doorslaggevend][:MAX_DOORSLAGGEVEND]

    acties = []
    for aid in fase_acties:
        a = profile.acties[aid]
        acties.append(
            ActieRegel(
                id=aid,
                label=t(a.label, f"acties.{aid}.label"),
                brief=t(a.brief, f"acties.{aid}.brief"),
                route=a.route,
                standaard=a.standaard,
                termijn_stopt=a.termijn_stopt,
                kanalen=a.kanalen,
                accepteert=a.accepteert,
                vooringevuld=a.vooringevuld,
            )
        )

    pos = mine.index(fase_id)
    tijdlijn = [
        TijdlijnStap(
            fase_id=fid,
            status="klaar" if i < pos else "nu" if i == pos else "later",
            datum=scenario.fase(fid).datum,
            documenten=[d.document for d in scenario.documenten_voor(burger_id, fid)],
        )
        for i, fid in enumerate(mine)
    ]

    def rol_in(fid: str) -> str | None:
        return scenario.burgers.get(burger_id, {}).get("fases", {}).get(fid, {}).get("rol")

    # Only the processing steps this person may see in their role (the profile decides per phase).
    inzage = [
        InzageRegel(datum=s.get("datum"), actie=str(s.get("actie", "")), resultaat_kort=_kort(s.get("resultaat")))
        for fid in mine[: pos + 1]
        for s in scenario.fase(fid).audit_trail
        if fid not in profile.fases or profile.fases[fid].inzage_voor(rol_in(fid), s.get("stap"))
    ]

    termijn = _termijn(profile, scenario, fase_id)
    alg = profile.algoritme
    algoritme = AlgoritmeRegel(
        naam=alg.get("naam"),
        eigenaar=alg.get("eigenaar"),
        type=alg.get("type"),
        rol=t(alg.get("rol"), "algoritme.rol"),
        kort=t(alg.get("kort"), "algoritme.kort"),
        register_url=alg.get("register_url"),
        regels_url=alg.get("regels_url"),
        echt_of_sim=alg.get("echt_of_sim"),
    )
    contact = [
        ContactRegel(
            niveau=c.niveau, wie=c.wie, kanalen=c.kanalen, wanneer=t(c.wanneer, f"contact.niveaus[{c.niveau}].wanneer")
        )
        for c in profile.contact.niveaus
    ]

    return ExplanationRecord(
        scenario_id=scenario.id,
        burger_id=burger_id,
        fase_id=fase_id,
        profiel_id=profile.id,
        profiel_versie=profile.versie,
        taal=taal,
        bestuursorgaan=fill(profile.bestuursorgaan, values) if profile.bestuursorgaan else "",
        kernzin=t(fp.kernzin_voor(rol) if fp else None, f"fases.{fase_id}.kernzin"),
        uitkomst=fase.uitkomst,
        doorslaggevend=beslissend,
        overige_gegevens=[f for f in feiten if f not in beslissend],
        documenten=scenario.documenten_voor(burger_id, fase_id),
        acties=acties,
        # A deadline only matters to someone who can take the matching action (objection, appeal).
        termijn=termijn if termijn and termijn.soort in fase_acties else None,
        tijdlijn=tijdlijn,
        contact=contact,
        hulp=profile.contact.hulp,
        machtigen=profile.contact.machtigen,
        inzage=inzage,
        algoritme=algoritme,
        verantwoording=t.bronnen,
        labels=scenario.legenda,
        fallback=t.fallback,
        ontvanger=scenario.naam_van(burger_id),
        adres=profile.presentatie.adressen.get(burger_id, []),
        huisstijl=profile.presentatie.huisstijl,
    )


def canonical_facts(record: ExplanationRecord) -> dict:
    """The language-independent part of a record; hashed by the ledger."""
    return {
        "scenario_id": record.scenario_id,
        "burger_id": record.burger_id,
        "fase_id": record.fase_id,
        "profiel_id": record.profiel_id,
        "profiel_versie": record.profiel_versie,
        "uitkomst": record.uitkomst,
        "feiten": {f.id: f.waarde for f in [*record.doorslaggevend, *record.overige_gegevens]},
        "documenten": [d.document for d in record.documenten],
        "termijn": record.termijn.einddatum.isoformat() if record.termijn else None,
    }
