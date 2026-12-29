"""Behavioral regressions and independent reconstructions for OA."""
from dataclasses import replace
from decimal import ROUND_DOWN, localcontext
from fractions import Fraction
from itertools import combinations
from random import Random

import pytest

from simtheory import chem_shell as sh
from simtheory.contracts import reactive_bend as m
from simtheory.contracts import reactive_md as legacy


def state(species, coords, length=16):
    box = length*m.Q
    x = tuple(tuple(round(v*m.Q) % box for v in row) for row in coords)
    return m.State(box, tuple(species), x, (m.ZERO,)*len(x))


def graph(s):
    """Independent all-pairs oracle, including all zero edges."""
    result = {}
    for i, j in combinations(range(len(s.x)), 2):
        d = [x-y for x, y in zip(s.x[i], s.x[j])]
        result[i, j] = tuple(x-s.box if 2*x >= s.box else x+s.box if 2*x < -s.box else x for x in d)
    return result


def stencil(s):
    edges = graph(s)
    result = [[0]*3 for _ in s.x]
    for (i, j), v in edges.items():
        for k in range(3):
            for shift in (1, -1):
                d = list(v)
                d[k] += shift
                u = m.potential(s.species, {**edges, (i, j): tuple(d)})
                result[i][k] -= shift*u
                result[j][k] += shift*u
    return tuple(map(tuple, result))


def test_hermite_and_switch():
    t = m.S//2
    assert m.hermite(10, 8, 40, -16, t) == 28
    assert m.hermite(10, 8, 40, -16, m.S) == 40
    assert m.taper(125*m.S, 110, 170) == m.S*459//512
    assert m.taper(170*m.S, 110, 170) == 0
    assert m.taper(110*m.S, 110, 170) == m.S
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 9, ROUND_DOWN
        a = m.table(1)
    m.table.cache_clear()
    assert a == m.table(1)


@pytest.mark.parametrize("species,r,depth", [((0, 0), .74144, 4.7446), ((0, 1), .96966, 4.621),
                                             ((1, 1), 1.20752, 5.213)])
def test_well(species, r, depth):
    s = state(species, [(0, 0, 0), (r, 0, 0)])
    f = s.forces()
    assert abs(f.potential/m.U + depth) < 1e-7
    assert f.bonds == ((0, 1),)
    assert f.kick == stencil(s)


