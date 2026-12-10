import re


class UnicodeEscapeDecoder:
    """Turns literal escapes such as ``\\u00eb`` back into the characters they stand for.

    TinyTroupe sends the conversation history to the model as ASCII-only JSON, so
    the model copies those escapes into its own answers. A run of escapes is
    decoded together so surrogate pairs (emoji) come out as one character.
    """

    ESCAPE_RUN = re.compile(r"(?:\\u[0-9a-fA-F]{4})+")

    def decode(self, text: str) -> str:
        return self.ESCAPE_RUN.sub(self._decode_run, text)

    def _decode_run(self, match: re.Match[str]) -> str:
        code_units = match.group(0).encode("ascii").decode("unicode_escape")
        return code_units.encode("utf-16", "surrogatepass").decode("utf-16")
