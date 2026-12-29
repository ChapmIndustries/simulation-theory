"""Exact mechanical, work, recoil and admission tests on the native walk."""

import inspect
from dataclasses import replace

import numpy as np
import pytest

from experiments.walk_reaction import fit, witness
from simtheory.reaction_boundary import boundary, freeze
from simtheory.contracts import walk_reaction as r
from simtheory.contracts.walk_radiate import Radiator, dot, hop, shifts


def pulse():
    p = np.zeros((4, 16, 16, 8), dtype=object)
    p[0, 8, 8, 0] = 1
    return p


def test_worked_example_rejects_atomically():
    law = Radiator(16, 16, 0, True)
    a = r.begin(law, pulse())
    assert r.sum_grid(a.m).tolist() == [384, 0, 0, 0]
    assert a.pw[:, 0].tolist() == [-2, 0]
    with pytest.raises(r.Unfunded):
        r.advance(law, a, funded=False)
    assert a.s.t == 0 and not a.bank.any() and not a.s.e.any()
    assert not a.bank.flags.writeable and not a.s.psi.flags.writeable
    b = r.advance(law, a, funded=True)
    assert b.s.d == 4 and not b.pw.any()
    assert r.sum_grid(b.m).tolist() == [1536, 0, 0, 0]
    assert b.s.field.tolist() == [128, 0, 0, 0]
    assert r.sum_grid(b.bank).tolist() == [-128, 0, 0, 0]
    assert b.bank[8, 8, 0] == -64 and b.bank[7, 8, 0] == b.bank[8, 7, 0] == -32
    assert b.mount[:, 0].tolist() == [-32, 0]


def test_zero_current_can_be_admitted():
    # G sends these raw amplitudes into just E and its opposing W.
    p = pulse()
    p[:, 8, 8, 0] = [-1, 1, 1, 1]
    p[:, 8, 9, 0] = [1, 1, -1, 1]
    law = Radiator(16, 16, 0, True)
    a = r.begin(law, p)
    b = r.advance(law, a, funded=False)
    assert b.s.t == 1 and not b.bank.any() and not b.s.j.any()


def test_checkerboard_and_gauge():
    p = pulse()
    p[2, 8, 9, 4] = -2
    p[3, 7, 8, 0] = 3
    y, x = np.indices((16, 16))
    parity = (1 - 2*((x+y) % 2))[None, ..., None].astype(object)
    laws = [Radiator(16, 16, g, True) for g in (0, 1, 0)]
    states = [r.begin(law, a) for law, a in zip(laws, (p, p, p*parity), strict=True)]
    for _ in range(6):
        for alt in states[1:]:
            for key in ("m", "bank", "pw", "pf", "mount", "total", "momentum"):
                np.testing.assert_array_equal(getattr(states[0], key), getattr(alt, key))
        states = [r.advance(law, s, funded=True) for law, s in zip(laws, states, strict=True)]


def test_neutral_norm_and_transport():
    law = Radiator(16, 16, 0, True)
    p = pulse()
    assert r.neutral(law, p, 8).tolist() == [384, 0, 0, 0]
    for _ in range(3):
        links = law.bias
        nxt = hop(p, shifts(links))
        assert np.array_equal(r.chi(nxt, links), hop(r.chi(p, links), shifts(links)))
        p = nxt


@pytest.mark.parametrize("q", [16, 32])
def test_closed_witness(q):
    assert witness(q)


@pytest.mark.parametrize("h", [4, 8])
def test_product_sitewise(h):
    v = np.arange(6*h).reshape(2, 3, h).astype(object)
    w = 11-v
    z = r.multiply(v, w)
    for ij in np.ndindex((2, 3)):
        assert np.array_equal(z[ij], dot(v[ij], w[ij]))


def test_mechanical_spectral_cross_check():
    # sin²(theta)=(1−cos(2 theta))/2. Check the full coefficient vector.
    law = Radiator(16, 16, 0, True)
    p = pulse()
    p[3, 7, 9, 4] = 3
    from simtheory.contracts.walk_radiate import correlation, parts
    a = r.begin(law, p)
    for _ in range(6):
        s = a.s
        u = shifts(s.links)
        real2 = parts(correlation(s.psi, hop(hop(s.psi, u), u)))[0]
        expected = -64*real2
        expected[0] += 512*s.d
        assert np.array_equal(r.sum_grid(a.m), expected)
        a = r.advance(law, a, funded=True)


