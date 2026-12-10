"""The decision profile: one per decision type and version (design §5.1)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .i18n import LText


class Herkomst(BaseModel):
    bron: str | None = None
    pad: str | None = None
    gegenereerd: bool = False
    gecureerd: bool = False
    goedgekeurd_door: str | None = None


class Termijn(BaseModel):
    soort: str
    weken: int
    vanaf: str = "uitkomst.datum"
    wet: str | None = None


class FaseProfiel(BaseModel):
    documenten: list[str] = Field(default_factory=list)
    kernzin: LText | None = None
    acties: list[str] = Field(default_factory=list)
    besluit_document: str | None = Field(None, description="Naam van het document met het besluit (voor bezwaar)")
    rollen: dict[str, list[str]] = Field(
        default_factory=dict, description="Acties per rol: sleutel = begin van burgercontext.rol, waarde = acties"
    )
    termijn: Termijn | None = None
    kernzin_per_rol: dict[str, LText] = Field(
        default_factory=dict, description="Kernzin per rol (sleutel = begin van burgercontext.rol); anders kernzin"
    )
    inzage: dict[str, list[int] | Literal["alle"]] | None = Field(
        None,
        description="Welke verwerkingsstappen van deze fase een rol ziet in 'wie gebruikte mijn gegevens'. "
        "Sleutel = begin van de rol, waarde = 'alle' of stapnummers. Leeg = iedereen ziet alles.",
    )

    def acties_voor(self, rol: str | None) -> list[str]:
        return per_rol(self.rollen, rol, self.acties)

    def kernzin_voor(self, rol: str | None) -> LText | None:
        return per_rol(self.kernzin_per_rol, rol, self.kernzin)

    def inzage_voor(self, rol: str | None, stap: int | None) -> bool:
        if self.inzage is None:
            return True
        keuze = per_rol(self.inzage, rol, [])
        return keuze == "alle" or (stap is not None and stap in keuze)


def per_rol(mapping: dict, rol: str | None, default):
    """Value for the first key that the person's role starts with."""
    for prefix, waarde in mapping.items():
        if rol and rol.startswith(prefix):
            return waarde
    return default


class RegelLink(BaseModel):
    """Links a fact to a rule in the scenario data. 'procedure': the rule only decides which route applies."""

    id: str
    soort: Literal["eis", "procedure"] = "eis"
    uitleg: LText | None = None


class Gegeven(BaseModel):
    id: str
    label: LText
    pad: str | list[str]  # alternatives: the first path that exists in the scenario wins
    bron: dict = Field(default_factory=dict)
    doorslaggevend: bool = False
    acties: list[str] = Field(default_factory=list)
    wat_als: LText | None = None
    regels: list[str | RegelLink] = Field(default_factory=list)  # rule ids in the scenario data
    herkomst: Herkomst | None = None


class Actie(BaseModel):
    label: LText
    # The sentence a paper letter uses for this action; without it the letter uses a standard sentence.
    brief: LText | None = None
    route: str | None = None
    standaard: str | None = None
    termijn_stopt: bool = False
    accepteert: list[str] = Field(default_factory=list)
    kanalen: list[str] = Field(default_factory=list)
    vooringevuld: bool = False
    anoniem: bool = False
    bindend: bool = True


class Contact(BaseModel):
    niveau: int
    wie: str
    kanalen: list[str] = Field(default_factory=list)
    wanneer: LText | None = None


class ContactBlok(BaseModel):
    niveaus: list[Contact] = Field(default_factory=list)
    hulp: list[str] = Field(default_factory=list)
    machtigen: bool = False


class Presentatie(BaseModel):
    talen: list[str] = Field(default_factory=lambda: ["nl"])
    niveau: str = "B1"
    vormen: list[str] = Field(default_factory=lambda: ["web"])
    huisstijl: str = Field("neutraal", pattern=r"^[a-z][a-z0-9-]{1,40}$")
    # Fictional postal address lines per resident id, for the paper letter's address window.
    adressen: dict[str, list[str]] = Field(default_factory=dict)


class VraagProfiel(BaseModel):
    """One pre-check question, answered by the resident before applying."""

    id: str
    vraag: LText
    opties: list[str] = Field(default_factory=lambda: ["ja", "nee"])
    gegeven_id: str
    ja_als: Literal["aanwezig", "voor"] = Field(
        "aanwezig", description="aanwezig: the fact has a value; voor: the fact is a date before `grens`"
    )
    grens: date | None = None


class Referentie(BaseModel):
    """A curated case whose facts are known to be right, with a general (not personal) outcome text."""

    scenario: str
    uitkomst: LText


class Vooraf(BaseModel):
    vragen: list[VraagProfiel] = Field(default_factory=list)
    referenties: list[Referentie] = Field(default_factory=list)


class Besluitprofiel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, title="Besluitprofiel")

    schema_: str = Field(default="besluitprofiel/1", alias="schema")
    id: str
    versie: int
    status: Literal["concept", "goedgekeurd"]
    domein: str = ""
    scenarios: list[str] = Field(default_factory=list)
    waarden: dict[str, str | list[str]] = Field(default_factory=dict)
    bestuursorgaan: str = ""
    algoritme: dict = Field(default_factory=dict)
    verantwoordelijk: list[dict] = Field(default_factory=list)
    fases: dict[str, FaseProfiel] = Field(default_factory=dict)
    gegevens: list[Gegeven] = Field(default_factory=list)
    acties: dict[str, Actie] = Field(default_factory=dict)
    geschiedenis: dict = Field(default_factory=dict)
    contact: ContactBlok = Field(default_factory=ContactBlok)
    presentatie: Presentatie = Field(default_factory=Presentatie)
    vooraf: Vooraf | None = None

    def ltexts(self) -> Iterator[tuple[str, LText]]:
        """All resident-facing language maps, with a readable path."""
        for fid, f in self.fases.items():
            if f.kernzin is not None:
                yield f"fases.{fid}.kernzin", f.kernzin
        for g in self.gegevens:
            yield f"gegevens[{g.id}].label", g.label
            if g.wat_als is not None:
                yield f"gegevens[{g.id}].wat_als", g.wat_als
        for aid, a in self.acties.items():
            yield f"acties.{aid}.label", a.label
        for c in self.contact.niveaus:
            if c.wanneer is not None:
                yield f"contact.niveaus[{c.niveau}:{c.wie}].wanneer", c.wanneer
        if self.vooraf:
            for v in self.vooraf.vragen:
                yield f"vooraf.vragen[{v.id}].vraag", v.vraag
            for r in self.vooraf.referenties:
                yield f"vooraf.referenties[{r.scenario}].uitkomst", r.uitkomst

    @model_validator(mode="after")
    def _check(self) -> Besluitprofiel:
        used = [(f"fases.{fid}", a) for fid, f in self.fases.items() for a in f.acties]
        used += [(f"fases.{fid}.rollen", a) for fid, f in self.fases.items() for r in f.rollen.values() for a in r]
        used += [(f"gegevens[{g.id}]", a) for g in self.gegevens for a in g.acties]
        unknown = [f"{where}: {a}" for where, a in used if a not in self.acties]
        if unknown:
            raise ValueError(f"onbekende acties: {', '.join(unknown)}")
        if self.status == "goedgekeurd":
            missing = []
            for path, text in self.ltexts():
                have = {"nl"} if isinstance(text, str) else set(text)
                missing += [f"{path} ({t})" for t in self.presentatie.talen if t not in have]
            if missing:
                raise ValueError(f"vertaling ontbreekt: {', '.join(missing)}")
        return self
