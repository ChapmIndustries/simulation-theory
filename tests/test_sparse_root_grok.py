"""Grok mutation tests for sparse-index update_indices and _parents.

Each test loads a source copy exactly as load_copy in test_sparse_root.py,
applies a named mutant via str.replace, and shows the test fails on the
mutant while passing on an unchanged copy loaded the same way.

Delivered by Grok (brief CA, 2026-12-20, chat 8184307a); reconstructed by
Claude from the chat text (indentation restored), so the file hash differs
from Grok's quoted 609ff750...
"""

from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

from simtheory import ledger


def reference(a):
    h, w = a.shape
    return ledger.state_root(ledger.World(w, h, bytearray(a.tobytes())))


def check(cls):
    """Deterministic checks that exercise odd lengths, promote, empty, 1x1, 1xN."""
    cases = [
        np.zeros((1, 1), dtype=np.uint8),
        np.zeros((1, 3), dtype=np.uint8),
        np.zeros((1, 33), dtype=np.uint8),
        np.arange(15, dtype=np.uint8).reshape(3, 5),
        np.zeros((7, 9), dtype=np.uint8),
    ]
    for old in cases:
        tree = cls(old)
        assert tree.root == reference(old), "initial"
        # single change on last cell (promote path)
        new = old.copy()
        new.flat[-1] ^= 1
        idx = np.array([old.size - 1], dtype=np.int64)
        actual = tree.update_indices(new, idx)
        assert actual == reference(new), "last-cell promote"
        # single change on first cell
        new2 = new.copy()
        new2.flat[0] ^= 1
        idx2 = np.array([0], dtype=np.int64)
        actual2 = tree.update_indices(new2, idx2)
        assert actual2 == reference(new2), "first-cell"
        # empty change list
        assert tree.update_indices(new2, np.array([], dtype=np.int64)) == reference(new2)
        # two non-adjacent
        new3 = new2.copy()
        if new3.size > 1:
            new3.flat[1] ^= 1
        if new3.size > 2:
            new3.flat[min(4, new3.size - 1)] ^= 1
        idx3 = np.flatnonzero(new2 != new3).astype(np.int64)
        assert tree.update_indices(new3, idx3) == reference(new3)


def load_mutant(replacements):
    """Load IncrementalRoot from a source copy with replacements, matching load_copy style."""
    import simtheory.incremental_root as ir

    path = Path(ir.__file__)
    source = path.read_text()
    for old, new in replacements:
        count = source.count(old)
        assert count >= 1, f"hook missing: {old!r}"
        source = source.replace(old, new, 1)
    module = ModuleType("root_mutant")
    exec(compile(source, str(path), "exec"), vars(module))
    return module.IncrementalRoot


MUTANTS = {
    "skip_promote": [
        (
            "if len(level) % 2 and indices.size and indices[-1] == len(parents) - 1:",
            "if False and len(level) % 2 and indices.size and indices[-1] == len(parents) - 1:",
        )
    ],
    "always_promote": [
        (
            "if len(level) % 2 and indices.size and indices[-1] == len(parents) - 1:",
            "if len(level) % 2:",
        )
    ],
    # Grok's "keep_first_parent" (keep[0] = True) left keep[-1] uninitialised
    # (np.empty), so its kill depended on garbage memory and was flaky. Keeping
    # the first rather than the last of each equal run is an equivalent mutant
    # (same unique parents), so it is replaced by dropping the last parent.
    "drop_last_dirty_parent": [("keep[-1] = True", "keep[-1] = False")],
    "node_missing_right": [
        ("ctx.update(level[j] + level[j + 1])", "ctx.update(level[j] + level[j])")
    ],
    "no_data_update": [("np.frombuffer(data, np.uint8)[changed] = values", "pass")],
    "wrong_root_person": [
        (
            'self._root = H(b"st-root", self._header + level[0])',
            'self._root = H(b"st-rootX", self._header + level[0])',
        )
    ],
    "wrong_leaf_person": [
        ("ctx = _LEAF()", 'ctx = blake2b(digest_size=32, person=b"st-leafX").copy()')
    ],
}


def test_unchanged_copy_passes():
    check(load_mutant([]))


@pytest.mark.parametrize("name", sorted(MUTANTS))
def test_mutant_killed(name):
    mutant = load_mutant(MUTANTS[name])
    with pytest.raises((AssertionError, IndexError)):
        check(mutant)
    check(load_mutant([]))
