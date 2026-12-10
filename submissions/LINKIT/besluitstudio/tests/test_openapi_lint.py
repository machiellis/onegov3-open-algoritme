import json
import subprocess
from pathlib import Path

import pytest

from besluitstudio.api.app import openapi_document

RULESET = Path(__file__).parent / "spectral" / ".spectral.yaml"


@pytest.mark.slow
def test_openapi_passes_adr_lint(tmp_path):
    spec = tmp_path / "openapi.json"
    spec.write_text(json.dumps(openapi_document()))
    r = subprocess.run(
        [
            "npx",
            "-y",
            "@stoplight/spectral-cli",
            "lint",
            str(spec),
            "--ruleset",
            str(RULESET),
            "--fail-severity",
            "error",
        ],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert r.returncode == 0, r.stdout + r.stderr
