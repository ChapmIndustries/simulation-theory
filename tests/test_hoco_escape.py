"""Native-free checks of law 26 against the registered correction on top of law 20."""
from __future__ import annotations

import math
from dataclasses import replace
from fractions import Fraction

import pytest

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon as c
from simtheory.contracts.reactive_md.hoco_escape import EscapeFrame, EscapeReceipt
from simtheory.contracts.reactive_md.hoco_path import PathFrame

Q, F = 1 << 32, 1 << 40
BOX = 112*Q
TRANS = (1.17630346, 1.33927676, .96068227, 127.09441841, 107.82710893, 180.)
CIS = (1.18149153, 1.32640570, .97020803, 130.28467334, 108.10036500, 0.)


def _cluster(r: float, s: float, h: float, alpha: float = 130, beta: float = 110,
             phi: float = 167) -> EscapeFrame:
    a, d, p = map(math.radians, (alpha, beta, phi))
    points = ((0., 0., 0.), (r*math.cos(a), r*math.sin(a), 0.), (s, 0., 0.),
              (s-h*math.cos(d), h*math.sin(d)*math.cos(p), h*math.sin(d)*math.sin(p)))
    # Intentionally put the quartet across the seam in a many-cell box.
    pos = tuple(sub.vector(*(round(z*Q) % BOX for z in row)) for row in points)
    return EscapeFrame(BOX, (c.C, b.O, b.O, b.H), pos, (b.ZERO,)*4)


def _old(f: EscapeFrame) -> PathFrame:
    return PathFrame(f.box, f.species, f.x, f.p)


