from pathlib import Path


class ExampleInput:
    """The gezag example the app and the hill climb start with, so a demo needs no typing."""

    LETTER_PATH = (
        Path(__file__).resolve().parents[2]
        / "examples"
        / "gezag"
        / "besluit-realistisch.md"
    )
    PURPOSE = "burger begrijpt of bezwaar maken zinvol is"

    @classmethod
    def letter(cls) -> str:
        return cls.LETTER_PATH.read_text(encoding="utf-8")
