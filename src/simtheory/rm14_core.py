"""Shared RM-14 definitions used by the experiment drivers and analysis.

Moved verbatim from experiments/reactive_md_rm14.py and experiments/rm14_analysis.py
so that experiment scripts do not import each other (AGENTS.md shared-helper rule).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from struct import Struct

from simtheory import ignited as rm10
from simtheory import rm9_trace as tr
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import PEROXIDE as law

__all__ = [
    "CHECKPOINT", "LABEL", "ORIGIN", "PACKET", "PERIODS", "PLAN", "PREFIX", "REG", "SEEDS",
    "TARGET", "THRESHOLD", "cell", "check", "history", "law", "line", "start", "validate",
]

REG = "7c68a9b740d2cdc42c048a835a5ee98dd887e99f22060b7e57f5090ecf6856a1"
PLAN = Path("runs/2026-12-29_rm14_REGISTRATION.md")
CHECKPOINT = "43b87b3d5f19e7a257b282bace6cef1dd48180486a0b3ea84761911519e80765"
ORIGIN = "6ca3f0f6578c9d4b34ad71b7bef069ffe40a099048276a78e09fb845dbe64b78"
PERIODS = (256, 1024, 4096)
SEEDS = (291401, 291402, 291403)
TARGET = 16384
PACKET = Struct("<i2304q")
PREFIX = "2026-12-29_rm14_"
LABEL = ("H", "OH", "HO2")
THRESHOLD = -5.213
check = rm10.check


def validate() -> None:
    rm10.check_plan()
    check(hashlib.sha256(PLAN.read_bytes()).hexdigest() == REG, "registration")


def start(checkpoint: Path) -> b.State:
    validate()
    raw = checkpoint.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == CHECKPOINT, "checkpoint digest")
    check(json.loads(raw)["root"] == ORIGIN, "checkpoint root")
    return rm10.initial("ignited", checkpoint)


def line(*values: object) -> str:
    return "\t".join(map(str, values)) + "\n"


def cell(work: Path, p: int, s: int) -> Path:
    return work / f"{p}-{s}"


def history(folder: Path, end: int, digest: str) -> list[tr.Sample]:
    rows: list[tr.Sample] = []
    h = hashlib.sha256()
    with (folder / "graphs").open("rb") as f:
        for data in f:
            t, graph = json.loads(data)
            if t > end:
                break
            h.update(data)
            rows.append((t, tuple((i, j) for i, j in graph)))
    check(h.hexdigest() == digest, "graph digest")
    return rows
