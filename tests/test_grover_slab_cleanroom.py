"""Worked examples, ring oracles and sensitivity of the LB differential."""

import hashlib
from dataclasses import replace

import numpy as np
import pytest

from experiments import grover_slab_cleanroom as lb
from impl.grover_slab_ref import Model, phase, product


def seed(ports=(1, -1, 1, 1), n=16):
    psi = np.zeros((4, n, 8), object)
    psi[:, n // 2, 0] = ports
    return psi


def scalar(v, unit, num, den=1):
    assert tuple(x * den for x in v) == (num * unit, 0, 0, 0)


def test_north_and_second_balance():
    model = Model(16, 0, 3, 4)
    s0 = model.prepare(seed())
    s1 = model.step(s0)
    s2 = model.step(s1)
    assert (s0.d, s1.d, s2.d) == (64, 256, 1024)
    assert (s0.D, s1.D, s2.D) == (64, 2048, 65536)
    scalar(s1.j[1, 8], s1.d, 1, 4)
    scalar(s1.e[1, 8], s1.D, -1, 4)
    scalar(s1.field, 8 * s1.D**2, 1, 2)
    scalar(s1.support, 8 * s1.D**2, -1, 2)
    assert not s1.heat.any()
    scalar(s2.a[1, 8], s2.D, 1, 16)
    scalar(s2.b[7], s2.D, 1, 16)
    scalar(s2.b[8], s2.D, -1, 16)
    scalar(s2.p[1, 8], s2.D, 7, 32)
    scalar(s2.e[1, 8], s2.D, -9, 128)
    for i in (7, 9):
        scalar(s2.e[1, i], s2.D, -1, 16)
    scalar(s2.j[0, 7], s2.d, -1, 16)
    scalar(s2.j[0, 8], s2.d, 1, 16)
    assert not s2.j[1].any() and not s2.charge.any()
    assert np.count_nonzero(s2.heat) == 1
    unit = 8 * s2.D**2
    scalar(s2.heat[1, 8], unit, 7, 8192)
    scalar(s2.thermal, unit, 7, 512)
    scalar(s2.bare, unit, 49, 512)
    scalar(s2.stagger, unit, 63, 2048)
    scalar(s2.field, unit, 865, 2048)
    scalar(s2.support + (2 * s2.D**2 // s2.d) * s2.k, unit, -9, 16)


@pytest.mark.parametrize("start,width,conducts", [(0, 3, True), (-1, 2, False), (1, 2, False), (0, 1, False)])
def test_east_needs_two_ends(start, width, conducts):
    model = Model(16, start, width, 0)
    s1 = model.step(model.prepare(seed((-1, 1, 1, 1))))
    s2 = model.step(s1)
    scalar(s1.j[0, 8], s1.d, 1, 4)
    scalar(s2.p[0, 8], s2.D, int(conducts), 4)
    scalar(s2.charge[8], s2.D, int(conducts), 16)
    scalar(s2.charge[9], s2.D, -int(conducts), 16)
    assert np.count_nonzero(s2.charge) == 2 * int(conducts)
    assert not s2.heat.any()


def oracle(x, y):
    def expand(v):
        a, b, c, d = v
        return (a, b, c, d, 0, -d, -c, -b)

    out = [0] * 8
    for i, a in enumerate(expand(x)):
        for j, b in enumerate(expand(y)):
            q, r = divmod(i + j, 8)
            out[r] += (-1) ** q * a * b
    assert tuple(out) == expand(out[:4])
    return np.array(out[:4], object)


def test_ring_basis_and_large_signed_values():
    rows = np.eye(4, dtype=object).tolist() + [[1 << 257, -13, 5, 3 - (1 << 158)], [-31, 0, 71, -97]]
    x = np.asarray([[u for _ in rows] for u in rows], object)
    y = x.transpose(1, 0, 2).copy()
    np.testing.assert_array_equal(product(x, y), [[oracle(u, v) for v in rows] for u in rows])


def test_half_even_and_both_irrational_sides():
    # (3-2 sqrt(2))**96 lies strictly between zero and one.
    u, v = 1, 0
    for _ in range(96):
        u, v = 3 * u - 4 * v, 3 * v - 2 * u
    assert u * u - 2 * v * v == 1 and u > 0 and v < 0
    rows, want = [], []
    for k in range(-18, 19):
        for sign, answer in ((-1, k), (0, k + k % 2), (1, k + 1)):
            rows.append([2 * k + 1 + sign * u, 0, sign * v, 0])
            want.append(answer % 16)
    a = np.asarray(rows, object)
    np.testing.assert_array_equal(phase(a, 2), want)
    np.testing.assert_array_equal(phase(a * 37, 74), want)


def test_periodic_switch_and_support():
    # Unscored small torus, deliberately allowed to cross the exterior strip.
    model = Model(16, 0, 0, 0)
    grid = lb.api.Grid(16, 0, 0, 0)
    a = seed((-1, 1, 1, 1))
    s, native = model.prepare(a), lb.api.start(grid, a[:, None].copy())
    changed = paid = False
    for _ in range(20):
        old = s
        s, native = model.step(s), lb.api.step(grid, native)
        changed |= not np.array_equal(old.links, s.links)
        paid |= bool(s.switch.any())
        for name in lb.ARRAYS:
            np.testing.assert_array_equal(getattr(s, name), lb.adapted(native, name))
        assert np.array_equal(s.switch, native.k - 4 * old.k)
        assert np.array_equal(s.support - 16 * old.support, s.work - 2 * s.D * s.switch)
    assert changed and paid


def test_launch_guard_and_copy():
    model, a = Model(16, 0, 3, 4), seed()
    s = model.prepare(a)
    a[0, 1, 0] = 5
    assert s.psi[0, 1, 0] == 0
    with pytest.raises(ValueError, match="guard"):
        model.prepare(a)


def test_full_square_xb9_vacuum_with_feedback():
    # No quotient or slab code on the oracle side. The small torus is
    # periodic here, outside the scored empty-guard experiment.
    from simtheory.contracts.walk_radiate import Radiator

    psi = seed((1, 2, 3, 4))
    row_model = Model(16, 0, 0, 0)
    square = Radiator(16, 16, 0, True)
    row = row_model.prepare(psi)
    full = square.start(np.repeat(psi[:, None], 16, axis=1))
    switched = False
    for t in range(21):
        if t:
            row = row_model.step(row)
            full = square.step(full)
        assert row.t == full.t == t and row.D == row.d == full.d
        for key in ("psi", "rho", "beta", "j", "links", "e", "b", "a"):
            axis = int(key in lb.LINKS)
            repeated = np.repeat(np.expand_dims(getattr(row, key), axis), 16, axis)
            np.testing.assert_array_equal(repeated, getattr(full, key))
        for key in ("k", "re", "support", "field", "total"):
            scale = 1 if key in {"k", "re"} else 2
            np.testing.assert_array_equal(getattr(row, key), scale * getattr(full, key))
        switched |= bool(row.switch.any())
    assert switched


def test_neighbour_dependence():
    model = Model(32, 0, 3, 3)
    pair = []
    for sign in (-1, 1):
        a = seed(n=32)
        a[2, 10, 4] = sign
        pair.append(model.step(model.prepare(a)))
    for name in lb.SITES | lb.LINKS:
        left, right = (np.take(getattr(s, name), 16, axis=int(name in lb.LINKS)) for s in pair)
        np.testing.assert_array_equal(left, right)
    assert not np.array_equal(pair[0].psi, pair[1].psi)


def density(s, i):
    x, y = s.e[:, i]
    b = s.b[i]
    ce = s.e[1, (i + 1) % len(s.b)] - y
    h = 4 * (oracle(x, x) + oracle(y, y) + oracle(b, 4 * b - ce))
    for p, u, heat in zip(s.p[:, i], s.e[:, i], s.heat[:, i], strict=True):
        h += oracle(p, p - u) + heat
    return h


@pytest.mark.parametrize("m", [0, 1, 3, 256])
def test_column_identity(m):
    # Check local transport with different polynomial arithmetic, including the seam.
    model = Model(16, -2, 5, m)
    a = seed((1, -2, 3, -4))
    a[:, 9, 4] = (2, 3, 0, -5)
    old = model.prepare(a)
    for _ in range(12):
        s = model.step(old)
        u = model.f * old.e + s.e
        flux = [4 * oracle(s.b[i], u[1, (i + 1) % 16]) for i in range(16)]
        for i in range(16):
            work = 4 * (s.D // s.d) * sum(oracle(s.j[k, i], u[k, i]) for k in range(2))
            difference = density(s, i) - model.f**2 * density(old, i)
            np.testing.assert_array_equal(difference, flux[i - 1] - flux[i] - work)
        old = s


@pytest.fixture
def pair():
    model, grid = Model(16, 0, 3, 4), lb.api.Grid(16, 0, 3, 4)
    a = seed()
    row, native = model.prepare(a), lb.api.start(grid, a[:, None].copy())
    for _ in range(2):
        prev = native
        row, native = model.step(row), lb.api.step(grid, prev)
    return model, grid, row, native, prev


def test_matching_counts(pair):
    c = lb.Comparison()
    c.snapshot(2, *pair)
    assert not c.diffs and not c.failed and c.first is None
    assert c.count == dict(settings=69, state=1455, balances=28, increments=8)
    assert lb.digest(pair[2]) == lb.digest(pair[3])


@pytest.mark.parametrize("key", ("t", "d", "D", *lb.ARRAYS, "field", "bare", "stagger", "thermal", "work", "switch"))
def test_fault_detected(pair, key):
    model, grid, row, native, prev = pair
    value = getattr(row, key)
    if isinstance(value, np.ndarray):
        altered = value.copy()
        altered.flat[-1] += 1
    else:
        altered = value + 1
    bad = replace(row, **{key: altered})
    c = lb.Comparison()
    c.snapshot(2, model, grid, bad, native, prev)
    name = {"D": "den", **{v: "account." + v for v in ("field", "bare", "stagger", "thermal")}}.get(key, key)
    assert c.diffs[name] == 1
    assert c.first[:2] == [2, name]
    assert (lb.digest(bad) != lb.digest(row)) == (key in lb.ARRAYS)


def test_offsetting_heat_errors(pair):
    model, grid, row, native, prev = pair
    heat = row.heat.copy()
    heat[1, 8, 0] -= 1
    heat[1, 9, 0] += 1
    c = lb.Comparison()
    c.snapshot(2, model, grid, replace(row, heat=heat), native, prev)
    assert c.diffs == {"heat": 2} and c.first[2] == (1, 8, 0)


def test_digest_signed_boundaries():
    # Explicit bytes, including the protocol's extra FF for -128.
    class Sample:
        pass

    obj = Sample()
    for key in lb.ARRAYS:
        setattr(obj, key, np.zeros(0, object))
    obj.psi = np.array([0, 127, 128, -1, -128, -129], object)
    raw = bytes.fromhex("010000 01007f 02008000 0100ff 020080ff 02007fff")
    assert lb.digest(obj) == hashlib.sha256(raw).hexdigest()
