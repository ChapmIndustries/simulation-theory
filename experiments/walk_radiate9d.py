"""Registered XB-9d. Clamp a turning source and measure the released pulse."""

from __future__ import annotations

import argparse
import os
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory import radiation_readout as rr
from simtheory.contracts import walk_radiate as law
from simtheory.contracts.walk_waves import require
from simtheory.walk_landau7 import angles, packet

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "runs/2026-12-27_walk_radiate9d_REGISTRATION.md"
PIN = "9ddb68b33f9b327741eaa9ddb2f43937157cec993d5a2d56c891928b549dbed5"
LEVELS = (1 / 128, 3 / 128, 4 / 128)
N, END, L, BOX = 39, 256, 544, 128
RADII, PERIOD = (52, 68), 19.7378021
TOL = 1e-9


def freeze(path=PLAN):
    require(sha256(path.read_bytes()).hexdigest() == PIN, "registration drift")
    for name, pin in (
        ("contracts/walk_radiate", "32b9c7c2db69114eabc5b305f7307f8d954127cb435875df908c4ab9155ce6e9"),
        ("walk_landau7", "82ff13488482c977348ce064582cf82f21f813cc5bec0f1980656d8d9ba3fff2"),
        ("radiation_readout", "543dc0c1fa8ed99616b399eec713e8f562abc7a441d88012065ffd36a6e777c8"),
    ):
        require(sha256((ROOT / f"src/simtheory/{name}.py").read_bytes()).hexdigest() == pin, "dependency drift")


