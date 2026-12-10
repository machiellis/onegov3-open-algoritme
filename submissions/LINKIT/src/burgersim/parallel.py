from collections.abc import Callable, Iterator
from concurrent.futures import FIRST_EXCEPTION, Future, wait
from threading import Lock, Thread


class DaemonThreadPool:
    """Runs tasks in parallel on daemon threads and stops at the first error.

    ThreadPoolExecutor's worker threads are not daemons, and Python waits for
    them at exit. A citizen's task runs for minutes of model calls, so Ctrl+C
    stopped the server but left the process waiting for the running citizens.
    Daemon threads end with the process, like Streamlit's own script thread.

    Fail fast: on the first error, tasks still waiting do not start, and the
    error raised is the task's own, not a cancellation.

    on_tick, when given, is called on the calling thread every TICK_SECONDS
    while the tasks run, so a Streamlit script can redraw its progress.
    """

    TICK_SECONDS = 0.5

    def __init__(self, max_workers: int, thread_name_prefix: str):
        self._max_workers = max_workers
        self._thread_name_prefix = thread_name_prefix

    def run[T](
        self, tasks: list[Callable[[], T]], on_tick: Callable[[], object] | None = None
    ) -> list[T]:
        work = [(Future[T](), task) for task in tasks]
        pending = iter(work)
        pending_lock = Lock()
        for number in range(min(self._max_workers, len(work))):
            Thread(
                target=self._work,
                args=(pending, pending_lock),
                name=f"{self._thread_name_prefix}_{number}",
                daemon=True,
            ).start()
        futures = [future for future, _ in work]
        self._wait(futures, on_tick)
        for future in futures:
            future.cancel()
        for future in futures:
            if not future.cancelled() and future.exception() is not None:
                raise future.exception()
        return [future.result() for future in futures]

    def _wait(self, futures: list[Future], on_tick: Callable[[], object] | None):
        """Returns when all tasks are done or one has failed."""
        timeout = None if on_tick is None else self.TICK_SECONDS
        while True:
            done, not_done = wait(futures, timeout=timeout, return_when=FIRST_EXCEPTION)
            if not not_done or any(future.exception() is not None for future in done):
                return
            on_tick()

    def _work[T](
        self, pending: Iterator[tuple[Future[T], Callable[[], T]]], pending_lock: Lock
    ):
        while True:
            with pending_lock:
                item = next(pending, None)
            if item is None:
                return
            future, task = item
            if not future.set_running_or_notify_cancel():
                continue
            try:
                future.set_result(task())
            except BaseException as error:
                # Handed to the caller, which raises it from run().
                future.set_exception(error)
