"""Python re-derivation of the long run behind explorer lesson 7 (viewer/make_channel_reference.js).

The JavaScript ledger computed runs/2026-12-13_explorer_channel_reference.json: the explorer's driven channel
(48 x 26, walls on rows 0 and 25, force along e1 with threshold 2^24) run for 20,000 blocks. This script rebuilds the
same chain with the Python engines (ForcedChain.advance_fast: NumPy transition, reference state roots and headers)
and compares block hashes at height 200 and at the tip, the cumulative firings and impulses, and the per-row integer
sums of mass and of twice the x-momentum. Equal numbers are cross-implementation reproducibility, not new physics.

Usage: PYTHONPATH=src python experiments/explorer_channel_reference.py runs/2026-12-13_explorer_channel_reference.json
       add --quick to check only the 600-block record (a few seconds; tests/test_js_viewer.py does this)
Exit status 0 only if every compared field is equal.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import numpy as np  # noqa: E402

from simtheory import forced_ledger as F  # noqa: E402
from simtheory import ledger as L  # noqa: E402
from simtheory.contracts import lattice_gas as lg  # noqa: E402

FIELDS = ("hash200", "tip_hash", "total_mass", "firings", "firings_after_warm", "force_impulse", "wall_impulse",
          "row_mass", "row_px2")
MASS = np.array([lg.mass(s & 63) for s in range(128)], dtype=np.int64)
PX2 = np.array([2 * lg.momentum(s & 63)[0] + lg.momentum(s & 63)[1] for s in range(128)], dtype=np.int64)


def record(ch: dict, seed_text: str, blocks: int, warm: int) -> dict:
    """The same record make_channel_reference.js writes, from the Python ledger."""
    w, h = ch["w"], ch["h"]
    seed = L.H(b"st-explorer", seed_text.encode("ascii"))
    walls = frozenset((q, r) for r in (0, h - 1) for q in range(w))
    c = F.ForcedChain.start(seed, w, h, ch["a"], ch["d"], ch["k"], ch["threshold"], walls)
    mass = np.zeros(h - 2, dtype=np.int64)
    px2 = np.zeros(h - 2, dtype=np.int64)
    hash200, at_warm = None, 0
    for _ in range(blocks):
        b = c.advance_fast()
        if b.height == 200:
            hash200 = b.hash().hex()
        if b.height == warm:
            at_warm = b.force_firings
        if b.height > warm:
            a = np.frombuffer(bytes(c.world.cells), dtype=np.uint8).reshape(h, w)[1:-1]
            mass += MASS[a].sum(axis=1)
            px2 += PX2[a].sum(axis=1)
    b = c.blocks[-1]
    return {"hash200": hash200, "tip_hash": b.hash().hex(), "total_mass": b.mass, "firings": b.force_firings,
            "firings_after_warm": b.force_firings - at_warm, "force_impulse": list(b.force_impulse),
            "wall_impulse": list(b.obstacle_impulse), "row_mass": mass.tolist(), "row_px2": px2.tolist()}


def main() -> int:
    ref = json.load(open(sys.argv[1]))
    names = ["quick"] if "--quick" in sys.argv else ["quick", "page"]
    bad = []
    for name in names:
        want = ref[name]
        got = record(ref["channel"], want["seed_text"], want["blocks"], want["warm"])
        bad += [f"{name}.{k}" for k in FIELDS if got[k] != want[k]]
        print(f"{name}: {want['blocks']} blocks, tip {got['tip_hash'][:16]}..., "
              f"{'equal' if not any(x.startswith(name) for x in bad) else 'DIFFERENT'}")
    if bad:
        print("different fields:", ", ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
