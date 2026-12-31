"""Native-free checks of the two HOCO transition states, local forces and audit."""
from __future__ import annotations

import math
from dataclasses import replace
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from random import Random

import pytest

from experiments import carbon as ex
from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon as c
from simtheory.contracts.reactive_md import hoco_saddle as hs

Q = b.Q
TS1 = (1.12942951, 2.1297158, .96742378, 123.378632, 92.963726, 180.)
TS2 = (1.16518619, 1.20788115, 1.33120463, 156.956951, 115.078945, 0.)
NATIVE = pytest.mark.skipif(not Path(ex.__file__).with_name("_carbon_db.so").is_file(), reason="optional accelerator")


def cluster(r: float, s: float, h: float, a: float, d: float, phi: float, *, seam: bool = False) -> hs.HocoFrame:
    a, d, phi = map(math.radians, (a, d, phi))
    sites = ((0., 0., 0.), (r*math.cos(a), r*math.sin(a), 0.), (s, 0., 0.),
             (s-h*math.cos(d), h*math.sin(d)*math.cos(phi), h*math.sin(d)*math.sin(phi)))
    side = qct.BOX
    delta = 0 if seam else side//2
    pos = tuple(sub.vector(*((delta+round(z*Q)) % side for z in point)) for point in sites)
    return hs.HocoFrame(side, ex.SP, pos, (b.ZERO,)*4)


def electronic(f: c.Frame) -> float:
    return (f.forces().potential / b.U + 15.86602142)*96.48533212331/4.184


def old(f: c.Frame) -> c.Frame:
    return c.Frame(f.box, f.species, f.x, f.p, f.tick)


@pytest.mark.parametrize("site,target,legacy,j", [(TS1, -.58, .004495, 1), (TS2, 2.41, -6.0974863, 2)])
def test_published_points(site: tuple[float, ...], target: float, legacy: float, j: int) -> None:
    f = cluster(*site)
    assert electronic(f) == pytest.approx(target, abs=1e-6)
    assert electronic(old(f)) == pytest.approx(legacy, abs=1e-6)
    assert max(abs(z) for p in f.forces().kick for z in p) < 50
    for sign in (-1, 1):
        q = list(site)
        q[j] += sign * .02
        assert electronic(cluster(*q)) < target
        q = list(site)
        q[5] += sign * 8
        assert electronic(cluster(*q)) > target


@pytest.mark.parametrize("site", [
    (1.16, 2.02, .97, 113., 97., 152.), (1.17, 1.26, 1.3, 163., 107., 21.),
    (1.62, 1.63, 1.35, 155., 104., 25.), (1.63, 2.11, 1.56, 122., 110., 154.),
])
def test_gradient_ownership_and_periodic_seam(site: tuple[float, ...]) -> None:
    f = cluster(*site, seam=True)
    ev = f.forces()
    assert ev == cluster(*site).forces()
    assert ev != old(f).forces()
    assert ev.potential == md.HOCO_SADDLE.potential(f.species, md.HOCO_SADDLE.neighbours(f.box, f.x))
    assert sub.vector(*(sum(p[k] for p in ev.kick) for k in range(3))) == b.ZERO
    h = 2**19
    for i, j in enumerate(ev.kick):
        for axis in range(3):
            def potential(step: int, atom: int = i, k: int = axis) -> float:
                x = list(f.x)
                x[atom] = sub.vector(*((z+step*(a == k)) % f.box for a, z in enumerate(x[atom])))
                return replace(f, x=tuple(x)).forces().potential/b.U
            diff = (potential(-h)-potential(h))*Q/(2*h)
            assert j[axis]/2**28 == pytest.approx(diff, abs=2e-4)
    perm = (3, 2, 0, 1)
    g = replace(f, x=tuple(f.x[i] for i in perm), species=tuple(f.species[i] for i in perm))
    assert g.forces().potential == ev.potential
    assert g.forces().kick == tuple(ev.kick[i] for i in perm)


