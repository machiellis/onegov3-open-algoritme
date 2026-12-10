"""Workarounds for TinyTroupe when it runs against models other than OpenAI's.

The embedding-model workaround lives with the providers, in providers.py.
"""

import os
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any, ClassVar

from openai.lib._parsing import type_to_response_format_param
from tinytroupe import clients as tinytroupe_clients
from tinytroupe import config_manager
from tinytroupe import utils as tinytroupe_utils
from tinytroupe.clients.openai_client import OpenAIClient
from tinytroupe.utils import llm as tinytroupe_llm

from burgersim.usage import TokenUsage, UsageMeter


class UnicodeEscapeFix:
    """Keeps \\uXXXX escapes in model JSON from turning into literal text.

    TinyTroupe's extract_json strips the backslash from every escape it does not
    recognise, and it does not recognise \\u. Models that ASCII-escape their JSON
    (such as glm-5.3) then produce "u00e9n" instead of "één". This decodes those
    escapes to the real characters before TinyTroupe's clean-up runs.
    """

    # An odd number of backslashes before "u" means a real escape; an even number
    # means an escaped backslash followed by a literal "u".
    _SURROGATE_PAIR = re.compile(
        r"(?<!\\)((?:\\\\)*)\\u(d[89ab][0-9a-f]{2})\\u(d[c-f][0-9a-f]{2})", re.I
    )
    _SINGLE = re.compile(r"(?<!\\)((?:\\\\)*)\\u([0-9a-f]{4})", re.I)
    # Characters that must stay escaped for the JSON to remain valid, written as
    # the short escapes that TinyTroupe's clean-up leaves alone.
    _SHORT_ESCAPES = {
        ord('"'): '\\"',
        ord("\\"): "\\\\",
        0x08: "\\b",
        0x09: "\\t",
        0x0A: "\\n",
        0x0C: "\\f",
        0x0D: "\\r",
    }
    _MARKER = "_burgersim_unicode_fix"

    @classmethod
    def install(cls):
        original = tinytroupe_utils.extract_json
        if getattr(original, cls._MARKER, False):
            return
        fixed = cls._wrap(original)
        # Every TinyTroupe caller looks the function up on these modules at call time.
        setattr(tinytroupe_utils, "extract_json", fixed)
        setattr(tinytroupe_llm, "extract_json", fixed)

    @classmethod
    def _wrap(cls, original: Callable[..., Any]) -> Callable[..., Any]:
        def extract_json(text: Any) -> Any:
            if isinstance(text, str):
                text = cls.decode(text)
            return original(text)

        setattr(extract_json, cls._MARKER, True)
        return extract_json

    @classmethod
    def decode(cls, text: str) -> str:
        text = cls._SURROGATE_PAIR.sub(cls._decode_pair, text)
        return cls._SINGLE.sub(cls._decode_single, text)

    @classmethod
    def _decode_pair(cls, match: re.Match[str]) -> str:
        high = int(match.group(2), 16)
        low = int(match.group(3), 16)
        code_point = 0x10000 + ((high - 0xD800) << 10) + (low - 0xDC00)
        return match.group(1) + chr(code_point)

    @classmethod
    def _decode_single(cls, match: re.Match[str]) -> str:
        code_point = int(match.group(2), 16)
        if code_point in cls._SHORT_ESCAPES:
            return match.group(1) + cls._SHORT_ESCAPES[code_point]
        if code_point < 0x20 or 0xD800 <= code_point <= 0xDFFF:
            return match.group(0)
        return match.group(1) + chr(code_point)


class ModelResponseFormatError(Exception):
    """Raised when a model reply contains no text that TinyTroupe can read."""


class BearerTokenRefresh:
    """Puts a fresh credential in OPENAI_API_KEY before every model request.

    TinyTroupe builds a new OpenAI client per request from OPENAI_API_KEY. That
    is enough for a fixed API key, but Entra ID bearer tokens expire after about
    an hour, so a long run would start failing halfway. The active provider sets
    its token source here; the client asks it for a token before each request.
    """

    _token_source: ClassVar[Callable[[], str] | None] = None

    @classmethod
    def use(cls, token_source: Callable[[], str]):
        cls._token_source = token_source

    @classmethod
    def apply(cls):
        if cls._token_source is not None:
            os.environ["OPENAI_API_KEY"] = cls._token_source()


