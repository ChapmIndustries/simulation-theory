"""Exact, native-free law-19 edge probes. See docs/drafts/LAW19_WINDOW_CONTINUITY.md."""

from itertools import pairwise
from unittest.mock import patch

import pytest

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import carbon as c
from simtheory.contracts.reactive_md import hoco_saddle as hs

Q, F = b.Q, c.F
Sample = tuple[int, tuple[int, ...]]  # Q40 energy and flattened Q28 kicks


def test_m4_below_rise() -> None:
    # F/5 < 7F/32 < F/4. The chain rejects this range before calling the helper.
    assert hs._window(7 * F // 32, 0, 1) == (0, 0)
    assert hs._window(3 * F // 8, 0, 1) == (F // 2, 6 * F)


def test_m5_skip_spectator_work_at_equality() -> None:
    # Output-equivalent at equality. Check only the promised short circuit.
    with patch.object(hs, "_window", wraps=hs._window) as window:
        for q, row in enumerate(hs.COEFFICIENTS, 1):
            for sign in (-1, 1):
                x = list(row[:6])
                x[q] += sign * row[-1]
                assert hs._patch(tuple(x), q, row) == (0, [0] * 6)
        window.assert_not_called()


def _lengths(row: tuple[int, ...], edge: int, radius: int) -> b.Vector:
    r, s, h = (radius if i == edge else b.nearest(row[i], 256) for i in range(3))
    return r, s, h


def _max_step(samples: list[Sample]) -> tuple[int, int]:
    de = max(abs(e - f) for (e, _), (f, _) in pairwise(samples))
    dk = max(abs(x - y) for (_, u), (_, v) in pairwise(samples) for x, y in zip(u, v, strict=True))
    return de, dk


@pytest.mark.parametrize("q,sign,total_step", [
    (1, -1, (2214, 5)), (1, 1, (0, 0)),
    (2, -1, (2668, 3)), (2, 1, (73, 1)),
])
def test_changing_bond(q: int, sign: int, total_step: tuple[int, int]) -> None:
    row = hs.COEFFICIENTS[q - 1]
    endpoint = row[q] + sign * row[-1]
    # The exact Q40 edge and one unit on either side.
    for offset in (-1, 0, 1):
        x = list(row[:6])
        x[q] = endpoint + offset
        assert hs._patch(tuple(x), q, row) == (0, [0] * 6)

    # Physical lengths are multiples of 256 in Q40. Check both enclosing
    # lattice points and contrast the full law with its law-18 background.
    mid = b.nearest(endpoint, 256)
    assert endpoint % 256 and (mid - 1) * 256 < endpoint < (mid + 1) * 256
    species = (c.C, b.O, b.O, b.H)
    samples: list[Sample] = []
    for offset in (-1, 0, 1, -sign * (Q // 128)):
        r, s, h = _lengths(row, q, mid + offset)
        pos = (b.ZERO, (r, 0, 0), (0, s, 0), (0, s, h))
        base = c.Frame(64 * Q, species, pos, (b.ZERO,) * 4).forces()
        result = hs.HocoFrame(64 * Q, species, pos, (b.ZERO,) * 4).forces()
        if abs(offset) > 1:  # Positive control 1/128 Å inward.
            assert result.potential != base.potential and result.kick != base.kick
        else:
            assert result == base
            samples.append((result.potential >> 19, tuple(k for p in result.kick for k in p)))
    assert _max_step(samples) == total_step


# (join in hundredths of an Å, max |Δenergy|, max |Δkick component|).
# The changing bond's rise is outside its active interval. It has no fall.
@pytest.mark.parametrize("q,edge,joins", [
    (1, 0, [(25, 0, 1), (50, 34, 1), (150, 34, 0), (200, 0, 0)]),
    (1, 1, [(25, 0, 0), (50, 0, 0)]),
    (1, 2, [(25, 0, 0), (50, 28, 0), (130, 28, 1), (180, 0, 0)]),
    (2, 0, [(25, 0, 84), (50, 289, 82), (150, 289, 19), (200, 0, 18)]),
    (2, 1, [(25, 0, 81), (50, 147, 80), (150, 147, 83), (174, 0, 82)]),
    (2, 2, [(25, 0, 0), (50, 0, 0)]),
])
def test_radial_joins(q: int, edge: int, joins: list[tuple[int, int, int]]) -> None:
    row = hs.COEFFICIENTS[q - 1]
    for join, de, dk in joins:
        end = b.nearest(join * F, 100)
        assert hs._window(end, edge, q) == (F if join in (50, 130, 150) else 0, 0)
        mid = b.nearest(end, 256)
        samples: list[Sample] = []
        for radius in (mid - 1, mid, mid + 1):
            r, s, h = _lengths(row, edge, radius)
            kicks = [[0] * 3 for _ in range(4)]
            e = hs._chain(((r, 0, 0), (0, s, 0), (0, 0, h)), ((1, 0), (2, 0), (3, 2)), kicks)
            assert all(sum(axis) == 0 for axis in zip(*kicks, strict=True))
            samples.append((e, tuple(k for p in kicks for k in p)))
        assert _max_step(samples) == (de, dk), (q, edge, join)
