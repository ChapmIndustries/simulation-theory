"""Independent checks for both static probes and the registered feedback pilot."""
from dataclasses import replace
from hashlib import sha256

import numpy as np
import pytest

from experiments import walk_landau7 as xb
from experiments import walk_landau7_feedback as fb
from experiments import walk_landau7_mutants as mut
from simtheory.contracts import walk_magnetic as m


def test_freezes(tmp_path):
    xb.freeze()
    fb.freeze()
    bad = tmp_path / "bad"
    bad.write_bytes(xb.REG.read_bytes() + b" ")
    for fn in (lambda: xb.freeze(bad), lambda: xb.freeze(cor=bad), lambda: fb.freeze(bad)):
        with pytest.raises(ValueError, match="registration mismatch"):
            fn()
    assert len({m.H, m.G, fb.RULE, 0x52500003}) == 4
    assert xb.CASES == ((1, 8), (3, 8), (1, 16), (3, 16), (5, 16), (7, 16), (1, 32))


def test_reject_bad_inputs():
    with pytest.raises(TypeError):
        m.snapshot(True, 8)
    with pytest.raises(ValueError):
        m.snapshot(1, 12)
    with pytest.raises(ValueError):
        m.snapshot(9, 8)
    em = m.snapshot(1, 8)
    op = m.Walk(em, 0, m.H)
    em.bz[-1][-1] += 1
    with pytest.raises(ValueError, match="uniform"):
        m.Walk(em, 1, m.G)
    a = m.empty(8)
    with pytest.raises(ValueError):
        op.step(a[:, :, 0])
    for bad in (True, .5, np.int64(1)):
        a[0, 0, 0, 0] = bad
        with pytest.raises(TypeError):
            op.step(a)