class ContentBlockClient(OpenAIClient):
    """An OpenAI client that accepts replies made of content blocks.

    Reasoning models such as Mistral Large 4 return the message content as a list
    of blocks, a "thinking" block followed by a "text" block, instead of a single
    string. TinyTroupe only reads strings, so every reply failed validation and
    was retried with growing waits. This joins the text blocks into one string
    and leaves the reasoning out.

    Structured requests go through chat.completions.create instead of the SDK's
    parse(), because parse() validates the reply before this client can flatten
    it. The schema sent to the model is the same; TinyTroupe validates the JSON
    text against its pydantic model itself afterwards.

    The blocks are flattened on the response object straight after the call.
    TinyTroupe later serializes the response (message.to_dict() for the reply,
    model_dump() for the API cache), and pydantic warns when it finds a list in
    a field the SDK declares as a string. Flattening first also means the cache
    only ever stores string content, which is what it reads back.
    """

    def _raw_model_call(self, model: str, chat_api_params: dict) -> Any:
        params = dict(chat_api_params)
        response_format = params.pop("response_format", None)
        if response_format is None:
            response = super()._raw_model_call(model, params)
        else:
            params.pop("stream", None)
            params["response_format"] = type_to_response_format_param(
                response_format
            )
            response = self.client.chat.completions.create(**params)
        self._flatten_content_blocks(response)
        return response

    def _flatten_content_blocks(self, response: Any):
        for choice in response.choices:
            if isinstance(choice.message.content, list):
                choice.message.content = self._text_of(choice.message.content)

    def _update_cost_stats(self, response, was_cached):
        super()._update_cost_stats(response, was_cached)
        # TinyTroupe also adds the tokens of answers from its cache, which cost nothing.
        if not was_cached:
            UsageMeter.record(TokenUsage.of_response(response))

    def _setup_from_config(self, timeout=None):
        # Runs before every request; refresh the credential first.
        BearerTokenRefresh.apply()
        return super()._setup_from_config(timeout=timeout)

    # TinyTroupe only knows OpenAI tokenizers and logs an ERROR for every other
    # model. The count only feeds a debug log line, so GPT-4's tokenizer is a
    # good enough estimate for any model.
    TOKEN_COUNT_MODEL = "gpt-4-0613"

    def _count_tokens(self, messages: list, model: str) -> int | None:
        return super()._count_tokens(messages, self.TOKEN_COUNT_MODEL)

    def _text_of(self, blocks: list) -> str:
        texts = [
            block["text"]
            for block in blocks
            if isinstance(block, dict) and block.get("type") == "text"
        ]
        if not texts:
            kinds = [block.get("type") for block in blocks if isinstance(block, dict)]
            raise ModelResponseFormatError(
                f"Model reply has no text block, only these block types: {kinds}"
            )
        return "".join(texts)


class ApiCache:
    """Turns on TinyTroupe's cache of model calls, kept in the project folder.

    TinyTroupe only reads a config.ini from the working directory, so the cache
    is switched on in code. An identical request (same model, prompt and
    history) is then answered from the file instead of the API. Embeddings for
    the helpdesk knowledge base do not go through this client and are not cached.
    """

    FILE = Path(__file__).resolve().parents[2] / "tinytroupe_api_cache.json"

    @classmethod
    def install(cls):
        tinytroupe_clients.force_api_cache(True, str(cls.FILE))

    @classmethod
    def pause(cls):
        """Stops reading and writing the cache until install() is called again."""
        tinytroupe_clients.force_api_cache(False, str(cls.FILE))


class FullMemoryContentFix:
    """Keeps the whole letter in the citizen's prompt after the first question.

    TinyTroupe shows an agent only its latest stimulus in full; earlier ones,
    the letter included, reach the model through the episodic-memory block of
    the system prompt, where each entry is cut at max_content_display_length
    (4000 characters by default). From the second question on, a citizen then
    no longer saw the end of a longer letter, which is where the objection
    period, deadlines and contact details usually are. The setting also limits
    console display, which is harmless at this length.
    """

    KEY = "max_content_display_length"
    MAX_CONTENT_LENGTH = 50_000

    @classmethod
    def install(cls):
        # TinyTroupe reads the value each time it renders a prompt.
        config_manager.update(cls.KEY, cls.MAX_CONTENT_LENGTH)


class ContentBlockFix:
    """Replaces TinyTroupe's default OpenAI client with ContentBlockClient."""

    API_TYPE = "openai"

    @classmethod
    def install(cls):
        if isinstance(tinytroupe_clients.client(), ContentBlockClient):
            return
        tinytroupe_clients.register_client(cls.API_TYPE, ContentBlockClient())


class TinyTroupeFixes:
    """Installs every workaround above; safe to call from more than one module."""

    @classmethod
    def install(cls):
        UnicodeEscapeFix.install()
        FullMemoryContentFix.install()
        ContentBlockFix.install()
        # After ContentBlockFix, so the cache is switched on for the client actually used.
        ApiCache.install()
