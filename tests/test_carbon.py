"""Law 18, independent continuous energy/gradient, replay and RM-27 scoring."""

from __future__ import annotations

import hashlib
import inspect
import math
import random
from collections.abc import Callable
from dataclasses import replace
from decimal import localcontext
from fractions import Fraction
from pathlib import Path
from types import ModuleType

import pytest

from experiments import carbon as ex
from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import carbon as c
from simtheory.contracts.reactive_md import nitrogen as air

Q, ZERO = 2**32, (0, 0, 0)
NATIVE = pytest.mark.skipif(not Path(ex.__file__).with_name("_carbon.so").exists(), reason="compile experiments/carbon.cpp")


def cluster() -> c.Frame:
    # One switching arm crosses a periodic seam. Include a noncoplanar O-H.
    sites = [(0., 0., 0.), (-1.178, 0., 0.), (1.55, .55, -.1), (1.82, 1.51, .08)]
    box = 70*Q
    x = tuple((round(a*Q)%box, round(d*Q)%box, round(z*Q)%box) for a, d, z in sites)
    return c.Frame(box, (3, 1, 1, 0), x, (ZERO,)*4)


def _continuous(f: c.Frame) -> float:
    # Direct continuous model for the three-edge chain O-C-O-H.
    edges = [(0, 1), (0, 2), (2, 3)]
    arms = [tuple(((a-d+f.box//2)%f.box-f.box//2)/Q for a, d in zip(f.x[i], f.x[j], strict=True)) for i,j in edges]
    radii = [math.hypot(*u) for u in arms]
    rep = 0.
    att: list[float] = []
    for i, r in enumerate(radii):
        m = 12. if i < 2 else 1.00794
        de, re, we = (11.24502142, 1.128323, 2169.81358) if i < 2 else (4.621, .96966, 3737.76)
        width = math.tau * 2.99792458 * we * math.sqrt(m * 15.9994 / (m+15.9994) * 1.66053906660e-27 / (2 * de * 1.602176634e-19))
        t = max(0., (r-1.5)/.5) if i < 2 else 0.
        w = (1-t)**3 * (1+3*t+6*t*t)
        g = math.exp(width*(re-r))
        rep += w * de * g*g
        att.append(w * 2*de*g)
    norm = math.hypot(*att[:2]), math.hypot(*att), math.hypot(*att[1:])
    pair = rep - sum(a*a/s for a, s in zip(att, norm, strict=True))
    cosine = sum(u*v for u, v in zip(arms[0], arms[1], strict=True)) / (radii[0]*radii[1])
    return pair + 12.928893272 * cosine * math.prod(1 - max(0., 1-a/44.192422881)**2 for a in att[:2])


def _force_oracle() -> None:
    f = cluster()
    result = f.forces()
    assert result.potential/b.U == pytest.approx(_continuous(f), abs=1e-6)
    assert result.bonds == ((0,1), (2,3))
    assert all(sum(p[k] for p in result.kick) == 0 for k in range(3))
    h = 2**16
    for i, row in enumerate(result.kick):
        for k, v in enumerate(row):
            values: list[float] = []
            for shift in (-h, h):
                pos = list(f.x)
                x, y, z = ((a + shift * (k == j)) % f.box for j, a in enumerate(pos[i]))
                pos[i] = x, y, z
                values.append(_continuous(replace(f, x=tuple(pos))))
            assert v / 2**28 == pytest.approx((values[0]-values[1])*Q/(2*h), abs=7e-5)


def _pair_oracle() -> None:
    for kind, d, re in ((6,3.6431564,1.1199), (7,11.24502142,1.128323), (8,7.851834,1.17182), (9,6.359316,1.24253)):
        v, a, dv, da = c.radial(kind, round(re * Q))
        assert (v-a)/c.F == pytest.approx(-d, abs=2e-7)
        assert abs(dv-da)/c.F < 2e-5
        assert c.radial(kind, 2*Q) == (0,0,0,0)
        assert c.KINDS[3][kind-6] == c.KINDS[kind-6][3] == kind
    assert ex._well(1.16, 1.16) == pytest.approx(-16.8780386, abs=1e-6)
    assert ex._well(1.16, 1.16, 160) > ex._well(1.16, 1.16, 175) > ex._well(1.16, 1.16)
    assert ex._well(1.16, 1.16) < ex._well(1.14, 1.18)
    assert ex._well(1.128323, 2.1) == ex._well(1.128323)


def _sampling_oracle() -> None:
    f, impact, energy = ex.launch(1500, 11)
    g = random.Random(270202612301500011)
    assert impact == pytest.approx(4.1 * math.sqrt(g.random()))
    assert energy == pytest.approx(-qct.KB * 1500 * math.log((1-g.random())*(1-g.random())))
    assert f.momentum() == ZERO and f.forces().bonds == ((0, 1), (2, 3))
    assert f == ex.launch(1500, 11)[0]
    assert f != ex.launch(1500, 12)[0]
    sync = b.plus(f.p, f.forces().kick)
    ma, mb = 12288+16383, 16383+1032
    mu = ma*mb/((ma+mb)*1024)
    beam = round(math.sqrt(2*energy*mu/qct.AMU) * 16 * 1024 * Q * md.DT_FS)
    assert tuple(a+d for a,d in zip(sync[0], sync[1], strict=True)) == (beam, 0, 0)
    com = [tuple(sum(f.x[j][k] * m for j,m in pair)/sum(m for _,m in pair)/Q for k in range(3))
           for pair in (((0,12288),(1,16383)),((2,16383),(3,1032)))]
    assert math.dist(*com) == pytest.approx(4.1, abs=1e-9)
    assert math.dist(com[0][1:], com[1][1:]) == pytest.approx(impact, abs=1e-9)
    # Independent draw of first accepted CO arm then the internal momentum.
    g.random()
    while True:
        r = 1.5 * g.random()**(1/3)
        g.random()
        g.random()
        gap = 11.24502142 * (math.exp(-2.2975518095*(r-1.128323))-1)**2 + 1e-6
        if g.random() < math.exp(-gap/(1500*qct.KB)):
            break
    assert math.dist(f.x[0], f.x[1])/Q == pytest.approx(r, abs=4e-10)
    sd = 16*Q*md.DT_FS*math.sqrt(1024*1500*qct.KB*12288*16383/ma/qct.AMU)
    assert sync[0] == tuple(round(sd*g.gauss(0,1) + (beam*12288/ma if not k else 0)) for k in range(3))


def _score_oracle() -> None:
    assert ex.electronic(1500) == pytest.approx(.53333012306537, rel=1e-11)
    assert ex.flux(1500) == pytest.approx(9.1495912278763e-10, rel=1e-11, abs=0)
    assert ex.evaluated(1500) == pytest.approx(4.9210051670031e-13, rel=1e-11, abs=0)
    for ratio, expected in ((.333333, "FAIL"), (1/3, "PASS"), (3., "PASS"), (3.00001, "FAIL")):
        assert ex.gate({1000: 0., 1500: ratio, 2000: 99.}) == expected
    assert ex.interval(0, 100)[1] == pytest.approx(.0369934982)
    assert ex.interval(100, 100)[0] == pytest.approx(.9630065018)
    assert ex.first_spell({"spells":"1","running":"3","first":"3"}) == (2, True)
    assert ex.first_spell({"spells":"2","running":"2","first":"3"}) == (3, False)
    quantiles, tails = ex.survival([(100, False), (100, True), (3000, False)])
    assert quantiles[2] == 3000*qct.DT
    assert tails[:3] == pytest.approx([2/3, 2/3, 0.])


def test_analytic_oracles() -> None:
    for check in (_force_oracle, _pair_oracle, _sampling_oracle, _score_oracle):
        check()


def test_locality_and_relabeling() -> None:
    f = cluster()
    assert c._evaluate(f.species, b.neighbours(f.box, f.x), set(range(4))) == f.forces()
    rev = replace(f, species=f.species[::-1], x=f.x[::-1])
    assert rev.forces().kick[::-1] == f.forces().kick
    assert rev.forces().potential == f.forces().potential
    far = replace(f, species=(*f.species, 3), x=(*f.x, (26*Q,0,0)), p=(*f.p, ZERO))
    assert far.forces().kick == (*f.forces().kick, ZERO)
    assert far.forces().potential == f.forces().potential
    # Inactive graph entries cannot change either the response or its rounding.
    edges = b.neighbours(f.box, f.x)
    assert md.CARBON.potential(f.species, {**edges, (0,3):(2*Q,0,0)}) == f.forces().potential


def test_identity_masses_and_stagger() -> None:
    f = cluster()
    h = hashlib.blake2b(digest_size=32, person=b"st-chem-v17")
    for v in (0x434D0011, 18, f.box, 0, 4):
        h.update(v.to_bytes(8,"little"))
    h.update(bytes((3,1,1,0)))
    for data in (f.x, f.p):
        for row in data:
            for v in row:
                h.update(v.to_bytes(8,"little",signed=True))
    assert h.hexdigest() == f.root()
    assert md.CARBON.ID == 18 and md.CARBON.RULESET == 0x434D0011
    assert f.root() != replace(f, tick=1).root()
    m = 12288
    p = (64*m,192*m,-320*m)
    atom = c.Frame(10*Q,(3,),(ZERO,),(p,))
    assert atom.energy() == Fraction(sum(a*a for a in p), 1024*b.U*m)
    assert atom.step().x == ((0,2,10*Q-2),)
    assert atom.step().undo() == atom
    with pytest.raises(ValueError):
        air.ZELDOVICH.genesis(f, 0)
    with pytest.raises(ValueError):
        air.Frame(atom.box, atom.species, atom.x, atom.p)
    with pytest.raises(ValueError):
        replace(atom, species=(True,))
    with pytest.raises(ValueError):
        replace(atom, x=((0,0,0.0),))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        replace(atom, tick=2**64-1).step()


def test_committed_block_and_replay() -> None:
    f, _, _ = ex.launch(1000, 41)
    law = md.CARBON
    parent = law.genesis(f, Fraction(1, 100))
    receipt = law.audit_block(parent)
    assert receipt.counts == (8,)*4
    assert receipt.energies[0] == parent.reference == f.energy()*law.DEN
    assert receipt.root() != replace(receipt, parent="0"*64).root()
    assert receipt.state.height == 1
    assert law.verify(parent, receipt) == law.apply_block(parent)
    assert law.undo(receipt) == parent
    assert receipt.state.frame.momentum() == ZERO
    assert law.start(cluster(), 0).frame.p == tuple(tuple(7*v for v in u) for u in cluster().forces().kick)
    with pytest.raises(ValueError):
        law.verify(parent, replace(receipt, energies=receipt.energies[::-1]))
    with pytest.raises(ValueError):
        law.verify(parent, replace(receipt, parent="0"*64))
    with pytest.raises(ValueError):
        law.audit_block(replace(parent, reference=parent.reference+1))
    with pytest.raises(ValueError):
        law.audit_block(replace(parent, band=Fraction(0)))
    with pytest.raises(ValueError):
        law.genesis(f, .01)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        law.genesis(f, Fraction(1, 9))


def test_fixed_knots_and_registration() -> None:
    ex.check_pin()
    original = c.table(c.CO)
    with localcontext() as ctx:
        ctx.prec = 4
        c.table.cache_clear()
        assert c.table(c.CO) == original
    for kind in (-1, 10, True):
        with pytest.raises(ValueError):
            c.table(kind)


@NATIVE
def test_full_native_forces_and_reversible_replay() -> None:
    g = random.Random(27181)
    for _ in range(256):
        p = tuple(tuple(g.uniform(-1.4,1.4) for _ in range(3)) for _ in range(4))
        if min(math.dist(u,v) for i,u in enumerate(p) for v in p[i+1:]) < .24:
            continue
        mid = qct.BOX//2
        x = tuple((mid+round(a*Q),mid+round(d*Q),mid+round(z*Q)) for a,d,z in p)
        f = c.Frame(qct.BOX,ex.SP,x,(ZERO,)*4)
        assert ex.native(f,-1)[1].p == f.forces().kick
    f = cluster()
    pos = tuple(tuple((v+f.box//2)%f.box-f.box//2+qct.BOX//2 for v in row) for row in f.x)
    start = c.Frame(qct.BOX,ex.SP,tuple((a,d,z) for a,d,z in pos),f.p)
    end = ex.native(start, 160)[1]
    for _ in range(160):
        end = end.undo()
    assert end == start


MUTATIONS = (
    ("one_star", c, "_evaluate", "stars[e[0]] | stars[e[1]]", "stars[e[0]]", _force_oracle),
    ("no_saturation", c, "_evaluate", "rep - _mul(a, share[e])", "rep - a", _force_oracle),
    ("missing_response", c, "_evaluate", "2 * share[e] - sum", "share[e] - sum", _force_oracle),
    ("wrong_pair_sign", c, "_evaluate", "dr - _mul", "dr + _mul", _force_oracle),
    ("no_reaction", c, "_evaluate", "kicks[j][k] -= impulse", "kicks[j][k] += impulse", _force_oracle),
    ("impulse_bits", c, "_evaluate", "isqrt(sq) << 12", "isqrt(sq) << 11", _force_oracle),
    ("zero_bend", c, "_bend", "return _mul(angular, c)", "return 0", _force_oracle),
    ("no_angle_derivative", c, "_bend", "j.unit(k) - _mul(c, h)", "0", _force_oracle),
    ("wrong_cosine", c, "_bend", "b.dot(u.d, v.d)", "-b.dot(u.d, v.d)", _force_oracle),
    ("missing_switch_derivative", c, "_evaluate", "2 * (F - t)", "0 * (F - t)", _force_oracle),
    ("wrong_occupancy", c, "_evaluate", "2 * F - t", "F - t", _force_oracle),
    ("drop_bend_reaction", c, "_bend", "kicks[i.oxygen][k] -= impulse", "kicks[i.oxygen][k] -= 0", _force_oracle),
    ("half_well", c, "radial", "return rep, att,", "return rep, att//2,", _pair_oracle),
    ("uniform_impact", ex, "launch", "math.sqrt(g.random())", "g.random()", _sampling_oracle),
    ("one_log", ex, "launch", " + math.log(1 - g.random())", "", _sampling_oracle),
    ("stagger_sign", ex, "launch", "full.forces().kick, -1", "full.forces().kick, 1", _sampling_oracle),
    ("wrong_reduced_mass", ex, "launch", "a * d / (a + d)", "a / 2", _sampling_oracle),
    ("wrong_JW_sign", ex, "evaluated", "exp(139", "exp(-139", _score_oracle),
    ("wrong_spin_sign", ex, "electronic", "-139.2", "139.2", _score_oracle),
    ("flux_units", ex, "flux", "1e-9", "1e-8", _score_oracle),
    ("exclusive_gate", ex, "gate", "<= 3", "< 3", _score_oracle),
    ("late_censor", ex, "first_spell", 'int(row["spells"]) == 1', 'int(row["spells"]) >= 1', _score_oracle),
    ("censor_as_event", ex, "survival", "counts[tick, False] / at_risk", "(counts[tick, False]+counts[tick, True]) / at_risk", _score_oracle),
)


@pytest.mark.parametrize("name,module,fn,old,new,oracle", MUTATIONS, ids=[r[0] for r in MUTATIONS])
def test_mutant(name: str, module: ModuleType, fn: str, old: str, new: str,
                oracle: Callable[[], None], monkeypatch: pytest.MonkeyPatch) -> None:
    oracle()
    src = inspect.getsource(getattr(module, fn))
    assert src.count(old) == 1
    scope = vars(module).copy()
    exec(compile(src.replace(old, new), name, "exec"), scope)
    monkeypatch.setattr(module, fn, scope[fn])
    with pytest.raises(AssertionError):
        oracle()


def test_carbon_oxygen_zero_radius_is_the_first_knot() -> None:
    # At t=0 the interpolant returns the tabulated values. The derivatives
    # are per angstrom, while the stored slopes are per 1/200 angstrom.
    rep, dr, att, da = c.table(c.CO)[0]
    assert c.radial(c.CO, 0) == (rep, att, 200 * dr, 200 * da)
    with pytest.raises(ValueError, match="distance"):
        c.radial(c.CO, -1)
