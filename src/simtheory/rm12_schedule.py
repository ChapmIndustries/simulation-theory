"""Sealed RM-12 temperature schedule, draw mask and historical receipts."""

from __future__ import annotations

import json
from hashlib import blake2b, sha256
from pathlib import Path
from struct import pack
from typing import Any

from simtheory.contracts import heat_bath as h
from simtheory.rm9_kernel import require

PLAN = Path("runs/2026-12-29_rm12_REGISTRATION.md")
SEAL = "0177e1bac4661c1e9434757e490bb5e0e620c510eec5a00d6044e9b182da382e"
KEYS = (291207, 291208, 291209)
LADDER = (3000, 2500, 2000, 1500)
B = h.RM9.block
SPAN = 8 * B
END = B + 4 * SPAN
Row = dict[str, Any]


def law_at(key: int, t: int) -> h.ScheduledLaw:
    if key not in KEYS or not 0 <= t < END:
        raise ValueError("outside ladder")
    target = LADDER[max(0, t - B) // SPAN]
    return h.ScheduledLaw(seed=key, hot=target, cold=target, ramp=1)


def selected(key: int, t: int) -> tuple[int, ...]:
    if t < B:
        return ()
    prefix = pack("<QQ", key, t)
    return tuple(i for i, suffix in enumerate(h._RM9_IDS)
                 if blake2b(prefix + suffix, person=b"RA02-hit", digest_size=8).digest()[0] == 0)


def history(side: str) -> Row:
    data = Path("runs/2026-12-29_rm9_receipts.json").read_bytes()
    require(sha256(data).hexdigest() == "0a4fa5bc5b60e15b5c886f977e3117fa193b5ce8e1a8526686669cb264114138", "receipts")
    return json.loads(data)[side]
