"""Exercise identical update sequences against live, copied and mutated code."""

from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

from simtheory import fast, incremental_root, ledger
from simtheory.incremental_root import IncrementalRoot


def reference(a):
    h, w = a.shape
    return ledger.state_root(ledger.World(w, h, bytearray(a.tobytes())))


def check_grids(cls):
    rng = np.random.default_rng(20261220)
    shapes = [(3, 5), (1, 1), (1, 33), (8, 8), (13, 1),
              (7, 9), (2, 17), (17, 19), (4, 6), (11, 12)]
    for case in range(200):
        shape = shapes[(case // 2) % len(shapes)]
        old = rng.integers(64, size=shape, dtype=np.uint8)
        if case % 2:
            old[rng.random(shape) >= 0.03] = 0
            old.flat[rng.integers(old.size)] = 1
        tree = cls(old)
        assert tree.root == reference(old)
        for tick in range(8):
            bits = rng.integers(2, size=shape, dtype=np.uint8)
            new = fast.step(old, bits)[0]
            idx = np.flatnonzero(old != new).astype(np.int64)
            actual = tree.update_indices(new, idx)
            assert actual == tree.root == reference(new), f"root mismatch case={case} tick={tick}"
            old = new
        assert tree.update(old, old) == reference(old)


def test_200_grids():
    check_grids(IncrementalRoot)


def load_copy(mutate):
    path = Path(incremental_root.__file__)
    source = path.read_text()
    hook = "            dirty = self._parents(dirty)\n"
    assert source.count(hook) == 1
    if mutate:
        source = source.replace(hook, hook +
            "            if len(level) == 15 and hasattr(self, '_root'):\n"
            "                dirty.indices = dirty.indices[:-1]\n")
    module = ModuleType("root_copy")
    exec(compile(source, str(path), "exec"), vars(module))
    return module.IncrementalRoot


def test_unchanged_copy():
    check_grids(load_copy(False))


def test_drop_last_parent():
    with pytest.raises(AssertionError, match="root mismatch case=0 tick=0"):
        check_grids(load_copy(True))


def test_validation_and_mixed_updates():
    old = np.arange(15, dtype=np.uint8).reshape(3, 5)
    tree = IncrementalRoot(old)
    empty = np.array([], dtype=np.int64)
    assert tree.update_indices(old, empty) == reference(old)
    for bad in ([-1], [15], [3, 2], [2, 2], [[0]]):
        with pytest.raises(ValueError):
            tree.update_indices(old, np.array(bad, dtype=np.int64))
    with pytest.raises(ValueError):
        tree.update_indices(old, empty.astype(np.int32))
    for bad_grid in (old.T, old.view(np.int8)):
        with pytest.raises(ValueError):
            tree.update_indices(bad_grid, empty)
    new = old[:, ::-1]
    idx = np.flatnonzero(old != new).astype(np.int64)
    assert tree.update_indices(new, idx) == reference(new)
    with pytest.raises(ValueError):
        tree.update(old, new)
    assert tree.update(new, old) == reference(old)


def test_margin_and_interval(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "experiments"))
    from sparse_root_bench import score

    rows = [[[105, 100]]] * 10 + [[[106, 100]]] * 2
    assert score(rows)["within_5pct"]
    rows[9] = [[106, 100]]
    assert not score(rows)["within_5pct"]
    for b in (101, 115):
        result = score([[[100, b]]] * 12)
        assert result["faster"] and result["in_range"]
    assert not score([[[100, 116]]] * 12)["in_range"]
    assert not score([[[100, 101]]] * 9 + [[[100, 100]]] * 3)["faster"]
