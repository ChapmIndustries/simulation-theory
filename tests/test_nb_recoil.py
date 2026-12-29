"""Exact small oracles for NB. Run from the repository with PYTHONPATH=.:src."""

from dataclasses import replace
from fractions import Fraction
from math import isqrt

import numpy as np
import pytest

from impl import dipole_recoil_ref as ref


def cold(p, funded=True, charge=4):
    n = len(p)
    x = np.indices((n, n))[1] - n//2
    law = ref.Law((0*x, x % 16), charge=charge, funded=funded)
    return ref.Native.cold(p, sum(i*i for i in p.flat), law)


def test_east_slot_and_atomic_rejection():
    p = np.zeros((16, 16, 4, 8), object)
    p[8, 8, 0, 0] = 1
    a = cold(p)
    b, audit = a.step()
    assert audit["accepted"] and b.t == 1
    assert ref.coin(p)[8, 8, :, 0].tolist() == [-1, 1, 1, 1]
    for s in (a, b):
        assert ref.total(s.m).tolist() == [96*4*s.d, 0, 0, 0]
    assert audit["H4"].tolist() == [8*b.d**2, 0, 0, 0]
    payments = np.zeros_like(b.bank)
    payments[8, 8, 0] = -4*b.d**2
    payments[8, 7, 0] = payments[7, 8, 0] = -2*b.d**2
    np.testing.assert_array_equal(b.bank, payments)
    assert not audit["PM"].any()
    assert b.mount.tolist() == [[-2*b.d**2, 0, 0, 0], [0]*4]
    z = cold(p, funded=False)
    same, denied = z.step()
    assert not denied["accepted"] and same is z and z.t == 0
    assert not z.bank.any() and not z.b.any() and not any(e.any() for e in z.E)
    np.testing.assert_array_equal(z.psi, p)
    np.testing.assert_array_equal(denied["candidate"].bank, payments)
    with pytest.raises(ValueError, match="horizon"):
        replace(a, t=124).step()


def test_opposed_streams_across_seam_and_neutral_momentum():
    p = np.zeros((16, 16, 4, 8), object)
    p[8, -1, :, 0] = [-1, 1, 1, 1]
    b, r = cold(p, funded=False, charge=0).step()
    assert b.t == 1 and not any(j.any() for j in r["J"])
    assert r["PM"].tolist() == [[2*b.d, 0, 0, 0], [0]*4]
    p[8, 0, :, 0] = [1, 1, -1, 1]
    b, r = cold(p, funded=False).step()
    assert r["accepted"] and b.t == 1 and not b.bank.any()
    assert not any(j.any() for j in r["J"])


def test_rectangle_closed_spinor_open_energy():
    q = 16
    p = np.zeros((2*q, 2*q, 4, q//2), object)
    moves = [0]*q + [1]*2 + [2]*q + [3]*2
    x = y = 0
    for i, port in enumerate(moves):
        if not i % 2:
            p[y, x, port, 0] = 1
            p[y, x, (moves[i-1]+2) % 4, 0] = -1
        x += (1, 0, -1, 0)[port]
        y += (0, 1, 0, -1)[port]
    a = cold(p)
    b, first = a.step()
    c, second = b.step()
    assert a.d == len(moves) and c.d == 16*a.d
    np.testing.assert_array_equal(c.psi, 4*p)
    for s, r, energy in ((b, first, Fraction(8, a.d)),
                         (c, second, Fraction(8*q, a.d**2))):
        np.testing.assert_array_equal(s.links, a.links)
        assert Fraction(r["H4"][0], 4*s.d**2) == energy
        assert not r["H4"][1:].any()


def test_real_basis_and_exact_rounding():
    # z^2 + z^-2 = sqrt(2) at q=16. Straddle a half by less than 2^-119.
    v = np.array([[0, 0, 1, 0]], object)
    assert ref.realprod(v, v).tolist() == [[2, 0, 0, 0]]
    k = isqrt(2 << 240)
    for j in (0, 1):
        assert ref.nearest([1-k-j, 0, 1 << 120, 0], 2, "even") == 1-j
    assert [ref.nearest([i, 0, 0, 0], 2, "even")
            for i in (-5, -3, -1, 1, 3, 5)] == [-2, -2, 0, 0, 2, 2]


@pytest.mark.parametrize("bias", [15, 20])
@pytest.mark.parametrize("g", [0, 1])
def test_dipole_cold_force_energy_and_free_rotation(bias, g):
    a = ref.Dipole.cold(12, bias, g, (2,))
    b, r = a.step()
    h, c = 256+g*g, 2*bias
    assert [Fraction(i, b.d) for i in r["u"]] == [
        Fraction(256*i, h*h+c*c) for i in (h, c)]
    np.testing.assert_array_equal(b.z, r["u"])
    assert r["W2"] == -g*g*(b.z @ b.z)
    assert r["H4"] == -2*r["W2"] and 2*r["K"] == 64*b.d**2 + r["W2"]
    assert (b.mount + 128*b.d*b.v).tolist() == [128*b.d**2, 0]
    assert b.flux4[2] == 0
    if g == 0:
        for _ in range(5):
            b, r = a.step()
            dv, sv = b.v*a.d - a.v*b.d, b.v*a.d + a.v*b.d
            assert (128*dv).tolist() == [-bias*sv[1], bias*sv[0]]
            assert r["K"] == 32*b.d**2 and r["H4"] == r["W2"] == 0
            a = b


def test_periodic_face_and_signed_cut():
    x = np.zeros((8, 8), object)
    y = x.copy()
    y[0, 0] = 1
    expected = x.copy()
    expected[0, -1], expected[0, 0] = 1, -1
    np.testing.assert_array_equal(ref.curl(x, y), expected)
    y[4, 6], x[6, 4], y[4, 2], x[2, 4] = 1, 2, 4, 8
    assert ref.cut((x, y), np.ones_like(x), 2, ref.times) == 2*(1-2-4+8)


def test_driver_detects_ledger_mutations_even_when_totals_agree(capsys):
    from experiments.nb_recoil import Charged

    p = np.zeros((4, 16, 16, 8), object)
    p[0, 8, 8, 0] = 1
    x = Charged("mutation", p, 16)
    assert x.step() and not x.audit.bad
    original, expected = x.audit.last
    keys = ("a", "b", "e", "psi", "j", "rho", "beta", "joint_m", "joint_bank",
            "joint_mount", "joint_pf", "joint_pw", "support", "k", "re")
    # Offset two nonconstant coefficients in each array. The exact comparison
    # must fail even if scalar totals or a later terminal check agree.
    damaged = original.copy()
    for key in keys:
        v = damaged[key] = np.array(original[key], object, copy=True)
        v.flat[1] += 1
        v.flat[-1] -= 1
    x.audit.check(1, damaged, expected)
    assert {row[1] for row in x.audit.bad} == set(keys)
    assert all(row[2] == 2 for row in x.audit.bad)
    x.audit.check(1, original, expected)
    assert not x.audit.finish(4)
    capsys.readouterr()


def test_driver_encoding_covers_shapes_and_rejects_omissions():
    from experiments.nb_recoil import Audit, digest

    a = dict(v=[1, -2], t=3)
    assert digest("x", a) == digest("x", dict(t=3, v=[1, -2]))
    assert digest("x", a) != digest("x", dict(v=[[1, -2]], t=3))
    assert digest("x", a) != digest("y", a)
    with pytest.raises(KeyError):
        Audit("missing").check(0, a, dict(t=3))
