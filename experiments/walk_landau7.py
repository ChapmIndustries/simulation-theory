"""XB-7. Static field, two coins. Physical failures are part of the record."""
import math
from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory.contracts.lattice_em import DIRS
from simtheory.contracts.rational_phase_walk import BASE_Q, Orbit, link, rotate
from simtheory.contracts.walk_magnetic import G, H, Walk, empty, frame, grid, snapshot
from simtheory.contracts.walk_waves import Mesh, bar, mul, require, transport

REG = Path(__file__).resolve().parents[1] / "runs/2026-12-26_walk_landau7_REGISTRATION.md"
COR = REG.with_name("2026-12-26_walk_landau7_coefficients_REGISTRATION.md")
SHA = "609a54a2465e6607343dbcf87af7226ff3b78534193a595eb4f6f4631a13594b"
FIX = "10d9d0fad72de72bd87114cf1058d09bc480599058a64e1ffe726829e4da76e5"
CASES = ((1, 8), (3, 8), (1, 16), (3, 16), (5, 16), (7, 16), (1, 32))
TWISTS = ((0., 0.), (math.pi, math.pi), (.37, 1.11))
TAU = 2 * math.pi


def freeze(reg=REG, cor=COR):
    for path, digest in ((reg, SHA), (cor, FIX)):
        require(sha256(path.read_bytes()).hexdigest() == digest, "registration mismatch")


def polynomial(p, q):
    """Transfer trace + 2. Ascending s powers, each in basis 1,z,...,z^(q/2-1)."""
    if q not in (8, 16, 32) or math.gcd(p, q) != 1:
        raise ValueError("magnetic period")
    d = q // 2
    a = np.zeros((q + 1, d, 2), dtype=object)
    b = a.copy()
    a[0, 0, 0] = b[0, 0, 1] = 1
    for x in range(q):
        # a,b are the two rows. Shift the coefficients in z antiperiodically.
        ext = np.concatenate((a, -a), axis=1)
        v = np.roll(ext, p * x, axis=1)[:, :d] + np.roll(ext, -p * x, axis=1)[:, :d]
        a, b = np.roll(a, 1, axis=0) - v - b, a  # degree before shift < q
    trace = a[:, :, 0] + b[:, :, 1]
    trace[0, 0] += 2
    return tuple(map(tuple, trace.tolist()))


def check_coefficients(poly, p, q):
    """Enforce XB-7C and return the original XB-7 cancellation verdict."""
    d = q // 2
    one = (1,) + (0,) * (d - 1)
    if len(poly) != q + 1 or poly[q] != one:
        raise ValueError("monic degree")
    for row in poly:
        if len(row) != d or any(type(v) is not int for v in row):
            raise ValueError("integer coefficient vector")
        if any(row[j] != -row[d - j] for j in range(1, d)):
            raise ValueError("nonreal coefficient")
    expected = [0] * d
    for k in (p, -p):
        expected[k % d] += q if k % q >= d else -q
    if poly[q - 4][1:] != tuple(expected[1:]):
        raise ValueError("plaquette coefficient")
    return all(not any(row[1:]) for row in poly)


