"""Publish a snapshot's calibration and JSONL without replacing other runs."""

from __future__ import annotations

import gzip
import os
import sys
import tempfile
from typing import Any

from simtheory.quantum import record as R


def preflight_snapshot(out: str) -> None:
    """Reject collisions before simulation. Even a dangling symlink reserves its path."""
    if not out:
        sys.exit("empty snapshot output path")
    for path in (out, R.calibration_path(out)):
        if os.path.lexists(path):
            sys.exit(f"{path} exists: stored records are never overwritten; choose a new output path")


def write_snapshot(out: str, records: list[dict[str, Any]], calib: bytes) -> None:
    """Stage both files, then publish complete files exclusively, JSONL last.

    Hard links within the destination filesystem fail if another writer wins.
    A crash or a late JSONL collision may leave a complete calibration sidecar.
    Keep it for inspection and refuse reuse of that path.
    """
    preflight_snapshot(out)
    directory = os.path.dirname(out) or "."
    os.makedirs(directory, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory, prefix=".snapshot-") as stage:
        data = os.path.join(stage, "records.jsonl")
        side = R.calibration_path(data)
        R.dump(records, data)
        with gzip.GzipFile(side, "wb", mtime=0) as gz:
            gz.write(calib)
        for src, dst in ((side, R.calibration_path(out)), (data, out)):
            try:
                os.link(src, dst)
            except FileExistsError:
                sys.exit(f"{dst} exists: stored records are never overwritten; choose a new output path")