def _shift(f: EscapeFrame) -> int:
    """Independent scalar oracle in Q59, using Fraction for all ties."""
    def mul(x: int, y: int) -> int:
        return round(Fraction(x*y, F))

    def smooth(x: int, lo: int, hi: int) -> int:
        a, z = (round(Fraction(v*F, 100)) for v in (lo, hi))
        t = round(Fraction((min(z, max(x, a))-a)*F, z-a))
        return mul(mul(t, t), 3*F-2*t)

    lengths: list[int] = []
    for i, j in ((0, 1), (0, 2), (2, 3), (0, 3), (1, 2), (1, 3)):
        diff = [(x-y+BOX//2) % BOX - BOX//2 for x, y in zip(f.x[i], f.x[j], strict=True)]
        lengths.append(math.isqrt(sum(u*u for u in diff)) << 8)
    lift = round(Fraction(19883395*F, 10**8))
    value = lift-mul(lift+round(Fraction(15*F, 100)), smooth(lengths[1], 138, 183))
    rises = ((80, 95), (85, 100), (55, 70), (128, 161), (158, 198), (133, 165))
    falls = ((142, 165), (192, 204), (100, 124))
    for i, length in enumerate(lengths):
        window = smooth(length, *rises[i])
        if i < 3 and window == F:
            window -= smooth(length, *falls[i])
        value = mul(value, window)
    return value << 19


@pytest.mark.parametrize("site,kcal", [(TRANS, -29.59), (CIS, -27.82)])
def test_equal_lift_and_unchanged_forces(site: tuple[float, ...], kcal: float) -> None:
    f = _cluster(*site)
    old, new = _old(f).forces(), f.forces()
    depth = (old.potential/b.U + 15.86602142)*96.48533212331
    assert math.isclose(depth, kcal*4.184, abs_tol=5e-6)
    assert math.isclose((new.potential/b.U+15.86602142)*96.48533212331,
                        (29.59+kcal)*4.184-104.62, abs_tol=5e-6)
    assert new.potential-old.potential == _shift(f) == round(Fraction(19883395*F, 10**8)) << 19
    assert new.kick == old.kick and new.bonds == old.bonds


def test_integer_pulse_in_opening() -> None:
    """Only the s derivative is active. Resolve the pulse in three dimensions."""
    # C–O(H) points along (3, 4, 12)/13. All six windows are on their plateaux.
    arm = sub.vector(*(round(Fraction(1605*v*Q, 13000)) for v in (3, 4, 12)))
    x = (b.ZERO, (BOX-round(1.18*Q), 0, 0), arm, (arm[0], arm[1], arm[2]+round(.97*Q)))
    f = EscapeFrame(BOX, (c.C, b.O, b.O, b.H), x, (b.ZERO,)*4)
    r = math.isqrt(sum(v*v for v in x[2]))
    lo, hi = (round(Fraction(v*F, 100)) for v in (138, 183))
    t = round(Fraction(((r << 8)-lo)*F, hi-lo))
    ds = round(Fraction(6*t*(F-t), hi-lo))
    amplitude = round(Fraction(19883395*F, 10**8))+round(Fraction(15*F, 100))
    radial = round(Fraction(amplitude*ds, F))
    unit = [round(Fraction(v*F, r)) for v in x[2]]
    pulse = sub.vector(*(round(Fraction(round(Fraction(radial*u, F)), 4096)) for u in unit))
    delta = b.plus(f.forces().kick, _old(f).forces().kick, -1)
    assert delta == (sub.vector(*(-v for v in pulse)), b.ZERO, pulse, b.ZERO)


@pytest.mark.parametrize("site", [
    (1.12942951, 2.1297158, .96742378, 123.378632, 92.963726, 180.),
    (1.16518619, 1.20788115, 1.33120463, 156.956951, 115.078945, 0.),
    (.79, 1.32, .97), (1.18, .84, .97), (1.18, 1.37, .54),
    (1.66, 1.37, .97), (1.18, 2.041, .97), (1.18, 1.37, 1.241),
    (1.18, 1.3, .98, 130., 50.), (1.18, 1.3, .98, 58.),
    (1.18, 1.23, .97, 88., 90., 0.), (1.18, 2.7, .97),
])
def test_saddles_and_guards(site: tuple[float, ...]) -> None:
    f = _cluster(*site)
    assert _shift(f) == 0
    assert f.forces() == _old(f).forces()


@pytest.mark.parametrize("site", [
    (.88, 1.42, .97), (1.18, .93, .98, 148., 142.), (1.18, 1.54, .64),
    (1.18, 1.28, .97, 130., 82.), (1.2, 1.3, .98, 91.), (1.18, 1.5, .99, 88., 90., 0.),
    (1.51, 1.59, 1.11), (1.18, 1.87, .97), (1.18, 1.96, .97), (1.18, 2.02, 1.14),
    (1.18, 1.38, .97), (1.18, 1.83, .97), (1.18, 1.92, .97),
])
def test_scalar_gradient_permutation_and_seam(site: tuple[float, ...]) -> None:
    f = _cluster(*site)
    old, new = _old(f).forces(), f.forces()
    assert new.potential-old.potential == _shift(f) != 0
    assert new.bonds == old.bonds
    assert all(sum(j[k] for j in new.kick) == 0 for k in range(3))
    law = md.HOCO_ESCAPE
    assert law.potential(f.species, law.neighbours(f.box, f.x)) == new.potential
    for perm in ((0, 2, 1, 3), (3, 2, 0, 1)):
        g = replace(f, species=tuple(f.species[i] for i in perm), x=tuple(f.x[i] for i in perm))
        ev = g.forces()
        assert ev.potential == new.potential and ev.kick == tuple(new.kick[i] for i in perm)
    # Differentiate the scalar oracle alone to exclude errors from the base surface.
    for i in range(4):
        for k in range(3):
            slopes: list[float] = []
            for step in (2**18, 2**17):
                energies: list[int] = []
                for delta in (-step, step):
                    x = list(f.x)
                    x[i] = sub.vector(*((v+delta*(j == k)) % BOX for j, v in enumerate(x[i])))
                    energies.append(_shift(replace(f, x=tuple(x))))
                slopes.append((energies[0]-energies[1])*Q/(2*step*b.U))
            # Cancel the leading O(step) bias at the cubic joins.
            force = (new.kick[i][k]-old.kick[i][k])/2**28
            assert math.isclose(force, 2*slopes[1]-slopes[0], abs_tol=5e-5)


def test_domains_audit_and_disjoint_halos() -> None:
    f = _cluster(1.18, 1.53, 1.06)
    law = md.HOCO_ESCAPE
    assert (law.ID, law.RULESET, law.DOMAIN) == (26, 0x434D0019, b"st-chem-v25")
    assert f.identity == (law.DOMAIN, law.RULESET, law.ID)
    assert f.root() != _old(f).root() and f.step().undo() == f
    assert law.forces(f) == f.forces()
    state = law.genesis(f, Fraction(1, 100))
    receipt = law.audit_block(state)
    assert type(receipt) is EscapeReceipt
    assert (receipt.domain, receipt.ruleset) == (law.DOMAIN, law.RULESET)
    assert law.verify(state, receipt) == receipt.state == law.apply_block(state)
    assert law.undo(receipt) == state
    assert receipt.state.frame.momentum() == b.ZERO and receipt.counts == (8,)*4
    assert len(receipt.energies) == 9 and receipt.energies[0] == f.energy()*law.DEN
    with pytest.raises(ValueError):
        law.verify(state, replace(receipt, energies=(0,)*9))
    with pytest.raises(ValueError):
        md.HOCO_PATH.verify(state, receipt)
    with pytest.raises(ValueError):
        law.genesis(_old(f), 0)
    for invalid in ((False,), (-1,), (len(c.MASS),)):
        with pytest.raises(ValueError):
            law.potential(invalid, {})
    distant = tuple(sub.vector(*((z+50*Q) % BOX for z in row)) for row in f.x)
    pair = replace(f, x=f.x+distant, p=f.p*2, species=f.species*2)
    assert pair.forces().potential == 2*f.forces().potential
    assert pair.forces().kick == f.forces().kick*2
    inert = replace(f, species=(c.C, b.O, b.O, 2))
    assert inert.forces() == _old(inert).forces()
