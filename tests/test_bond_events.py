"""Endpoint graph tests. Mutants run against the same checks as the clean source."""

from __future__ import annotations

from collections.abc import Callable
from inspect import getsource
from types import ModuleType

import pytest

from simtheory import bond_events as events
from simtheory.contracts.reactive_bend import H, O


def abstraction(m: ModuleType) -> None:
    start = [(0, 1), (2, 3)]
    end = [(2, 1), (2, 3)]
    sp = (H, H, O, H)
    result = m.classify(sp, start, end)
    assert len(result) == 1
    e = result[0]
    assert e.ids == (0, 1, 2, 3)
    assert e.lost == ((0, 1),) and e.made == ((1, 2),)
    assert e.kind == "transfer" and e.reaction == "H2+OH->H2O+H"
    assert e.delta == (1, 0, -1, 0, -1, 1, 0, 0, 0, 0)
    rev = m.classify(sp, end, start)[0]
    assert rev.reaction == "H2O+H->H2+OH" and rev.delta == tuple(-k for k in e.delta)


def branching(m: ModuleType) -> None:
    e = m.classify((O, O, H), [(0, 1)], [(1, 2)])[0]
    assert (e.kind, e.reaction) == ("transfer", "H+O2->OH+O")
    f = m.classify((H, H, O), [(0, 1)], [(1, 2)])[0]
    assert (f.kind, f.reaction) == ("transfer", "O+H2->OH+H")


def peroxide(m: ModuleType) -> None:
    sp = (H, O, O, H)
    a = [(1, 2)]
    b = [*a, (1, 0)]
    c = [*b, (2, 3)]
    d = [(0, 1), (2, 3)]
    e = m.classify(sp, a, b)[0]
    assert e.ids == (0, 1, 2)
    assert (e.kind, e.reaction) == ("association", "H+O2->HO2")
    assert m.classify(sp, b, c)[0].reaction == "HO2+H->H2O2"
    f = m.classify(sp, c, d)[0]
    assert (f.kind, f.reaction) == ("dissociation", "H2O2->OH+OH")


def hydroperoxyl(m: ModuleType) -> None:
    e = m.classify((H, O, O, O, H), [(0, 1), (1, 2), (3, 4)], [(0, 3), (1, 2), (3, 4)])[0]
    assert (e.kind, e.reaction) == ("transfer", "HO2+OH->H2O+O2")
    assert e.delta == (0, 0, 0, 1, -1, 1, -1, 0, 0, 0)


def independent(m: ModuleType) -> None:
    sp = (H, O, H, H, H, O, O)
    old = [(1, 2), (5, 6), (0, 1)]
    new = [(1, 0), (4, 3), (5, 6)]
    changes = m.classify(sp, old, new)
    assert len(changes) == 2
    a, b = changes
    assert a.ids == (0, 1, 2) and b.ids == (3, 4)
    assert (a.reaction, b.reaction) == ("H2O->OH+H", "H+H->H2")
    assert a.lost == ((1, 2),) and b.made == ((3, 4),)
    assert not a.made and not b.lost


def geometry(m: ModuleType) -> None:
    for new in ([(0, 1), (0, 2)], [(0, 1), (1, 2), (0, 2)]):
        e = m.classify((H, O, H), [(0, 1)], new)[0]
        assert e.kind == "unresolved" and e.right[0].startswith("XH2O1/")
        assert e.delta[-2:] == (2, 1)


def exchange(m: ModuleType) -> None:
    e = m.classify((H, O, O), [(0, 1), (1, 2)], [(0, 2), (1, 2)])[0]
    assert (e.kind, e.reaction) == ("exchange", "HO2->HO2")
    assert e.delta == (0,) * 10


def disjoint(m: ModuleType) -> None:
    changed = m.classify((H, O, O, H), [(0, 1), (1, 2)], [(1, 2), (2, 3)])
    assert len(changed) == 1
    assert changed[0].kind == "unresolved"
    assert changed[0].reaction == "HO2+H->HO2+H"


def multistep(m: ModuleType) -> None:
    e = m.classify((H, H, O, H), [(0, 1), (2, 3)], [(0, 2), (1, 2)])[0]
    assert e.reaction == "H2+OH->H2O+H" and e.kind == "unresolved"
    assert len(e.lost) == len(e.made) == 2


def canonical(m: ModuleType) -> None:
    assert not m.classify((H, O, O), [(2, 1)], [(1, 2)])
    assert m.edges_text(()) == "."
    assert m.edges_text(((0, 3), (1, 4))) == "0-3,1-4"


def invalid(m: ModuleType) -> None:
    for bad in ([(0, 0)], [(-1, 0)], [(0, 2)], [(True, 0)], [(0, 1), (1, 0)]):
        try:
            m.classify((H, O), bad, bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted invalid graph {bad}")
    for sp in ((H, 2), (False, O)):
        try:
            m.classify(sp, [], [])
        except ValueError:
            continue
        raise AssertionError(f"accepted invalid species {sp}")


Check = Callable[[ModuleType], None]
CHECKS = [
    abstraction,
    branching,
    peroxide,
    hydroperoxyl,
    independent,
    geometry,
    exchange,
    disjoint,
    multistep,
    canonical,
    invalid,
]


@pytest.mark.parametrize("check", CHECKS, ids=lambda f: f.__name__)
def test_clean(check: Check) -> None:
    check(events)


# Replace one unique source site per trial. Only an assertion from the named
# behavioral check counts. An import failure or unexpected exception fails the test.
MUTANTS: dict[str, tuple[str, str, Check]] = {
    "reverse_delta": ("v - u for", "u - v for", abstraction),
    "drop_gains": ("old - new, new - old", "old - new, set()", abstraction),
    "drop_losses": ("old - new, new - old", "set(), new - old", abstraction),
    "split_survivors": ("_adj(old | new)", "_adj(old ^ new)", disjoint),
    "merge_unrelated": ("group = _walk(min(active), union)", "group = set(range(len(sp)))", independent),
    "omit_spectator_bond": ("_adj(old), _adj(new)", "_adj(removed), _adj(added)", hydroperoxyl),
    "invert_direction": ('+ "->" +', '+ "<-" +', branching),
    "transfer_as_exchange": ('return "transfer"', 'return "exchange"', abstraction),
    "ignore_exchange": ('return "exchange"', 'return "unresolved"', exchange),
    "claim_disjoint_transfer": ("and set(lost[0]).intersection(made[0])", "", disjoint),
    "claim_multi_transfer": ("len(lost) == len(made) == 1", "len(lost) == len(made) >= 1", multistep),
    "alias_residual": ('term.startswith("X")', 'term.startswith("Y")', geometry),
    "wrong_association": ('return "association"', 'return "dissociation"', peroxide),
    "wrong_dissociation": ('return "dissociation"', 'return "association"', peroxide),
    "duplicate_ok": ("if edge in result:", "if False:", invalid),
    "self_ok": ("or i == j:", ":", invalid),
    "bool_vertex_ok": ("type(i) is not int or ", "", invalid),
    "bool_element_ok": ("type(el) is not int or ", "", invalid),
}


@pytest.mark.parametrize("name", MUTANTS)
def test_kill(name: str) -> None:
    before, after, check = MUTANTS[name]
    source = getsource(events)
    assert source.count(before) == 1
    mutant = ModuleType(events.__name__)
    exec(compile(source.replace(before, after), name, "exec"), mutant.__dict__)
    check(events)
    with pytest.raises(AssertionError):
        check(mutant)