def _real_bounds(q):
    """Outward integer bounds on 2*cos(2*pi*j/q) in units of 2^-256."""
    scale = 1 << 256
    lo = hi = 0  # q=4
    for _ in range(q.bit_length() - 3):
        lo = math.isqrt((2 * scale + lo) * scale)
        hi = math.isqrt((2 * scale + hi) * scale) + 1
    bounds = [(2 * scale, 2 * scale), (lo, hi)]
    for _ in range(2, q // 4):
        # Both factors in this product are positive in this range.
        a, b = bounds[-1]
        c, d = bounds[-2]
        bounds.append((lo * a // scale - d, -((-hi * b) // scale) - c))
    bounds[0] = (scale, scale)  # rational part has coefficient one
    return bounds


def certify(poly, rhs, roots):
    """Certify both multiplicity and all corner roots in s=4μ by degree count."""
    q = len(poly) - 1
    if rhs not in (-4, 4) or len(roots) != q or not np.isfinite(roots).all():
        raise ValueError("corner data")
    bounds = _real_bounds(q)
    den = 10**12
    rows = [list(row) for row in poly]
    rows[0][0] -= int(rhs)
    mult = next(i for i, row in enumerate(rows) if any(row))
    if mult not in (0, 2):
        raise ValueError("central multiplicity")

    def sign(n):
        # Evaluate den^q (P(n/den)-rhs) over integers before enclosing its real embedding.
        weights = [n**i * den ** (q - i) for i in range(q + 1)]
        low = high = 0
        for j, (a, b) in enumerate(bounds):
            v = sum(w * row[j] for w, row in zip(weights, rows, strict=True))
            low += min(a * v, b * v)
            high += max(a * v, b * v)
        if low <= 0 <= high:
            raise ValueError("uncertified sign")
        return 1 if low > 0 else -1

    last = -5 * den
    zeros = 0
    for root in roots:
        n = round(float(root) * den)
        if abs(n) <= 100:
            if last > 0 or zeros >= mult:
                raise ValueError("unexpected zero")
            zeros += 1
            last = 0
        else:
            left, right = n - 100, n + 100
            if left <= last or sign(left) == sign(right):
                raise ValueError("overlap or missing sign change")
            last = right
    if zeros != mult:
        raise ValueError("missing zero")
    return 200 / den


def harper(p, q, tx=0., ty=0.):
    """4D in a cell with twists q*kx, q*ky, centre-index coordinates."""
    x = np.arange(q) - q // 2
    west = np.roll(np.eye(q, dtype=complex), 1, axis=0)
    west[0, -1] = np.exp(-1j * tx)
    return west + west.conj().T + np.diag(2 * np.cos((ty - TAU * p * x) / q))


def angles(p, q, tx=0., ty=0.):
    return np.arccos(np.linalg.eigvalsh(harper(p, q, tx, ty))[::-1] / 4)


def h_angles(q, tx=0., ty=0.):
    a = math.acos(2.0**(-q // 2) * math.cos((tx - ty) / 2))
    return np.array([(TAU * m + s * a - (tx + ty) / 2) / q for m in range(q) for s in (-1, 1)])


def direct(p, q, tx, ty, rule):
    """Independent dense one-step scatter. Bloch phase distributed on all hops."""
    coin = (np.kron(np.eye(2), [[1, 1], [1, -1]]) / math.sqrt(2)
            if rule == H else np.full((4, 4), .5) - np.eye(4))
    u = np.zeros((4*q, 4*q), complex)
    for i in range(q):
        for d, (dx, dy) in enumerate(DIRS):
            slot = d if rule == H else (d + 2) % 4
            phase = (dy * (TAU * p * (i - q // 2) - ty) - dx * tx) / q
            u[4*((i+dx) % q) + slot, 4*i:4*i+4] = np.exp(1j * phase) * coin[d]
    return u


def compare_unitary(u, predicted):
    require(np.max(abs(u.conj().T @ u - np.eye(len(u)))) <= 2e-7, "unitarity")
    target = np.sort(np.angle(np.exp(1j * predicted)))
    actual = np.sort(np.angle(np.linalg.eigvals(u)))
    require(len(actual) == len(target), "multiplicity")
    # Circular bijection also handles a degenerate cluster straddling the phase cut.
    error = min(max(abs(np.exp(1j * (actual - np.roll(target, j))) - 1)) for j in range(len(u)))
    require(error <= 2e-7, "one-step spectrum")


def band(p, q):
    poly = polynomial(p, q)
    cancellation = check_coefficients(poly, p, q)
    edges = []
    for i, (tx, ty) in enumerate(TWISTS):
        roots = np.linalg.eigvalsh(harper(p, q, tx, ty))
        if i < 2:
            require(certify(poly, 4 if i == 0 else -4, roots) <= 1e-9, "root width")
        w = np.arccos(roots[::-1] / 4)
        edges.append(w)
        hs = np.r_[h_angles(q, tx, ty), h_angles(q, -tx, -ty)]
        gs = np.r_[w, -w, np.zeros(q), np.full(q, math.pi)]
        compare_unitary(direct(p, q, tx, ty, H), hs)
        compare_unitary(direct(p, q, tx, ty, G), gs)
    w = edges[0]
    gap = w[1] - w[0]
    widths = abs(edges[1] - w)
    h_gap = 2 * math.acos(2 ** (-q // 2)) / q
    h_flat = math.pi / q <= .01 * h_gap
    if p == 1 and q >= 16:
        require(max(widths[:2]) <= .01 * gap, "G low bands")
    print(f"flux={p}/{q} H_diagonal/gap={math.pi/q/h_gap:.6f} G_w0={w[0]:.9f} G_w1={w[1]:.9f} "
          f"widths={widths[0]:.11f},{widths[1]:.11f} coeff_Z={verdict(cancellation)}")
    print("  P ascending " + " ".join(f"{j}=" + ",".join(map(str, row)) for j, row in enumerate(poly) if any(row)))
    if p == 1:
        print(f"  H_beat={TAU/h_gap:.7f} G_T={TAU/gap:.7f} small_B={math.sqrt(math.pi/q):.7f},"
              f"{math.sqrt(3*math.pi/q):.7f}")
    return w, h_flat, cancellation


def verdict(ok):
    return "PASS" if ok else "FAIL"


def cayley_check():
    """Cross the q=4 overlap with production transport, all channels and rational frames."""
    m = Mesh(4, 4)
    psi = empty(4)
    for j in range(psi.size):
        psi.flat[j] = (19*j + j*j) % 29 - 14
    a, b, den = link(BASE_Q, BASE_Q // 512)
    frames = [(a, b) if i % 3 else (den, 0) for i in range(16)]
    for gauge in (0, 1):
        walk = Walk(snapshot(1, 4), gauge, H)
        hops = []
        for i, (r, u, _, _) in enumerate(m.near):
            x, y = i % 4 - 2, i // 4 - 2
            phases = (-y, 0) if gauge else (0, x)
            hops.append(tuple(rotate(mul(frames[j], bar(frames[i])), k)
                              for j, k in zip((r, u), phases, strict=True)))

        def framed(arr):
            return tuple(Orbit(tuple(mul(tuple(pair), g) for pair in row))
                         for row, g in zip(arr.reshape(4, 16, 2).transpose(1, 0, 2), frames, strict=True))

        inp = framed(psi)
        expected = framed(walk.step(psi) * den**2)
        require(all(transport(inp, hops, adj, i) == expected[i] for i, adj in enumerate(m.near)), "H overlap")


def readout(raw, divisor):
    """Evaluate a copy at the physical complex embedding, never reinsert it."""
    d = raw.shape[-1]
    return (raw.astype(float) / divisor) @ np.exp(1j * math.pi * np.arange(d) / d)


def paired(psi, rule, steps, magnetic, stripe=False):
    """Every static run is paired, either gauges A/B or fluxes zero/one."""
    q = psi.shape[1]
    p = int(magnetic)
    left = Walk(snapshot(p, q), 0, rule)
    right = Walk(snapshot(1 if magnetic else q, q), int(magnetic), rule)
    transform = frame(p, q)
    a, b = psi, transform(psi)
    norm0 = sum(n*n for n in psi.flat)
    require(norm0 > 0 and not np.any(psi[..., 1:q//4]) and not np.any(psi[..., q//4+1:]), "Gaussian input")
    x, y = grid(q)
    for t in range(steps + 1):
        require(np.array_equal(b, transform(a)), "gauge or flux-one identity")
        scale = left.factor**t
        # The signed permutation preserves the sum over every conjugate embedding.
        require(sum((a*a).flat) == norm0 * scale, "integer trace norm")
        if stripe:
            mask = (x + y - t) % q == 0
            require(np.array_equal(a[2:, :, :, 0], np.stack([mask, mask]).astype(object) * (1 << t))
                    and not np.any(a[:2]) and not np.any(a[..., 1:]), "ballistic stripe")
        spin = readout(a, math.sqrt(norm0 * scale))
        require(abs((abs(spin)**2).sum() - 1) <= 1e-9, "measured norm")
        yield spin
        if t < steps:
            a, b = left.step(a), right.step(b)


def pencil(signal):
    """Return sorted signed phases and weights. No spectrum, q or rank input."""
    y = np.asarray(signal, complex)
    require(len(y) >= 5 and len(y) % 2 and np.isfinite(y).all(), "bad record")
    n = len(y) // 2
    i = np.arange(n)
    matrix = y[i[:, None] + i]
    lagged = y[i[:, None] + i + 1]
    u, s, v = np.linalg.svd(matrix, full_matrices=False)
    keep = s > 1e-8 * s[0]
    require(keep.any(), "no peaks")
    pencil_matrix = (u[:, keep].conj().T @ lagged @ v[keep].conj().T) / s[keep]
    poles = np.linalg.eigvals(pencil_matrix)
    require(max(abs(abs(poles) - 1)) <= 1e-5, "damped peaks")
    poles = poles[np.argsort(np.angle(poles))]
    model = poles[None, :] ** np.arange(len(y))[:, None]
    weights = np.linalg.lstsq(model, y, rcond=None)[0]
    require(max(abs(model @ weights - y)) <= 1e-6, "poor reconstruction")
    return np.angle(poles), weights


def local(rule, q, w):
    a = empty(q)
    c = q // 2
    a[:1 if rule == H else 4, c, c, 0] = 1
    record = []
    for spin in paired(a, rule, 8*q, True):
        record.append(spin[0, c, c] if rule == H else spin[:, c, c].sum()/2)
    freq, weight = pencil(record)
    t = np.arange(len(record))
    if rule == H:
        want = np.angle(np.exp(1j * h_angles(q)))
        analytic = np.where(t % q == 0, np.cos((t//q) * math.acos(2**(-q//2))), 0.)
    else:
        want = np.r_[w, -w]
        analytic = np.cos(np.outer(t, w)).mean(axis=1)
    lines, counts = np.unique(np.round(want, 12), return_counts=True)
    require(max(abs(analytic - record)) <= 1e-8, "local recurrence")
    require(len(lines) == len(freq), "missing or extra line")
    require(max(abs(weight - counts / (2*q))) <= 1e-5, "line weights")
    err = max(abs(freq - lines) / abs(lines))
    require(err <= .01, "line frequency")
    print(f"local {'H' if rule == H else 'G'} q={q} lines={len(freq)} max_rel={err:.8f} "
          "positive=" + ",".join(f"{x:.8f}" for x in freq if x > 0))
    return freq


def diagonal(q, freq):
    a = empty(q)
    a[0, q//2, q//2, 0] = a[1, q//2, q//2, q//4] = 1
    paths = []
    for magnetic in (False, True):
        pos = [0j]
        for t, spin in enumerate(paired(a, H, 4*q, magnetic)):
            if t:
                e, n, w, s = (abs(spin)**2).sum(axis=(1, 2))
                pos.append(pos[-1] + complex(e-w, n-s))
            require(abs(pos[t].real + pos[t].imag - t) <= 1e-9, "directed cover")
            if not magnetic:
                require(abs(pos[t] - (.5 + .5j) * t) <= 1e-9, "zero-field ray")
        paths.append(np.array(pos))
    pred = math.pi * q / math.acos(2**(-q//2))
    beat = TAU / (min(freq[freq > 0]) - max(freq[freq < 0]))
    require(abs(beat / pred - 1) <= .02, "beat period")
    path = paths[1]
    end = round(pred)
    dist = abs(path[end])
    area = .5 * abs(np.vdot(path[:end], path[1:end+1]).imag)
    print(f"H q={q} measured_beat={beat:.7f} at={end} x={path[end].real:.6f} y={path[end].imag:.6f} "
          f"distance={dist:.6f} zero_v=(0.5,0.5)")
    samples(path, q//2)
    return dist <= .1 and area > 0


def samples(path, every):
    def clean(v):
        return 0. if abs(v) < .000005 else v
    print(f"  xy every {every} ticks " + " ".join(
        f"({clean(z.real):.5f},{clean(z.imag):.5f})" for z in path[::every]))


def project(f, level):
    q = len(f)
    modes = np.fft.fft(f, axis=0)
    for m in range(q):
        v = np.linalg.eigh(harper(1, q, 0, TAU*m))[1][:, -1-level]
        modes[m] = v * np.vdot(v, modes[m])
    return np.fft.ifft(modes, axis=0)


def normalized(f):
    n = np.linalg.norm(f)
    require(n > 1e-10, "empty projection")
    return f / n


def packet(q, w):
    """Design only. Use an independent floating point stream for state preparation."""
    x, y = grid(q)
    f0 = normalized(project((x == 0) & (y == 0), 0))
    choices = [project((np.sin(TAU*x/q) + sign*1j*np.sin(TAU*y/q)) * f0, 1) for sign in (-1, 1)]
    f1 = normalized(max(choices, key=np.linalg.norm))
    state = np.zeros((4, q, q), complex)
    for j, f in enumerate((f0, f1)):
        sv = np.empty_like(state)
        for d, (dx, dy) in enumerate(DIRS):
            sv[(d + 2) % 4] = np.roll(f * np.exp(1j * dy * TAU*x/q), (dy, dx), (0, 1)) / 2
        state += normalized(f[None, ...] / 2 - np.exp(1j*w[j]) * sv)
    state *= 2**20 / math.sqrt(2)
    a = empty(q)
    for idx, values in ((0, state.real), (q//4, state.imag)):
        require(np.min(abs(values % 1 - .5)) > 1e-7, "ambiguous launch rounding")
        a[..., idx] = np.rint(values).astype(np.int64).astype(object)
    return a


def centre(spin):
    x, y = grid(spin.shape[1])
    cut = -len(x)//2
    coord = np.where(x == cut, 0, x) + 1j * np.where(y == cut, 0, y)
    rho = (abs(spin)**2).sum(axis=0)
    return (rho * coord).sum(), rho[(x == cut) | (y == cut)].sum()


def orbit(path, prediction):
    require(len(path) == 121 and np.isfinite(path).all(), "orbit sample")
    a, b = np.linalg.lstsq(np.column_stack((path[:-1], np.ones(120))), path[1:], rcond=None)[0]
    require(abs(1-a) > 1e-8 and abs(np.angle(a)) > 1e-8, "no rotation")
    rel = path - b / (1-a)
    radius = abs(rel).mean()
    require(radius >= .25, "tiny orbit")
    variation = max(abs(abs(rel) / radius - 1))
    require(variation <= .10, "radial deviation")
    increments = np.angle(rel[1:] * rel[:-1].conj())
    turns = sum(increments) / TAU
    require(abs(turns) >= 3 and min(increments * turns) > 0, "winding")
    period = TAU / abs(np.angle(a))
    require(abs(period/prediction - 1) <= .02, "orbit period")
    times = prediction * np.arange(1, 4)
    require(times[-1] <= 120, "short record")
    closure = max(abs(np.interp(times, np.arange(121), path) - path[0])) / radius
    require(closure <= .10, "open orbit")
    return period, radius, variation, turns, closure


def turning(q, w):
    stripe = empty(q)
    x, y = grid(q)
    stripe[2:, :, :, 0] = ((x+y) % q == 0).astype(int).astype(object)
    for _ in paired(stripe, G, 2*q, False, stripe=True):
        pass
    initial = packet(q, w)
    pred = TAU / (w[1] - w[0])
    series = np.array([centre(s) for s in paired(initial, G, 120, True)])
    path = series[:, 0]
    seam = max(series[:, 1].real)
    require(seam < .02, "seam mass")
    control = np.array([centre(s)[0] for s in paired(initial, G, 120, False)])
    split = max(abs(path - control))
    require(split > .25, "zero contrast")
    period, radius, variation, turns, closure = orbit(path, pred)
    print(f"G q={q} T={period:.7f} rel={abs(period/pred-1):.8f} R={radius:.6f} radial={variation:.7f} "
          f"turns={turns:.5f} closure/R={closure:.7f} seam={seam:.8f} zero_split={split:.6f}")
    samples(path, 5)


def run():
    freeze()
    print(f"XB-7 H={H:#x} G={G:#x} registration_sha256={SHA}")
    print(f"XB-7C registration_sha256={FIX}")
    results = {key: band(*key) for key in CASES}
    require(len(results) == 7 and len(TWISTS) == 3, "incomplete spectra")
    print("unitaries=42 corner_sets=14 bracket_s<=2e-10 XB-7C=PASS")
    cayley_check()
    closed = []
    for q in (8, 16, 32):
        w = results[1, q][0]
        if q <= 16:
            closed.append(diagonal(q, local(H, q, w)))
        local(G, q, w)
        if q >= 16:
            turning(q, w)
    flat = all(v[1] for v in results.values())
    integers_only = all(v[2] for v in results.values())
    print(f"H flat={verdict(flat)} orbit={verdict(all(closed))} directed_prediction=PASS")
    print(f"G physical=PASS gauges=PASS controls=PASS original_coefficient_gate={verdict(integers_only)}")
    print(f"XB-7 original_conjunction={verdict(flat and all(closed) and integers_only)}")


if __name__ == "__main__":
    run()
