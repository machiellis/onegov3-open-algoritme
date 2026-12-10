import pytest
from pydantic import ValidationError

from besluitstudio.generate import draft_texts as dt
from besluitstudio.generate.draft_texts import DraftLabels
from besluitstudio.profile.loader import load_profile


def test_draft_labels_rejects_jargon():
    with pytest.raises(ValidationError, match="ingevolge"):
        DraftLabels(label={"nl": "Ingevolge de wet is dit uw geboortedatum"})


def test_draft_labels_rejects_long_sentences():
    with pytest.raises(ValidationError):
        DraftLabels(label={"nl": " ".join(["woord"] * 30) + "."})


def test_draft_only_fills_empty_fields(monkeypatch, tmp_path):
    monkeypatch.setattr(dt, "LOG", tmp_path / "log.md")
    calls = []

    def fake(role, response_model, messages, max_retries=2):
        calls.append(messages)
        return DraftLabels(label={"en": "Width of the dormer"}, wat_als={"en": "Ask us to check it."})

    monkeypatch.setattr(dt, "structured", fake)
    p = load_profile("omgevingsvergunning-dakkapel")
    before = {g.id: g.label for g in p.gegevens}
    out = dt.draft_texts(p, ["nl", "en"])
    breedte = next(g for g in out.gegevens if g.id == "breedte")
    assert breedte.label["nl"] == before["breedte"]["nl"]  # curated text untouched
    assert breedte.label["en"] == "Width of the dormer"
    assert breedte.herkomst.gegenereerd and out.status == "concept"
    assert calls and (tmp_path / "log.md").exists()


@pytest.mark.llm
def test_smoke_default_provider():
    from besluitstudio.llm.smoke import smoke

    assert smoke()["ok"]
