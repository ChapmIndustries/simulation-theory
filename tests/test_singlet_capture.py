"""RM-25. Independent rational tail, graph differences and native trajectories."""

from __future__ import annotations

import inspect
from dataclasses import replace
from fractions import Fraction
from itertools import combinations
from math import floor, isqrt
from pathlib import Path
from random import Random

import pytest

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_bend import Q, S, U, ZERO, State, Vector
from simtheory.contracts.reactive_md import spin as module
from simtheory.contracts.reactive_md.coordination import Graph
from simtheory.rm15_core import tables

LAW = md.SINGLET_CAPTURE
PARENT = md.SPIN_WEIGHTED


def _point(x: float, y: float = 0, z: float = 0) -> Vector:
    return sub.vector(*(qct.BOX // 2 + round(c * Q) for c in (x, y, z)))


def _path(r: float, oo: float = 1.375, oh: float = 0.97) -> State:
    x = (_point(-r), _point(oh + oo/2), _point(-oo/2), _point(oo/2))
    return State(qct.BOX, qct.SP[3], x, (ZERO,) * 4)


def _overlap() -> State:
    # Both resident OH switches, OO and radial taper are all fractional.
    x = (_point(-3.68, 0.26, 0.12), _point(0.08, 1.14, -0.11), _point(-0.89), _point(0.89))
    return State(qct.BOX, qct.SP[3], x, (ZERO,) * 4)


def _pairs(frame: State) -> Graph:
    half = frame.box // 2
    pairs: Graph = {}
    for i, j in combinations(range(4), 2):
        pairs[i, j] = sub.vector(*((a-c+half) % frame.box - half for a, c in zip(frame.x[i], frame.x[j], strict=True)))
    return pairs


def _tail(pairs: Graph) -> int:
    # All six minimum images, no production stencil, taper or rounding functions.
    def mul(a: int, c: int) -> int:
        return round(Fraction(a * c, U))

    def fade(squared: int, low: int, high: int, divisor: int = 1) -> int:
        r = isqrt(squared * S**2 // (divisor * Q)**2)
        t = Fraction(max(0, min(S, (100*r - low*S) // (high-low))), S)
        drop = (10*t**3 - 15*t**4 + 6*t**5) * S
        return round(Fraction((S - floor(drop)) * U, S))

    def gate(i: int, j: int, low: int, high: int) -> int:
        return fade(sum(u*u for u in pairs[i, j]), low, high)

    if any(sum(u*u for u in pairs[0, j]) > (5*Q+1)**2 for j in (2, 3)):
        return 0
    if sum((x-y)**2 for x, y in zip(pairs[0, 2], pairs[0, 3], strict=True)) > (2*Q+2)**2:
        return 0
    sq = sum((x+y)**2 for x, y in zip(pairs[0, 2], pairs[0, 3], strict=True))
    q = round(Fraction(sq * U, (8*Q)**2))
    sixth = mul(q, mul(q, q))
    radial = round(Fraction(round(Fraction(147*U, 10)) * U, 4**6 * sixth + 2**6 * U))
    both_absent = mul(U - gate(1, 2, 125, 168), U - gate(1, 3, 125, 168))
    connected = mul(U - both_absent, gate(2, 3, 160, 200))
    return -mul(radial, mul(connected, fade(sq, 350, 400, 2)))


def _oracle(frame: State) -> b.Evaluation:
    base = PARENT.forces(frame, 1)
    graph = _pairs(frame)
    impulse = [list(row) for row in base.kick]
    for (i, j), d in graph.items():
        for axis in range(3):
            for step in (-1, 1):
                shifted = graph.copy()
                shifted[i, j] = sub.vector(*(a + step * (k == axis) for k, a in enumerate(d)))
                contribution = -step * _tail(shifted)
                impulse[i][axis] += contribution
                impulse[j][axis] -= contribution
    return b.Evaluation(base.potential + _tail(graph), tuple(sub.vector(*v) for v in impulse), base.bonds)


def _check(frame: State) -> None:
    expected = _oracle(frame)
    assert LAW.potential(frame.species, LAW.edges(frame), 1) == expected.potential
    assert LAW.forces(frame, 1) == expected
    assert all(sum(row) == 0 for row in zip(*expected.kick, strict=True))
    for label in (0, 3):
        assert LAW.forces(frame, label) == PARENT.forces(frame, label)
        assert LAW.potential(frame.species, LAW.edges(frame), label) == PARENT.forces(frame, label).potential


def test_capture_graph() -> None:
    for frame in (_overlap(), _path(0), _path(1.8), _path(2.95), _path(3.71), _path(4.5), _path(8)):
        _check(frame)
    separated = _path(3.125)
    baseline = PARENT.forces(separated, 1)
    active = LAW.forces(separated, 1)
    assert active.potential < baseline.potential
    assert active.kick[0][0] > 0 and baseline.kick[0] == ZERO
    for absent in (_path(3, oo=2.05), _path(3, oh=1.72), _path(4)):
        assert LAW.forces(absent, 1) == PARENT.forces(absent, 1)


def test_capture_symmetry_and_seams() -> None:
    for frame in (_overlap(), _path(3.34)):
        order = (0, 1, 3, 2)
        swap = replace(frame, x=tuple(frame.x[i] for i in order))
        before, after = LAW.forces(frame, 1), LAW.forces(swap, 1)
        assert after.potential == before.potential
        assert after.kick == tuple(before.kick[i] for i in order)
        box = 64 * Q
        seam = replace(frame, box=box, x=tuple(sub.vector(*(v % box for v in p)) for p in frame.x))
        assert LAW.forces(seam, 1) == before
        _check(seam)


def test_capture_roles() -> None:
    frame = _path(3)
    spectator = State(qct.BOX, qct.SP[2], frame.x[1:], frame.p[1:])
    assert LAW.forces(spectator) == md.TRANSFER.forces(spectator)
    with pytest.raises(ValueError):
        LAW.forces(spectator, 1)
    for label in (True, -1, 2, 4):
        with pytest.raises(ValueError):
            LAW.forces(frame, label)


def test_capture_width_and_opposite_image() -> None:
    # The two O sites are close through the seam but their near images
    # as seen from the incoming H are opposite. Their midpoint is a ghost.
    box = 11*Q
    x = tuple((round(c*Q) % box, 0, 0) for c in (0, 3.63, 4.6, -4.6))
    fixture = State(box, qct.SP[3], x, (ZERO,) * 4)
    assert LAW.forces(fixture, 1) == PARENT.forces(fixture, 1)
    _check(fixture)
    with pytest.raises(ValueError):
        LAW.forces(replace(fixture, box=box-2), 1)


def test_capture_switches_native() -> None:
    native = pytest.importorskip("experiments._qct")
    frames = [_overlap(), _path(0), _path(1.85), _path(2.95), _path(4.5), _path(23)]
    for h in (-2, -1, 0, 1, 2):
        dx = h / Q
        frames.extend(_path(r + dx) for r in (3.5, 4))
        frames.extend(_path(2.83, oo + dx) for oo in (1.6, 2))
        frames.extend(_path(2.91, oh=oh + dx) for oh in (1.25, 1.68))
    rng = Random(252026)
    for _ in range(32):
        ref = _overlap()
        pts = tuple(sub.vector(*(v + rng.randint(-Q//4, Q//4) for v in row)) for row in ref.x)
        frames.append(replace(ref, x=pts))
    for frame in frames:
        _check(frame)
        for label in (0, 1, 3):
            observed = native.run(17, 3, frame.x, frame.p, -1, 4, 5, tables(), 0, label)
            assert observed == LAW.forces(frame, label).kick


def test_capture_precontact_native() -> None:
    native = pytest.importorskip("experiments._qct")
    # A prepared approach with four steps in the tail before the short-range clock.
    frame = _path(2.78)
    p = ((128*b.MASS[0]*round(.025*Q), 0, 0), ZERO, ZERO, ZERO)
    frame = replace(frame, p=p)
    for label in (1, 3):
        args = (17, 3, frame.x, frame.p)
        early, late = native.run(*args, -3, 4, 7, tables(), 20, label)
        assert 0 < early[2] == late[2] < 10
        assert (early[0], late[0]) == (early[2]+7, late[2]+20)
        cycle = sub.Subcycle(8, frame)
        for tick in range(1, late[0]+1):
            cycle, _ = cycle._advance(LAW.forces(cycle.frame, label))
            if tick == early[0]:
                assert early[-2:] == (cycle.frame.x, cycle.frame.p)
        assert late[-2:] == (cycle.frame.x, cycle.frame.p)
        assert native.run(*args, late[0], 4, 7, tables(), 0, label)[-2:] == late[-2:]
    with pytest.raises(ValueError):
        native.run(17, 3, frame.x, frame.p, -3, 4, 7, tables(), 20, 0)


def test_capture_spectator_native() -> None:
    native = pytest.importorskip("experiments._qct")
    st = _path(3.125)
    args = (2, st.x[1:], st.p[1:], -1, 4, 7, tables(), 0)
    assert native.run(17, *args, 0) == native.run(14, *args, 0)
    for multiplicity in (1, 3):
        with pytest.raises(ValueError):
            native.run(17, *args, multiplicity)


def _challenge() -> None:
    for frame in (_overlap(), _path(3.13), _path(1.74)):
        _check(frame)


_MUTANTS = (
    ("oo_start", "_tail", "160, 200", "150, 200"),
    ("oo_end", "_tail", "160, 200", "160, 190"),
    ("resident_start", "_tail", "125, 168", "120, 168"),
    ("resident_end", "_tail", "125, 168", "125, 161"),
    ("radial_start", "_tail", "350, 400", "340, 400"),
    ("radial_end", "_tail", "350, 400", "350, 390"),
    ("coefficient", "_tail", "_at(147, 10)", "_at(146, 10)"),
    ("cap", "_tail", "64 * b.U", "32 * b.U"),
    ("power", "_tail", "_mul(_mul(u, u), u)", "_mul(u, u)"),
    ("normalization", "_tail", "2048", "2049"),
    ("midpoint", "_tail", "x + y for", "2 * x for"),
    ("lose_resident_2", "_tail", "b.U - arm(2)", "b.U"),
    ("lose_resident_3", "_tail", "b.U - arm(3)", "b.U"),
    ("repulsive", "_tail", "return -_mul", "return _mul"),
    ("triplet", "capture_forces", "spin != 1", "spin != 3"),
    ("drop_edge", "capture_forces", "in TAIL_EDGES:", "in TAIL_EDGES[1:]:"),
    ("one_sided", "capture_forces", "_change(d, k, -1)", "d"),
    ("lost_reaction", "capture_forces", "kick[j][k] -= diff", "kick[j][k] -= 0"),
    ("reverse_kick", "capture_forces", "kick[i][k] += diff", "kick[i][k] -= diff"),
    ("no_energy", "capture_forces", "base.potential + _tail(edges)", "base.potential"),
)


@pytest.mark.parametrize("name,fn,old,new", _MUTANTS, ids=[m[0] for m in _MUTANTS])
def test_capture_mutant(name: str, fn: str, old: str, new: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Require a baseline pass, one production substitution, then an assertion failure."""
    _challenge()
    source = inspect.getsource(getattr(module, fn))
    assert source.count(old) == 1
    scope = dict(vars(module))
    exec(compile(source.replace(old, new), name, "exec"), scope)
    # The public law binds its force evaluator as a static method.
    if fn == "capture_forces":
        monkeypatch.setattr(type(LAW), "forces", staticmethod(scope[fn]))
    else:
        monkeypatch.setattr(module, fn, scope[fn])
    with pytest.raises(AssertionError):
        _challenge()


def test_capture_receipts_and_band() -> None:
    from simtheory.rm15_core import force

    assert (LAW.ID, LAW.RULESET, LAW.DOMAIN) == (17, 0x434D0010, b"st-chem-v16")
    for code in (1, 3):
        seed = next(i for i in range(100) if LAW.draw(i, 9) == code)
        s = _path(3.125)
        a = LAW.start(s, Fraction(1, 10), seed, 9)
        assert a.spin == PARENT.draw(seed, 9) == code and a.contact == 0
        r = LAW.audit_block(a)
        assert r.state.spin == code and (r.ruleset, r.domain) == (LAW.RULESET, LAW.DOMAIN)
        assert r.state.boundary.cycle.frame.momentum() == s.momentum()
        assert LAW.verify(a, r) == LAW.apply_block(a) == r.state
        assert LAW.undo(r) == a and LAW.undo(LAW.audit_block(r.state)) == r.state
        assert r.energies[0] == a.boundary.reference
        assert all(type(v) is int for v in r.energies + r.bounds)
        with pytest.raises(ValueError):
            replace(a, spin=4-code)
        with pytest.raises(ValueError):
            replace(a, contact=-1, spin=0)
        with pytest.raises(ValueError):
            LAW.audit_block(LAW.start(s, 0, seed, 9))
        with pytest.raises(ValueError):
            force(17, s)
        for bad in (replace(r, energies=(r.energies[0]+1, *r.energies[1:])), replace(r, parent="0"*64),
                    replace(r, bounds=(False, *r.bounds[1:])), replace(r, counts=(1,)*4)):
            with pytest.raises(ValueError):
                LAW.verify(a, bad)
        prev = PARENT.start(s, Fraction(1, 10), seed, 9)
        with pytest.raises(ValueError):
            PARENT.verify(prev, r)
        with pytest.raises(ValueError):
            LAW.verify(a, PARENT.audit_block(prev))

    other = State(qct.BOX, qct.SP[2], s.x[1:], s.p[1:])
    x = LAW.start(other, Fraction(1, 10), 5)
    y = PARENT.start(other, Fraction(1, 10), 5)
    assert x.spin == 0 and x.contact == -1 and x.boundary == y.boundary
    assert x.root() != y.root() and LAW.audit_block(x).root() != PARENT.audit_block(y).root()


def test_capture_gates() -> None:
    from experiments.rm15_score import gate25, langevin25

    assert gate25(140, 50) == (False, True)
    assert gate25(141, 50) == gate25(1267, 200) == (True, True)
    assert gate25(1268, 200) == (False, True)
    assert gate25(243, 125) == gate25(972, 125) == (True, True)
    assert gate25(242, 125) == gate25(973, 125) == gate25(200, 0) == (True, False)
    with pytest.raises(ValueError):
        gate25(3300, 1)
    assert langevin25(0.125) == pytest.approx(2*langevin25(1))
    with pytest.raises(ValueError):
        langevin25(-1)


def test_capture_join() -> None:
    from experiments.rm15_score import join25

    singlet = ["17", "3", "0", "2000", "2120261233000000", "a"*64, "2.85", "0.23"]
    triplet = ["17", "3", "1", "2000", "2120261233000001", "b"*64, "3.14", "0.24"]
    miss = ["1008", "1", "-1", "-1", "-1", "-1", "8320", "0", "0", "0"]
    a = ["14", *singlet[1:], *miss]
    c = ["14", *triplet[1:], *miss]
    fresh = [*singlet, *miss[:-2], "1", "0"]
    reused = [*triplet, "same_triplet"]
    assert join25(fresh, a, 0).spin == 1 and join25(reused, c, 1).spin == 3
    for bad in ([*singlet, "same_triplet"], [*fresh[:-2], "3", "0"], [*fresh[:-1], "nan"],
                [*singlet, "301750", "3", *fresh[10:]], [*fresh[:5], "b"*64, *fresh[6:]]):
        with pytest.raises(ValueError):
            join25(bad, a, 0)
    with pytest.raises(ValueError):
        join25([*triplet, *miss[:-2], "3", "0"], c, 1)


def test_capture_frozen_plan(tmp_path: Path) -> None:
    import hashlib

    from experiments.reactive_md_rm15 import REG25, campaign25

    pin = Path("runs/2026-12-30_rm25_REGISTRATION.md").read_bytes()
    assert hashlib.sha256(pin).hexdigest() == REG25
    other = tmp_path / "other.md"
    other.write_bytes(pin + b"\n")
    with pytest.raises(ValueError):
        campaign25(other, tmp_path / "should_not_exist.tsv", 1)
    assert not (tmp_path / "should_not_exist.tsv").exists()
