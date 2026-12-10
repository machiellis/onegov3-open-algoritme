"""Request and receipt models for the (mock) resident actions."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class Basis(BaseModel):
    scenarioId: str  # noqa: N815 - ADR camelCase
    burgerId: str  # noqa: N815


class Correctieverzoek(Basis):
    faseId: str  # noqa: N815
    feitId: str  # noqa: N815
    toelichting: str = Field(default="", max_length=2000)


class Aanvulling(Basis):
    faseId: str  # noqa: N815
    soort: str
    toelichting: str = Field(default="", max_length=2000)


class Bezwaar(Basis):
    faseId: str  # noqa: N815
    gronden: str = Field(max_length=5000)


class Terugbelverzoek(Basis):
    dagdeel: Literal["ochtend", "middag"]
    telefoon: str = Field(pattern=r"^[0-9 +()-]{6,20}$")


class Vooringevuld(BaseModel):
    naam: str
    besluit: str | None
    datum: date | None
    zaak: str


class Ontvangstbewijs(BaseModel):
    id: str
    ontvangen: datetime
    route: str | None = None
    standaard: str | None = None
    termijn_stopt: bool = False
    mock: bool = True
    melding: str = "Voorbeeld: er is niets verstuurd."
    vooringevuld: Vooringevuld | None = None
    waarschuwing: str | None = None
