"""Independent fixed-box reference, matched controls and XB-9f boundary tests."""

from fractions import Fraction as Q

import numpy as np
import pytest

from experiments import walk_radiate9f as run
from simtheory import far_field as ff
from simtheory import far_source as fs


def test_plan(tmp_path):
    fs.freeze()
    bad = tmp_path / "plan"
    bad.write_bytes(fs.PLAN.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration drift"):
        fs.freeze(bad)


def test_margin():
    ff.domain(986, 768, 213, ff.CUTS)
    with pytest.raises(ValueError, match="causal margin"):
        ff.domain(985, 768, 213, ff.CUTS)
    a = np.zeros((2, 192, 192), dtype=object)
    a[0, 96-87, 96+87] = 1
    assert fs.inside(a, 87)
    a[1, 96, 96-88] = 1
    assert not fs.inside(a, 87)


def test_checkpoint():
    j = np.zeros(fs.SHAPE, dtype=object)
    j[0, 3, 110], j[1, 105, 130] = -(1 << 309) + 13, 1 << 310
    assert np.array_equal(fs.decode(fs.encode(j)), j)


def test_integer_support():
    a = np.zeros((2, 10, 10), dtype=object)
    ff.local_current(a, 5, 8)
    a[0, 5, 2] = 42
    with pytest.raises(ValueError, match="current support"):
        ff.local_current(a, 5, 8)
    a[0, 5, 2] = 0.0
    with pytest.raises(ValueError, match="plain integer"):
        ff.local_current(a, 5, 8)


def test_envelope():
    rows = [np.array([t, 1-t*t], dtype=object) for t in range(1, 80)]
    seq, d = run.drives(rows, 4)
    seq = list(seq)
    assert d == 512 * 1600**2 * fs.UNIT
    assert all(np.array_equal(v, 4 * (t*(80-t))**2 * rows[t-1]) for t, v in enumerate(seq, 1))
    assert fs.P[0] == fs.P[-1] == 79**2 and fs.P[39] == fs.PEAK


def test_mean():
    rows = [np.array([t*t, 1-t], dtype=object) for t in range(1, 80)]
    drive, d = run.drives(rows, 4)
    mean, h = run.drives(rows, "mean")
    seq = list(mean)
    assert np.array_equal(sum(drive) * h, sum(seq) * d)
    assert np.array_equal(seq[0] * 1600**2, seq[39] * 79**2)


def test_controls():
    energy, peak, null = ff.controls()
    assert energy > 0 and peak == Q(636, 128 * 4096)
    assert null == Q(1, 128**2 * 8)


def test_stencil():
    old = np.arange(196, dtype=object).reshape(14, 14) - 27
    now = old**2 + 3*old
    src = np.arange(36, dtype=object).reshape(6, 6) - 9
    got = ff.next_a(old, now, src, 64, 6)
    for y, x in np.ndindex(12, 12):
        i, j = y+1, x+1
        want = 4 * now[i, j] - 16 * old[i, j]
        want += sum(now[i+a, j+b] for a, b in ((-1, 0), (1, 0), (0, 1), (0, -1)))
        if 3 <= y < 9 and 3 <= x < 9:
            want += 64 * src[y-3, x-3]
        assert got[y, x] == want
    with pytest.raises(ValueError, match="read halo"):
        ff.next_a(old, now, src, 1, 7)


def test_edges():
    y, x = np.indices((18, 18)).astype(object) - 9
    a, z = 2*x*y*y + x + 2*y, x*x + y**3 - 9
    sides, probes = ff.boundary(a, z, 4)
    b = z - 4*a
    f = z + 4*a
    for k, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        want = 0
        for s in range(-4, 4):
            i = 9 + (s if dx else (3 if dy > 0 else -4))
            j = 9 + (s if dy else (3 if dx > 0 else -4))
            bs = b[i, j] + b[i+dy, j+dx]
            want += (f[i, j] - f[i+dy, j+dx]) * bs
            if s == 0:
                assert probes[k] == bs
        assert sides[k] == want


def test_direct_reference():
    """Fixed, unpruned, first-order Yee with explicit side slices. No A or lr calls."""
    d, cut, end, k = 1237, (8, 11, 14), 52, 80
    js = np.zeros((5, 2, 10, 10), dtype=object)
    for t, j in enumerate(js, 1):
        j[0, 5, 5] = t*t
        j[1, 6, 4] = 1-3*t
        j[1, 4, 6] = -1
    got = ff.receive(js, d, len(js), end, cut, k)
    ex, ey, b = (np.zeros((2*k, 2*k), dtype=object) for _ in range(3))
    f = {r: [0] * 4 for r in cut}
    for t in range(1, end+1):
        b = 4*b - (np.roll(ey, -1, 1) - ey) + np.roll(ex, -1, 0) - ex
        x = 4*ex + b - np.roll(b, 1, 0)
        y = 4*ey - b + np.roll(b, 1, 1)
        if t <= len(js):
            for field, j in zip((x, y), js[t-1], strict=True):
                field[k-5:k+5, k-5:k+5] -= j * 4**t
        fx = (y+4*ey) * (b + np.roll(b, 1, 1))
        fy = -(x+4*ex) * (b + np.roll(b, 1, 0))
        for r in cut:
            l, h = k-r, k+r
            s = slice(l, h)
            additions = [sum(fx[s, h]), sum(fy[h, s]), -sum(fx[s, l]), -sum(fy[l, s])]
            f[r] = [16 * old + change for old, change in zip(f[r], additions, strict=True)]
            probe = (b[k, h]+b[k, h-1], b[h, k]+b[h-1, k], b[k, l]+b[k, l-1], b[l, k]+b[l-1, k])
            assert got.traces[r][t-1] == tuple(z*4**(end-t) for z in probe)
        ex, ey = x, y
    for r in cut:
        assert got.sides[r] == tuple(Q(z, 4*(d*4**end)**2) for z in f[r])
    got.stored[11] += Q(1, 10**40)
    with pytest.raises(ValueError, match="square balance"):
        got.verify()


def test_centroid():
    assert run.centroid([0, -1, 2, 0]) == Q(14, 5)
    assert run.centroid([0, 0]) is None


def test_speed():
    lag = 32 / run.V
    assert run.on_time(50, 50 + lag*Q(27, 25), 32)
    assert not run.on_time(50, 50 + lag*Q(22, 25), 32)
    assert not run.on_time(50, 50, 32)
    assert not run.on_time(None, 50, 32)


def test_scaling():
    assert run.scaled(9, 3, 16)
    assert not run.scaled(12, 3, 16)
    assert not run.scaled(1+Q(1, 10**60), 1, 16)


def test_energy_limits():
    assert run.radial(200, 198, 2) == (True, False)
    assert run.radial(200, 199, 1) == (True, False)
    assert run.radial(200, 201-Q(1, 10**40), -1+Q(1, 10**40)) == (True, True)
    assert run.radial(200, 203, -3) == (False, False)
    assert not run.limits(Q(1), [Q(1, 800)]*4)
    assert not run.limits(Q(1), [1, 1, 1, 0])


def test_contrast():
    assert run.contrast(4, 1)
    assert not run.contrast(4, 1 + Q(1, 10**20))
    assert not run.contrast(0, 0)


def test_spectrum():
    # Independent rFFT is a test oracle, never the gate implementation.
    traces = [[(i*i + 3*a*i) % 101 - 44 for a in range(4)] for i in range(ff.END)]
    amp, part = run.spectral(traces, 3)
    ft = np.fft.rfft(np.array(traces), n=1024, axis=0)
    band = 2 * np.sum(abs(ft[36:69])**2) / 1024
    assert abs(float(amp * (3 * 4**ff.END)**2) / band - 1) < 1e-13
    assert abs(float(part) - band / np.sum(np.array(traces)**2)) < 1e-13
    assert run.spectral([(0, 0, 0, 0)] * ff.END, 4) == (0, 0)