def test_brenner_valence_and_barrier():
    s = state((0, 0, 0), [(-.945, 0, 0), (0, 0, 0), (.945, 0, 0)])
    assert abs(s.forces().potential/m.U + 4.7446 - .416) < .003
    assert m.order(-1) == m.S
    assert abs(m.order(m.S//8)/m.S - (1+(22859298/2**24)/32)**(-.5)) < 1e-14
    oo = state((1, 1, 0), [(0, 0, 0), (1.20752, 0, 0), (-.96966, 0, 0)])
    assert oo.forces().potential/m.U > -9.0  # double-bond coordination weakens OH


def test_screened_water_and_worked_example():
    a, b = 2549675538, 3292951572
    t = 8*m.Q
    s = m.State(2*t, (1, 0, 0), ((t, t, t), (t+a, t+b, t), (t+a, t-b, t)), (m.ZERO,)*3)
    f = s.forces()
    assert f.potential == -5327650273006865502
    assert f.kick == ((2, 0, 0), (-1, -2, 0), (-1, 2, 0))
    assert f.bonds == ((0, 1), (0, 2))
    assert s.root().hex() == "a45fca760c16663b202befbaba7268d8e257de46afb90f866b2a93023a2057bf"
    linear = state(s.species, [(0, 0, 0), (.96966, 0, 0), (-.96966, 0, 0)])
    assert 1.20 < (linear.forces().potential-f.potential)/m.U < 1.26
    assert s.step().unstep() == s


def test_angle_off_axis_and_switch():
    # Orthogonal arms of radius 1 Å give C=0 exactly.
    a, b = (m.Q, 0, 0), (0, m.Q, 0)
    u = m.angle(a, b, m.S, m.S)
    assert abs(u/m.U - 2.185*.25038**2) < 1e-14
    assert abs(2*m.angle(a, b, m.S//2, m.S)-u) <= 1
    assert m.angle(a, b, 0, m.S) == 0
    s = state((1, 0, 0), [(0, 0, 0), (1, 0, 0), (0, 1, 0)])
    assert s.forces().kick[1][1] != 0


@pytest.mark.parametrize("species,xyz", [
    ((0, 0, 0, 0), [(0, 0, 0), (.8, .1, 0), (2.16, .1, 0), (3.4, .2, .1)]),
    ((1, 0, 0, 1), [(0, 0, 0), (1, 0, 0), (.55, 1.26, 0), (1.4, 1.15, .8)]),
    ((1, 1, 0), [(0, 0, 0), (1.77, .1, .2), (-1.42, .3, .1)]),
    ((0, 0, 1), [(0, 0, 0), (1.7, 0, 0), (0, 1.8, 0)]),
])
def test_full_energy_stencil(species, xyz):
    s = state(species, xyz)
    f = s.forces()
    assert f.potential == m.potential(species, graph(s))
    assert f.kick == stencil(s)
    assert tuple(map(sum, zip(*f.kick))) == m.ZERO


def test_wallet_cells():
    s = state((0, 1, 0, 0, 1, 0, 0, 1),
              [(-.55, .03, 0), (.1, .8, 0), (.74, .1, 0), (2.21, 0, 0),
               (3.8, 0, 0), (22, 22, 22), (23.31, 22, 22), (22.7, 23, 22)], 56)
    assert s.forces() == m.evaluate(s.species, graph(s))
    assert s.forces().kick == stencil(s)
    remote = replace(s, x=s.x[:-1]+((28*m.Q, 22*m.Q, 22*m.Q),))
    assert remote.forces().kick[:5] == s.forces().kick[:5]
    assert s.step().unstep() == s
    assert (0, 1) in m.neighbours(s.box, s.x)


def test_nearest_signed_and_drift():
    assert [m.nearest(i, 2) for i in (-5, -3, -1, 1, 3, 5)] == [-2, -2, 0, 0, 2, 2]
    s = m.State(8*m.Q, (0,), (m.ZERO,), ((-1548, 2580, 516),))
    assert s.step().x == ((s.box-2, 2, 0),)
    assert replace(s, p=((-516, 1548, 700),)).step().x == ((0, 2, 1),)
    assert s.step().unstep() == s
    assert s.energy(s.forces()) == Fraction(1548**2+2580**2+516**2, 4*1032*m.U)
    with pytest.raises(ValueError):
        replace(s, p=((1032*(m.Q+1), 0, 0),)).step()


def test_audit_and_bound():
    s = state((0, 1), [(0, 0, 0), (1.16, .1, 0)])
    f = s.forces()
    t = s.step()
    g = t.forces()
    ref = s.energy(f)
    e2 = t.energy(g)
    assert e2 != ref
    assert abs(e2-ref) <= m.error_bound(s.species, t.p, f, g)
    assert m.apply_block(s, 1, ref, abs(e2-ref)) == t
    root = s.root()
    with pytest.raises(ValueError, match="band"):
        m.apply_block(s, 1, ref, 0)
    assert s.root() == root
    with pytest.raises(ValueError):
        m.apply_block(s, 0, float(ref), 1)
    with pytest.raises(ValueError):
        replace(s, p=((1., 0, 0), m.ZERO))
    with pytest.raises(ValueError):
        replace(s, tick=-1)
    assert replace(s, tick=1).root() != root


@pytest.mark.parametrize("arm", ["legacy", "full", "dilute"])
def test_relocation_cache(arm):
    g = sh.Gas(arm, True)
    rng = Random(713)
    for _ in range(3):
        for _ in range(250):
            g.attempt(rng)
        if arm == "legacy":
            s = legacy.ChemState(g.box, [0]*128, g.x, [m.ZERO]*128)
            f = s.forces()
            assert f.potential == g.pe
            assert legacy.census(s, f).get("H2", 0) == g.sample()[0]
        else:
            assert m.potential((0,)*128, m.neighbours(g.box, g.x)) == g.pe


def test_deletion_controls():
    d = round(1.32*m.Q)**2
    v, a, w, inner = sh.row(d, "full")
    assert v > 0 and a > 0 and 0 < w < m.S and not inner
    assert sh.row(d, "noV") == (0, 0, w, False)
    assert sh.row(d, "noW") == (v, a, 0, False)
    assert sh.row(d, "neither") == (0, 0, 0, False)
    r = sh.row(round(.8*m.Q)**2, "full")
    assert sh.energy_order(r, r[2]+w, r[2], "double")[0] > sh.energy_order(r, r[2]+w, r[2], "full")[0]
    assert abs(sh.predict(30)["n"]-32.72) < .01
    with pytest.raises(ValueError):
        sh.summarize([])


def test_proposal_cube_corners():
    g = sh.Gas("full", False)
    # The plus corner of atom 0's cube is outside its interaction ball.
    point = tuple(x+g.w for x in g.x[0])
    near, hits = g.query(5, point)
    assert hits == 1 and not near


def test_shared_oxygen_fold_order():
    # Synthetic fixed-point witness. Amplify a one-bit mask change to 1 energy unit.
    vals = {(0, 1): (m.S*(m.S//m.U), 0, m.S, m.S)}
    for o, w in enumerate((1, 1, m.S//2), 2):
        vals[0, o] = (0, 0, m.S, 0)
        vals[1, o] = (0, 0, w, 0)
    edges = dict.fromkeys(vals, m.ZERO)
    sp = (0, 0, 1, 1, 1)
    assert m.terms(sp, edges, vals) == m.terms(sp, edges, dict(reversed(vals.items())))


def test_reversibility_at_switch():
    s = state((1, 0, 0), [(0, 0, 0), (.79, .45, 0), (-.52, 1.32, .1)])
    init = s
    for _ in range(40):
        s = s.step()
        assert s.momentum() == m.ZERO
    for _ in range(40):
        s = s.unstep()
    assert s == init


def test_bond_census_threshold_is_half_order():
    """Grok UB survivor: a star of H leaves on one centre. Three leaves keep
    effective order 0.530 (bonded); four drop to 0.451, which lies between
    S/3 and S/2, so no edge may be reported as a bond."""
    r = int(0.74144 * m.Q)
    dirs = [(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0)]
    for n, bonded in ((3, True), (4, False)):
        species = [m.H] * (n + 1)
        edges = {(0, k): dirs[k - 1] for k in range(1, n + 1)}
        values = {e: m.radial(0, m.dot(d, d)) for e, d in edges.items()}
        _, orders = m.terms(species, edges, values)
        if not bonded:
            assert all(m.S // 3 < b < m.S // 2 for b in orders.values())
        assert bool(m.evaluate(species, edges).bonds) is bonded
