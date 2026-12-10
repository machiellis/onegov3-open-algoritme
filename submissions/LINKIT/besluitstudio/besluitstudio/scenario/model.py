"""Typed view on a case scenario (the onegov3-scenarios JSON format)."""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from pydantic import BaseModel, Field


class Ontvanger(BaseModel):
    burger: str
    rol_bij_ontvangst: str = ""


class Document(BaseModel):
    document: str
    tekst: str | None = None
    inhoud: str | dict | list | None = None  # a description of attached content (no full text)
    intern: bool = False
    ontvangers: list[Ontvanger] = Field(default_factory=list)
    bron: str | None = None


class Fase(BaseModel):
    id: str
    datum: date | None = None
    uitkomst: dict | None = None
    communicatie: list[Document] = Field(default_factory=list)
    audit_trail: list[dict] = Field(default_factory=list)
    data: dict[str, Any] = Field(default_factory=dict)


class Scenario(BaseModel):
    id: str
    titel: str
    domein: str = ""
    legenda: dict[str, str] = Field(default_factory=dict)
    betrokkenen: dict = Field(default_factory=dict)
    wettelijk_kader: list[str] = Field(default_factory=list)
    algoritme: dict = Field(default_factory=dict)
    fases: list[Fase] = Field(default_factory=list)
    burgers: dict[str, dict] = Field(default_factory=dict)
    raw: dict = Field(default_factory=dict, repr=False)

    def fase(self, fase_id: str) -> Fase:
        for f in self.fases:
            if f.id == fase_id:
                return f
        raise KeyError(fase_id)

    def naam_van(self, burger_id: str) -> str:
        """Display name: a 'naam' in betrokkenen whose slug equals the id, else the id title-cased."""

        def names(node):
            if isinstance(node, dict):
                for k, v in node.items():
                    if k in ("naam", "namen") and isinstance(v, str):
                        yield v
                    yield from names(v)
            elif isinstance(node, list):
                for v in node:
                    yield from names(v)

        for n in names(self.betrokkenen):
            if re.sub(r"[^a-z0-9]+", "_", n.lower()).strip("_") == burger_id:
                return n
        return burger_id.replace("_", " ").title()

    def documenten_voor(self, burger_id: str, fase_id: str) -> list[Document]:
        return [
            d
            for d in self.fase(fase_id).communicatie
            if not d.intern and any(o.burger == burger_id for o in d.ontvangers)
        ]
