import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
try:
    import dirty_set_bench as bench
finally:
    sys.path.pop(0)


@pytest.mark.parametrize("sparse", [False, True])
@pytest.mark.parametrize("walls", [False, True])
def test_random(sparse, walls):
    rng = np.random.default_rng(71)
    for shape in ((9, 13), (24, 32), (31, 30)):
        old = rng.integers(64, size=shape, dtype=np.uint8)
        if sparse:
            old[rng.random(shape) >= 0.01] = 0
        if walls:
            old[rng.random(shape) < 0.2] |= 64
            old[0, 0] = 65
        tree = bench.ReportTree(old)
        for _ in range(8):
            bits = rng.integers(2, size=shape, dtype=np.uint8)
            old.flags.writeable = False
            expected = bench.fast.step(old, bits)[0]
            new, dirty = bench.step_dirty(old, bits)
            np.testing.assert_array_equal(new, expected)
            np.testing.assert_array_equal(dirty, old != expected, strict=True)
            assert tree.reported(old, new, dirty) == bench.reference(expected)
            old = new


def test_replacement_and_omission():
    old = np.zeros((5, 5), dtype=np.uint8)
    old[0, [4, 0]] = 1
    new, dirty = bench.step_dirty(old, np.zeros_like(old))
    assert np.flatnonzero(dirty).tolist() == [1, 4]
    expected = bench.reference(new)
    result = bench.control(old, new, dirty, expected)
    assert result["index"] == 1
    assert result["intact"] == expected.hex() != result["omitted"]
    tree = bench.ReportTree(old)
    assert tree.reported(old, new, np.zeros_like(dirty)) != expected
    with pytest.raises(ValueError, match="stale"):
        bench.ReportTree(new).reported(old, new, dirty)


def test_empty_mutant(monkeypatch):
    original = bench.step_dirty

    def empty(old, bits):
        new, dirty = original(old, bits)
        return new, np.zeros_like(dirty)

    monkeypatch.setattr(bench, "step_dirty", empty)
    with pytest.raises(RuntimeError, match="dirty mismatch"):
        bench.run("dense", 8, 2, 2, None)


def test_interval():
    rows = [[[1, 2]]] * 9 + [[[2, 2]]] * 3
    assert bench.summarize(rows)["interval_ns"] == [-1, 0]
    assert not bench.summarize(rows)["faster"]
    rows[-1] = [[1, 2]]
    assert bench.summarize(rows)["faster"]


def test_control_refuses_mask_already_missing_a_cell():
    # Grok review BR (2026-12-20): a mask that already omits a changed cell must not pass.
    old = np.zeros((5, 5), dtype=np.uint8)
    old[0, [4, 0]] = 1
    new, dirty = bench.step_dirty(old, np.zeros_like(old))
    expected = bench.reference(new)
    assert bench.control(old, new, dirty, expected)["intact"] == expected.hex()
    mutant = dirty.copy()
    mutant.flat[int(np.flatnonzero(dirty)[0])] = False
    with pytest.raises(RuntimeError, match="omission control failed"):
        bench.control(old, new, mutant, expected)
