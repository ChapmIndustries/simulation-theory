import numpy as np
import pytest

from simtheory import fast, ledger
from simtheory.incremental_root import Grid, IncrementalRoot, Mask


def reference(a: Grid) -> bytes:
    h, w = a.shape
    return ledger.state_root(ledger.World(w, h, bytearray(a.tobytes())))


@pytest.mark.parametrize("shape", [(1, 1), (5, 3), (7, 7), (24, 24), (256, 256), (8, 13), (1, 33)])
def test_ticks(shape: tuple[int, int]) -> None:
    rng = np.random.default_rng(19)
    a = rng.integers(64, size=shape, dtype=np.uint8)
    tree = IncrementalRoot(a)
    assert tree.root == reference(a)
    for _ in range(32):
        bits = rng.integers(2, size=shape, dtype=np.uint8)
        b, _ = fast.step(a, bits)
        assert tree.update(a, b) == tree.root == reference(b)
        a = b
    for target in (a.copy(), np.bitwise_not(a), a.copy()):
        assert tree.update(a, target) == reference(target)
        a = target


def test_single_changes() -> None:
    a = np.arange(255, dtype=np.uint8).reshape(15, 17)[::-1, ::2].T
    tree = IncrementalRoot(a)
    for index in range(a.size):
        b = a.copy()
        b.flat[index] ^= 255
        b.flags.writeable = False
        assert tree.update(a, b) == reference(b)
        a = b


def test_validation() -> None:
    a = np.zeros((3, 5), dtype=np.uint8)
    tree = IncrementalRoot(a)
    old = a.copy()
    a[1, 2] = 1
    with pytest.raises(ValueError):
        tree.update(a, a)
    for bad in (a[:0], a.ravel(), a.view(np.int8)):
        with pytest.raises(ValueError):
            IncrementalRoot(bad)
    for invalid in (a.T, a.view(np.int8), a.ravel()):
        with pytest.raises(ValueError):
            tree.update(old, invalid)
        with pytest.raises(ValueError):
            tree.update(invalid, a)
    assert tree.update(old, a) == reference(a)


class SkipAncestor(IncrementalRoot):
    def _parents(self, dirty: Mask) -> Mask:
        result = super()._parents(dirty)
        if dirty.size == 8:
            result[0] = False
        return result


class DuplicateTail(IncrementalRoot):
    def _promote(self, tail: bytes) -> bytes:
        return ledger.H(b"st-node", tail + tail)


@pytest.mark.parametrize(("mutant", "index"), [(SkipAncestor, 1), (DuplicateTail, 14)])
def test_mutants(mutant: type[IncrementalRoot], index: int) -> None:
    a = np.arange(15, dtype=np.uint8).reshape(3, 5)
    b = a.copy()
    b.flat[index] ^= 1
    expected = reference(b)

    def check(cls: type[IncrementalRoot]) -> None:
        tree = IncrementalRoot(a.copy())
        assert tree.root == reference(a)
        tree.__class__ = cls  # Activate only after valid initialization.
        actual = tree.update(a.copy(), b.copy())
        assert actual == expected, "root mismatch"

    check(IncrementalRoot)
    with pytest.raises(AssertionError, match="root mismatch"):
        check(mutant)
