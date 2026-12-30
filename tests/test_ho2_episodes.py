"""Synthetic phase histories, including transients invisible at census cadence."""

from __future__ import annotations

from itertools import combinations

import pytest

from simtheory import ho2_episodes as obs
from simtheory.bond_events import Graph
from simtheory.contracts.reactive_bend import H, O
from simtheory.rm9_trace import Sample

HOO = (H, O, O)
OO: Graph = ((1, 2),)
CHAIN: Graph = ((0, 1), (1, 2))
FLIP: Graph = ((0, 2), (1, 2))
HOO_ID = (0, 1, 2)


def test_orientation() -> None:
    sp = (O, O, H, O, H, H, O, O)
    g = obs.components(sp, ((0, 1), (2, 1), (3, 4), (6, 7)))
    assert g["HO2"] == ((2, 1, 0),)
    assert g["OH"] == ((4, 3),)
    assert g["H"] == ((5,),)
    assert g["O2"] == ((6, 7),)
    assert not g["H2O2"]


def test_whole_component() -> None:
    assert not obs.components(HOO, CHAIN + ((0, 2),))["HO2"]  # triangle
    assert not obs.components(HOO, ((0, 1), (0, 2)))["HO2"]  # O-H-O
    bigger = obs.components((*HOO, H), CHAIN + ((2, 3),))
    assert not bigger["HO2"] and bigger["H2O2"] == ((0, 1, 2, 3),)


def test_single_frame() -> None:
    (s,) = obs.spells(HOO, [(0, CHAIN)], 0)
    assert s.start == 0 and s.stop == 1
    assert s.formation is None and s.loss is None
    assert not s.confirmed(0) and not s.returned and not s.switch
    assert obs.spells(HOO, [(0, OO)], 12) == []


def test_short_excursion() -> None:
    (s,) = obs.spells(HOO, [(0, OO), (18, CHAIN), (19, ((0, 1),))], 100)
    assert (s.ids, s.start, s.stop) == (HOO_ID, 18, 19)
    assert s.formation and s.formation.reaction == "H+O2->HO2"
    assert s.formation.before == (("H", (0,)), ("O2", (1, 2)))
    assert s.formation.after == (("HO2", HOO_ID),)
    assert s.formation.made == ((0, 1),) and s.formation.lost == ()
    assert s.loss and s.loss.reaction == "HO2->OH+O"
    assert s.loss.kind == "dissociation" and s.loss.lost == OO and not s.loss.made
    assert s.loss.before == (("HO2", HOO_ID),)
    assert s.loss.after == (("O", (2,)), ("OH", (0, 1)))
    assert s.confirmed(100) and not s.returned


def test_exchange_and_return() -> None:
    result = obs.spells(HOO, [(0, CHAIN), (1, FLIP), (4, CHAIN)], 4)
    assert len(result) == 3
    before, flip, back = result
    assert before.switch and flip.switch and not back.switch
    assert before.stop == flip.start == 1 and flip.stop == back.start == 4
    assert flip.ids == (0, 2, 1) and before.ids == back.ids == HOO_ID
    assert before.loss and before.loss == flip.formation
    assert before.loss.kind == "exchange" and before.loss.reaction == "HO2->HO2"
    assert before.returned and before.gap == back.previous_gap == 3
    assert not flip.returned and flip.gap is None and back.stop == 5


def test_gap_edges() -> None:
    a, b, c, d = obs.spells(
        HOO, [(0, CHAIN), (1, OO), (2, CHAIN), (5, OO), (69, CHAIN), (100, OO), (165, CHAIN)], 400
    )
    assert (a.gap, b.gap, c.gap, d.gap) == (1, 64, 65, None)
    assert (a.previous_gap, b.previous_gap, c.previous_gap, d.previous_gap) == (None, 1, 64, 65)
    assert a.returned and b.returned and not c.returned and not d.returned
    assert not b.confirmed(400) and c.confirmed(400) and not c.confirmed(400, 256)
    assert b.confirmed(400, 16) and not d.confirmed(400)