def centre(a, n):
    d = n - a.shape[-1]
    require(d >= 0 and d % 2 == 0 and a.shape[-1] == a.shape[-2], "centred square")
    result = np.zeros((*a.shape[:-2], n, n), dtype=a.dtype)
    result[..., d // 2 : n - d // 2, d // 2 : n - d // 2] = a
    return result


def empty_rim(a):
    return not (a[..., :2, :].any() or a[..., -2:, :].any() or a[..., :, :2].any() or a[..., :, -2:].any())


def embed(a, d):
    mid, _ = law.embedding(16, 112)
    return np.asarray(a @ mid, dtype=float) / float(d << 112)


@dataclass
class Drive:
    j: np.ndarray
    rho: np.ndarray
    e: np.ndarray | None = None
    b: np.ndarray | None = None


def source():
    """Contract state stays integer. Only the returned readouts are normalized to unit q."""
    model = law.Radiator(16, BOX, 0, False)
    a = packet(16, angles(1, 16))
    launch = np.zeros((4, BOX, BOX, a.shape[-1]), dtype=object)
    lo = BOX // 2 - 8
    launch[:, lo : lo + 16, lo : lo + 16] = a
    s = model.start(launch)
    require(s.d == 1099510193681 and np.array_equal(s.beta, -s.rho), "launch")
    k = s.k
    digest = sha256()
    rows = []
    for t in range(N + 1):
        if t:
            old = s
            s = model.step(old)
            require(np.array_equal(s.beta, 4 * old.beta) and np.array_equal(s.links, old.links), "clamp and bias")
            w = 2 * law.dot(s.j, s.e + 4 * old.e)
            require(np.array_equal(s.field - 16 * old.field, -w), "drive work")
            require(np.array_equal(s.support - 16 * old.support, w), "support")
            require(np.array_equal(s.total, 16 * old.total), "total")
            rows.append(tuple(embed(v, 4 * s.d) for v in (s.j, s.rho + s.beta, s.e, s.b)))
        require(s.t == t and s.d == 1099510193681 * 4**t and np.array_equal(s.k, k * 4**t), "native clock/K")
        for v in (s.psi, s.j, s.rho, s.beta, s.a, s.e, s.b):
            require(empty_rim(np.moveaxis(v, -1, 0)), "native guard")
        for v in (s.k, s.re, s.field, s.support, s.total):
            digest.update((" ".join(map(str, v)) + "\n").encode("ascii"))
    print(f"native exact t=0..{N} box={BOX} ledger_sha256={digest.hexdigest()} audits=PASS", flush=True)
    return Drive(*[np.stack(items) for items in zip(*rows, strict=True)])


def controls(drive):
    count = len(drive.j)
    time = np.arange(1, count + 1)[:, None, None] / count
    avg = Drive(np.broadcast_to(drive.j.mean(axis=0), drive.j.shape), time * drive.rho[-1])
    n = drive.j.shape[-1]
    point = np.zeros((n, n))
    point[n // 2, n // 2] = 1.0
    gradient = np.stack([np.roll(point, -1, i) - point for i in (1, 0)])
    final = point - sum(np.roll(point, k, i) for i in (0, 1) for k in (-1, 1)) / 4
    null = Drive(np.broadcast_to(gradient / (4 * count), drive.j.shape), time * final)
    return avg, null


def spectrum(currents, n=L):
    """Unit-charge reference from currents alone, including both signs of k."""
    k = np.fft.fftfreq(n) * (2 * np.pi)
    v = 4 * np.sin(k / 2) ** 2
    lam = v[:, None] + v
    omega = np.arccos(1 - lam / 8)
    phase = np.exp(-1j * omega)
    z = np.ones_like(phase)
    a = np.zeros_like(phase)
    for j in currents:
        z *= phase
        a += z * np.fft.fft2(law.curl(centre(j, n)))
    lam[0, 0] = np.inf
    mode = abs(a) ** 2 / (2 * n * n * lam)
    band = abs(omega / (2 * np.pi) - 1 / PERIOD) <= 1 / len(currents)
    require(np.isfinite(mode).all(), "nonfinite spectrum")
    return float(mode.sum()), float(mode[band].sum())


@dataclass
class Audits:
    q: float
    maxima: dict = field(default_factory=dict)

    def check(self, key, residual, power=1):
        scaled = rr.peak(residual) / self.q**power
        require(np.isfinite(scaled) and scaled <= TOL, f"{key} audit {scaled}")
        self.maxima[key] = max(self.maxima.get(key, 0.0), scaled)

    def split(self, e, b):
        et, el, mean, _ = rr.project(e)
        hl = np.sum(el**2) / 2
        h0 = len(b) ** 2 * np.sum(mean**2) / 2
        ht = rr.global_energy(et, b)
        self.check("split", rr.peak(e - et - el - mean, law.div(et), law.curl(el), et.mean((1, 2)), el.mean((1, 2))))
        self.check("partition", rr.global_energy(e, b) - ht - hl - h0, 2)
        return et, el, mean, ht, hl, h0


def half_time(series, expected, start=N + 1):
    reached = np.flatnonzero(np.cumsum(series) >= expected / 2)
    return int(reached[0]) + start if reached.size else None


@dataclass
class Result:
    q: float
    amplitude: float
    release: float
    final: float
    long: float
    charge: float
    trace: np.ndarray
    free_peak: float

    def sides(self):
        return self.trace.sum(axis=0)

    def total(self):
        return self.sides().sum(axis=1)

    def times(self, energy):
        return [half_time(x, energy) for x in self.trace.sum(axis=2).T]


def receive(name, drive, q, predicted, compare=None, *, size=L, end=END, radii=RADII):
    """Evolve the physical field. Only the observer subtracts the static field."""
    count = len(drive.j)
    require(0 < count < end and q > 0 and len(radii) == 2, "receiver geometry")
    audit = Audits(q)
    e = np.zeros((2, size, size))
    b = np.zeros((size, size))
    zero = np.zeros_like(e)
    rho = np.zeros_like(b)
    work = amplitude = free_peak = 0.0
    squares = [rr.Square(size, r) for r in radii]
    trace = []
    for t in range(1, end + 1):
        if t <= count:
            j = centre(q * drive.j[t - 1], size)
            target = centre(q * drive.rho[t - 1], size)
            audit.check("continuity", target - rho + law.div(j))
            rho = target
        else:
            # The same rho is retained, and there are no further crossings.
            j = zero
            require(not j.any(), "coast current")
        new, b = rr.advance(e, b, j)
        require(empty_rim(new) and empty_rim(b), "physical guard")
        amplitude = max(amplitude, rr.peak(new) / 2, rr.peak(b))
        if t <= count:
            work += np.sum((e + new) * j) / 2
            if drive.e is not None:
                audit.check(
                    "native", rr.peak(new - centre(q * drive.e[t - 1], size), b - centre(q * drive.b[t - 1], size))
                )
        audit.check("gauss", law.div(new) - rho)
        audit.check("net_b", b.sum())
        audit.check("work", rr.global_energy(new, b) + work, 2)
        e = new
        if t == count:
            et, el, mean, release, hl, h0 = audit.split(e, b)
            audit.check("source", release - predicted, 2)
            static = (rho, el, mean)
            if compare is not None:
                audit.check("static", rr.peak(*(v - w for v, w in zip(static, compare, strict=True))))
            previous = np.array([s.energy(et, b) for s in squares])
            print(
                f"{name} q={q:.9g} H_T={release:.13e} H_L={hl:.13e} H_0={h0:.13e} H_pred={predicted:.13e}", flush=True
            )
        if t > count:
            last = et
            et = e - el - mean
            free_peak = max(free_peak, rr.peak(b, et))
            mid = (last + et) / 2
            flow = np.stack([s.sides(mid, b) for s in squares])
            trace.append(flow)
            now = np.array([s.energy(et, b) for s in squares])
            residual = now - previous + flow.sum(axis=1)
            audit.check("squares", residual, 2)
            audit.check("annulus", residual[1] - residual[0], 2)
            previous = now
            audit.check("coast", rr.global_energy(et, b) - release, 2)
    again, final_l, final_0, final, _, _ = audit.split(e, b)
    audit.check("frozen", rr.peak(again - et, final_l - el, final_0 - mean))
    result = Result(q, amplitude, release, final, hl, rr.peak(rho), np.stack(trace), free_peak)
    require(np.isfinite(result.trace).all() and np.isfinite([amplitude, free_peak]).all(), "finite trace")
    print(" normalized_maxima " + " ".join(f"{k}={v:.3e}" for k, v in audit.maxima.items()))
    print(
        f" max_field={amplitude:.10e} free_peak={free_peak:.10e} H_T_end={final:.13e} net_charge_peak={result.charge:.10e}"
    )
    for i, r in enumerate(radii):
        sides = ",".join(f"{x:.10e}" for x in result.sides()[i])
        print(f" R={r} ENWS={sides} I={result.total()[i]:.13e} I/q^2={result.total()[i] / q**2:.12f}")
    return result, static


def transport(result, h):
    energy = result.q**2 * h
    values = result.total()
    a, b = result.times(energy)
    return dict(
        sides=bool(np.all(result.sides() > 0)),
        escape=bool(np.all((values >= 0.90 * energy) & (values <= 1.01 * energy))),
        gap=bool(abs(values[0] - values[1]) <= 0.05 * energy),
        lag=a is not None and b is not None and 28 <= b - a <= 52,
    )


def null_gates(r):
    q = r.q
    peak_flux = rr.peak(np.cumsum(r.trace.sum(axis=2), axis=0))
    return dict(
        charged=bool(r.charge >= 0.99 * q and r.long >= 0.1 * q**2),
        dark=bool(max(abs(r.release), abs(r.final), peak_flux) <= TOL * q**2 and r.free_peak <= 1e-10 * q),
    )


def spectral_gates(h, band, control):
    return dict(signal=h > 1e-4, dominance=band >= 0.50 * h, contrast=control <= 0.10 * band)


def scaling(rows, weak):
    if tuple(r.q for r in rows) != LEVELS:
        return False, None, None
    q = np.array([r.q for r in rows])
    values = np.stack([r.total() for r in rows])
    if not weak or not np.all(values > 0):
        return False, None, None
    x = np.log(q)
    x -= x.mean()
    slopes = x @ np.log(values) / (x @ x)
    norm = values / q[:, None] ** 2
    spread = np.max(abs(norm - norm[-1]) / norm[-1], axis=0)
    passed = bool(np.all(spread <= 1e-9) and np.all(abs(slopes - 2) <= 1e-8))
    return passed, slopes, spread


def verdict(ok):
    return "PASS" if ok else "FAIL"


def report(gates):
    print(" ".join(f"{key}={verdict(v)}" for key, v in gates.items()))
    return all(gates.values())


def run():
    freeze()
    cpu = sorted(os.sched_getaffinity(0))
    require(len(cpu) == 1, "pin to one CPU")
    np.set_printoptions(precision=13)
    print(f"XB-9d registered={PIN} cpu={cpu} sequential L={L} N={N} T={END} R={RADII}", flush=True)
    primary = source()
    average, gradient = controls(primary)
    h, band = spectrum(primary.j)
    hmean, bmean = spectrum(average.j)
    print(f"unit h={h:.14e} band={band:.14e} mean_h={hmean:.14e} mean_band={bmean:.14e}")
    print(f"band_fraction={band / h if h else None} contrast_ratio={bmean / band if band else None}")
    spec_ok = report(spectral_gates(h, band, bmean))
    rows = []
    for q in LEVELS:
        result, static = receive("turn", primary, q, h * q * q)
        rows.append(result)
    q = LEVELS[-1]
    control, _ = receive("mean", average, q, hmean * q * q, static)
    null, _ = receive("gradient", gradient, q, 0.0)
    print("null max_abs_cumulative", rr.peak(np.cumsum(null.trace.sum(axis=2), axis=0)))
    null_ok = report(null_gates(null))
    weak = all(r.amplitude <= 0.01 for r in [*rows, control, null])
    checks = []
    for row in rows:
        energy = h * row.q**2
        print(f"q={row.q} captured={row.total() / energy if energy else None} first_half={row.times(energy)}")
        checks.append(report(transport(row, h)))
    scale, slopes, spread = scaling(rows, weak)
    print("ln_slopes", slopes, "max_relative_spread", spread)
    ok = report(dict(weak=weak, spectrum=spec_ok, transport=all(checks), null=null_ok, scaling=scale))
    print(f"XB-9d conjunction={verdict(ok)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sequential", action="store_true", help="document the only execution mode")
    parser.parse_args()
    with np.errstate(over="raise", divide="raise", invalid="raise"):
        run()
