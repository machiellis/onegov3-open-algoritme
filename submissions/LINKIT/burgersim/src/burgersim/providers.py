import logging
import os
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, ClassVar

from azure.core.exceptions import ClientAuthenticationError
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from llama_index.core import Settings
from llama_index.core.base.embeddings.base import BaseEmbedding
from llama_index.core.bridge.pydantic import PrivateAttr
from llama_index.embeddings.openai import OpenAIEmbedding
from tinytroupe import config_manager

from burgersim.tinytroupe_fixes import BearerTokenRefresh
from burgersim.usage import TokenPrices

logger = logging.getLogger(__name__)


class ProviderNotConfiguredError(Exception):
    """Raised when a provider is activated without the credentials it needs."""


class EmbeddingUnavailableError(Exception):
    """Raised when something tries to embed text for a provider without embeddings."""


class TruncatingEmbedding(OpenAIEmbedding):
    """An OpenAI-compatible embedding model that shortens over-long input.

    TinyTroupe embeds a memory-search text at every action: the agent's context,
    goals and up to 30 recent memories. After a long letter that text passes 8K
    tokens, which some embedding models (such as mistral-embed) reject with a 400.
    The start of the text holds the current context and goals, so the end is cut.

    The credential comes from the provider's token source for every request, so
    Entra ID bearer tokens are refreshed before they expire, as for chat calls.
    """

    # Conservative: Dutch text measured about 2.9 characters per token with Mistral.
    CHARS_PER_TOKEN: ClassVar[float] = 2.5

    _max_input_chars: int = PrivateAttr()
    _token_source: Callable[[], str] = PrivateAttr()

    def __init__(
        self, max_input_tokens: int, token_source: Callable[[], str], **kwargs: Any
    ):
        # A reused client would keep the first token; a new one per request reads
        # a fresh one from the token source, which caches it until near expiry.
        super().__init__(reuse_client=False, **kwargs)
        self._max_input_chars = int(max_input_tokens * self.CHARS_PER_TOKEN)
        self._token_source = token_source

    def _get_credential_kwargs(self, is_async: bool = False) -> dict[str, Any]:
        return {
            **super()._get_credential_kwargs(is_async=is_async),
            "api_key": self._token_source(),
        }

    def _truncate(self, text: str) -> str:
        if len(text) <= self._max_input_chars:
            return text
        logger.info(
            "Embedding input of %d characters shortened to %d for %s.",
            len(text),
            self._max_input_chars,
            self.model_name,
        )
        return text[: self._max_input_chars]

    def _get_query_embedding(self, query: str) -> list[float]:
        return super()._get_query_embedding(self._truncate(query))

    async def _aget_query_embedding(self, query: str) -> list[float]:
        return await super()._aget_query_embedding(self._truncate(query))

    def _get_text_embedding(self, text: str) -> list[float]:
        return super()._get_text_embedding(self._truncate(text))

    async def _aget_text_embedding(self, text: str) -> list[float]:
        return await super()._aget_text_embedding(self._truncate(text))

    def _get_text_embeddings(self, texts: list[str]) -> list[list[float]]:
        return super()._get_text_embeddings([self._truncate(t) for t in texts])

    async def _aget_text_embeddings(self, texts: list[str]) -> list[list[float]]:
        return await super()._aget_text_embeddings([self._truncate(t) for t in texts])


class UnavailableEmbedding(BaseEmbedding):
    """Stands in for the embedding model of a provider that has none.

    Without it, the previous provider's embedding model would stay installed and
    receive this provider's text with the wrong credentials.
    """

    provider_label: str

    def _fail(self) -> list[float]:
        raise EmbeddingUnavailableError(
            f"{self.provider_label} heeft geen embeddingmodel; "
            "documenten lezen en langetermijngeheugen werken hiermee niet."
        )

    def _get_query_embedding(self, query: str) -> list[float]:
        return self._fail()

    async def _aget_query_embedding(self, query: str) -> list[float]:
        return self._fail()

    def _get_text_embedding(self, text: str) -> list[float]:
        return self._fail()


class MemoryFeatures:
    """TinyTroupe's long-term memory features, which need an embedding model.

    The per-action memory search and the episode summaries stored in semantic
    memory both embed text. They are switched off for providers without an
    embedding model and restored to the configured value for the others.
    """

    KEYS = (
        "enable_continuous_contextual_semantic_memory_retrieval",
        "enable_memory_consolidation",
    )
    DEFAULTS: ClassVar[dict[str, Any]] = {key: config_manager.get(key) for key in KEYS}

    @classmethod
    def apply(cls, enabled: bool):
        for key in cls.KEYS:
            config_manager.update(key, cls.DEFAULTS[key] if enabled else False)


@dataclass(frozen=True)
class ApiKey:
    variable: str

    def missing_variables(self) -> list[str]:
        return [] if os.environ.get(self.variable, "").strip() else [self.variable]

    def token_source(self) -> Callable[[], str]:
        return lambda: os.environ[self.variable].strip()


@dataclass(frozen=True)
class EntraIdLogin:
    """Microsoft Entra ID bearer tokens from the local Azure login (az login).

    azure-identity caches each token and fetches a new one shortly before it
    expires, so asking for a token before every request costs nothing extra.
    """

    scope: str
    _credential: ClassVar[DefaultAzureCredential | None] = None

    def missing_variables(self) -> list[str]:
        return []

    def token_source(self) -> Callable[[], str]:
        if EntraIdLogin._credential is None:
            EntraIdLogin._credential = DefaultAzureCredential()
        return get_bearer_token_provider(EntraIdLogin._credential, self.scope)


@dataclass(frozen=True)
class Embedding:
    model: str
    max_input_tokens: int


