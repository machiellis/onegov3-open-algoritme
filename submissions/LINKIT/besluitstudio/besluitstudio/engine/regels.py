"""Rules behind a fact: the requirement and, if checked, whether the application met it.

Rule definitions and check results come from the scenario itself (algoritme.regels and the
results the rule engine logged per phase). The profile only links a fact to rule ids.
"""

from typing import Any

from pydantic import BaseModel


class RegelToets(BaseModel):
    regel: str
    tekst: str
    eis: str
    bron: str
    voldoet: bool | None = None  # None: the rule exists but was not checked yet in this phase
    soort: str = "eis"  # "procedure": decides the route, not whether the application is acceptable
    uitleg: str | None = None


def _walk(node: Any, found: dict[str, dict], last_bron: list[str]) -> None:
    if isinstance(node, dict):
        if "regel" in node and "eis" in node:
            item = dict(node)
            bron = str(item.get("bron", ""))
            if bron.startswith("idem") and last_bron[0]:
                rest = bron.removeprefix("idem").lstrip(", ")
                cut = last_bron[0].find(rest.split(" ")[0]) if rest else -1
                bron = (last_bron[0][:cut] + rest) if cut > 0 else bron
            else:
                last_bron[0] = bron
            item["bron"] = bron
            # A logged result (with voldoet) replaces a bare definition; a later result replaces an earlier one.
            if "voldoet" in item or item["regel"] not in found:
                found[item["regel"]] = item
            return
        for v in node.values():
            _walk(v, found, last_bron)
    elif isinstance(node, list):
        for v in node:
            _walk(v, found, last_bron)


def toetsing(raw: dict, fase_id: str, regel_ids: list) -> list[RegelToets]:
    """regel_ids: rule ids, or links with .id, .soort and an already translated .uitleg (str)."""
    found: dict[str, dict] = {}
    _walk(raw.get("algoritme", {}).get("regels", {}), found, [""])
    for key in sorted(k for k in raw if k.startswith("fase_")):
        if key > fase_id:
            break
        _walk(raw[key], found, [""])
    out = []
    for link in regel_ids:
        rid = link if isinstance(link, str) else link.id
        r = found.get(rid)
        if r:
            out.append(
                RegelToets(
                    regel=rid,
                    tekst=str(r.get("tekst", "")),
                    eis=str(r["eis"]),
                    bron=r["bron"],
                    voldoet=r.get("voldoet"),
                    soort="eis" if isinstance(link, str) else link.soort,
                    uitleg=None if isinstance(link, str) else link.uitleg,
                )
            )
    return out
