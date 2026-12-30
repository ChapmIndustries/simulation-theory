"""Run one source mutant in a fresh interpreter. Exit 1 is expected only on assertion failure.

Example: PYTHONPATH=src:. python -m experiments.challenge_mutants 1
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
from pathlib import Path

import pytest

from simtheory import em_spot, sampled_challenge
from simtheory.challenge_bench import check_plan

# Exact replacements with one designated baseline-passing behavioural test.
EDITS = [
    ("approve honest output", " and local[cell] != committed[cell]", "",
     "honest_output_never_proves_fraud"),
    ("ignore supplied recomputation", "tuple(expected) == local[cell] and ", "",
     "recomputed_output_required"),
    ("ignore proof block", " or block != child.hash()", "", "bind_envelope_and_header"),
    ("ignore proof height", " or height != child.height", "", "bind_envelope_and_header"),
    ("skip verification on post", "if not check_fraud(parent, self._pending[at].tip, wire):",
     "if False:", "paths_sizes_and_no_side_effects"),
    ("keep challenged entry", "del self._pending[at:]", "del self._pending[at + 1:]",
     "last_tick_then_stale"),
    ("erase good prefix", "del self._pending[at:]", "del self._pending[:]",
     "middle_rolls_back_exact_suffix"),
    ("keep orphan descendants", "del self._pending[at:]", "del self._pending[at]",
     "middle_rolls_back_exact_suffix"),
    ("one tick early", "self._clock + self._width", "self._clock + self._width - 1",
     "last_tick_then_stale"),
    ("one tick late", "deadline > self._clock", "deadline >= self._clock",
     "pending_is_not_canonical_even_in_silence"),
    ("ignore mismatch at maturity", "return result if result.tip == child else None",
     "return result", "pending_is_not_canonical_even_in_silence"),
    ("admit sampled mismatch", "if not spot.verify(self.head, child, indices, proof):",
     "if False:", "sampling_is_mandatory_and_one_shot"),
    ("allow nonce retry", "if self._used or type(header) is not bytes:", "if type(header) is not bytes:",
     "sampling_is_mandatory_and_one_shot"),
    ("wrong snapshot accepted", "if claimed.root != child.root:", "if False:",
     "data_availability_and_wrong_snapshot"),
    ("reject just the parent", "self._pending.clear()", "del self._pending[0]",
     "invalid_parent_cannot_leave_descendants"),
    ("truncate wide draw", "chosen.add(word & mask)", "chosen.add(word & mask & 65535)",
     "wide_sampling_independent_codec[1024]"),
    ("accept trailing bytes", "if stream.read(1):", "if False:", "paths_sizes_and_no_side_effects"),
    ("unbound Merkle roots", "if _root(tip.side, tip.height, level[0][1]) != tip.root:",
     "if False:", "paths_sizes_and_no_side_effects"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int, choices=range(1, len(EDITS) + 1))
    n = parser.parse_args().number
    check_plan()
    name, before, after, test = EDITS[n - 1]
    module = em_spot if n >= 16 else sampled_challenge
    if module.__file__ is None:
        raise RuntimeError("missing mutation target path")
    path = Path(module.__file__)
    rel = path.relative_to(Path.cwd()).as_posix()
    original = path.read_text()
    if original.count(before) != 1:
        raise RuntimeError("mutation does not have exactly one target")
    source = original.replace(before, after)
    code = compile(source, str(path), "exec")
    print(n, name, "compiled", hashlib.sha256(source.encode()).hexdigest())
    print("".join(difflib.unified_diff(original.splitlines(True), source.splitlines(True),
                                       "a/" + rel, "b/" + rel, n=2)), flush=True)
    # Only this process sees the mutation. The checked-out sources stay intact.
    exec(code, module.__dict__)
    raise SystemExit(pytest.main(["-q", "--tb=short", "--color=no", "-p", "no:cacheprovider",
                                 "tests/test_sampled_challenge.py::test_" + test]))


if __name__ == "__main__":
    main()
