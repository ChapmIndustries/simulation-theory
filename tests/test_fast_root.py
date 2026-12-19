from collections.abc import Callable

import numpy as np
import pytest
from numpy.typing import NDArray

from simtheory import fast, ledger
from simtheory.fast_root import state_root_fast

Grid = NDArray[np.uint8]


def check(a: Grid, root: Callable[[Grid], bytes] = state_root_fast) -> None:
    h, w = a.shape
    expected = ledger.state_root(ledger.World(w, h, bytearray(a.tobytes())))
    assert root(a) == expected


@pytest.mark.parametrize("shape", [(1, 1), (5, 3), (7, 7), (24, 24), (256, 256)])
def test_ticks(shape: tuple[int, int]) -> None:
    rng = np.random.default_rng(13)
    a = rng.integers(128, size=shape, dtype=np.uint8)
    check(a)
    for tick in range(2):
        bits, _ = fast.tie_bits_lazy(bytes(32), tick, a)
        a, _ = fast.step(a, bits)
        check(a)


def test_edges() -> None:
    a = np.arange(256, dtype=np.uint8).reshape(16, 16)
    for grid in (a, a.T, a[::-1, ::3], a[:1], a[:, :1], np.zeros_like(a), np.full_like(a, 255)):
        check(grid)
    b = a[:3, :5].copy()
    b.flags.writeable = False
    check(b, lambda x: state_root_fast(x.copy()))
    with pytest.raises(AssertionError):
        check(b, lambda x: state_root_fast(x.T))
    for bad in (a[:0], a.ravel(), a.view(np.int8)):
        with pytest.raises(ValueError):
            state_root_fast(bad)