def test_cut_orientation_and_clock():
    e = np.zeros((2, 10, 10), dtype=object)
    b = np.zeros((10, 10), dtype=object)
    e[1, 5, 7], e[0, 7, 5] = 2, -3
    e[1, 5, 3], e[0, 3, 5] = -5, 7
    b[5, 7], b[6, 5], b[5, 2], b[3, 5] = 1, 2, 3, 4
    assert boundary(e, 3*e, b, 2, 4) == 7*(2+6+15+28)
    assert fit(3-2j+np.exp(-0.31j*np.arange(63))) == pytest.approx(.31/(2*np.pi))


@pytest.mark.parametrize("bias", [15, 20])
def test_signed_flux_is_the_exterior_shadow(bias):
    from simtheory.contracts.dipole_recoil import Dipole

    # Split each electric link equally between its two incident faces.
    # Every driven edge has both incident faces strictly in the cut.
    s = Dipole(bias, 1, n=17)
    cumulative = {2: 0, 4: 0}
    for _ in range(10):
        e0, d = s.e, s.d
        s.step()
        scale = s.d//d
        x, y = s.e
        inside = np.zeros_like(s.b)
        for i, j in np.ndindex(s.b.shape):
            l, u = (j+1) % s.n, (i+1) % s.n
            sides = (x[i, j], y[i, l], -x[u, j], -y[i, j])
            inside[i, j] = sum(a*a for a in sides) + 8*s.b[i, j]**2 - 2*s.b[i, j]*sum(sides)
        assert inside.sum() == 2*s.field
        for radius in cumulative:
            cumulative[radius] *= scale*scale
            cumulative[radius] += boundary(e0, s.e, s.b, radius, scale)
            box = slice(s.n//2-radius, s.n//2+radius)
            assert cumulative[radius] == 2*s.field - inside[box, box].sum()
    assert all(f > 0 for f in cumulative.values())


def test_native_gate_needs_all_124_unsupported_steps():
    from experiments.walk_reaction import native_score

    p = dict(frequency=0.05, p1=0.45, power=0.04)
    assert native_score(p, 124, 0.04, 0.05, 0.05, 1)
    for args in ((0, 0.04, 0.05, 0.05, 1), (123, 0.04, 0.05, 0.05, 1),
                 (124, 0.06, 0.05, 0.05, 1), (124, 0.04, 0.05, 0.05, -1),
                 (124, 0.04, 0.05, 0.052, 1), (124, 0.04, 0.04, 0.04, 1)):
        assert not native_score(p, *args)
    assert not native_score(dict(p, p1=-0.01), 124, 0.04, 0.05, 0.05, 1)


def test_registration_pin(tmp_path):
    freeze()
    bad = tmp_path / "other"
    bad.write_bytes(b"changed\n")
    with pytest.raises(ValueError, match="registration mismatch"):
        freeze(bad)


@pytest.mark.parametrize("item,gate", [
    ("bank", "mechanical ledger"), ("total", "mechanical ledger"),
    ("mount", "joint momentum"), ("momentum", "joint momentum"),
    ("pf", "field momentum"), ("m", "mechanical transport"),
])
def test_altered_receipt(item, gate):
    law = Radiator(16, 16, 0, True)
    a = r.begin(law, pulse())
    wrong = getattr(a, item).copy()
    wrong.flat[0] += 1
    with pytest.raises(ValueError, match=gate):
        r.advance(law, replace(a, **{item: wrong}), funded=True)


@pytest.mark.parametrize("before,after,gate", [
    ("work = 2 *", "work = -2 *", "deposited work"),
    ("+ work - cost", "- work - cost", "mechanical ledger"),
    ("kick - d*recoil", "kick + d*recoil", "joint momentum"),
    ("// 2", "// 3", "stream momentum"),
    ("4*parent.pw", "2*parent.pw", "joint momentum"),
    ("16*parent.total", "4*parent.total", "mechanical ledger"),
])
def test_admission_faults(before, after, gate):
    source = inspect.getsource(r.advance)
    assert source.count(before) == 1
    scope = vars(r).copy()
    exec(compile(source.replace(before, after), "<admission mutant>", "exec"), scope)
    law = Radiator(16, 16, 0, True)
    p = pulse()
    p[1, 8, 8, 0] = 2
    a = r.begin(law, p)
    with pytest.raises(ValueError, match=gate):
        scope["advance"](law, a, funded=True)
