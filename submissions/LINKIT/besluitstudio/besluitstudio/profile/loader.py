"""Load decision profiles (profiles/<id>/v<n>.yaml)."""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from .schema import Besluitprofiel

ROOT = Path(__file__).resolve().parents[2]
PROFILES = ROOT / "profiles"


def versions(profiel_id: str, root: Path = PROFILES) -> list[int]:
    matches = (re.fullmatch(r"v(\d+)", p.stem) for p in (root / profiel_id).glob("v*.yaml"))
    return sorted(int(m.group(1)) for m in matches if m)


def load_profile(profiel_id: str, versie: int | None = None, root: Path = PROFILES) -> Besluitprofiel:
    available = versions(profiel_id, root)
    if not available:
        raise FileNotFoundError(f"geen profiel {profiel_id} in {root}")
    v = versie if versie is not None else available[-1]
    data = yaml.safe_load((root / profiel_id / f"v{v}.yaml").read_text(encoding="utf-8"))
    return Besluitprofiel.model_validate(data)


def all_profiles(root: Path = PROFILES) -> list[Besluitprofiel]:
    return [load_profile(p.name, root=root) for p in sorted(root.iterdir()) if p.is_dir() and versions(p.name, root)]


def export_schema(path: Path) -> None:
    path.write_text(json.dumps(Besluitprofiel.model_json_schema(by_alias=True), indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    export_schema(ROOT / "profile.schema.json")
