"""Cross-machine determinism: 1,000 blocks on a 32 x 32 box with obstacles must reproduce block
hashes recorded on a different machine and interpreter (tests/golden/xmachine_1000.json, produced
in the Claude container; CI re-derives them on GitHub's Ubuntu runner with Python 3.11).
The NumPy engine must also reach the same 1,000 state roots (two implementations agree)."""

import json
from pathlib import Path

import pytest

from simtheory import ledger as L

G = json.loads((Path(__file__).parent / "golden" / "xmachine_1000.json").read_text())


def _setup():
    seed = L.H(G["seed_person"].encode(), G["seed_data"].encode())
    obst = frozenset(tuple(o) for o in G["obstacles"])
    return seed, obst


def test_1000_block_hashes_match_golden():
    seed, obst = _setup()
    w, h = G["box"]
    c = L.Chain.start(seed, w, h, G["a"], G["d"], obst)
    for t in range(1000):
        c.advance()
        if str(t + 1) in G["block_hashes"]:
            assert c.blocks[-1].hash().hex() == G["block_hashes"][str(t + 1)], f"block {t + 1}"


def test_fast_engine_reaches_same_1000_state_roots():
    np = pytest.importorskip("numpy")
    from simtheory import fast

    seed, obst = _setup()
    w, h = G["box"]
    c = L.Chain.start(seed, w, h, G["a"], G["d"], obst)
    arr = np.frombuffer(bytes(c.world.cells), dtype=np.uint8).reshape(h, w).copy()
    for t in range(1000):
        bits, _ = fast.tie_bits_lazy(seed, t, arr)
        arr, _ = fast.step(arr, bits)
        c.advance()
        assert L.state_root(L.World(w, h, bytearray(arr.tobytes()))) == c.blocks[-1].state_root
