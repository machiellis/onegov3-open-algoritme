"""Render an ExplanationRecord as a letter (HTML, printable) and as a short MijnOverheid message (mock)."""

from __future__ import annotations

import hashlib
import json
from functools import cache
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from besluitstudio.engine.record import ExplanationRecord
from besluitstudio.engine.values import format_date

from .locales import strings

ENV = Environment(loader=FileSystemLoader(Path(__file__).parent / "templates"), autoescape=select_autoescape())
RTL = {"ar", "he", "fa", "ur"}
MOCK_PREFIX = "[Voorbeeld – geen echt bericht]"
MAX_BERICHT = 300
THEMES = Path(__file__).resolve().parents[1] / "web" / "themes" / "themes.json"
QR_N = 25  # modules per side, like a version-2 QR code


def _taal(r: ExplanationRecord) -> str:
    return "nl" if r.fallback else r.taal


def link_for(r: ExplanationRecord) -> str:
    return f"/burger/{r.scenario_id}/{r.burger_id}?fase={r.fase_id}"


@cache
def themes() -> dict[str, dict]:
    return {t["id"]: t for t in json.loads(THEMES.read_text(encoding="utf-8"))}


def qr_svg(code: str) -> str:
    """A decorative QR-like pattern derived from the check code. Not scannable: it only looks like a QR code."""
    bits = "".join(f"{b:08b}" for b in hashlib.sha256(code.encode()).digest() * 3)
    corners = [(0, 0), (QR_N - 7, 0), (0, QR_N - 7)]

    def in_finder(x: int, y: int) -> bool:
        return any(cx - 1 <= x <= cx + 7 and cy - 1 <= y <= cy + 7 for cx, cy in corners)

    cells = [
        f'<rect x="{x}" y="{y}" width="1" height="1"/>'
        for y in range(QR_N)
        for x in range(QR_N)
        if not in_finder(x, y) and bits[y * QR_N + x] == "1"
    ]
    finders = [
        # a ring and a centre, no white fill: the paper shows through
        f'<g class="vinder"><rect x="{cx + 0.5}" y="{cy + 0.5}" width="6" height="6" fill="none" stroke="#1b1f24"/>'
        f'<rect x="{cx + 2}" y="{cy + 2}" width="3" height="3"/></g>'
        for cx, cy in corners
    ]
    return (
        f'<svg viewBox="-2 -2 {QR_N + 4} {QR_N + 4}" width="116" height="116" aria-hidden="true" '
        f'shape-rendering="crispEdges">'
        f'<g fill="#1b1f24">{"".join(cells)}{"".join(finders)}</g></svg>'
    )


def _termijn(r: ExplanationRecord, t: dict[str, str], taal: str) -> str | None:
    if not r.termijn:
        return None
    datum = format_date(r.termijn.einddatum, taal)
    key = "brief.termijn_verlopen" if r.termijn.verlopen else f"brief.termijn_{r.termijn.soort}"
    return t.get(key, t["brief.termijn_bezwaar"]).format(datum=datum)


def _code(code: str | None) -> str:
    return "-".join(code[i : i + 4] for i in range(0, 12, 4)) if code else ""


def render_letter(r: ExplanationRecord, huisstijl: str | None = None) -> str:
    """The decision as a paper letter in the body's house style; the QR code leads to Mijn besluit."""
    taal = _taal(r)
    t = strings(taal)
    stijl = huisstijl or r.huisstijl
    thema = themes().get(stijl) or themes()["neutraal"]
    nu = next((s for s in r.tijdlijn if s.status == "nu"), None)
    afzender = r.bestuursorgaan if thema["id"] == "neutraal" else thema["naam"]
    return ENV.get_template("brief.html.j2").render(
        r=r,
        t=t,
        taal=taal,
        dir="rtl" if taal in RTL else "ltr",
        termijn=_termijn(r, t, taal),
        code=_code(r.controlecode),
        link=link_for(r),
        thema=thema,
        afzender=afzender,
        datum=format_date(nu.datum, taal) if nu and nu.datum else "",
        qr=qr_svg(r.controlecode or r.scenario_id),
    )


def render_message(r: ExplanationRecord) -> str:
    t = strings(_taal(r))
    organisatie = r.bestuursorgaan.split(",")[0]
    text = f"{MOCK_PREFIX} {t['bericht.nieuw'].format(organisatie=organisatie)} {link_for(r)}"
    if len(text) > MAX_BERICHT:
        keep = MAX_BERICHT - len(link_for(r)) - 2
        text = text[:keep].rstrip() + "… " + link_for(r)
    return text
