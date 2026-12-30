"""Run with PYTHONPATH=src:. python3 tests/ho2_mutants.py at repository root.

Only an assertion failure from the specified regression counts as a kill.
The original must pass the same regression. No on-disk module is edited.
"""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from sys import modules
from types import ModuleType
from unittest.mock import patch

import simtheory

CASES = (
    ("episodes", "orientation", "(h, mid, tip)\n", "(h, tip, mid)\n"),
    ("episodes", "orientation", 'name == "OH" and el == O', 'name == "OH" and el == H'),
    ("episodes", "single_frame", "end + 1, why", "end, why"),
    ("episodes", "short_excursion", "start, t, why", "start, t + 1, why"),
    ("episodes", "short_excursion", "event.lost, event.made", "event.made, event.lost"),
    ("episodes", "short_excursion", "_side(old, event)", "_side(parts, event)"),
    ("episodes", "short_excursion", "event.kind,", '"transfer",'),
    ("episodes", "exchange_and_return", "(h, tip, mid)) in", "(h, mid, tip)) in"),
    ("episodes", "exchange_and_return", "live.keys() != current", "len(live) != len(current)"),
    ("episodes", "hydrogen_exchange", "live[ids] = (t,", "live[ids] = (t + 1,"),
    ("episodes", "gap_edges", "self.gap <= QUIET", "self.gap < QUIET"),
    ("episodes", "gap_edges", "spell.start - result[j].stop", "spell.start - result[j].stop + 1"),
    ("episodes", "gap_edges", "replace(spell, previous_gap=gap)", "spell"),
    ("episodes", "gap_edges", "self.gap > quiet", "self.gap >= quiet"),
    ("episodes", "quiet_tail", "self.stop + quiet <= end", "self.stop + quiet < end"),
    ("episodes", "partner_history", "old = parts", "pass"),
    ("episodes", "disjoint_and_joint", "if ids[0] in touched", "if True"),
    ("contacts", "periodic_and_cutoff", "dist <= CUTOFF2", "dist < CUTOFF2"),
    ("contacts", "periodic_and_cutoff", "min(a, box - a)", "a"),
    ("contacts", "against_brute_force", "1 << 62", "0"),
    ("contacts", "capture_includes_both_ends_once", "frame.box) <= CUTOFF2", "frame.box) < CUTOFF2"),
    ("energy", "nearly_linear_one_quantum_offset", "_SCALE = 16 *", "_SCALE = 8 *"),
    ("energy", "taper_permutation_and_environment", ", (0, 2): _arm(h, end, frame.box)", ""),
    ("energy", "taper_permutation_and_environment", "tuple(kick[i] for i in ids)", "(b.ZERO,) * 3"),
)


def main() -> None:
    for i, (part, test, old, new) in enumerate(CASES, 1):
        name = "ho2_" + part
        path = Path("src/simtheory", name + ".py")
        suite = "tests/test_" + name + ".py"
        source = path.read_text(encoding="utf8")
        if source.count(old) != 1:
            raise ValueError(f"nonunique mutation {i}")
        original = run_path(suite)
        args = (original["BOX"],) if test == "against_brute_force" else ()
        original["test_" + test](*args)
        mutant = source.replace(old, new)
        mod = ModuleType("simtheory." + name)
        with patch.dict(modules, {mod.__name__: mod}), patch.object(simtheory, name, mod):
            exec(compile(mutant, str(path), "exec"), vars(mod))
            regression = run_path(suite)["test_" + test]
            try:
                regression(*args)
            except AssertionError:
                print(i, part, test, "KILLED", sha256(mutant.encode()).hexdigest())
            else:
                raise AssertionError(f"survived mutation {i}")
    print("Killed", len(CASES), "of", len(CASES))


if __name__ == "__main__":
    main()
