"""Ordered experiment maps with an opt-in limit on process memory."""

import os
from concurrent.futures import ProcessPoolExecutor
from contextlib import AbstractContextManager, nullcontext


class _Serial:
    """The same ordered map interface without spawning a child or copying inputs."""

    map = staticmethod(map)


def worker_pool(default: int, *, limit: int | None = None) -> AbstractContextManager[ProcessPoolExecutor | _Serial]:
    """Read ST_WORKERS at call time. Unset keeps the caller's original width.

    One runs in the caller. Larger overrides stop at the runner's useful
    width (default unless a separate limit is specified).
    """
    raw = os.getenv("ST_WORKERS")
    count = default
    if raw is not None:
        if not raw.isascii() or not raw.isdecimal() or not raw.strip("0"):
            raise ValueError("ST_WORKERS must be a positive decimal integer")
        count = min(int(raw), default if limit is None else limit)
    if count == 1:
        return nullcontext(_Serial())
    return ProcessPoolExecutor(max_workers=count)
