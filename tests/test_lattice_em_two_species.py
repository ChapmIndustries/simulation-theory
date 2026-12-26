"""Worked examples, invariants, fixed limit and measurement failures for WB."""

import hashlib
import math
from dataclasses import replace
from random import Random

import pytest

from experiments import lattice_em_two_species as run
from simtheory.contracts import lattice_em as old
from simtheory.contracts import lattice_em_two_species as wb

M = 1 << 32


def box(n=M // 4, mass=4 * M, k=0, w=4, h=3):
    s = wb.TwoSpeciesState.vacuum(w, h, ion_mass=mass, pressure=k)
    for g in (s.equilibrium, s.pos, s.neg):
        for row in g:
            row[:] = [n] * w
    return s


def test_uniform_current():
    s = box()
    for row in s.ex:
        row[:] = [32] * 4
    t = s.step()
    assert t.px == [[-32] * 4] * 3
    assert t.ix == [[32] * 4] * 3
    assert t.ex == [[22] * 4] * 3  # 32 + (-8) - 2
    assert (s.pos, s.neg) == (t.pos, t.neg)
    a = wb.audit_block(s, t)
    assert a.impulse == (0, 0)
    assert a.after == a.before == 49152 * M
    assert s.state_root().hex() == "3dd944e4bb8d9cb06d538dda13ea7b47b480b8eadf122b676551bfedb3559345"
    assert t.state_root().hex() == "3ba8eb34519ec5b88e640f34584cf5f5ad7350da57805817b4dda4302032f5c8"


def test_warm_compression():
    n = M // 8
    s = box(n, 16 * M, 1)
    for j in range(3):
        for g in (s.pos, s.neg):
            g[j] = [n, n + 8, n, n - 8]
    t = s.step()
    assert t.px == [[-8, 8, 8, -8]] * 3
    assert t.ex == [[-1, 1, 1, -1]] * 3
    assert t.neg == [[n, n + 6, n, n - 6]] * 3
    assert t.pos == s.pos and t.ix == s.ix
    assert t.step().ix == t.ex
    a = wb.audit_block(s, t)
    assert a.before == a.after == 384 * 16 * M
    cold = replace(s, pressure=0)
    assert cold.step().grids() == cold.grids()


def test_no_pressure_on_the_reference_profile():
    s = box(k=1)
    for g in (s.neg, s.pos, s.equilibrium):
        g[0][0], g[1][2] = 7, 0
    assert s.step().grids() == s.grids()


@pytest.mark.parametrize("p,grant", [(-10, -2), (-6, -2), (-2, 0), (2, 0), (6, 2), (10, 2)])
def test_ion_ties_and_wrap(p, grant):
    s = box(M // 2, 2 * M)
    s.iy[-1][0] = p
    t = s.step()
    assert t.ey[-1][0] == -grant
    assert t.pos[0][0] == M // 2 + grant
    assert t.pos[-1][0] == M // 2 - grant
    assert t.iy[-1][0] == p
    wb.audit_block(s, t)


def test_two_donor_budgets():
    s = run.launch("L")
    t = s.step()
    for g, want in ((t.pos, (2, 2, 1, 0)), (t.neg, (2, 1, 0, 0))):
        assert (g[1][2], g[2][1], g[1][0], g[0][1]) == want and g[1][1] == 0
    assert (t.ex[1][1], t.ey[1][1], t.ex[1][0], t.ey[0][1]) == (0, -1, 1, 0)
    assert t.gauss_residuals() == s.gauss_residuals()
    assert t.token_totals() == (5, 3)
    a = wb.audit_block(s, t)
    assert (a.electron_caps, a.ion_caps) == (3, 2)
    assert a.after - a.before == a.electron_work + a.ion_work != 0


def test_no_new_arrivals_spent():
    s = box(M)
    s.pos[0] = [1, 0, 0, 0]
    s.ix[0] = [4, 4, 0, 0]
    t = s.step()
    assert t.pos[0] == [0, 1, 0, 0]
    assert t.ex[0] == [-1, 0, 0, 0]
    assert wb.audit_block(s, t).ion_caps == 1


def test_radius_two():
    # One ion at (0,0) wants to move +y. Opening the +x link uses it first.
    s = box(M, w=7, h=7)
    s.pos[0][0] = 1
    s.iy[0][0] = 4
    s.ex[0][0] = 4
    s.equilibrium[0][1] = 0
    a = s.step()
    s.equilibrium[0][1] = M
    b = s.step()
    assert a.pos[1][0] == b.pos[1][0] + 1
    for g in s.grids():
        g[4][0] += -1 if g is s.equilibrium else 1
    assert [g[1][0] for g in s.step().grids()] == [g[1][0] for g in b.grids()]


def test_fixed_and_very_heavy_projection():
    # Nonuniform background, vacuum edges, caps, 2D curls and signed requests.
    # Over this finite horizon the heavy ions accumulate p but never cross.
    rng = Random(773)
    legacy = old.EMState.vacuum(5, 4, old.RULESET_PLASMA)
    for g in (legacy.ex, legacy.ey, legacy.bz):
        for row in g:
            row[:] = [rng.randint(-100, 100) for _ in row]
    legacy.pos = [[M // 2, 0, M // 8, M, M // 4] for _ in range(4)]
    for j in range(4):
        for i in range(5):
            legacy.neg[j][i] = rng.randrange(12)
            nx, ny = legacy.link_densities(i, j)
            legacy.px[j][i] = -128 if nx else 0
            legacy.py[j][i] = 128 if ny else 0
    s = box(0, wb.FIXED, w=5, h=4)
    for g, src in zip(s.grids()[:7], legacy.grids(), strict=True):
        g[:] = [row[:] for row in src]
    s.equilibrium = [row[:] for row in s.pos]
    heavy = replace(s.copy(), ion_mass=2**64 - 1)
    for _ in range(40):
        t, u = s.step(), heavy.step()
        legacy = legacy.step()
        assert t.grids()[:7] == u.grids()[:7] == legacy.grids()
        assert t.tick == u.tick == legacy.tick
        assert len({legacy.state_root(), t.state_root(), u.state_root()}) == 3
        assert not any(any(row) for g in (t.ix, t.iy) for row in g)
        wb.audit_block(s, t)
        wb.audit_block(heavy, u)
        s, heavy = t, u
    assert any(any(row) for row in heavy.ix)


def test_legacy_six_ticks():
    s = box(0, wb.FIXED, w=5)
    for j in range(3):
        s.equilibrium[j] = [0, M, M, M, 0]
        s.pos[j] = s.equilibrium[j][:]
        s.neg[j] = [0, M - 4, M, M + 4, 0]
        s.ex[j], s.px[j] = [0, 4, 4, 0, 0], [0, 2, 2, 0, 0]
    for pair in [(2, -2), (-2, -4), (-4, -2), (-2, 2), (2, 4), (4, 2)]:
        s = s.step()
        assert (s.ex[1][1], s.px[1][1]) == pair
        assert wb.shadow_energy(s) == 72 * M


def test_commitment_and_purity():
    s = run.launch("D")
    raw = b"".join(v.to_bytes(8, "little") for v in (0x454D0005, 5, 4, 0, 16 * M, 1))
    for name in "ex ey bz pos neg px py ix iy equilibrium".split():
        raw += b"".join(x.to_bytes(8, "little", signed=True) for row in getattr(s, name) for x in row)
    root = hashlib.blake2b(raw, digest_size=32, person=b"st-em-root").digest()
    assert root == s.state_root()
    for g in s.grids():
        g[0][0] += 1
        assert s.state_root() != root
        g[0][0] -= 1
    for attrs in (dict(tick=2), dict(pressure=0), dict(ion_mass=3 * M)):
        assert replace(s, **attrs).state_root() != root
    t = s.step()
    assert t == s.step() and t.state_root() == s.step().state_root()
    for g in t.grids():
        g[0][0] += 1
    assert s.state_root() == root


@pytest.mark.parametrize(
    "attrs",
    [
        dict(pressure=True),
        dict(pressure=2),
        dict(ion_mass=M),
        dict(ion_mass=1),
        dict(ion_mass=2**64),
        dict(ion_mass=0, pressure=1),
        dict(ion_mass=False),
        dict(tick=-1),
        dict(height=1),
        dict(ruleset=0x454D0004),
        dict(width=4.0),
    ],
)
def test_invalid_header(attrs):
    s = replace(box(), **attrs)
    for call in (s.step, s.state_root, lambda: wb.shadow_energy(s)):
        with pytest.raises(ValueError):
            call()


def test_invalid_planes_and_inactive_links():
    for plane, bad in [("pos", -1), ("neg", -1), ("equilibrium", M + 1), ("px", True), ("ix", 1.5), ("bz", 1 << 63)]:
        s = box()
        getattr(s, plane)[0][0] = bad
        with pytest.raises((ValueError, TypeError, OverflowError)):
            s.state_root()
    with pytest.raises(ValueError):
        box(k=1, n=M // 4 + 1).step()
    s = box()
    s.iy[0].pop()
    with pytest.raises(ValueError):
        s.step()
    for plane in ("px", "py", "ix", "iy"):
        s = box(0)
        getattr(s, plane)[1][1] = 3
        with pytest.raises(ValueError):
            s.step()
    for plane in ("pos", "ix", "iy"):
        s = box(mass=0)
        getattr(s, plane)[1][1] += 1
        with pytest.raises(ValueError):
            s.step()


def test_atomic_overflow_and_wide_intermediates():
    s = box()
    s.ix[0][0], s.ex[0][0] = (1 << 63) - 1, 1
    root = s.state_root()
    with pytest.raises(OverflowError):
        s.step()
    assert s.state_root() == root
    s = box()
    s.tick = 2**64 - 1
    with pytest.raises(ValueError):
        s.step()
    s = box(M)
    s.pos[0][1] = (1 << 63) - 1
    s.ix[0][0] = 4
    with pytest.raises(OverflowError):
        s.step()
    s = box(M)
    s.ix[0][0] = 1 << 62
    t = s.step()
    assert t.pos[0][0] == 0 and t.pos[0][1] == 2 * M
    assert wb.audit_block(s, t).ion_caps == 1


def test_audit_rejects_plausible_forgeries():
    s = box()
    t = s.step()
    for g in ("ix", "iy", "px", "py", "bz", "equilibrium"):
        u = t.copy()
        getattr(u, g)[0][0] += 1
        assert u.token_totals() == s.token_totals() and u.gauss_residuals() == s.gauss_residuals()
        with pytest.raises(ValueError):
            wb.audit_block(s, u)
    for u in (replace(t, tick=3), replace(t, pressure=1), replace(t, ion_mass=5 * M)):
        with pytest.raises(ValueError):
            wb.audit_block(s, u)
    u = t.copy()
    for g in (u.neg, u.pos):
        g[0][0] -= 1
        g[0][1] += 1
    with pytest.raises(ValueError, match="arrival"):
        wb.audit_block(s, u)
    u = t.copy()
    u.ey = [[1] * s.width for _ in range(s.height)]
    with pytest.raises(ValueError, match="Ampere"):
        wb.audit_block(s, u)


def test_pressure_impulse_and_balance():
    s = run.launch("D")
    s.ion_mass += 17
    work = [False] * 3
    impulse = False
    for _ in range(17):
        t = s.step()
        a = wb.audit_block(s, t)
        terms = a.faraday, a.electron_work, a.ion_work
        assert a.after - a.before == sum(terms)
        for i, v in enumerate(terms):
            work[i] |= bool(v)
        for d, (di, dj) in enumerate(((1, 0), (0, 1))):
            force = 0
            for j in range(s.height):
                for i in range(s.width):
                    x, y = (i + di) % s.width, (j + dj) % s.height
                    n = min(s.equilibrium[j][i], s.equilibrium[y][x])
                    force += n * (s.neg[j][i] - s.equilibrium[j][i] - s.neg[y][x] + s.equilibrium[y][x])
            assert a.impulse[d] == force
            impulse |= bool(force)
        s = t
    assert all(work) and impulse


def test_fit_is_data_driven():
    r = run.fit([(1, 1), (1, 0), (0, -1), (-1, 0), (-1, 1), (0, 0)])
    assert r.matrix == ((1, 0), (0, 2)) and r.roots == (1, 2) and r.residual == 0
    assert run.fit([(1,), (0,), (-1,), (0,), (1,)]).roots == (2,)
    assert run.frequency(2) == pytest.approx(math.pi / 2)
    for bad in ([(1, 1)] * 5, [(0,)] * 3, [(1,), (-1,), (1,)], [(1,), (1,)]):
        with pytest.raises(RuntimeError):
            run.fit(bad)
    with pytest.raises(RuntimeError, match="frequency error"):
        run.assess("A1", r, None)


def test_frozen_and_complete(monkeypatch, tmp_path):
    assert run.check_registration() == "db27e3e80229b78e8c5a1307042aec1121c412af1597bce07b5f677de9ee1ec5"
    with monkeypatch.context() as change:
        p = tmp_path / "altered.md"
        p.write_bytes(run.PLAN.read_bytes() + b" ")
        change.setattr(run, "PLAN", p)
        with pytest.raises(RuntimeError, match="hash mismatch"):
            run.main()
    monkeypatch.setattr(run, "STEPS", {"L": 1})
    with pytest.raises(RuntimeError, match="incomplete"):
        run.main()


def test_transport_uses_equilibrium():
    s = box(M)
    s.pos[0][0] = M // 2
    s.ix[0][0] = 8
    t = s.step()
    assert t.pos[0][0] == M // 2 - 2
    assert t.pos[0][1] == M + 2
    assert t.ex[0][0] == -2
    assert t.equilibrium == s.equilibrium
    wb.audit_block(s, t)
