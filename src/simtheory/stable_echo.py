"""XB-11b optical observer. Only projected records cross the ledger boundary."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

N = 128
STEPS = 48
BINS = 256


def check(ok, why):
    if not ok:
        raise ArithmeticError(why)


def finite(*arrays):
    check(all(np.isfinite(a).all() for a in arrays), "nonfinite observation or solve")


@dataclass
class Stats:
    # Each entry counts systems (two least-squares calls per system).
    rows: dict = field(default_factory=dict)

    def add(self, name, condition, relative, absolute):
        n, c, r, a = self.rows.get(name, (0, 0, 0, 0))
        self.rows[name] = (n + 1, max(c, condition), max(r, relative), max(a, absolute))


def solve(a, b, stats, kind, stencil=None):
    """Checked complex SVD least squares with one mandatory correction."""
    a = np.asarray(a, dtype=np.complex128)
    b = np.asarray(b, dtype=np.complex128)
    finite(a, b)
    m, n = a.shape
    check(0 < m <= n and b.shape == (m,), "system dimensions")
    data = m < n
    scale = np.linalg.norm(a, axis=1) if data else np.ones(m)
    finite(scale)
    check((scale > 0).all(), "zero row")
    matrix = a / scale[:, None]
    finite(matrix)

    def fit(y):
        rhs = y / scale
        finite(rhs)
        x, _, rank, s = np.linalg.lstsq(matrix, rhs, rcond=None)
        finite(x, s)
        check(rank == m and s[-1] > 0, f"{kind} rank {rank}/{m}")
        cond = s[0] / s[-1]
        check(cond <= (1e8 if data else 1e6), f"{kind} condition {cond}")
        return x, cond

    def residual(x):
        if stencil is None:
            ax = (a * x).sum(axis=1)
        else:
            low, main, high = stencil
            ax = low * np.roll(x, 1) + main * x + high * np.roll(x, -1)
        return b - ax

    x, c1 = fit(b)
    correction, c2 = fit(residual(x))
    x = x + correction
    diff = residual(x)
    absolute, norm = np.linalg.norm(diff), np.linalg.norm(b)
    finite(x, diff, absolute, norm)
    if norm == 0:
        check(not b.any() and not x.any() and not diff.any(), "zero RHS")
        relative = 0.0
    else:
        relative = float(absolute / norm)
    check(relative <= (1e-8 if data else 1e-10), f"{kind} relative residual {relative}")
    check(not data or absolute <= 1e-8, f"{kind} absolute residual {absolute}")
    stats.add(kind, max(c1, c2), relative, absolute)
    return x


def inverse(a, d):
    """Coefficients of the inverse of a I + d R where R² = -I."""
    den = a * a + d * d
    finite(a, d, den)
    check(den != 0, "singular response")
    ans = a / den, -d / den
    finite(*ans)
    return ans


def response(h, turn, coupling):
    a, d = inverse(h, -turn)
    return inverse(h + coupling * a, coupling * d)


def ports(z, theta):
    center = np.exp(-0.5j * theta)
    cosine = (1 + (z - 1) ** 2 / z) / np.cos(theta / 2)
    if abs(abs(z) - 1) < 1e-13:
        check(abs(cosine.imag) < 1e-12 and abs(cosine.real) < 1, "no incident mode")
        root = np.exp(-1j * np.arccos(cosine.real))
    else:
        disc = np.sqrt(cosine**2 - 1 + 0j)
        root = max((cosine + disc, cosine - disc), key=abs)
        check(abs(z) > 1 and abs(root) > 1, "outgoing root")
    return center / root, center * root


def operator(z, theta, t, slab):
    """Three cyclic coefficients and two vector coefficients for the force."""
    h = z - 1
    check(h != 0, "zero frequency")
    c = np.array([1, -1])
    d = np.array([-1, np.exp(1j * theta)])
    H = np.tile(np.eye(2, dtype=complex) / h, (N, 1, 1))
    if slab:
        a, b = response(h, t * (z + 1), z / 4)
        H[:2] = [[a, -b], [b, a]]
    here = c @ H
    ahead = np.roll(d @ H, -1, axis=0)
    low = z * (here @ d.conj())
    main = 4 * h + z * (here @ c + ahead @ d.conj())
    high = z * (ahead @ c)
    return (low, main, high), here, ahead


def reflect(z, theta, t, stats):
    fwd, rev = ports(z, theta)
    (lo, main, hi), _, _ = operator(z, theta, t, True)
    a = [[main[-1] + lo[-1] / rev, hi[-1], 0],
         [lo[0], main[0], hi[0]],
         [0, lo[1], main[1] + hi[1] * fwd]]
    b = [-lo[-1] * (1 / fwd - 1 / rev), 0, 0]
    return complex(solve(a, b, stats, "interface")[0] - 1)


def forced(z, theta, t, j, slab, stats):
    bands, here, ahead = operator(z, theta, t, slab)
    lo, main, hi = bands
    rhs = (here * j + ahead * np.roll(j, -1, axis=0)).sum(axis=1)
    i = np.arange(N)
    matrix = np.diag(main)
    matrix[i, i - 1] = lo
    matrix[i, (i + 1) % N] = hi
    return solve(matrix, rhs, stats, "slab" if slab else "vacuum", bands)[-1]


def taper():
    return np.sin(np.pi * np.arange(STEPS) / (STEPS - 1)) ** 2


def incident_mask():
    return ((np.arange(N) + N // 2) % N - N // 2 <= -2)[:, None]


def echo(record, theta, t, stats):
    _, _, b, j = record
    radius = np.exp(32 / BINS)
    undo = radius ** np.arange(STEPS)
    currents = np.fft.fft(j / undo[:, None, None], n=BINS, axis=0)
    left = incident_mask()
    spectra = np.empty((BINS, 3), complex)
    for k, current in enumerate(currents):
        z = radius * np.exp(2j * np.pi * k / BINS)
        inc = forced(z, theta, t, current * left, False, stats)
        other = forced(z, theta, t, current * ~left, True, stats)
        spectra[k] = inc, other, inc * reflect(z, theta, t, stats)
    inc, other, target = np.fft.ifft(spectra, axis=0)[:STEPS].T * undo
    observed = b[:STEPS, -1] - inc - other
    norm = np.linalg.norm(taper() * target)
    check(norm > 0, "zero predicted echo")
    error = np.linalg.norm(taper() * (observed - target)) / norm
    finite(norm, error)
    return float(norm), float(error)


def synthesize(records, z, theta, stats):
    """Infer both optical and local responses without a material model."""
    fwd, rev = ports(z, theta)
    scatter, hall, probes, momenta = [], [], [], []
    window = taper()
    layers = [-1, 0, 1, 2]
    for e, p, b, j in records:
        v = np.column_stack((e[:, layers].reshape(49, 8), p[:, :2].reshape(49, 4), b[:, [-1, 0, 1]]))
        left = b[1:, -2] / z - b[:-1, -1] / rev
        right = b[1:, 2] / z - fwd * b[:-1, 1]
        eq = np.column_stack((v[1:] - z * v[:-1], j[:, layers].reshape(48, 8), left, right))
        scatter.append(eq.T * window)
        probes.append(b[:-1, -1] * window)
        local = np.column_stack((p[1:, 0] - z * p[:-1, 0], e[:-1, 0]))
        hall.append(local.T * window)
        momenta.append(p[:-1, 0].T * window)
    rhs = np.zeros(25, complex)
    rhs[-2] = 1 / fwd - 1 / rev
    weights = solve(np.hstack(scatter), rhs, stats, "optical")
    r = np.concatenate(probes) @ weights - 1
    drive = solve(np.hstack(hall), [0, 0, 1, 0], stats, "local")
    px, py = np.hstack(momenta) @ drive
    finite(r, px, py)
    check(abs(px) > 1e-8, "weak longitudinal drive")
    return complex(r), complex(py / px)


def phase(a, b):
    """Principal phase of a relative to b, robust at the branch cut."""
    finite(a, b)
    check(abs(a) > 0 and abs(b) > 0, "undefined phase")
    return float(np.angle(a * np.conj(b)))


def geometry(w, theta):
    """Wave-normal, ray and continuum tilt (degrees), total and angular Δ|k|."""
    delta = theta / 2
    base = 1 - 4 * np.sin(w / 2) ** 2
    f = np.arccos(base / np.cos(delta))
    vx, vy = np.sin(f + delta), np.sin(f - delta)
    q = theta / np.sqrt(2)
    k = np.hypot(np.sqrt(2) * f, q)
    angles = np.degrees([np.arctan2(delta, f), np.arctan2(vx - vy, vx + vy), np.arcsin(q / (2 * w))])
    values = (*angles, k - 2 * w, k - np.sqrt(2) * np.arccos(base))
    finite(values)
    return values


def continuum(w, theta, t, stats, u=0.25):
    """Continuous slab with the same frequency, tangential k and thickness."""
    q = theta / np.sqrt(2)
    a, d = response(-1j * w, 2 * t, u)
    kn = np.sqrt(complex((4j * w / a - q * q).real, 0))
    k0 = np.sqrt(4 * w * w - q * q)
    yp, ym = 1j * (d * q + a * kn), 1j * (d * q - a * kn)
    vp, vm = -k0 / w, k0 / w
    s = np.exp(1j * kn * np.sqrt(2))
    # Unknowns r, internal forward, internal backward, transmitted.
    matrix = [[1, -1, -1, 0], [vm, -yp, -ym, 0],
              [0, s, 1 / s, -1], [0, s * yp, ym / s, -vp]]
    return complex(solve(matrix, [-1, -vp, 0, 0], stats, "continuum")[0])
