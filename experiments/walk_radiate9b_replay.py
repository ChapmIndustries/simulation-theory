"""Isolate expensive paired calls, then let XB-9 print its own report.

The cache is private, trusted local scratch for a single reconstruction.
Only use files written by this script in a new working directory.
"""

import fcntl
import os
import pickle
import sys
from hashlib import sha256

from experiments import walk_radiate9 as old
from experiments.walk_radiate9b_capture import ROOT, freeze, trace
from simtheory.contracts.walk_waves import require

CACHE = ROOT / "cache"


def suffix(case):
    q, on = case
    return f"{q}-{'on' if on else 'off'}"


def record(case):
    freeze()
    CACHE.mkdir(parents=True, exist_ok=True)
    label = suffix(case)
    trace(False)
    payload = old.paired(case)
    sys.setprofile(None)
    path = CACHE / label
    with path.with_suffix(".tmp").open("wb") as out:
        pickle.dump(payload, out, protocol=5)
    os.replace(path.with_suffix(".tmp"), path)
    key = sha256(path.read_bytes()).hexdigest()
    path.with_suffix(".sha256").write_text(key + "\n", encoding="ascii")
    print(f"{label} paired_slices=125 ledger_sha256={payload[0]['ledger']}")


class Completed:
    """Synchronous reader of the four original paired() return values."""

    def __init__(self, max_workers):
        require(max_workers == 4, "cases")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def map(self, fn, cases):
        require(fn is old.paired, "only paired")
        for case in cases:
            path = CACHE / suffix(case)
            data = path.read_bytes()
            require(sha256(data).hexdigest() == path.with_suffix(".sha256").read_text().strip(), "cache")
            yield pickle.loads(data)


if __name__ == "__main__":
    freeze()
    if sys.argv[1:] == ["report"]:
        from unittest.mock import patch

        with patch.object(old, "ProcessPoolExecutor", Completed):
            old.run()
    else:
        n, mode = sys.argv[1:]
        require(n in ("16", "32") and mode in ("off", "on"), "case")
        case = int(n), mode == "on"
        CACHE.mkdir(parents=True, exist_ok=True)
        entry = CACHE / suffix(case)
        # A scheduler may request the same case twice. Never start a second
        # paired run while its first writer is active.
        with entry.with_suffix(".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if entry.with_suffix(".sha256").exists():
                require(
                    sha256(entry.read_bytes()).hexdigest() == entry.with_suffix(".sha256").read_text().strip(),
                    "cache changed",
                )
                print(f"{suffix(case)} already complete")
            else:
                record(case)
