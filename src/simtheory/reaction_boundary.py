"""Shared XB-12 helpers: registration pin check and the 9g outward boundary numerator.

Moved from experiments/walk_reaction.py so experiment runners (walk_reaction, nb_recoil)
import them from the package instead of from each other (AGENTS.md shared-helper rule).
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from simtheory.contracts.walk_waves import require

PIN = "62383398f4806cb1d9aad445135e38cbeb0555767c0957ef8b467e397119027f"
PLAN = Path(__file__).resolve().parents[2] / "runs/2026-12-28_walk_reaction_REGISTRATION.md"


def freeze(path=PLAN):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == PIN, "registration mismatch")


def boundary(e0, e1, b1, r, scale):
    """9g outward numerator in units 1/(4*d_new^2), common tail indexing.

    East/north/west/south inside face columns or rows end at r-1, -r.
    The shared link lies on r or -r. M uses the new denominator.
    """
    c = len(b1) // 2
    require(1 <= r < c, "cut")
    s = slice(c-r, c+r)
    total = 0
    for i, sign in ((c+r, 1), (c-r, -1)):
        ey = scale * e0[1, s, i] + e1[1, s, i]
        ex = scale * e0[0, i, s] + e1[0, i, s]
        bx, by = b1[s, i-1] + b1[s, i], b1[i-1, s] + b1[i, s]
        if b1.ndim == 2:
            total += sign * (ey @ bx - ex @ by)
        else:
            from simtheory.contracts.walk_radiate import dot
            total += sign * (dot(ey, bx) - dot(ex, by))
    return total
