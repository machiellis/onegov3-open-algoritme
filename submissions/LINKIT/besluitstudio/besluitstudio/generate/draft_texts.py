"""Draft missing profile texts (labels, what-ifs, key sentences) with an LLM. Curated text is never overwritten.

CLI: python -m besluitstudio.generate.draft_texts --profiel <id> --talen nl,en [--out path]
The result is a concept profile; a person reviews it before it gets status goedgekeurd.
"""

from __future__ import annotations

import argparse
import re
from datetime import UTC, datetime
from pathlib import Path

import yaml
from pydantic import BaseModel, field_validator

from besluitstudio.llm.client import structured
from besluitstudio.profile.i18n import LText
from besluitstudio.profile.loader import PROFILES, load_profile
from besluitstudio.profile.schema import Besluitprofiel

HERE = Path(__file__).resolve().parent
LOG = HERE.parents[1] / "docs" / "generation-log.md"
MAX_WORDS = 25
PLACEHOLDER = re.compile(r"\{(\w+)\}")


def jargon() -> list[str]:
    lines = (HERE / "jargon.txt").read_text(encoding="utf-8").splitlines()
    return [x.strip().lower() for x in lines if x.strip() and not x.startswith("#")]


def check_text(text: str) -> str:
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        if len(sentence.split()) > MAX_WORDS:
            raise ValueError(f"zin langer dan {MAX_WORDS} woorden: {sentence[:60]}…")
    low = text.lower()
    found = [w for w in jargon() if re.search(rf"\b{re.escape(w)}\b", low)]
    if found:
        raise ValueError(f"jargon: {', '.join(found)}")
    return text


class DraftLabels(BaseModel):
    label: dict[str, str]
    wat_als: dict[str, str] | None = None
    kernzin: dict[str, str] | None = None

    @field_validator("label", "wat_als", "kernzin")
    @classmethod
    def _plain_language(cls, v: dict[str, str] | None) -> dict[str, str] | None:
        for text in (v or {}).values():
            check_text(text)
        return v


def _as_map(text: LText | None) -> dict[str, str]:
    if text is None:
        return {}
    return {"nl": text} if isinstance(text, str) else dict(text)


def _missing(text: LText | None, talen: list[str]) -> list[str]:
    have = _as_map(text)
    return [t for t in talen if not have.get(t)] if have else []


def _merge(current: LText | None, new: dict[str, str] | None, talen: list[str]) -> tuple[LText | None, bool]:
    have, changed = _as_map(current), False
    source = set(PLACEHOLDER.findall(next(iter(have.values()), "")))
    for t in _missing(current, talen):
        text = (new or {}).get(t)
        if text and set(PLACEHOLDER.findall(text)) == source:
            have[t], changed = text, True
    return (have if changed else current), changed


def _prompt(kind: str, current: dict[str, str], talen: list[str]) -> list[dict]:
    return [
        {
            "role": "system",
            "content": "Je schrijft overheidsteksten op taalniveau B1: korte zinnen, geen ambtelijke woorden. "
            "Laat {plaatshouders} precies staan. Verzin geen nieuwe feiten.",
        },
        {
            "role": "user",
            "content": f"Vul de ontbrekende talen {', '.join(talen)} aan voor dit veld ({kind}). "
            f"Bestaande tekst: {current}",
        },
    ]


def _log(entries: list[str], profile: Besluitprofiel) -> None:
    stamp = datetime.now(UTC).isoformat(timespec="seconds")
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## draft_texts {profile.id} v{profile.versie} ({stamp})\n" + "\n".join(f"- {e}" for e in entries) + "\n"
        )


def draft_texts(profile: Besluitprofiel, talen: list[str]) -> Besluitprofiel:
    p = profile.model_copy(deep=True)
    entries: list[str] = []
    for g in p.gegevens:
        todo = sorted(set(_missing(g.label, talen) + _missing(g.wat_als, talen)))
        if not todo:
            continue
        msgs = _prompt("gegeven", {"label": _as_map(g.label), "wat_als": _as_map(g.wat_als)}, todo)
        draft = structured("drafter", DraftLabels, msgs)
        if draft is None:
            entries.append(f"gegevens[{g.id}]: geen geldig antwoord")
            continue
        g.label, a = _merge(g.label, draft.label, talen)
        g.wat_als, b = _merge(g.wat_als, draft.wat_als, talen)
        if a or b:
            g.herkomst.gegenereerd = True
            entries.append(f"gegevens[{g.id}]: {draft.model_dump_json(exclude_none=True)}")
    for fid, f in p.fases.items():
        todo = _missing(f.kernzin, talen)
        if not todo:
            continue
        draft = structured("drafter", DraftLabels, _prompt("kernzin", _as_map(f.kernzin), todo))
        if draft is None:
            entries.append(f"fases.{fid}.kernzin: geen geldig antwoord")
            continue
        f.kernzin, changed = _merge(f.kernzin, draft.kernzin, talen)
        if changed:
            entries.append(f"fases.{fid}.kernzin: {draft.kernzin}")
    p.status = "concept"
    _log(entries or ["niets te doen"], p)
    return p


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--profiel", required=True)
    ap.add_argument("--talen", default="nl,en")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    profile = load_profile(a.profiel)
    out = draft_texts(profile, a.talen.split(","))
    path = a.out or PROFILES / a.profiel / "draft.yaml"
    data = out.model_dump(by_alias=True, exclude_none=True)
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
