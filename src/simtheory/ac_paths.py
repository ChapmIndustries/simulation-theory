"""AC path selection shared by experiments/ac_record.py and experiments/ac_replay.py.

Moved out of experiments/ac_record.py so experiment scripts do not import each
other (AGENTS.md). Behaviour is unchanged: callers pass the clean-room
spin_ref.draw so the launch cross-check still runs.
"""

from __future__ import annotations

import csv
from collections.abc import Callable
from pathlib import Path

from simtheory import qct
from simtheory import rm15_core as rm
from simtheory.contracts.reactive_bend import State
from simtheory.contracts.reactive_md import spin

ARCHIVE = Path("runs/2026-12-30_rm20_case4_raw.tsv")
SEED = 2120261233000000


def selected20() -> dict[int, dict[str, str]]:
    with ARCHIVE.open() as stream:
        rows = sorted(
            (r for r in csv.DictReader(stream, delimiter="\t") if r["law"] == "12" and int(r["contact"]) >= 0),
            key=lambda r: int(r["index"]),
        )
    groups = [[r for r in rows if bool(int(r["valid"]) & 64) == hit][:32] for hit in (True, False)]
    if any(len(g) != 32 for g in groups):
        raise ValueError("missing RM-20 stratum")
    return {int(r["index"]): r for group in groups for r in group}


def start(law: int, i: int, draw_ref: Callable[[int], int]) -> tuple[State, int]:
    if law == 12:
        st = rm.launch(12, 4, 1500, i)[0]
        return st, 0
    seed = SEED + i
    st = qct.sample(14, 3, 1500, seed, qct.RADIUS[3])[0]
    code = spin.draw(seed)
    if code != draw_ref(seed) or st != qct.sample(9, 3, 1500, seed, qct.RADIUS[3])[0]:
        raise ArithmeticError(("spin draw or launch", i))
    return st, code