def test_exact_domains_and_undo() -> None:
    ex.check_db()
    f = cluster(1.15, 1.25, 1.275, 151., 111., 15., seam=True)
    law = md.HOCO_SADDLE
    assert (law.ID, law.RULESET, law.DOMAIN) == (19, 0x434D0012, b"st-chem-v18")
    assert f.root() != old(f).root()
    assert law.forces(f) == f.forces()
    parent = law.genesis(f, Fraction(1, 100))
    assert law.start(f, 0).frame.p == sub.scale(f.forces().kick, 7)
    receipt = law.audit_block(parent)
    assert receipt.state == law.verify(parent, receipt) == law.apply_block(parent)
    assert law.undo(receipt) == parent
    assert receipt.counts == (8,)*4 and receipt.state.frame.momentum() == b.ZERO
    assert len(receipt.energies) == 9 and parent.reference == f.energy()*law.DEN
    assert type(receipt.state.frame) is hs.HocoFrame
    with pytest.raises(ValueError):
        md.CARBON.verify(parent, receipt)
    with pytest.raises(ValueError):
        md.CARBON.undo(receipt)
    with pytest.raises(ValueError):
        md.CARBON.genesis(f, 0)
    with pytest.raises(ValueError):
        law.forces(old(f))
    with pytest.raises(ValueError):
        law.start(old(f), 0)
    with pytest.raises(ValueError):
        c.Boundary(f, 0, Fraction(0))
    with pytest.raises(ValueError):
        law.verify(parent, replace(receipt, energies=(0,)*9))
    with pytest.raises(ValueError):
        law.audit_block(replace(parent, band=Fraction()))
    with pytest.raises(ValueError):
        law.potential((False,), {})


def test_no_patch_outside_support_and_cutoff() -> None:
    for x in ((1.13, 2.53, .98), (1.16, 1.16, 1.81), (1.17, 1.74, 1.35), (1.13, 2.1, .24)):
        f = cluster(*x, 135., 120., 180.)
        assert f.forces() == old(f).forces()
    for t, count in ex.DB_PLAN.items():
        for i in (0, count-1):
            start, _, _ = ex.launch(t, i, saddle=True)
            assert start.forces() == old(start).forces()
            assert start.momentum() == b.ZERO
            assert ex.db_seed(t, i) == 271202612310000000+1000*t+i
        with pytest.raises(ValueError):
            ex.db_seed(t, count)
    assert hs._window(c.F//4, 0, 2) == (0, 0)
    assert hs._window(3*c.F//8, 1, 1) == (c.F//2, 6*c.F)
    assert hs._window(2*c.F, 0, 1) == (0, 0)


def test_extra_species_and_multi_owner() -> None:
    f = cluster(1.1, 2.22, 1.05, 130., 120., 159., seam=True)
    # Two unrelated reaction sites in disjoint halos.
    shift = tuple(sub.vector(*((v+50*Q)%f.box for v in p)) for p in f.x)
    pair = replace(f, species=f.species*2, x=f.x+shift, p=f.p*2)
    assert pair.forces().potential == 2*f.forces().potential
    assert pair.forces().kick == f.forces().kick*2
    isolated = replace(f, species=(3, 1, 1, 2))
    assert isolated.forces() == old(isolated).forces()


@NATIVE
def test_native_agreement_including_entrance_tail() -> None:
    g = Random(12312026)
    for _ in range(160):
        f = cluster(g.uniform(.9, 1.99), g.uniform(.8, 2.53), g.uniform(.3, 1.82),
                    g.uniform(85, 179), g.uniform(90, 168), g.uniform(-180, 180))
        if min(math.dist(u, v) for u, v in combinations(f.x, 2)) < Q/8:
            continue
        assert ex.observe(f, -1)[1].p == f.forces().kick
    for s in (1.24, 2.14):
        f = cluster(1.17, s, 1.3, 165., 110., 28.)
        _, end, _ = ex.observe(f, 128)
        for _ in range(128):
            end = end.undo()
        assert f == end


@NATIVE
@pytest.mark.parametrize("legacy", [False, True])
def test_exit_is_first_off_sample(legacy: bool) -> None:
    initial = cluster(1.16, 1.16, 1.22, 180., 180., 0.)
    p = 128 * ex.M[3] * round(Q*.04)
    f: c.Frame = replace(initial, p=((-p, 0, 0), b.ZERO, b.ZERO, (p, 0, 0)))
    if legacy:
        f = old(f)
    stats, end, leaving = ex.observe(f, 25)
    assert leaving is not None and stats[5] == 1
    for tick in range(26):
        if tick == leaving.tick:
            assert f == leaving and math.dist(*f.x[2:]) >= 1.8*Q
        if tick < leaving.tick:
            assert math.dist(*f.x[2:]) < 1.8*Q
        if tick < 25:
            f = f.step()
    assert f == end