@dataclass(frozen=True)
class Provider:
    """An OpenAI-compatible model provider that TinyTroupe can run against.

    TinyTroupe creates a new OpenAI client for every request, reading the key and
    base URL from the environment and the model from its config manager at call
    time. Activating a provider therefore switches all following calls to it.

    The base URL is either fixed (base_url) or specific to the user's own cloud
    resource and read from the environment (base_url_variable); exactly one is set.
    """

    key: str
    label: str
    credentials: ApiKey | EntraIdLogin
    chat_model: str
    # None: the provider has no embedding model, so memory features are off.
    embedding: Embedding | None
    # None leaves max_completion_tokens out of the request, for providers that do
    # not document it.
    max_completion_tokens: int | None
    # None: no prices known, so only tokens are shown.
    prices: TokenPrices | None = None
    base_url: str | None = None
    base_url_variable: str | None = None

    def __post_init__(self):
        if (self.base_url is None) == (self.base_url_variable is None):
            raise ValueError(
                f"{self.key}: set exactly one of base_url and base_url_variable."
            )

    def is_configured(self) -> bool:
        return not self._missing_variables()

    def activate(self):
        missing = self._missing_variables()
        if missing:
            raise ProviderNotConfiguredError(
                f"{self.label}: zet {' en '.join(missing)} in mise.toml of mise.local.toml."
            )
        token_source = self.credentials.token_source()
        api_key = self._first_token(token_source)
        base_url = self._resolved_base_url()
        BearerTokenRefresh.use(token_source)
        os.environ["OPENAI_API_KEY"] = api_key
        os.environ["OPENAI_BASE_URL"] = base_url
        config_manager.update("model", self.chat_model)
        config_manager.update("reasoning_model", self.chat_model)
        config_manager.update("max_completion_tokens", self.max_completion_tokens)
        MemoryFeatures.apply(enabled=self.embedding is not None)
        self._install_embedding_model(token_source, api_key, base_url)

    def _first_token(self, token_source: Callable[[], str]) -> str:
        try:
            return token_source()
        except ClientAuthenticationError as error:
            raise ProviderNotConfiguredError(
                f"{self.label}: geen Azure-login gevonden. Log in met `az login` "
                "en herstart de app."
            ) from error

    def _missing_variables(self) -> list[str]:
        missing = self.credentials.missing_variables()
        if self.base_url_variable is not None and not os.environ.get(
            self.base_url_variable, ""
        ).strip():
            missing.append(self.base_url_variable)
        return missing

    def _resolved_base_url(self) -> str:
        if self.base_url is not None:
            return self.base_url
        return os.environ[self.base_url_variable or ""].strip()

    def _install_embedding_model(
        self, token_source: Callable[[], str], api_key: str, base_url: str
    ):
        if self.embedding is None:
            Settings.embed_model = UnavailableEmbedding(provider_label=self.label)
            return
        # TinyTroupe builds its own OpenAIEmbedding on import, which only accepts
        # OpenAI model names (model_name bypasses that check) and reads the base URL
        # from OPENAI_API_BASE rather than OPENAI_BASE_URL. Without this override,
        # semantic-memory embeddings would go to api.openai.com.
        Settings.embed_model = TruncatingEmbedding(
            max_input_tokens=self.embedding.max_input_tokens,
            token_source=token_source,
            model_name=self.embedding.model,
            api_base=base_url,
            api_key=api_key,
            embed_batch_size=10,
        )


class Providers:
    GREENPT = Provider(
        key="greenpt",
        label="GreenPT · GLM 5.3",
        base_url="https://api.greenpt.ai/v1",
        credentials=ApiKey("GREENPT_API_KEY"),
        chat_model="glm-5.3",
        embedding=Embedding(model="green-embedding", max_input_tokens=32_000),
        max_completion_tokens=8000,
    )
    MISTRAL = Provider(
        key="mistral",
        label="Mistral · Large 4",
        # The EU endpoint keeps inference in EU/EFTA data centres; the global
        # endpoint makes no location commitment.
        base_url="https://api.eu.mistral.ai/v1",
        credentials=ApiKey("MISTRAL_API_KEY"),
        chat_model="mistral-large-4-0",
        embedding=Embedding(model="mistral-embed-2312", max_input_tokens=8_192),
        max_completion_tokens=None,
    )
    AZURE_FOUNDRY = Provider(
        key="azure_foundry",
        label="Azure Foundry · GPT-6.2 Astra",
        # The resource's v1 endpoint (Chat Completions; no api-version needed).
        # The deployment is Global Standard, which may process prompts in any
        # Azure region; Microsoft lists Data Zone deployments of Astra for the US only.
        base_url_variable="AZURE_FOUNDRY_BASE_URL",
        credentials=EntraIdLogin(scope="https://ai.azure.com/.default"),
        # Deployment name on the resource.
        chat_model="gpt-6.2-astra",
        # Deployment name on the resource; Global Standard, like the chat model.
        embedding=Embedding(model="text-embedding-3-small", max_input_tokens=8_191),
        # A reasoning model: this budget includes its reasoning tokens.
        max_completion_tokens=16_000,
        # Global Standard list prices per million tokens. BurgerSim does not set
        # prompt_cache_retention, so cache writes are priced at the 30-minute rate.
        prices=TokenPrices(input=14.59, cached_input=0.73, cache_write=18.24, output=54.70),
    )
    ALL = (GREENPT, MISTRAL, AZURE_FOUNDRY)

    @classmethod
    def configured(cls) -> list[Provider]:
        return [provider for provider in cls.ALL if provider.is_configured()]

    @classmethod
    def by_key(cls, key: str) -> Provider:
        return next(provider for provider in cls.ALL if provider.key == key)
