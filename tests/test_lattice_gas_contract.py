"""Conformance tests from CONTRACT_LatticeGas_v0.1 (ChatGPT, 2026-12-12), section 10.

Worked vectors (section 8) and the wall example (section 9.3) are normative golden vectors.
"""

import pytest

from simtheory import ledger as L
from simtheory.contracts import lattice_gas as lg

ZERO_SEED = bytes(32)
CENTRE = (3, 3)
NEIGHBOURS = [(CENTRE[0] - dq, CENTRE[1] - dr) for dq, dr in lg.OFFSETS]


def reflect(s: int) -> int:
    """Mirror about the e1 axis: channel i -> -i mod 6."""
    return sum(((s >> i) & 1) << ((-i) % 6) for i in range(6)) | (s & lg.OBSTACLE)


@pytest.mark.parametrize("tick, cells, bits, post, centre_after", [
    (0, [0x09, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20], [1, 0, 1, 0, 0, 0, 0],
     [0x12, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20], 0x3F),
    (1, [0x15, 0x09, 0x12, 0x24, 0x15, 0x2A, 0x00], [1, 1, 1, 1, 1, 1, 0],
     [0x2A, 0x12, 0x24, 0x09, 0x2A, 0x15, 0x00], 0x18),
    (2, [0x2A, 0x24, 0x09, 0x12, 0x01, 0x20, 0x04], [1, 1, 1, 0, 1, 1, 0],
     [0x15, 0x09, 0x12, 0x09, 0x01, 0x20, 0x04], 0x03),
])
def test_worked_seven_cell_examples(tick, cells, bits, post, centre_after):
    coords = [CENTRE] + NEIGHBOURS
    assert [lg.tie_bit(ZERO_SEED, tick, *c) for c in coords] == bits
    assert [lg.collide(s, b) for s, b in zip(cells, bits)] == post
    assert lg.stream_into(post[1:], cells[0]) == centre_after


def test_worked_examples_inside_a_full_world():
    # Same as example 1, but run through ledger.step on an 8x8 periodic box.
    w = L.World(8, 8, bytearray(64))
    for (q, r), s in zip([CENTRE] + NEIGHBOURS, [0x09, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20]):
        w.cells[w.idx(q, r)] = s
    _, nxt, _ = L.step(w, ZERO_SEED, 0)
    assert nxt.get(*CENTRE) == 0x3F


def test_wall_example():
    w = L.World(8, 8, bytearray(64))
    w.cells[w.idx(*CENTRE)] = 0x41
    post, nxt, imp = L.step(w, ZERO_SEED, 0)
    assert post.get(*CENTRE) == 0x48
    assert imp == (2, 0)
    assert nxt.get(*CENTRE) == 0x40
    assert nxt.get(2, 3) == 0x08


def test_only_head_on_pairs_depend_on_tie_bit():
    assert {s for s in range(64) if lg.collide(s, 0) != lg.collide(s, 1)} == {0x09, 0x12, 0x24}


def test_reflection_relation():
    for s in range(64):
        for b in (0, 1):
            flip = 1 - b if s in (0x09, 0x12, 0x24) else b
            assert lg.collide(reflect(s), b) == reflect(lg.collide(s, flip))


def test_obstacle_independent_of_tie_bit_and_books_impulse():
    for s in range(64):
        a, b = lg.collide(lg.OBSTACLE | s, 0), lg.collide(lg.OBSTACLE | s, 1)
        assert a == b == lg.OBSTACLE | lg._rot(s, 3)
        p0, p1 = lg.momentum(s), lg.momentum(a)
        assert (p0[0] - p1[0], p0[1] - p1[1]) == (2 * p0[0], 2 * p0[1])


@pytest.mark.parametrize("i", range(6))
def test_streaming_wraps_at_edges(i):
    w = L.World(5, 4, bytearray(20))
    w.cells[w.idx(0, 0)] = 1 << i
    _, nxt, _ = L.step(w, ZERO_SEED, 0)
    dq, dr = lg.OFFSETS[i]
    assert nxt.get(dq % 5, dr % 4) == 1 << i
    assert sum(1 for c in nxt.cells if c) == 1


def test_tie_bit_balance_large_sample():
    n = 200_000
    ones = sum(lg.tie_bit(ZERO_SEED, t, q, 0) for t in range(200) for q in range(1000))
    assert abs(ones / n - 0.5) < 0.01
