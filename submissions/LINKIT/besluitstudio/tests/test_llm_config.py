from pathlib import Path

import pytest

from besluitstudio.llm.config import LlmConfig, LlmUnavailable

ROOT = Path(__file__).resolve().parents[1]


def test_config_parses_all_providers():
    cfg = LlmConfig.load(ROOT / "llm.toml", override=None)
    assert {"greenpt", "ollama", "vllm", "openrouter"} <= set(cfg.providers)
    assert cfg.providers["ollama"].mode == "MD_JSON"
    assert cfg.providers["openrouter"].base_url == "https://openrouter.ai/api/v1"
    assert set(cfg.models) >= {"persona", "extractor", "suggester", "drafter"}


def test_missing_key_names_env_var(monkeypatch):
    cfg = LlmConfig.load(ROOT / "llm.toml", override="openrouter")
    monkeypatch.delenv(cfg.providers["openrouter"].api_key_env, raising=False)
    with pytest.raises(LlmUnavailable, match=cfg.providers["openrouter"].api_key_env):
        cfg.client("drafter")


def test_override_selects_provider():
    cfg = LlmConfig.load(ROOT / "llm.toml", override="ollama:qwen-test")
    provider, model = cfg.target("persona")
    assert provider.name == "ollama" and model == "qwen-test"
    cfg = LlmConfig.load(ROOT / "llm.toml", override="vllm")
    provider, model = cfg.target("drafter")
    assert provider.name == "vllm" and model == cfg.providers["vllm"].default_model


def test_base_url_can_come_from_env(monkeypatch):
    monkeypatch.setenv("OLLAMA_TEAM_URL", "http://10.0.0.1:11434/v1")
    cfg = LlmConfig.load(ROOT / "llm.toml", override="ollama-team")
    provider, model = cfg.target("persona")
    assert provider.url() == "http://10.0.0.1:11434/v1" and model == "qwen4:35b-a3b"
    monkeypatch.delenv("OLLAMA_TEAM_URL")
    with pytest.raises(LlmUnavailable, match="OLLAMA_TEAM_URL"):
        cfg.client("persona")
