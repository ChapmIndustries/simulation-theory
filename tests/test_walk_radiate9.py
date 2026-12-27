"""XB-9 worked cases, ring arithmetic, independent energy and instrument checks."""

from dataclasses import replace
from math import isqrt

import pytest

np = pytest.importorskip("numpy")

from experiments import walk_radiate9 as run
from experiments import walk_radiate9_mutants as mutants
from simtheory import radiate_metrics as metrics
from simtheory.contracts import walk_radiate as r
from simtheory.contracts.walk_magnetic import G, Walk, snapshot


def test_registration(tmp_path):
    run.freeze()
    path = tmp_path / "changed.md"
    path.write_bytes(run.PLAN.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="drift"):
        run.freeze(path)


@pytest.mark.parametrize(
    "args", [(32, 16, 0, True), (8, 16, 1, True), (16, 16, 2, True), (16, 16, 0, 1), (16, True, 1, False)]
)
def test_domain(args):
    with pytest.raises((TypeError, ValueError)):
        r.Radiator(*args)


def empty(q=16):
    return np.zeros((4, q, q, q // 2), object)


def test_launch_rejections():
    a = r.Radiator(16, 16, 0, True)
    p = empty()
    for bad in (p, p[0], p.astype(float)):
        with pytest.raises(ValueError):
            a.start(bad)
    p[0, 0, 0, 0] = True
    with pytest.raises(TypeError):
        a.start(p)
    p[0, 0, 0, 0] = 1
    p[0, 0, 0, 1] = 1
    with pytest.raises(ValueError):
        a.start(p)


def test_all_east():
    # G maps (-1,1,1,1)/2 to the east port. Flux wraps the x seam.
    a = r.Radiator(16, 16, 0, True)
    p = empty()
    p[:, 8, -1, 0] = [-1, 1, 1, 1]
    s = a.start(p)
    p[:] = 0
    assert s.d == 4 and s.psi[0, 8, -1, 0] == -1
    with pytest.raises(ValueError):
        s.psi[0, 8, -1, 0] = 0
    x = a.step(s)
    assert x.psi[2, 8, 0, 0] == 4
    assert x.j[0, 8, -1, 0] == 4 * x.d
    assert np.count_nonzero(x.j) == 1 and np.array_equal(x.e, -x.j)
    assert not x.b.any() and run.account(x) == (0, 0, 8, -8)
    y = a.step(x)
    assert y.b[8, -1, 0] == y.d and y.b[7, -1, 0] == -y.d
    assert y.links[0, 8, -1] == 1 and y.a[0, 8, -1, 0] == y.d
    assert not s.e.any()
    with pytest.raises(ValueError, match="joint energy"):
        a.audit(replace(y, support=y.support + 1))


def test_feedback_needs_interference():
    p = empty()
    p[:, 3, 4, 0] = [-1, 1, 1, 1]
    p[2, 3, 5, 4] = 1
    a, b = (r.Radiator(16, 16, 0, on) for on in (False, True))
    x, y = a.start(p), b.start(p)
    for t in range(1, 4):
        x, y = a.step(x), b.step(y)
        assert np.array_equal(x.links, y.links) == (t < 2)
        assert np.array_equal(x.e, y.e) == (t < 3)
        assert np.array_equal(x.rho, y.rho) == (t < 3)


def test_locality():
    a = r.Radiator(16, 16, 1, True)
    p = empty()
    p[1, 6, 4, 0] = 1
    p[2, 2, 2, 0] = 5
    q = p.copy()
    q[2, 2, 2, 0] = -5
    x, y = a.start(p), a.start(q)
    # Same divisor. Outside the periodic square of radius t no change is possible.
    z = (np.arange(16) - 2 + 8) % 16 - 8
    for t in range(1, 5):
        x, y = a.step(x), a.step(y)
        outside = np.maximum(abs(z), abs(z[:, None])) > t
        for name in ("psi", "e", "a", "j", "links"):
            assert np.array_equal(getattr(x, name)[:, outside], getattr(y, name)[:, outside])
        for name in ("b", "rho"):
            assert np.array_equal(getattr(x, name)[outside], getattr(y, name)[outside])


def test_ties_and_refinement():
    vals = np.zeros((8, 4), object)
    vals[:, 0] = [-7, -5, -3, -1, 1, 3, 5, 7]
    assert r.quantize(vals, 2).tolist() == [12, 14, 14, 0, 0, 2, 2, 4]
    n = 1 << 140
    floor = isqrt(2 * n * n)
    # Fixed 80-bit approximations cannot distinguish these neighbours.
    close = np.array([[1 - floor, 0, n, 0], [-floor, 0, n, 0]], object)
    assert r.quantize(close, 2).tolist() == [1, 0]


def polynomial(a, b, conj=False):
    # Bare multiplication modulo z^d+1, independent of subring and trace code.
    v = [0] * len(a)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            k = (-i if conj else i) + j
            v[k % len(v)] += (-1 if k // len(v) % 2 else 1) * x * y
    return v


def expand(x):
    return [*x, 0, *(-int(u) for u in x[:0:-1])]


@pytest.mark.parametrize("q", [16, 32])
def test_fold(q):
    d = q // 2
    a = np.array([(-1) ** i * ((1 << 127) + i * i + i + 2) for i in range(d)], object)
    b = np.array([j**3 - 77 for j in range(d)], object)
    assert r.correlation(a, b).tolist() == polynomial(a, b, True)
    u, v = r.weights(a), r.weights(b)
    assert expand(u) == polynomial(a, a, True)
    assert expand(r.dot(u, v)) == polynomial(expand(u), expand(v))
    for k in range(q):
        assert np.array_equal(r.weights(r.rot(a, k)), u)


@pytest.mark.parametrize("q", [16, 32])
@pytest.mark.parametrize("g", [0, 1])
def test_static_xb7(q, g):
    p = empty(q)
    p[:, 0, 1, 0] = [3, -4, 5, 2]
    p[:, 1, 1, q // 4] = [-4, 3, 1, 2]
    a = r.Radiator(q, q, g, False)
    old = Walk(snapshot(1, q), g, G)
    x = a.start(p)
    for _ in range(2):
        nxt = a.step(x)
        assert np.array_equal(nxt.psi, old.step(x.psi))
        assert np.array_equal(nxt.k, 4 * x.k)
        x = nxt


def test_energy_from_instantaneous_slice():
    p = empty()
    # Odd initial overlap coefficients and a link that actually switches.
    p[0, 8, 9, 0] = 1
    p[3, 9, 9, 0] = 1
    p[:, 8, 8, 0] = [-2, 2, 2, 2]
    a = r.Radiator(16, 16, 0, True)
    s = a.start(p)
    z = np.exp(2j * np.pi / 16)
    basis = z ** np.arange(8)
    cosine = np.r_[1.0, 2 * basis.real[1:4]]
    history = []
    for _ in range(10):
        psi = (s.psi.astype(float) @ basis) / np.sqrt(float(s.d))
        out = psi.sum(0) / 2 - psi
        ax, ay = z**s.links
        target = np.stack(
            (
                ax.conj() * np.roll(out[2], -1, 1),
                ay.conj() * np.roll(out[3], -1, 0),
                np.roll(ax * out[0], 1, 1),
                np.roll(ay * out[1], 1, 0),
            )
        )
        overlap = np.vdot(psi, target)
        ex, ey = s.e.astype(float) @ cosine / s.d
        b = s.b.astype(float) @ cosine / s.d
        ce = np.roll(ey, -1, 1) - ey - np.roll(ex, -1, 0) + ex
        h = np.sum(ex**2 + ey**2 + 4 * b**2 - ce * b) / 2
        k, u, field, support = run.account(s)
        assert (k, u, field) == pytest.approx((-overlap.imag, overlap.real, h), abs=1e-12, rel=1e-12)
        history.append((k, field, support))
        assert k + field + support == pytest.approx(history[0][0], abs=1e-12)
        s = a.step(s)
    assert np.ptp(np.asarray(history)[:, 0]) > 1e-6


@pytest.mark.parametrize("q", [16, 32])
def test_instruments(q):
    args = mutants.waves(q)
    m = metrics.measure(*args)
    assert m["orbit"] and m["radiation"] and (m["arrival16"], m["arrival24"]) == (32, 48)
    _, c, cut, a, b, e, j = args
    assert not metrics.measure(q, c, cut, a, b, -e, j)["outward"]
    assert not metrics.measure(q, c, cut, a, b, e, e)["clean"]
    args[4][:] = 0
    assert not metrics.measure(*args)["radiation"]
    args[4][0, 0] = np.nan
    with pytest.raises(ValueError):
        metrics.measure(*args)


def test_mutants():
    edits = mutants.EDITS
    assert len(edits) >= 16 and len(set(row[0] for row in edits)) == len(edits)
    for name, *edit in edits:
        assert mutants.trial(*edit), name
