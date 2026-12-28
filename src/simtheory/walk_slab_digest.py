"""WalkSlab terminal fingerprint, shared by experiments (AGENTS.md shared-helper rule).

Byte-for-byte the same record as experiments/walk_slab.digest (that script is
source-pinned by the KD registration, so it keeps its own copy).
"""

from __future__ import annotations

import hashlib

from simtheory.contracts.walk_slab import Setup, State


def digest(g: Setup, s: State) -> str:
    # Fixed field order and unambiguous, LF-terminated decimal records.
    h = hashlib.sha256()
    for row in (tuple(vars(g).values()), (s.tick, s.phase, s.x, s.y, s.k), s.ex, s.ey, s.b, s.p):
        h.update((" ".join(map(str, row)) + "\n").encode("ascii"))
    return h.hexdigest()