def test_quiet_tail() -> None:
    (s,) = obs.spells(HOO, [(0, CHAIN), (7, OO)], 71)
    assert not s.confirmed(70) and s.confirmed(71)
    assert not s.returned and not s.switch
    assert s.loss and s.loss.reaction == "HO2->H+O2"


def test_partner_and_unrelated_edit() -> None:
    sp = (*HOO, H, O, H)
    a, b = obs.spells(sp, [(0, CHAIN), (5, (*CHAIN, (4, 5))), (6, (*CHAIN, (2, 3))), (7, CHAIN)], 9)
    assert a.loss and a.loss.before == (("H", (3,)), ("HO2", HOO_ID))
    assert a.loss.reaction == "HO2+H->H2O2" and a.loss.after == (("H2O2", (0, 1, 2, 3)),)
    assert a.loss.made == ((2, 3),) and not a.loss.lost
    assert b.formation and b.formation.before == a.loss.after
    assert b.formation.after == a.loss.before and b.formation.reaction == "H2O2->HO2+H"
    assert (a.start, a.stop, b.start, b.stop) == (0, 6, 7, 10)
    assert a.gap == b.previous_gap == 1


def test_partner_history() -> None:
    # The unrelated edit at 5 changes the state of the future partner.
    (s,) = obs.spells((*HOO, H, O), [(0, CHAIN), (5, (*CHAIN, (3, 4))), (6, (*CHAIN, (0, 4)))], 9)
    assert s.loss and s.loss.before == (("HO2", HOO_ID), ("OH", (3, 4)))
    assert s.loss.after == (("H", (3,)), ("XH1O3/3", (0, 1, 2, 4)))
    assert s.loss.kind == "unresolved"


def test_disjoint_and_joint() -> None:
    sp = HOO + HOO
    both = (*CHAIN, (3, 4), (4, 5))
    first, second = obs.spells(sp, [(0, both), (1, ((1, 2), (3, 4)))], 1)
    assert first.loss and first.loss.reaction == "HO2->H+O2"
    assert second.loss and second.loss.reaction == "HO2->OH+O"
    assert first.loss.before == (("HO2", HOO_ID),) and second.loss.before == (("HO2", (3, 4, 5)),)
    first, second = obs.spells(sp, [(0, both), (1, (*both, (2, 5)))], 1)
    assert first.loss and first.loss == second.loss
    assert first.loss.before == (("HO2", HOO_ID), ("HO2", (3, 4, 5)))
    assert first.stop == second.stop == 1


def test_hydrogen_exchange() -> None:
    old, new = obs.spells((*HOO, H), [(0, CHAIN), (11, ((1, 3), (1, 2)))], 12)
    assert (old.ids, new.ids) == (HOO_ID, (3, 1, 2))
    assert old.stop == new.start == 11
    assert not old.returned and not old.switch
    assert old.loss and old.loss.reaction == "HO2+H->HO2+H"
    assert new.formation == old.loss


def test_reject_corruption() -> None:
    invalid: list[list[Sample]] = [
        [],
        [(1, CHAIN)],
        [(0, OO), (0, CHAIN)],
        [(0, CHAIN), (4, OO), (2, CHAIN)],
        [(0, CHAIN), (5, OO)],
        [(False, CHAIN)],
        [(0, (*CHAIN, (1, 0)))],
        [(0, ((1, 3),))],
        [(0, CHAIN), (1, ((1, 1),))],
    ]
    for rows in invalid:
        with pytest.raises(ValueError):
            obs.spells(HOO, rows, 4)


def test_all_four_atom_transitions() -> None:
    # Independent oracle: in HOOH a complete HOO leaves the other H isolated.
    choices = list(combinations(range(4), 2))
    graphs = [tuple(edge for i, edge in enumerate(choices) if bits & (1 << i)) for bits in range(64)]
    oracle = {tuple(sorted((tuple(sorted((h, m))), (1, 2)))): (h, m, 3 - m) for h in (0, 3) for m in (1, 2)}
    for a in graphs:
        for b in graphs:
            found = obs.spells((*HOO, H), [(0, a), (3, b)], 6)
            for t, g in ((0, a), (2, a), (3, b), (6, b)):
                assert [s.ids for s in found if s.start <= t < s.stop] == ([oracle[g]] if g in oracle else [])
