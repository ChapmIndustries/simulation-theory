"""QC, ReactiveMD v0.5. Behavioural tests also run unchanged on single mutants."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from hashlib import blake2b
from itertools import combinations, permutations, product
from math import isqrt
from typing import Any

import pytest

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_water5 as w
from simtheory.contracts.reactive_bend import H, O, Q, S, U, ZERO, Vector

SYMMETRIC = ((8*Q,)*3, (36878360119, 37612583419, 8*Q), (36878360119, 31106893317, 8*Q))
JET = (-365836762090026428073502774631, -47475589129237453039135810229,
       4183844844943502133842993783200)


def sample(species: tuple[int, ...], *coords: Vector) -> w.State:
    # Integers in hundredths of an Å. Include periodic seams and distant cells.
    box = 56*Q
    pos = tuple((b.nearest(x*Q, 100) % box, b.nearest(y*Q, 100) % box,
                 b.nearest(z*Q, 100) % box) for x, y, z in coords)
    return w.State(box, species, pos, (ZERO,)*len(species))


def graph(s: w.State) -> w.Graph:
    edges: w.Graph = {}
    for i, j in combinations(range(len(s.x)), 2):
        v = [a-c for a, c in zip(s.x[i], s.x[j])]
        x, y, z = [t + s.box if 2*t < -s.box else t - s.box if 2*t >= s.box else t for t in v]
        edges[i, j] = (x, y, z)
    return edges


def oracle(s: w.State) -> b.Evaluation:
    # Entire independent-edge energy, including zero edges. No star impulse logic.
    edges = graph(s)
    kick = [[0, 0, 0] for _ in s.x]
    for (i, j), d in edges.items():
        for axis, sign in product(range(3), (-1, 1)):
            a = list(d)
            a[axis] += sign
            shifted = {**edges, (i, j): (a[0], a[1], a[2])}
            pe = w.potential(s.species, shifted)
            kick[i][axis] -= sign*pe
            kick[j][axis] += sign*pe
    bonds = b.evaluate(s.species, edges).bonds
    return b.Evaluation(w.potential(s.species, edges), tuple((x, y, z) for x, y, z in kick), bonds)


def test_worked_example() -> None:
    s = w.State(16*Q, (O, H, H), SYMMETRIC, (ZERO,)*3)
    f = s.forces()
    assert f.potential == -5814874900635093409
    assert f.kick == ((2, 0, 0), (-1, 0, 0), (-1, 0, 0))
    assert f.bonds == ((0, 1), (0, 2))
    assert s.root().hex() == "ac23fb068d9fc5ccedb4c635b9bd7004cc16cdeb160238b32bfb53f6fdca9298"
    assert s.step().x == s.x and s.step().p == f.kick and s.step().unstep() == s


def test_jet_and_stretches() -> None:
    assert w.reference_jet() == JET
    for x in (0, 17, 71, 92, 95, 97, 126, 165, 180):
        a = (x*Q//100, -Q//11, Q//12)
        d = isqrt(sum(t*t for t in a) << 128) - round(Fraction(95785*S, 100000))
        dr = Fraction(d, S)
        expected = round(d / (1 + (dr*25/6)**2))
        assert w._stretch(a) == expected
        assert abs(expected) <= (3*S+24)//25


def rational_pair(a: Vector, c: Vector, wa: int, wc: int, rest: int) -> int:
    """Fraction oracle, independent scaling, sign, cross multiplicity and subtraction."""
    def coefficient(milli: int) -> Fraction:
        return Fraction(round(Fraction(milli*10**7*S, 1602176634)), S)

    x, y = Fraction(w._stretch(a), S), Fraction(w._stretch(c), S)
    r = (95785*Q)**2 // 10**10
    cosine = (4*r*sum(i*j for i, j in zip(a, c))*S //
              ((sum(i*i for i in a)+r)*(sum(j*j for j in c)+r)))
    target = -(25038*S//100000)
    z = Fraction(round(Fraction((target-cosine)*S, isqrt(S*S-target**2))), S)
    v, dv, ddv = (Fraction(i, S) for i in JET)
    delta = (-Fraction(round(Fraction(100872*S, 10000)), S) - 2*v - dv*(x+y)
             + (coefficient(8460) - ddv)*(x*x+y*y)/2 + coefficient(-103)*x*y
             + coefficient(703)*z*z/2 + coefficient(258)*(x+y)*z)
    return round(delta*U*Fraction(wa*wc*rest, S**3)) - round(Fraction(b.angle(a, c, wa, wc)*rest, S))


def test_fraction_oracle() -> None:
    for a, c in [((Q, 0, 0), (0, -Q, 0)), ((Q//3, -Q, 5), (Q//2, Q, 41)), (ZERO, ZERO)]:
        for wa, wc, rest in [(S, S, S), (S//9, S//2, S//5), (S//2, S, S), (0, S, S), (S, S, 0)]:
            expect = rational_pair(a, c, wa, wc, rest)
            assert w._pair(a, c, wa, wc, rest) == expect
            assert w._pair(c, a, wc, wa, rest) == expect


def test_all_edge_stencils() -> None:
    for s in (
        sample((O, H, H), ZERO, (100, 0, 0), (0, -100, 0)),
        sample((H, O, H), (2, 13, 0), (2, 14, 0), (-35, 149, 32)),
        sample((O, O, H, H), (0, 0, 0), (176, 0, 0), (86, 37, 2), (83, -91, 7)),
        sample((O, H, H, H), ZERO, (90, 10, 0), (-70, 68, -3), (0, 0, 153)),
        sample((H, H, O, H), (102, 0, 13), (0, -147, 0), ZERO, (-142, 21, 15)),
        sample((O, H, H, O), ZERO, ZERO, (0, 140, 0), (0, 0, -180)),
    ):
        got = s.forces()
        assert got == oracle(s)
        assert tuple(map(sum, zip(*got.kick))) == ZERO


def test_oo_gate_impulse_and_saturation() -> None:
    for element, near, mid, far in ((O, 150, 180, 205), (H, 121, 155, 185)):
        for distance in (near, mid, far):
            s = sample((O, H, H, element), ZERO, (97, 0, 0), (-17, 94, 0), (0, 0, distance))
            ref = b.local_evaluation(s.box, s.species, s.x)
            trial = s.forces()
            if distance == near:
                assert trial == ref
            elif distance == mid:
                assert trial.kick[3][2] != ref.kick[3][2]
                assert trial == oracle(s)
            else:
                assert trial.kick[3] == ref.kick[3] == ZERO
                assert trial.potential < ref.potential


def test_two_blockers_and_mapping_order() -> None:
    star = {0: (Q, 0, 0), 1: (0, Q, 0), 2: (0, 0, 7*Q//4), 3: (0, 0, -9*Q//5)}
    f = b.radial(2, b.dot(star[2], star[2]))[2]
    g = b.radial(2, b.dot(star[3], star[3]))[2]
    rest = (S-f)*(S-g)//S
    assert 0 < rest < S
    expect = rational_pair(star[0], star[1], S, S, rest)
    for ids in permutations(star):
        assert w.star_energy((H, H, O, O), {i: star[i] for i in ids}) == expect


def test_deletion_and_endpoints() -> None:
    # Atomic channels. The OH pair is retained exactly after the other arm leaves.
    for v in (180, 181, 205, 400):
        s = sample((H, O, H), (-99, 6, 0), ZERO, (v, 0, 0))
        assert s.forces() == b.local_evaluation(s.box, s.species, s.x)
    atoms = sample((O, H, H), ZERO, (-400, 0, 0), (400, 0, 0))
    assert atoms.forces() == b.Evaluation(0, (ZERO,)*3, ())
    for k in (130, 180):
        for off in (-1, 0, 1):
            a = (b.nearest(k*Q, 100)+off, 0, 0)
            s = w.State(16*Q, (O, H, H), (ZERO, a, (0, Q, 0)), (ZERO,)*3)
            assert s.forces() == oracle(s)


def test_diatomics_unchanged() -> None:
    for pair in product((H, O), repeat=2):
        for r in (0, 35, 74, 96, 110, 120, 130, 149, 160, 170, 180, 200, 220):
            s = sample(pair, ZERO, (-r, 0, 0))
            assert s.forces() == b.local_evaluation(s.box, s.species, s.x)
            assert w.potential(s.species, graph(s)) == b.potential(s.species, graph(s))


def test_halo_and_remote_cell() -> None:
    s = sample((O, H, H, O, H, H, H), (699, 700, 0), (750, 780, 0), (750, 620, 0),
               (2300, 2000, 1000), (2400, 2000, 1000), (2300, 2100, 1000), (697, 700, -154))
    assert s.forces() == oracle(s)
    remote = replace(s, x=(*s.x[:3], (25*Q, 21*Q, 10*Q), *s.x[4:]))
    assert s.forces().kick[:3] == remote.forces().kick[:3]
    assert s.forces().kick[-1] == remote.forces().kick[-1]
    assert s.forces().potential != remote.forces().potential


def test_relabel_and_reflect() -> None:
    s = sample((H, O, H), (64, 72, -9), ZERO, (88, -102, 21))
    f = s.forces()
    for order in permutations((0, 1, 2)):
        pos = tuple(s.x[i] for i in order)
        t = replace(s, species=tuple(s.species[i] for i in order), x=pos)
        assert t.forces().potential == f.potential
        assert t.forces().kick == tuple(f.kick[i] for i in order)
    t = replace(s, x=tuple(((-z) % s.box, x, y) for x, y, z in s.x))
    assert t.forces().potential == f.potential
    assert t.forces().kick == tuple((-z, x, y) for x, y, z in f.kick)


def test_block_inverse_bound_and_root() -> None:
    start = sample((O, H, H), ZERO, (58, 76, -1), (59, -75, 1))
    old = b.State(start.box, start.species, start.x, start.p)
    expect = blake2b((0x434D0005).to_bytes(8, "little") + old.root(),
                     digest_size=32, person=b"st-chem-water5").digest()
    assert start.root() == expect != old.root()
    s, f = start, start.forces()
    ref = last = start.energy(f)
    assert isinstance(ref, Fraction)
    for _ in range(16):
        t = s.step()
        assert type(t) is w.State and t.tick == s.tick+1
        assert t.p == b.plus(s.p, f.kick) and t.x == b.move(s.x, t.p, s.species, s.box, 1)
        g = t.forces()
        e = t.energy(g)
        assert abs(e-last) <= b.error_bound(t.species, t.p, f, g)
        assert t.momentum() == ZERO and t.unstep() == s
        s, f, last = t, g, e
    assert w.apply_block(start, 16, ref, Fraction(1, 10000)) == s
    with pytest.raises(ValueError, match="energy band"):
        w.apply_block(start, 1, ref, 0)
    assert start.root() == expect


def test_invalid_input_and_ruleset() -> None:
    s = sample((H,), ZERO)
    legacy: Any = b.State(s.box, s.species, s.x, s.p)
    malformed: Any = ((1.0, 1, 1),)
    inexact: Any = 0.1
    with pytest.raises(TypeError, match="water5"):
        w.apply_block(legacy, 0, 0, 0)
    with pytest.raises(ValueError):
        replace(s, p=malformed)
    with pytest.raises(ValueError):
        replace(s, species=(False,))
    with pytest.raises(ValueError):
        replace(s, p=((1032*(Q+1), 0, 0),)).step()
    with pytest.raises(ValueError):
        s.unstep()
    with pytest.raises(ValueError):
        w.apply_block(s, 1, 0, inexact)
