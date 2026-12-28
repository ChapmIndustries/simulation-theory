"""XB-9c. One exact turning source, three independent one-way field loads."""

from __future__ import annotations

import argparse
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import numpy as np

from experiments.walk_landau7 import angles, packet
from simtheory import radiate_metrics as metrics
from simtheory.contracts import walk_radiate as law
from simtheory.contracts.walk_waves import require

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "runs/2026-12-27_walk_radiate9c_REGISTRATION.md"
PIN = "35232089fc8cce5123ffa1343c3bf81529e55c809ae85fd9cee9d4c4b31081ff"
M, SIZE, FIRST, STOP = 16, 384, 102, 180
WEIGHT = 1099510193681
LOADS, RADII = (2, 3, 4), (22, 30)
COUNT = STOP - FIRST + 1
TOL = 1e-9


def freeze(path=PLAN):
    require(sha256(path.read_bytes()).hexdigest() == PIN, "registration drift")
    for module, pin in (
        (law, "32b9c7c2db69114eabc5b305f7307f8d954127cb435875df908c4ab9155ce6e9"),
        (metrics, "3b3c70e274ff857dbdb8bb4818b84dd7b64dd339d482abf6240c32200f1ecbeb"),
    ):
        require(sha256(Path(module.__file__).read_bytes()).hexdigest() == pin, "dependency drift")


def embed(a, d):
    mid, _ = law.embedding(M, 112)
    return np.asarray(a @ mid, dtype=float) / float(d << 112)


