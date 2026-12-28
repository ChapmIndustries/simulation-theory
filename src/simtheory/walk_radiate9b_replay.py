"""Isolate expensive paired calls, then let XB-9 print its own report.

The cache is private, trusted local scratch for a single reconstruction.
Only use files written by this script in a new working directory.
"""

import os
import pickle
import sys
from hashlib import sha256

from simtheory import walk_radiate9 as old
from simtheory.walk_radiate9b import ROOT, freeze, trace
from simtheory.contracts.walk_waves import require

CACHE = ROOT / "cache"


def suffix(case):
    q, on = case
    return f"{q}-{'on' if on else 'off'}"


def record(case):
    freeze()
    CACHE.mkdir(parents=True, exist_ok=True)
    label = suffix(case)
    prior = sys.getprofile()
    trace(False)
    try:
        payload = old.paired(case)
    finally:
        sys.setprofile(prior)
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
