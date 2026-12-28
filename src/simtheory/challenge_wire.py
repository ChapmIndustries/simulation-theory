"""Shared wire helpers for the LC sampled-challenge runners (moved from experiments/sampled_challenge.py)."""

from __future__ import annotations

import io
import json

from simtheory.replica_core import receive, require


def emit(**fields) -> None:
    """Print one canonical JSON record."""
    print(json.dumps(fields, sort_keys=True, separators=(",", ":")), flush=True)


def unframe(raw: bytes) -> bytes:
    """Decode exactly one length-prefixed frame and reject trailing bytes."""
    stream = io.BytesIO(raw)
    data = receive(stream)
    require(not stream.read(1), "extra frame")
    return data
