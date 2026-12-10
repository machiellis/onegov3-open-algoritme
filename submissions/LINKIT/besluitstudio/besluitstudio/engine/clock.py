"""'Today' for deadline countdowns; overridable for demos (BESLUITSTUDIO_VANDAAG)."""

import os
from datetime import date


def today() -> date:
    value = os.environ.get("BESLUITSTUDIO_VANDAAG")
    return date.fromisoformat(value) if value else date.today()
