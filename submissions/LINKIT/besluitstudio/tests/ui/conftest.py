import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def server(tmp_path_factory):
    port = _free_port()
    results = tmp_path_factory.mktemp("sim-results")  # only the hand-written example, not live runs
    shutil.copy(ROOT / "sim-results" / "example.json", results)
    env = {**os.environ, "BESLUITSTUDIO_VANDAAG": "2026-05-01", "BESLUITSTUDIO_SIM_RESULTS": str(results)}
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "besluitstudio.api.app:app", "--port", str(port)],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    base = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try:
            urllib.request.urlopen(base + "/v1/scenarios", timeout=0.5)
            break
        except Exception:
            time.sleep(0.1)
    yield base
    proc.terminate()
    proc.wait(timeout=5)


@pytest.fixture
def view(page, server):
    def _open(
        burger="ruben_pietersen",
        fase="fase_1_aanvraag_en_besluit",
        taal="nl",
        scenario="GZG-LHT-2026-001",
        extra="",
        alles=True,
    ):
        # alles=True shows every resident function; alles=False keeps the studio defaults.
        if alles and "verberg=" not in extra:
            extra += "&verberg="
        # The first step opens with the paper letter; most tests are about Mijn besluit itself.
        if "weergave=" not in extra:
            extra += "&weergave=besluit"
        page.set_viewport_size({"width": 1280, "height": 720})
        page.goto(f"{server}/burger/{scenario}/{burger}?fase={fase}&taal={taal}{extra}")
        page.wait_for_selector("[data-klaar='1']")
        return page

    return _open
