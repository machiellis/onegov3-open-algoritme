"""One validated call: `structured(role, Model, messages)` → Model | None, with an on-disk cache."""

from __future__ import annotations

import hashlib
import json
import logging

from pydantic import BaseModel

from .config import ROOT, LlmConfig

CACHE = ROOT / ".llm-cache"
log = logging.getLogger(__name__)


def _key(provider: str, model: str, role: str, messages: list[dict], schema: dict) -> str:
    blob = json.dumps([provider, model, role, messages, schema], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode()).hexdigest()


def structured[T: BaseModel](
    role: str,
    response_model: type[T],
    messages: list[dict],
    max_retries: int = 2,
    config: LlmConfig | None = None,
    context: dict | None = None,
) -> T | None:
    cfg = config or LlmConfig.load()
    provider, model = cfg.target(role)
    path = CACHE / f"{_key(provider.name, model, role, messages, response_model.model_json_schema())}.json"
    if path.exists():
        return response_model.model_validate_json(path.read_text(encoding="utf-8"), context=context)
    client, model = cfg.client(role)
    try:
        result = client.chat.completions.create(
            model=model,
            response_model=response_model,
            messages=messages,
            max_retries=max_retries,
            context=context,
        )
    except Exception as e:  # noqa: BLE001 - any provider/validation failure means "no answer"
        log.warning("LLM %s/%s gaf geen geldig antwoord: %s", provider.name, model, e)
        return None
    CACHE.mkdir(exist_ok=True)
    path.write_text(result.model_dump_json(), encoding="utf-8")
    return result
