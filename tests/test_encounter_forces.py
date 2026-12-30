"""Independent impulse totals, angular ablations and sparse neighbour checks."""

from itertools import combinations
from unittest import TestCase
from unittest.mock import patch

from simtheory.contracts.reactive_bend import H, O, Q, ZERO, State, Vector
from simtheory.contracts.reactive_md import ATCT, TRANSFER
from simtheory.contracts.reactive_md import coordination as c
from simtheory.encounter_forces import decompose


def _frame(sp: tuple[int, ...], *points: Vector) -> State:
    box = 24 * Q
    x = tuple(((a * Q // 100) % box, (b * Q // 100) % box, (z * Q // 100) % box) for a, b, z in points)
    return State(box, sp, x, (ZERO,) * len(sp))


def _scenes() -> list[State]:
    return [
        _frame((H, H, O, H), (-78, 0, 0), (0, 0, 0), (136, 2, 0), (140, 103, -12)),
        _frame((H, O, O, H), (-33, 112, 0), (0, 0, 0), (145, 0, 0), (180, -51, 97)),
        _frame((O, H, H, O, H, H), (0, 0, 0), (-8, 133, 0), (19, -57, 73), (141, 0, 0), (136, 119, 2), (80, 30, -48)),
        _frame((O, H, H, H), (0, 0, 0), (112, 0, 0), (0, 102, 0), (0, 0, 99)),
        _frame((O, O, O, H), (0, 0, 0), (-154, -3, 0), (173, 0, 0), (0, 99, 0)),
        _frame((H, H, O), (-70, 0, 0), (0, 0, 0), (92, 0, 0)),
    ]


class Decomposition(TestCase):
    def test_exact_terms(self) -> None:
        for f in _scenes():
            idx = range(len(f.species))
            base = ATCT.forces(f).kick
            full = TRANSFER.forces(f).kick
            parts = decompose(f.species, f.box, f.x, idx, transfer=True)
            control = decompose(f.species, f.box, f.x, idx, transfer=False)
            with patch.object(c, "_bend", return_value=0), patch.object(c, "_twist", return_value=0):
                plain = ATCT.forces(f).kick
            for i in idx:
                pair, bend, coord, extra = parts[i]
                self.assertEqual(control[i], (pair, bend, coord, ZERO))
                for k in range(3):
                    self.assertEqual(pair[k] + coord[k], plain[i][k])
                    self.assertEqual(bend[k], base[i][k] - plain[i][k])
                    self.assertEqual(extra[k], full[i][k] - base[i][k])
            for n in range(4):
                for k in range(3):
                    self.assertEqual(sum(parts[i][n][k] for i in idx), 0)

    def test_bare_pairs(self) -> None:
        for species in ((H, H), (H, O), (O, O)):
            f = _frame(species, (0, 0, 0), (-102, 41, 6))
            parts = decompose(f.species, f.box, f.x, [1], transfer=True)
            self.assertEqual(parts, {1: (ATCT.forces(f).kick[1], ZERO, ZERO, ZERO)})
            self.assertNotEqual(parts[1][0], ZERO)

    def test_sparse_periodic_candidates(self) -> None:
        for f in _scenes():
            idx = range(len(f.species))
            parts = decompose(f.species, f.box, f.x, idx, transfer=True)
            for i in idx:
                sparse = decompose(f.species, f.box, f.x, [i], transfer=True, edges=combinations(idx, 2))
                self.assertEqual(sparse, {i: parts[i]})

    def test_out_of_range(self) -> None:
        f = _frame((H, O), (0, 0, 0), (169, 0, 0))
        self.assertEqual(decompose(f.species, f.box, f.x, [0], transfer=True), {0: (ZERO,) * 4})
        with self.assertRaises(ValueError):
            decompose(f.species, f.box, f.x, [-1], transfer=False)
        with self.assertRaises(ValueError):
            decompose(f.species, f.box, f.x, [0], transfer=False, edges=[(1, 0)])