def pad(a, n, axis=0):
    k = n - a.shape[axis]
    require(k >= 0 and k % 2 == 0 and a.shape[axis] == a.shape[axis + 1], "padding")
    if not k:
        return a
    shape = list(a.shape)
    shape[axis : axis + 2] = [n, n]
    dst = np.zeros(shape, dtype=a.dtype)
    section = [slice(None)] * a.ndim
    section[axis : axis + 2] = [slice(k // 2, n - k // 2)] * 2
    dst[tuple(section)] = a
    return dst


def guard(s):
    # Two exterior layers must actually be empty, including the leading slot.
    for a, axis in ((s.psi, 1), (s.e, 1), (s.j, 1), (s.a, 1), (s.b, 0), (s.rho, 0), (s.beta, 0)):
        for i in (axis, axis + 1):
            require(not a.take([0, 1, -2, -1], axis=i).any(), "support guard")


def grow(s, n):
    model = law.Radiator(M, n, 0, False)
    before = s.b.shape[0]
    p = (n - before) // 2
    require(np.array_equal(model.bias[:, p : p + before, p : p + before], s.links), "bias extension")
    fields = {k: pad(getattr(s, k), n, 1) for k in ("psi", "e", "a", "j")}
    fields.update({k: pad(getattr(s, k), n) for k in ("b", "rho", "beta")})
    large = replace(s, links=model.bias, **fields)
    model.audit(large)
    return model, large


def ledger(old, s, k0):
    """Native integers. Factor 16 clears the squared load ratio in all three rows."""
    require(s.t == old.t + 1 and s.d == 4 * old.d, "clock")
    require(np.array_equal(s.beta, 4 * old.beta), "pinned charge")
    require(np.array_equal(s.links, old.links), "one-way links")
    require(np.array_equal(s.k, k0 * 4**s.t), "constant K")
    w = 2 * law.dot(s.j, s.e + 4 * old.e)
    for q in LOADS:
        scale = q * q
        h, support, exchange = (scale * v for v in (s.field, s.support, w))
        require(np.array_equal(h - 16 * scale * old.field, -exchange), "loaded field work")
        require(np.array_equal(support - 16 * scale * old.support, exchange), "loaded support work")
        require(np.array_equal(16 * s.d * s.k + h + support, 16 * s.total), "loaded total")
    require(np.array_equal(s.total, 16 * old.total), "total scale")


def trajectory(stop=STOP, *, compact=True):
    """Zero-padding is storage only. The link frame has the same origin at every size."""
    freeze()
    require(0 <= stop <= STOP and SIZE // 2 > 8 + stop + 2, "image bound")
    model = law.Radiator(M, 32 if compact else SIZE, 0, False)
    s = model.start(pad(packet(M, angles(1, M)), model.n, 1))
    require(s.d == WEIGHT and np.array_equal(s.rho, -s.beta), "launch")
    k0 = s.k
    guard(s)
    yield s
    for t in range(1, stop + 1):
        if model.n // 2 < 8 + t + 2:
            model, s = grow(s, model.n + M)
        child = model.step(s)
        ledger(s, child, k0)
        guard(child)
        s = child
        yield s


def step(e, b, j):
    """Advance an independent response from the crossings at one charge."""
    new_b = b - 0.25 * law.curl(e)
    return e + law.dual(new_b) - j, new_b


def split(e):
    """Zero-mean periodic Poisson solve, tail-anchored gradient, harmonic kept apart."""
    n = e.shape[-1]
    k = 4 * np.sin(np.pi * np.fft.fftfreq(n)) ** 2
    symbol = k[:, None] + k[None, : n // 2 + 1]
    symbol[0, 0] = 1
    potential = -np.fft.rfft2(law.div(e)) / symbol
    potential[0, 0] = 0
    phi = np.fft.irfft2(potential, s=(n, n), axes=(-2, -1))
    longitudinal = np.stack([np.roll(phi, -1, i) - phi for i in (1, 0)])
    harmonic = e.mean(axis=(1, 2), keepdims=True)
    return longitudinal, e - longitudinal - harmonic, harmonic


def peak(*values):
    return float(np.max([np.max(np.abs(a)) for a in values]))


def split_error(e, components, charge):
    long, trans, mean = components
    axes = (1, 2)
    energy = np.sum(e**2) - np.sum(long**2) - np.sum(trans**2) - e.shape[-1] ** 2 * np.sum(mean**2)
    errors = (
        e - long - trans - mean,
        long.mean(axis=axes),
        trans.mean(axis=axes),
        law.curl(long),
        law.div(trans),
        law.div(long) - charge,
        law.div(e) - charge,
        energy,
    )
    return peak(*errors)


def four_edges(v):
    x, y = v
    return x + np.roll(x, -1, 0) + y + np.roll(y, -1, 1)


def density(e, b):
    return four_edges(e * e) / 4 + 2 * b**2 - b * law.curl(e) / 2


def work(m, j):
    return four_edges(m * j) / 2


def inside(a, r):
    c = len(a) // 2
    return float(a[c - r : c + r, c - r : c + r].sum())


def rim(e, r):
    c = e.shape[1] // 2
    lo, hi = c - r, c + r
    x, y = e
    return np.stack((y[lo:hi, hi], x[hi, lo:hi], y[lo:hi, lo], x[lo, lo:hi]))


def contour(m, b, r):
    """The four signed side sums and 8r magnetic samples, ordered E,N,W,S."""
    c = len(b) // 2
    lo, hi = c - r, c + r
    require(0 < r < c and m.shape == (2, *b.shape), "contour geometry")
    shared = (
        np.stack(
            (
                b[lo:hi, hi - 1] + b[lo:hi, hi],
                b[hi - 1, lo:hi] + b[hi, lo:hi],
                b[lo:hi, lo - 1] + b[lo:hi, lo],
                b[lo - 1, lo:hi] + b[lo, lo:hi],
            )
        )
        / 2
    )
    sides = (rim(m, r) * shared).sum(axis=1) * [1, -1, -1, 1]
    return sides, shared.ravel()


def wave_gate(side, magnetic, current, q):
    require(np.isfinite(side).all() and np.isfinite(magnetic).all() and np.isfinite(current).all(), "finite wave")
    b_rms = float(np.sqrt(np.mean(magnetic**2)))
    j_rms = float(np.sqrt(np.mean(current**2)))
    ac = magnetic - magnetic.mean(axis=0)
    spec = np.fft.rfft(ac * np.hanning(COUNT)[:, None], n=metrics.FFT, axis=0)
    power = np.sum(abs(spec) ** 2, axis=1)
    require(np.isfinite(power).all(), "finite spectrum")
    f = (1 + int(np.argmax(power[1:]))) / metrics.FFT
    tests = {
        "outward": bool(np.all(side > 0) and side.sum() > 1e-4 * q**2),
        "clean": b_rms > 1e-6 * q and j_rms < 0.01 * b_rms,
        "frequency": abs(f * metrics.XB7[M][0] - 1) <= 0.08,
    }
    return tests, b_rms, j_rms, f


def radius_gate(inner, outer, delta, exchange):
    return {
        "storage": abs(delta) <= 2 * inner / COUNT,
        "work": abs(exchange) <= inner / COUNT,
        "annulus": abs(inner - outer - delta - exchange) <= TOL,
        "radius": abs(inner - outer) <= 3 * inner / COUNT + TOL,
    }


def scales(values):
    v = np.asarray(values, dtype=float)
    require(v.shape == (len(LOADS), len(RADII)) and np.isfinite(v).all(), "scan shape or values")
    normalized = v / np.square(LOADS)[:, None]
    ref = normalized[-1]
    return bool(np.all(ref > 0) and np.all(abs(normalized - ref) <= 1e-10 * abs(ref)))


def status(ok):
    return "PASS" if ok else "FAIL"


def labels(gates):
    return " ".join(f"{k}={status(v)}" for k, v in gates.items())


class Load:
    """A response channel with no state shared with the two other loads."""

    def __init__(self, q):
        self.q = q
        self.e = np.zeros((2, SIZE, SIZE))
        self.b = np.zeros((SIZE, SIZE))
        self.trans = self.e
        self.energy = np.zeros(2)
        self.start = np.zeros(2)
        self.exchange = np.zeros(2)
        self.rows = {r: [] for r in RADII}
        self.errors = dict.fromkeys(("reference", "split", "ampere", "balance"), 0.0)

    def audit(self, key, err):
        require(np.isfinite(err), "nonfinite " + key)
        self.errors[key] = max(self.errors[key], err)

    def advance(self, t, crossings, source_charge, ref_e, ref_b):
        factor = self.q / 4
        j = factor * crossings
        e, b = step(self.e, self.b, j)
        self.audit("reference", peak(e - factor * ref_e, b - factor * ref_b))
        se, sj = split(e), split(j)
        self.audit("split", peak(split_error(e, se, factor * source_charge), split_error(j, sj, law.div(j))))
        trans, jt = se[1], sj[1]
        self.audit("ampere", peak(trans - self.trans - law.dual(b) + jt))
        mid = (self.trans + trans) / 2
        h, w = density(trans, b), work(mid, jt)
        collecting = t >= FIRST
        if collecting:
            raw = (self.e + e) / 2
            if self.q == 4:
                wide = split(pad(raw, 2 * SIZE, 1))[1]
                # Retain the central edges. The magnetic faces have not changed.
                wide = wide[:, SIZE // 2 : 3 * SIZE // 2, SIZE // 2 : 3 * SIZE // 2]
        for i, r in enumerate(RADII):
            sides, mags = contour(mid, b, r)
            now, local = inside(h, r), inside(w, r)
            self.audit("balance", abs(now - self.energy[i] + sides.sum() + local))
            self.energy[i] = now
            if t == FIRST - 1:
                self.start[i] = now
            if collecting:
                self.exchange[i] += local
                padded = contour(wide, b, r)[0].sum() if self.q == 4 else 0.0
                self.rows[r].append((sides, mags, rim(j, r).ravel(), padded, contour(raw, b, r)[0].sum()))
        self.e, self.b, self.trans = e, b, trans

    def report(self):
        q = self.q
        ok = all(x <= TOL for x in self.errors.values())
        print(f"q={q} audits={status(ok)} maxima " + " ".join(f"{k}={v:.3e}" for k, v in self.errors.items()))
        sums = []
        for r in RADII:
            require(len(self.rows[r]) == COUNT, "incomplete window")
            sides, magnetic, current, padded, raw = map(np.asarray, zip(*self.rows[r], strict=True))
            side = sides.sum(axis=0)
            total = float(side.sum())
            tests, brms, jrms, f = wave_gate(side, magnetic, current, q)
            print(f" R={r} E,N,W,S=" + ",".join(f"{x:+.10f}" for x in side))
            print(f"  I_T={total:.12f} mean={total / COUNT:.12f} I_T/q^2={total / q**2:.12f} I_raw={raw.sum():.12f}")
            if q == 4:
                error = abs(padded.sum() - total)
                tests["volume"] = bool(error <= 0.005 * total)
                print(f"  I_T_768={padded.sum():.12f} abs_change={error:.6e}")
            print(f"  b_rms={brms:.8e} Jtan_rms={jrms:.8e} f={f:.9f} {labels(tests)}")
            ok &= all(tests.values())
            sums.append(total)
        delta = float(np.diff(self.energy - self.start)[0])
        exchange = float(np.diff(self.exchange)[0])
        a, b = sums
        gates = radius_gate(a, b, delta, exchange)
        print(f" D={delta:+.12f} W_A={exchange:+.12f} residual={a - b - delta - exchange:+.3e}")
        print(f" gap={abs(a - b):.12f} band={3 * a / COUNT + TOL:.12f} {labels(gates)}")
        return sums, ok and all(gates.values())


def run():
    freeze()
    print(f"XB-9c-F1 rule={law.RULE:#x} registration_sha256={PIN}")
    print(f"m={M} gauge=A one-way N={WEIGHT} size={SIZE} ticks={STOP} window={FIRST}..{STOP} sequential", flush=True)
    loads = [Load(q) for q in LOADS]
    digest = sha256()
    centers = []
    for s in trajectory():
        for v in (s.k, s.re, s.field, s.support, s.total):
            digest.update((" ".join(map(str, v)) + "\n").encode("ascii"))
        if s.t <= 124:
            n = s.b.shape[0]
            y, x = np.indices((n, n)) - n // 2
            centers.append(np.sum(embed(s.rho, 4 * s.d) * (x + 1j * y)))
        if not s.t:
            continue
        crossings, e = (pad(embed(a, s.d), SIZE, 1) for a in (s.j, s.e))
        charge, b = (pad(embed(a, s.d), SIZE) for a in (s.rho + s.beta, s.b))
        for load in loads:
            load.advance(s.t, crossings, charge, e, b)
        if s.t % 30 == 0:
            print(f" exact_t={s.t} box={s.b.shape[0]} guard=PASS ledger=PASS", flush=True)
    require(s.t == STOP and len(centers) == 125, "length")
    # guard() checked exact zeros at a box boundary no farther out than the periodic cut.
    orbit = metrics._orbit(np.array(centers), np.zeros(125), *metrics.XB7[M])
    print(f"native_ledger_sha256={digest.hexdigest()} lifted_balances=PASS")
    print(
        "native K={:+.10f} H={:.10f} S={:+.10f}".format(  # noqa: UP032 - keep the executed reporting code
            float(embed(s.k, 4 * s.d)), float(embed(s.field, 4 * s.d**2)), float(embed(s.support, 4 * s.d**2))
        )
    )
    print("orbit_f={orbit_f:.9f} radius={radius:.8f} turns={turns:.7f} max_step={max_step:.7f} seam=0".format(**orbit))
    reports = [c.report() for c in loads]
    gates = {"orbit": orbit["orbit"], "loads": all(ok for _, ok in reports), "q^2": scales([a for a, _ in reports])}
    print(f"XB-9c {labels(gates)} conjunction={status(all(gates.values()))}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sequential", action="store_true", help="explicitly select the default one-core run")
    parser.parse_args()
    with np.errstate(invalid="raise", divide="raise", over="raise"):
        run()
