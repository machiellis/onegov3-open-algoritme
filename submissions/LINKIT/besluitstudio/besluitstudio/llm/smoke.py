"""`make llm-smoke PROVIDER=x`: one Dutch prompt, validated output, latency."""

from __future__ import annotations

import json
import os
import time

from besluitstudio.generate.draft_texts import DraftLabels
from besluitstudio.llm.client import structured
from besluitstudio.llm.config import LlmConfig, LlmUnavailable

PROMPT = [
    {"role": "system", "content": "Je schrijft overheidsteksten op taalniveau B1. Antwoord alleen met JSON."},
    {
        "role": "user",
        "content": "Geef een label in het Nederlands (nl) en Engels (en) "
        "voor het gegeven 'geboortedatum van het kind'.",
    },
]


def smoke(provider: str | None = None) -> dict:
    cfg = LlmConfig.load(override=provider or os.environ.get("BESLUITSTUDIO_LLM") or None)
    p, model = cfg.target("drafter")
    start = time.perf_counter()
    try:
        result = structured("drafter", DraftLabels, PROMPT, config=cfg)
    except LlmUnavailable as e:
        return {"provider": p.name, "model": model, "ok": False, "fout": str(e)}
    return {
        "provider": p.name,
        "model": model,
        "latency_s": round(time.perf_counter() - start, 2),
        "ok": result is not None and {"nl", "en"} <= set(result.label),
        "antwoord": result.model_dump() if result else None,
    }


if __name__ == "__main__":
    print(json.dumps(smoke(), ensure_ascii=False, indent=2))
