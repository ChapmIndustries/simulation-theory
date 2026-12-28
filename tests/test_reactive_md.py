"""ReactiveMD v0.1: real-molecule anchors, exact invariants, reversibility, valence."""

import math

import numpy as np
import pytest

from simtheory.contracts import reactive_md as rm

BOX = rm.x_int(12.0) // 2 * 2


def state(species, xyz, P=None, box=BOX):
    X = np.array([[rm.x_int(c) % box for c in p] for p in xyz], dtype=np.int64)
    P = np.zeros_like(X) if P is None else np.array(P, dtype=np.int64)
    return rm.ChemState(box, np.array(species), X, P)


def energy(species, xyz):
    return rm.potential_ev(state(species, xyz).forces())


@pytest.mark.parametrize("pt", [0, 1, 2])
def test_well_depth_is_the_real_bond_energy(pt):
    p = rm.PAIRS[pt]
    sp = {0: (0, 0), 1: (1, 0), 2: (1, 1)}[pt]
    e = energy(sp, [(5, 5, 5), (5 + float(p.re), 5, 5)])
    assert e == pytest.approx(-float(p.De), abs=2e-6)


@pytest.mark.parametrize("pt,steps", [(0, 1500), (1, 1500), (2, 3000)])
def test_vibration_frequency_is_the_real_one(pt, steps):
    p = rm.PAIRS[pt]
    sp = {0: (0, 0), 1: (1, 0), 2: (1, 1)}[pt]
    s = state(sp, [(5, 5, 5), (5 + float(p.re) + 0.01, 5, 5)])
    r = []
    for _ in range(steps):
        s.step()
        r.append(int(s.X[1, 0] - s.X[0, 0]))
    r = np.array(r, dtype=float)
    r -= r.mean()
    up = np.where(np.diff(np.sign(r)) > 0)[0]
    period_fs = (up[-1] - up[0]) / (len(up) - 1) * rm.DT_FS
    wavenumber = 1 / (period_fs * 1e-15) / 2.99792458e10
    assert wavenumber == pytest.approx(float(p.we), rel=1e-3)
    assert s.total_momentum() == (0, 0, 0)


def test_h_plus_h2_barrier_matches_the_real_surface():
    """Collinear symmetric H3 saddle: real barrier 0.416 eV at 0.930 A."""
    best = min((energy((0, 0, 0), [(5, 5, 5), (5 + r, 5, 5), (5 + 2 * r, 5, 5)]), r)
               for r in np.arange(0.85, 1.05, 0.005))
    assert best[0] + float(rm.PAIRS[0].De) == pytest.approx(0.416, abs=0.003)
    assert best[1] == pytest.approx(0.93, abs=0.03)


def test_valence_h3_triangle_and_h2o_plus_h_are_unbound():
    tri = min(energy((0, 0, 0), [(5, 5, 5), (5 + r, 5, 5), (5 + r / 2, 5 + r * math.sqrt(3) / 2, 5)])
              for r in np.arange(0.7, 1.4, 0.01))
    assert tri > -float(rm.PAIRS[0].De) + 1.0
    th = math.radians(104.5)
    water = [(5, 5, 5), (5.97, 5, 5), (5 + 0.97 * math.cos(th), 5 + 0.97 * math.sin(th), 5)]
    e_w = energy((1, 0, 0), water)
    assert e_w < -8.5                  # two O-H bonds (real atomization 10.1 eV; v0.1 has no angle term)
    assert rm.census(state((1, 0, 0), water)) == {"H2O": 1}
    third = min(energy((1, 0, 0, 0), water + [(5, 5, 5 + q)]) for q in np.arange(0.9, 1.3, 0.02))
    assert third > e_w + 2.0          # a third H on O costs energy: no H3O


