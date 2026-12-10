"""The run log: one file in the project folder to inspect what each run did.

TinyTroupe writes its own, very detailed log to the working directory. This log
holds the run outline instead: which panel and provider, how long each step took
per citizen, and where TinyTroupe's detailed log for that process is.
"""

import logging
import threading
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path

from tinytroupe.utils import config as tinytroupe_config

logger = logging.getLogger("burgersim")


class RunLog:
    FILE = Path(__file__).resolve().parents[2] / "logs" / "burgersim.log"
    FORMAT = "%(asctime)s %(levelname)s [%(threadName)s] %(message)s"
    MAX_BYTES = 5_000_000
    BACKUPS = 5

    @classmethod
    def install(cls):
        """Adds the file handler once; Streamlit re-executes the app on every interaction."""
        if any(getattr(handler, "burgersim_run_log", False) for handler in logger.handlers):
            return
        cls.FILE.parent.mkdir(exist_ok=True)
        handler = RotatingFileHandler(
            cls.FILE, maxBytes=cls.MAX_BYTES, backupCount=cls.BACKUPS, encoding="utf-8"
        )
        handler.setFormatter(logging.Formatter(cls.FORMAT))
        handler.setLevel(logging.INFO)
        handler.burgersim_run_log = True
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.info(
            "BurgerSim gestart. Gedetailleerd TinyTroupe-log van dit proces: %s",
            tinytroupe_config.get_log_file_path(),
        )

    @staticmethod
    def new_run_id() -> str:
        return uuid.uuid4().hex[:8]


@dataclass(frozen=True)
class StepTiming:
    subject: str
    step: str
    seconds: float


@dataclass(frozen=True)
class ActiveStep:
    subject: str
    step: str
    started: float

    def seconds(self) -> float:
        return time.monotonic() - self.started


@dataclass
class RunTimings:
    """Collects how long each step took per citizen, from several threads.

    Also keeps the steps still running, so the app can show progress live.
    """

    run_id: str
    _timings: list[StepTiming] = field(default_factory=list)
    _active: list[ActiveStep] = field(default_factory=list)
    _lock: threading.Lock = field(default_factory=threading.Lock)
    started_at: datetime = field(default_factory=datetime.now)
    _started: float = field(default_factory=time.monotonic)

    @contextmanager
    def measure(self, subject: str, step: str) -> Iterator[None]:
        logger.info("[%s] %s: %s gestart", self.run_id, subject, step)
        active = ActiveStep(subject, step, time.monotonic())
        with self._lock:
            self._active.append(active)
        try:
            yield
        finally:
            seconds = active.seconds()
            with self._lock:
                self._active.remove(active)
                self._timings.append(StepTiming(subject, step, seconds))
            logger.info("[%s] %s: %s klaar in %.1f s", self.run_id, subject, step, seconds)

    def steps(self) -> list[StepTiming]:
        with self._lock:
            return list(self._timings)

    def active_steps(self) -> list[ActiveStep]:
        with self._lock:
            return list(self._active)

    def elapsed(self) -> float:
        return time.monotonic() - self._started

    def log_summary(self):
        timings = self.steps()
        lines = [f"[{self.run_id}] Tijdsoverzicht, doorlooptijd {self.elapsed():.1f} s:"]
        for subject in dict.fromkeys(timing.subject for timing in timings):
            own = [timing for timing in timings if timing.subject == subject]
            steps = ", ".join(f"{timing.step} {timing.seconds:.1f} s" for timing in own)
            total = sum(timing.seconds for timing in own)
            lines.append(f"  {subject}: {total:.1f} s ({steps})")
        steps = dict.fromkeys(timing.step for timing in timings)
        for step in steps:
            durations = [timing.seconds for timing in timings if timing.step == step]
            lines.append(
                f"  stap {step}: gemiddeld {sum(durations) / len(durations):.1f} s, "
                f"langst {max(durations):.1f} s over {len(durations)} keer"
            )
        logger.info("\n".join(lines))