@pytest.mark.parametrize("p,q", [(0, 8), *xb.CASES, (16, 16)])
def test_both_gauges_and_seams(p, q):
    em = m.snapshot(p, q)
    original = em.state_root()
    ax, ay = m.links(em, 0)
    bx, by = m.links(em, 1)
    for y in range(q):
        for x in range(q):
            r, u = (x + 1) % q, (y + 1) % q
            for a, b in ((ax, ay), (bx, by)):
                assert (a[y, x] + b[y, r] - a[u, x] - b[y, x]) % q == p % q
            assert (bx[y, x] - ax[y, x]) % q == (-p*(y-q//2)) % q
            assert (by[y, x] - ay[y, x]) % q == (-p*(x-q//2)) % q
    assert em.state_root() == original


def monomial(a, k, scalar):
    """Independent scatter by coefficient, no array rolls or plan inversion."""
    d = len(a)
    j, r = divmod(k, d)
    a[r] += (-scalar if j % 2 else scalar)


def exact_weights(a):
    """Direct products A conjugate(A), retained separately at each vertex."""
    d = a.shape[-1]
    result = np.zeros(a.shape[1:], object)
    for (_, y, x), row in zip(np.ndindex(a.shape[:-1]), a.reshape(-1, d), strict=True):
        for i, u in enumerate(row):
            for j, v in enumerate(row):
                monomial(result[y, x], i-j, u*v)
    return result


@pytest.mark.parametrize("rule", [m.H, m.G])
@pytest.mark.parametrize("gauge", [0, 1])
def test_integer_scatter_and_norm(rule, gauge):
    q = 8
    op = m.Walk(m.snapshot(3, q), gauge, rule)
    a = m.empty(q)
    for i in range(a.size):
        a.flat[i] = (i*i + 11*i + 1) % 37 - 18
    old = a.copy()
    b = m.empty(q)
    for y, x, k in np.ndindex(q, q, 4):
        e, n, w, s = a[:, y, x, k]
        if rule == m.H:
            outgoing = (e+n, e-n, w+s, w-s)
        else:
            outgoing = (-e+n+w+s, e-n+w+s, e+n-w+s, e+n+w-s)
        for d, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            power = -3*(y-4)*dx if gauge else 3*(x-4)*dy
            dest = d if rule == m.H else (d+2) % 4
            monomial(b[dest, (y+dy) % q, (x+dx) % q], k+power, outgoing[d])
    assert np.array_equal(op.step(a), b)
    assert np.array_equal(old, a)
    before = exact_weights(a)
    after = exact_weights(b)
    assert np.array_equal(after.sum((0, 1)), op.factor * before.sum((0, 1)))
    assert np.array_equal(exact_weights(m.frame(3, q)(a)), before)


@pytest.mark.parametrize("rule", [m.H, m.G])
def test_cone_and_lift(rule):
    q = 8
    a = m.empty(q)
    a[1, 0, 0, 3] = 1 << 100
    b = m.frame(1, q)(a)
    op = m.Walk(m.snapshot(1, q), 0, rule)
    alt = m.Walk(m.snapshot(1, q), 1, rule)
    for t in range(5):
        assert np.array_equal(b, m.frame(1, q)(a))
        assert np.array_equal(exact_weights(a), exact_weights(b))
        for y, x in np.argwhere(np.any(a != 0, axis=(0, 3))):
            assert min(y, q-y) + min(x, q-x) <= t
        a, b = op.step(a), alt.step(b)


def test_production_overlap():
    xb.cayley_check()


def test_hand_polynomial_and_corrected_gate():
    p = xb.polynomial(1, 8)
    assert p[::2] == ((4, 0, 0, 0), (-96, 32, 0, -32), (72, -8, 0, 8),
                      (-16, 0, 0, 0), (1, 0, 0, 0))
    assert not xb.check_coefficients(p, 1, 8)
    with pytest.raises(ValueError, match="plaquette"):
        xb.check_coefficients(p, 3, 8)
    with pytest.raises(ValueError, match="nonreal"):
        xb.check_coefficients(((4, 1, 0, 0), *p[1:]), 1, 8)
    roots = np.linalg.eigvalsh(xb.harper(1, 8))
    assert xb.certify(p, 4, roots) <= 1e-9
    roots[0] += .001
    with pytest.raises(ValueError):
        xb.certify(p, 4, roots)


@pytest.mark.parametrize("p,q", xb.CASES)
def test_corner_widths_and_dense_matrices(p, q):
    w, flat, rational = xb.band(p, q)
    assert not flat and not rational
    assert len(w) == q and 0 < w[0] < w[1] < np.pi


def test_blind_pencil_and_rejections():
    t = np.arange(65)
    y = .2*np.exp(.23j*t) + .3*np.exp(-1.2j*t) + .5*np.exp(2.2j*t)
    angles, weights = xb.pencil(y)
    assert angles == pytest.approx([-1.2, .23, 2.2], abs=1e-9)
    assert weights == pytest.approx([.3, .2, .5], abs=1e-9)
    for bad in (y[:-1], np.zeros_like(y), y * .97**t, np.full(33, np.nan)):
        with pytest.raises(ValueError):
            xb.pencil(bad)


def test_local_returns_and_nonorbit():
    w = xb.angles(1, 8)
    h = xb.local(m.H, 8, w)
    assert len(h) == 16 and len(xb.local(m.G, 8, w)) == 14
    assert not xb.diagonal(8, h)


def test_packet_period_and_rejections():
    w = xb.angles(1, 16)
    a = xb.packet(16, w)
    path = np.array([xb.centre(s)[0] for s in xb.paired(a, m.G, 120, True)])
    period = 2*np.pi/(w[1] - w[0])
    period_fit, r, variation, turns, closure = xb.orbit(path, period)
    assert abs(period_fit/period - 1) <= .02
    assert r >= .25 and variation <= .1 and abs(turns) >= 3 and closure <= .1
    for bad in (path[:100], path * .01, path.real, np.arange(121), path * np.linspace(.1, 1, 121)):
        with pytest.raises(ValueError):
            xb.orbit(bad, period)
    with pytest.raises(ValueError, match="period"):
        xb.orbit(path, period * 1.03)


def test_feedback_causal_checks():
    full, static, blind = (fb.history(i) for i in fb.MODES)
    assert fb.score(full, static, blind) == (3, 3, 2995776)
    assert static[3].rho[10] * 32 == 3 * sum(static[3].rho)
    assert full[3].rho[10] < static[3].rho[10]
    for x, y in zip(full[:3], static[:3], strict=True):
        assert x.rho == y.rho
    with pytest.raises(ValueError):
        fb.score(full[:-1], static, blind)
    x = replace(full[1], work=full[1].work + 1)
    with pytest.raises(ValueError, match="field work"):
        fb.audit(full[0], x, fb.flux(x.psi, fb.M, 1), fb.FULL)


def test_behavioral_changes(capsys):
    mut.run()
    killed = [s.split() for s in capsys.readouterr().out.splitlines() if s.startswith("KILL ")]
    assert len(killed) == len(mut.EDITS) >= 16
    assert len({s[-1] for s in killed}) == len(killed)
    for (_, key, old, new, _), row in zip(mut.EDITS, killed, strict=True):
        changed = mut.FILES[key].read_text(encoding="utf8").replace(old, new, 1)
        assert sha256(changed.encode()).hexdigest() == row[-1]


def refined_low(q):
    """Supplementary resolution check for bands narrower than a double ulp.

    Enclose the polynomial's real coefficients, then interval Horner at
    positive dyadic trial points. No subtraction of nearby float roots.
    Return rigorous s-width brackets as integers in units of 2^-100.
    """
    b = xb._real_bounds(q)
    poly = xb.polynomial(1, q)
    assert not xb.check_coefficients(poly, 1, q)
    enclosure = []
    for row in reversed(poly):
        low = high = 0
        for j, (l, h) in enumerate(b):
            low += min(row[j]*l, row[j]*h)
            high += max(row[j]*l, row[j]*h)
        enclosure.append((low, high))
    unit = 2**100

    def sign(n, rhs):
        lo = hi = 0
        for low, high in enclosure:
            lo = (lo*n)//unit + low
            hi = -((-hi*n)//unit) + high
        target = rhs * 2**256
        assert lo > target or hi < target
        return lo > target

    def bracket(k, rhs):
        t = np.pi if rhs == -4 else 0.
        estimate = np.linalg.eigvalsh(xb.harper(1, q, t, t))[-k]
        n = round(float(estimate) * unit)
        a, c = n - 2**70, n + 2**70
        assert a > 0 and sign(a, rhs) != sign(c, rhs)
        side = sign(a, rhs)
        while c-a > 1:
            m = (a+c)//2
            if sign(m, rhs) == side:
                a = m
            else:
                c = m
        return a

    result = []
    for k in (1, 2):
        distance = abs(bracket(k, 4) - bracket(k, -4))
        result.append((distance-1, distance+1))
    return result


@pytest.mark.parametrize("q", (16, 32))
def test_resolved_width(q):
    for low, high in refined_low(q):
        assert 0 < low < high
        # All four s roots lie below 3.9, so |dω/ds| < 1.13.
        assert 1.13 * high / 2**100 < .01 * np.diff(xb.angles(1, q)[:2])[0]


if __name__ == "__main__":
    xb.freeze()
    for size in (16, 32):
        print("G", size, "s-widths in 2^-100 units", refined_low(size))
