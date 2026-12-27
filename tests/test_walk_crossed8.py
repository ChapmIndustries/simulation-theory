"""Independent sends, polynomial products and adversarial readout checks for XB-8."""

from __future__ import annotations

import numpy as np
import pytest

from experiments import walk_crossed8 as ex
from simtheory.contracts import walk_crossed as law
from simtheory.contracts import walk_magnetic as old


def deposit(poly, power, value):
    j = power % 256
    if j < 128:
        poly[j] += value
    else:
        poly[j - 128] -= value


def scatter(state, e, b, g, tick):
    """Each input contributes to all four outputs. No production links or mixer."""
    n = state.shape[1]
    result = np.zeros_like(state)
    for i, y, x, k in zip(*state.nonzero(), strict=True):
        v = state[i, y, x, k]
        for j, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            mag = -dx * (int(y) - n // 2) * b if g else dy * (int(x) - n // 2) * b
            dest = result[(2, 3, 0, 1)[j], (y + dy) % n, (x + dx) % n]
            deposit(dest, int(k) + mag - e * tick * dx, -v if i == j else v)
    return result


def seed(n):
    a = np.zeros((4, n, n, 128), dtype=object)
    for i in range(4):
        for y, x in ((0, 0), (1, n - 1), (n - 1, 2), (n - 1, n - 1), (3, 1)):
            for k in (0, 1, 63, 64, 126, 127):
                a[i, y, x, k] = (-1) ** (i + x + k) * ((i + 1) ** 2 * (1 << 89) + y * 128 + k + x)
    return a


def polynomial_norm(p):
    out = [0] * 128
    for row in p.reshape(-1, 128):
        nz = row.nonzero()[0].tolist()
        for i in nz:
            for j in nz:
                deposit(out, i - j, row[i] * row[j])
    return out


def law_probe(m, name):
    if name == "field":
        source = m.snapshot(8, -3, 32)
        return source.ex == [[-12] * 8] * 8 and source.bz == [[32] * 8] * 8
    a = seed(8)
    if name == "frame":
        target = np.zeros_like(a)
        for d, y, x, k in zip(*a.nonzero(), strict=True):
            deposit(target[d, y, x], k - 32 * (x - 4) * (y - 4), a[d, y, x, k])
        return np.array_equal(m.Crossed(8, 3, 32, 0).frame()(a), target)
    if name == "links":
        for g in (0, 1):
            walk = m.Crossed(8, 3, 32, g)
            for t in (0, 129, 254, 256, 10**40 + 3):
                ax, ay = walk.links(t)
                for y in range(8):
                    for x in range(8):
                        if (ax[y, x], ay[y, x]) != ((-3 * t - 32 * g * (y - 4)) % 256, (32 * (1 - g) * (x - 4)) % 256):
                            return False
        return True
    if name == "hop":
        for g in (0, 1):
            walk = m.Crossed(8, 3, -32, g)
            for t in (0, 1, 61, 128, 257):
                if not np.array_equal(walk.step(a, t), scatter(a, 3, -32, g, t)):
                    return False
        return True
    raise KeyError(name)


def synthetic(w, sign=1, scale=8):
    """Eight points around a square with neither axis hit, plus linear drift."""
    loop = [(3, 1), (1, 3), (-1, 3), (-3, 1), (-3, -1), (-1, -3), (1, -3), (3, -1)]
    return [
        ((loop[t % 8][0] * scale + t) * ex.F // 16, (loop[t % 8][1] * sign * scale - 2 * t) * ex.F // 16)
        for t in range(6 * w + 1)
    ]


def analysis_probe(m, name):
    f = ex.F
    if name == "sign":
        return m.current((1, 4, 7, 2), 16) == (3 * f // 8, -f // 8)
    if name == "filter":
        path = [(t * t * f, t * f) for t in range(49)]
        # Means of (a+u+v)^2 with u,v uniform on 0..7, variance 21/2.
        expect = [(a * a * f + 21 * f // 2, a * f) for a in (7, 23, 39)]
        z = m.centres(path, 8)
        return z == expect and m.velocity(z, 8) == (46 * f, f)
    if name == "orbit":
        return (
            m.orbit(synthetic(8), 8)[:2] == (True, 5)
            and m.orbit(synthetic(8, -1), 8)[:2] == (True, -5)
            and not m.orbit(synthetic(8, scale=1), 8)[0]
            and not m.orbit(synthetic(8, scale=0), 8)[0]
        )
    if name == "bands":
        return (
            m.gate((0, -f // 8), 2, 16, False)
            and not m.gate((f // 64, -f // 8), 2, 16, False)
            and m.gate((0, -7 * f // 64), 2, 16, True)
            and not m.gate((0, -7 * f // 64), 2, 16, False)
            and not m.gate((0, -3 * f // 32), 2, 16, True)
            and not m.gate((0, f // 8), 2, 16, False)
            and m.gate((0, f // 8), 2, -16, False)
            and not m.gate((0, f // 400), 0, 16, False)
            and m.gate((0, f // 400), 0, 16, True)
        )
    if name == "budget":
        # b=64 and e=32 have exact cos/sin in Q(sqrt(2)).
        t = m.correction(((0, f // 4), (0, f // 8), f // 16), ((f // 2, -f // 4), (0, 0), 0), 32, 64)
        # sqrt(2)/2 between 70710 and 70711 in 100000ths.
        return (
            70710 * f < -200000 * t[0] < 70711 * f
            and t[1] == f // 2
            and 29289 * f < -400000 * t[2] < 29290 * f
            and t[3:] == (-f // 8, f // 16)
        )
    raise KeyError(name)


@pytest.mark.parametrize("probe", ("field", "frame", "links", "hop"))
def test_local_rule(probe):
    assert law_probe(law, probe)


@pytest.mark.parametrize("probe", ("sign", "filter", "orbit", "bands", "budget"))
def test_analysis(probe):
    assert analysis_probe(ex, probe)


@pytest.mark.parametrize("g", (0, 1))
def test_dense_all_powers_locality_and_purity(g):
    w = law.Crossed(4, -9, 64, g)
    a = np.arange(8192, dtype=object).reshape(4, 4, 4, 128) ** 3
    before = a.copy()
    ref = scatter(a, -9, 64, g, 10**40 + 7)
    assert np.array_equal(ref, w.step(a, 10**40 + 7))
    assert np.array_equal(a, before)
    a[3, 0, 0, 5] += 7
    changed = np.any(w.step(a, 7) != ref, axis=(0, 3))
    assert set(zip(*changed.nonzero(), strict=True)) == {(0, 1), (0, 3), (1, 0), (3, 0)}


def test_all_twists():
    a = np.arange(1, 129, dtype=object) ** 20
    for j in range(-256, 257):
        target = [0] * 128
        for k, v in enumerate(a):
            deposit(target, k + j, v)
        assert law.twist(a, j).tolist() == target


def test_continuity_each_sender_and_exact_gauges():
    a = seed(4)
    wa, wb = (law.Crossed(4, 5, 64, g) for g in (0, 1))
    frame = wa.frame()
    b = frame(a)
    for t in range(4):
        nxt = wa.step(a, t)
        b = wb.step(b, t)
        assert np.array_equal(frame(nxt), b)
        for y in range(4):
            for x in range(4):
                sent = np.array(
                    [nxt[2, y, (x + 1) % 4], nxt[3, (y + 1) % 4, x], nxt[0, y, (x - 1) % 4], nxt[1, (y - 1) % 4, x]],
                    dtype=object,
                )
                assert polynomial_norm(sent) == [4 * v for v in polynomial_norm(a[:, y, x])]
        a = nxt


@pytest.mark.parametrize("g", (0, 1))
@pytest.mark.parametrize("n", (4, 8, 16, 32))
def test_zero_drive_is_xb7(n, g):
    ref = old.Walk(old.snapshot(1, n), g, old.G)
    w = law.Crossed(n, 0, 256 // n, g)
    p = np.arange(2 * n**3, dtype=object).reshape(old.empty(n).shape) ** 4
    a = np.zeros(law.shape(n), dtype=object)
    a[..., :: 256 // n] = p
    for t in range(5):
        p = ref.step(p)
        a = w.step(a, t)
        expected = np.zeros_like(a)
        expected[..., :: 256 // n] = p
        assert np.array_equal(a, expected)


@pytest.mark.parametrize("args", ((8, 1, 1, 0), (4, 1, 64, -1), (8, 128, 32, 0), (7, 0, 0, 0)))
def test_bad_domain(args):
    with pytest.raises(ValueError):
        law.Crossed(*args)


def test_type_checks_and_clock():
    m = law.Crossed(4, 1, 64, 0)
    a = seed(4)
    for x in (False, np.int64(1), "1"):
        with pytest.raises(TypeError):
            law.Crossed(4, x, 64, 0)  # type: ignore[arg-type]  # invalid input by design
        with pytest.raises(TypeError):
            m.step(a, x)  # type: ignore[arg-type]  # invalid input by design
        a[0, 0, 0, 0] = x
        with pytest.raises(TypeError):
            m.step(a, 0)
    for data, t in ((a, -1), (a[:3], 0), (np.zeros_like(a, dtype=int), 0)):
        with pytest.raises(ValueError):
            m.step(data, t)


def test_root_enclosures_and_norm():
    for j in range(256):
        lo, hi = ex.bounds(j)
        assert 0 <= hi - lo < 1 << 16
        x, y = ex.root(j)
        assert abs(x * x + y * y - ex.U**2) < (1 << 19) * ex.U
    assert ex.root(64) == (0, ex.U)
    assert ex.root(-64) == (0, -ex.U)
    lo, hi = ex.bounds(32)
    assert 2 * lo**2 <= ex.U**2 <= 2 * hi**2
    lo, hi = ex.bounds(1)
    assert 999 * ex.U < 1000 * lo <= 1000 * hi < 1000 * ex.U


def test_electric_interference_exact():
    w = law.Crossed(16, 1, 0, 0)
    a = ex.launch(w)
    for t in range(3):
        a = w.step(a, t)
    expect = [0] * 128
    for k, v in ((-2, -4), (-1, 2), (-3, -2)):
        deposit(expect, k, v)
    assert a[2, 8, 9].tolist() == expect


def test_freeze_and_short_registered_control(monkeypatch, tmp_path):
    ex.freeze()
    assert ex.measure((16, 1, 0))[0]
    f = tmp_path / "bad.md"
    f.write_bytes(ex.PLAN.read_bytes() + b" ")
    monkeypatch.setattr(ex, "PLAN", f)
    with pytest.raises(ValueError, match="registration"):
        ex.freeze()
