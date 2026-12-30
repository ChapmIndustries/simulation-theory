"""Independent all-pairs checks of RM-14's off-ledger encounter geometry."""

from itertools import product
from random import Random

import pytest

from simtheory.contracts.reactive_bend import H, O, Q, ZERO, State, Vector
from simtheory.ho2_contacts import Contact, Near, Partner, Snapshot, Triple, scan

BOX = 24 * Q
TRIO = (0, 1, 2)
PATH = ((0, 1), (1, 2))


def line(sp: tuple[int, ...], *x: int) -> State:
    return State(BOX, sp, tuple((u, 0, 0) for u in x), (ZERO,) * len(sp))


def test_periodic_and_cutoff() -> None:
    # H3 reaches the focal H0 across the face. H4 is exactly at
    # cutoff from O2. H5 is just outside, in the same coarse bin.
    r = 5 * Q // 2
    f = line((H, O, O, H, H, H), 0, Q, 2 * Q, BOX - Q, 2 * Q + r, 2 * Q + r + 1)
    assert scan(f, PATH) == Snapshot(
        {TRIO: (((3,), Q * Q), None, None)}, {(TRIO, (3,)), (TRIO, (4,))}, set()
    )


def test_refines_close_minima_and_exact_ties() -> None:
    f = line((H, O, O, H, H, H), 0, Q, 2 * Q, 5 * Q + 1, 5 * Q, BOX - 3 * Q)
    assert scan(f, PATH) == Snapshot({TRIO: (((4,), 9 * Q**2), None, None)}, set(), set())


def test_capture_includes_both_ends_once() -> None:
    f = line((O, H, O, H, H), Q, 0, 2 * Q, 9 * Q // 2, 9 * Q // 2 + 1)
    assert scan(f, ((0, 2),)) == Snapshot({}, set(), {(1, 0, 2), (3, 0, 2)})
    assert scan(f, ()) == Snapshot({}, set(), set())


def test_distinct_molecules_only() -> None:
    # Includes an HOOH and an O-H-O, neither eligible as a partner.
    sp = (H, O, O, H, O, O, H, O, H, O)
    f = line(sp, *(i * Q // 4 for i in range(len(sp))))
    graph = PATH + ((3, 4), (4, 5), (5, 6), (7, 8), (8, 9))
    assert scan(f, graph) == Snapshot({TRIO: (None, None, None)}, set(), set())


def test_all_contacts_directed() -> None:
    f = line((H, O, O, O, O, H, O, H), 0, Q, 2 * Q, 4 * Q, 5 * Q, 6 * Q, 8 * Q, 9 * Q)
    graph = PATH + ((3, 4), (4, 5), (6, 7))
    trio2 = (5, 4, 3)
    assert scan(f, graph) == Snapshot(
        {TRIO: (None, ((7, 6), 36 * Q**2), (trio2, 4 * Q**2)),
         trio2: (None, ((7, 6), 4 * Q**2), (TRIO, 4 * Q**2))},
        {(TRIO, trio2), (trio2, TRIO), (trio2, (7, 6))},
        set(),
    )


@pytest.mark.parametrize("box", (7 * Q, BOX, 2**63 - 2))
def test_against_brute_force(box: int) -> None:
    # The graph is fixed independently of positions. Only the observer
    # computes distances. Include lengths that overflow a uint64 square.
    gen = Random(20261229)
    sp = (H, O, O, O, H, O, O, H, H, O, O, O, O, H, H, H, O, H)
    graph = PATH + ((3, 5), (4, 5), (6, 7), (8, 9), (10, 11), (12, 13), (15, 16), (16, 17))
    hoos = (TRIO, (4, 5, 3))
    partners = ((14,), (7, 6), (8, 9), (13, 12), *hoos)
    for _ in range(50):
        x = tuple((gen.randrange(box), gen.randrange(box), gen.randrange(box)) for _ in sp)
        f = State(box, sp, x, (ZERO,) * len(sp))
        near: dict[Triple, tuple[Near, Near, Near]] = {}
        contacts: set[Contact] = set()
        for ids in hoos:
            best: list[Near] = []
            for size in range(1, 4):
                choices = sorted((distance(x, box, ids, p), p) for p in partners if len(p) == size and p != ids)
                best.append((choices[0][1], choices[0][0]))
                contacts.update((ids, p) for d, p in choices if 4 * d <= 25 * Q**2)
            near[ids] = best[0], best[1], best[2]
        capture = {(14, 10, 11)} if 4 * distance(x, box, (14,), (10, 11)) <= 25 * Q**2 else set()
        assert scan(f, graph) == Snapshot(near, contacts, capture)


def distance(x: tuple[Vector, ...], box: int, ids: Triple | Partner, p: Partner) -> int:
    half = box // 2
    return min(
        sum(((a - b + half) % box - half) ** 2 for a, b in zip(x[i], x[j], strict=True))
        for i, j in product(ids, p)
    )
