import json

import pytest
from pydantic import ValidationError

from besluitstudio.profile.i18n import Resolved, fill, resolve
from besluitstudio.profile.loader import export_schema
from besluitstudio.profile.schema import Besluitprofiel


def minimal(**over):
    p = {
        "schema": "besluitprofiel/1",
        "id": "test",
        "versie": 1,
        "status": "concept",
        "domein": "test",
        "bestuursorgaan": "Gemeente X",
        "algoritme": {},
        "verantwoordelijk": [],
        "fases": {"fase_1": {"documenten": ["Besluit"], "kernzin": {"nl": "Kern"}, "acties": ["bezwaar"]}},
        "gegevens": [],
        "acties": {"bezwaar": {"label": {"nl": "Ik ben het niet eens"}}},
        "geschiedenis": {},
        "contact": {"niveaus": [{"niveau": 1, "wie": "behandelaar"}], "hulp": [], "machtigen": True},
        "presentatie": {"talen": ["nl", "en"], "niveau": "B1", "vormen": ["web"]},
    }
    p.update(over)
    return p


def test_resolve_plain_string_is_nl():
    assert resolve("hallo", "nl") == Resolved(tekst="hallo", taal="nl", fallback=False)


def test_resolve_plain_string_in_en_falls_back():
    assert resolve("hallo", "en") == Resolved(tekst="hallo", taal="nl", fallback=True)


def test_resolve_unknown_language_falls_back():
    assert resolve({"nl": "a", "en": "b"}, "ar") == Resolved(tekst="a", taal="nl", fallback=True)


def test_resolve_requested_language():
    assert resolve({"nl": "a", "en": "b"}, "en") == Resolved(tekst="b", taal="en", fallback=False)


def test_fill_missing_placeholder_raises():
    with pytest.raises(KeyError, match="naam"):
        fill("Hallo {naam}", {})


def test_fill_replaces():
    assert fill("Hallo {naam}", {"naam": "Ruben"}) == "Hallo Ruben"


def test_unknown_action_rejected():
    p = minimal()
    p["fases"]["fase_1"]["acties"] = ["vliegen"]
    with pytest.raises(ValidationError, match="vliegen"):
        Besluitprofiel.model_validate(p)


def test_approved_profile_requires_all_languages():
    with pytest.raises(ValidationError, match="en"):
        Besluitprofiel.model_validate(minimal(status="goedgekeurd"))


def test_concept_profile_allows_missing_en():
    assert Besluitprofiel.model_validate(minimal()).status == "concept"


def test_schema_export_is_valid_json(tmp_path):
    out = tmp_path / "s.json"
    export_schema(out)
    assert json.loads(out.read_text())["title"] == "Besluitprofiel"
