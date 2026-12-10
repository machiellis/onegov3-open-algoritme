"""Tokens and costs of the chat model calls this process makes.

Every chat call that reaches the provider is counted; answers from TinyTroupe's
API cache cost nothing and are left out. Embedding calls for the helpdesk
sources go through another client and are not counted either.
"""

import threading
from dataclasses import dataclass
from typing import Any, ClassVar


@dataclass(frozen=True)
class TokenPrices:
    """Euros per million tokens, as on the provider's price sheet."""

    input: float
    cached_input: float
    cache_write: float
    output: float

    PER_TOKENS: ClassVar[int] = 1_000_000


@dataclass(frozen=True)
class TokenUsage:
    """Tokens of a number of model calls.

    input_tokens is the whole prompt: the cached tokens and the tokens written
    to the cache are part of it. output_tokens includes reasoning tokens.
    """

    model_calls: int = 0
    input_tokens: int = 0
    cached_input_tokens: int = 0
    cache_write_tokens: int = 0
    output_tokens: int = 0

    @classmethod
    def of_response(cls, response: Any) -> TokenUsage:
        usage = getattr(response, "usage", None)
        if usage is None:
            return cls(model_calls=1)
        details = getattr(usage, "prompt_tokens_details", None)
        return cls(
            model_calls=1,
            input_tokens=usage.prompt_tokens or 0,
            cached_input_tokens=getattr(details, "cached_tokens", None) or 0,
            cache_write_tokens=getattr(details, "cache_write_tokens", None) or 0,
            output_tokens=usage.completion_tokens or 0,
        )

    def __add__(self, other: TokenUsage) -> TokenUsage:
        return TokenUsage(
            model_calls=self.model_calls + other.model_calls,
            input_tokens=self.input_tokens + other.input_tokens,
            cached_input_tokens=self.cached_input_tokens + other.cached_input_tokens,
            cache_write_tokens=self.cache_write_tokens + other.cache_write_tokens,
            output_tokens=self.output_tokens + other.output_tokens,
        )

    def __sub__(self, other: TokenUsage) -> TokenUsage:
        return TokenUsage(
            model_calls=self.model_calls - other.model_calls,
            input_tokens=self.input_tokens - other.input_tokens,
            cached_input_tokens=self.cached_input_tokens - other.cached_input_tokens,
            cache_write_tokens=self.cache_write_tokens - other.cache_write_tokens,
            output_tokens=self.output_tokens - other.output_tokens,
        )

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    @property
    def uncached_input_tokens(self) -> int:
        return self.input_tokens - self.cached_input_tokens - self.cache_write_tokens

    def cost(self, prices: TokenPrices) -> float:
        """Euros, from the token counts and the provider's list prices."""
        euros_per_million = (
            self.uncached_input_tokens * prices.input
            + self.cached_input_tokens * prices.cached_input
            + self.cache_write_tokens * prices.cache_write
            + self.output_tokens * prices.output
        )
        return euros_per_million / TokenPrices.PER_TOKENS


class UsageMeter:
    """Adds up the usage of every chat call of this process; safe across threads."""

    _lock: ClassVar[threading.Lock] = threading.Lock()
    _total: ClassVar[TokenUsage] = TokenUsage()

    @classmethod
    def record(cls, usage: TokenUsage):
        with cls._lock:
            cls._total = cls._total + usage

    @classmethod
    def total(cls) -> TokenUsage:
        with cls._lock:
            return cls._total


class UsageWindow:
    """The usage of this process from the moment it was created until now."""

    def __init__(self):
        self._start = UsageMeter.total()

    def so_far(self) -> TokenUsage:
        return UsageMeter.total() - self._start


@dataclass(frozen=True)
class UsageText:
    """Usage and, when the prices are known, cost, in Dutch notation."""

    usage: TokenUsage
    prices: TokenPrices | None

    def text(self) -> str:
        parts = [
            f"{self._number(self.usage.model_calls)} "
            + ("modelaanroep" if self.usage.model_calls == 1 else "modelaanroepen"),
            f"{self._number(self.usage.total_tokens)} tokens",
        ]
        if self.prices is not None:
            parts.insert(0, self.euros())
        return " · ".join(parts)

    def euros(self) -> str:
        if self.prices is None:
            return "kosten onbekend"
        return "€ " + f"{self.usage.cost(self.prices):.2f}".replace(".", ",")

    def breakdown(self) -> str:
        usage = self.usage
        return (
            f"invoer {self._number(usage.uncached_input_tokens)}, "
            f"uit cache {self._number(usage.cached_input_tokens)}, "
            f"naar cache {self._number(usage.cache_write_tokens)}, "
            f"uitvoer {self._number(usage.output_tokens)}"
        )

    def _number(self, value: int) -> str:
        return f"{value:,}".replace(",", ".")
