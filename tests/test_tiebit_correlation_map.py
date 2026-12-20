import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import tiebit_prf as p


def test_copy():
    row = next(x for x in p.control() if x["offset"] == (1, 0, 0))
    assert row["alarm"] and row["hits"] == row["n"] == 4096


def test_null_and_repeat():
    bits = np.random.default_rng(19731).integers(2, size=(4, 32, 32, 32), dtype=np.uint8)
    rows = p.correlation_map(bits)
    assert rows == p.correlation_map(bits.copy())
    assert len({x["offset"] for x in rows}) == 64
    assert not any(x["alarm"] for x in rows)
    row = next(x for x in rows if x["offset"] == (0, 1, -1))
    assert row["n"] == 4 * 32 * 16 * 31
    assert row["hits"] == np.sum(bits[:, :, ::2, 1:] == bits[:, :, 1::2, :-1])
