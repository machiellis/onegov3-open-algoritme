"""Read llm.toml and build Instructor clients for any OpenAI-compatible provider."""

from __future__ import annotations

import os
import tomllib
from pathlib import Path

from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "llm.toml"


class LlmUnavailable(RuntimeError):
    """No usable provider: missing key, placeholder URL or missing package."""


class Provider(BaseModel):
    name: str
    base_url: str = ""
    base_url_env: str = ""
    api_key_env: str = ""
    mode: str = "JSON"
    default_model: str

    def url(self) -> str:
        return os.environ.get(self.base_url_env, "") if self.base_url_env else self.base_url


def _load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.partition("=")
        if sep and not key.strip().startswith("#") and value.strip():
            os.environ.setdefault(key.strip(), value.strip())


class LlmConfig(BaseModel):
    providers: dict[str, Provider]
    models: dict[str, str]
    default_provider: str
    override: str | None = None

    @classmethod
    def load(cls, path: Path = CONFIG, override: str | None = "env") -> LlmConfig:
        _load_dotenv(path.parent / ".env")
        if override == "env":
            override = os.environ.get("BESLUITSTUDIO_LLM") or None
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        providers = {n: Provider(name=n, **p) for n, p in data.get("providers", {}).items()}
        return cls(
            providers=providers,
            models=data.get("models", {}),
            default_provider=data.get("defaults", {}).get("provider", next(iter(providers))),
            override=override,
        )

    def target(self, role: str) -> tuple[Provider, str]:
        spec = self.override or self.models.get(role) or self.default_provider
        name, _, model = spec.partition(":")
        if name not in self.providers:
            raise LlmUnavailable(f"onbekende provider {name!r} in llm.toml")
        provider = self.providers[name]
        return provider, model or provider.default_model

    def client(self, role: str):
        provider, model = self.target(role)
        key = "not-needed"
        if provider.api_key_env:
            key = os.environ.get(provider.api_key_env, "")
            if not key:
                raise LlmUnavailable(f"zet {provider.api_key_env} in .env om {provider.name} te gebruiken")
        if provider.base_url_env and not provider.url():
            raise LlmUnavailable(f"zet {provider.base_url_env} in .env om {provider.name} te gebruiken")
        if provider.url().startswith("SET_FROM") or model.startswith("SET_FROM"):
            raise LlmUnavailable(f"vul base_url en default_model van {provider.name} in llm.toml in")
        try:
            import instructor
            from openai import OpenAI
        except ImportError as e:
            raise LlmUnavailable("installeer de extra: uv sync --extra llm") from e
        raw = OpenAI(base_url=provider.url(), api_key=key)
        return instructor.from_openai(raw, mode=instructor.Mode[provider.mode]), model
