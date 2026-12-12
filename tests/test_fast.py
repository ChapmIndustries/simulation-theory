"""The NumPy engine must match the reference ledger bit for bit (white paper 5: reference is the judge)."""

import pytest

np = pytest.importorskip("numpy")

from simtheory import fast
from simtheory import ledger as L

SEED = bytes.fromhex("11" * 32)


def test_fast_matches_reference_with_obstacles():
    obstacles = frozenset({(4, 4), (5, 4), (6, 4), (4, 9)})
    ch = L.Chain.start(SEED, 12, 10, 1, 4, obstacles)
    arr = np.frombuffer(bytes(ch.world.cells), dtype=np.uint8).reshape(10, 12).copy()
    for t in range(40):
        bits = fast.tie_bits(SEED, t, 12, 10)
        arr, imp = fast.step(arr, bits)
        _, nxt, ref_imp = L.step(ch.world, SEED, t)
        ch.world = nxt
        assert arr.tobytes() == bytes(nxt.cells)
        assert imp == ref_imp