def gas(seed=3, n=24, box_a=10.0, t_ev=0.6):
    rng = np.random.default_rng(seed)
    box = rm.x_int(box_a) // 2 * 2
    pts = []
    while len(pts) < n:
        p = rng.uniform(0, box_a, 3)
        if all(np.linalg.norm(((p - q) + box_a / 2) % box_a - box_a / 2) > 1.2 for q in pts):
            pts.append(p)
    species = np.array([rm.O if k % 3 == 0 else rm.H for k in range(n)], dtype=np.int8)
    P = rng.integers(-3_000_000, 3_000_000, size=(n, 3)) * np.where(species == rm.O, 4, 1)[:, None]
    P[0] -= P.sum(axis=0)
    X = np.array([[rm.x_int(c) % box for c in p] for p in pts], dtype=np.int64)
    return rm.ChemState(box, species, X, P)


def test_exact_momentum_counts_and_bit_reversibility():
    s = gas()
    root0, mom0, counts0 = s.state_root(), s.total_momentum(), s.counts()
    for _ in range(400):
        s.step()
        assert s.total_momentum() == mom0
        assert s.counts() == counts0
    assert s.state_root() != root0
    for _ in range(400):
        s.unstep()
    assert s.tick == 0 and s.state_root() == root0


def test_energy_is_bounded():
    s = gas()
    p_old = s.P.copy()
    es = []
    for _ in range(600):
        f = s.step()
        es.append(s.kinetic_ev(p_old, s.P) + rm.potential_ev(f))
        p_old = s.P.copy()
    assert max(es) - min(es) < 0.05


def test_two_atoms_alone_never_stay_bound():
    """Exact reversibility forbids two-body capture: what comes in from far away leaves."""
    for b in (0.0, 0.3, 0.6):
        v = 0.02                                   # A/fs, about 0.2 eV of relative energy
        P = rm.momentum_for_velocity(rm.H, v)
        s = state((0, 0), [(3, 5, 5), (8, 5 + b, 5)], [(P, 0, 0), (-P, 0, 0)])
        min_r = 99.0
        for _ in range(3000):
            s.step()
            d = (s.X[1] - s.X[0] + s.box // 2) % s.box - s.box // 2
            r = float(np.sqrt((d.astype(float) ** 2).sum())) / (1 << rm.POS_BITS)
            min_r = min(min_r, r)
        assert min_r < 1.1                         # they did meet inside the bond
        assert r > float(rm.PAIRS[0].w_off)        # and flew apart again


def test_root_covers_every_field():
    s = gas()
    r = s.state_root()
    for mutate in (lambda t: t.X.__setitem__((2, 1), t.X[2, 1] + 1),
                   lambda t: t.P.__setitem__((5, 0), t.P[5, 0] - 1),
                   lambda t: t.species.__setitem__(1, 1 - t.species[1]),
                   lambda t: setattr(t, "tick", 1)):
        t = s.copy()
        mutate(t)
        assert t.state_root() != r


def test_tables_are_exact_integers_from_decimal():
    t = rm.pair_tables(0)
    assert all(v.dtype == np.int64 for v in t.values())
    k = int(float(rm.PAIRS[0].re) ** 2 * (1 << rm.TSHIFT))
    assert t["W"][k] == rm.ONE and t["W"][-1] == 0


def test_validation_and_guard():
    with pytest.raises(ValueError):
        rm.ChemState(rm.x_int(3.0) // 2 * 2, np.array([0]), np.zeros((1, 3)), np.zeros((1, 3)))
    with pytest.raises(OverflowError):
        rm._guard(np.array([1 << 62]))


def test_block_audit_accepts_in_band_and_rejects_out_of_band_atomically():
    s = gas()
    p0 = s.P.copy()
    t = s.copy()
    f = t.step()
    e0 = t.kinetic_ev(p0, t.P) + rm.potential_ev(f)
    out = rm.apply_block(s, 50, e0, 0.05)
    assert out.tick == 50 and s.tick == 0
    root = s.state_root()
    with pytest.raises(rm.EnergyBandError):
        rm.apply_block(s, 50, e0 + 1.0, 0.05)
    assert s.state_root() == root
