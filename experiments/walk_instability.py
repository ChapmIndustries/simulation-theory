"""EA. Registered transverse growth, two cuts of the feedback loop and a smooth map."""

from __future__ import annotations

import argparse
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from hashlib import sha256
from math import gcd, lcm, log, pi
from pathlib import Path
from unittest.mock import patch

import numpy as np

from simtheory.contracts import rational_phase_walk as rp
from simtheory.contracts.walk_light import FEEDBACK_OFF, FULL, PHASE_OFF, Light, Mesh, Setup, audit, dot
from simtheory.contracts.walk_waves import CAP, D, Edges, Ints, flux, phase, require, transport

if __package__:
    from . import walk_light6 as xb
else:
    import walk_light6 as xb

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / "runs/2026-12-27_walk_instability_REGISTRATION.md"
MAP = ROOT / "runs/2026-12-27_xb6_linear_instability_map_REGISTRATION.md"
PIN = "6737aa944db4ca5c14549ac34605e5dec72fbd195bc79babb60197ff033db00b"
ORIGINAL = "87530295e8249f2e7f3edea84dfb3340e15266b440ef147763b48473a5c0a3fc"
P, LAST, F = 44, 400, 2 * D**2
MODES = FULL, FEEDBACK_OFF, PHASE_OFF
LABEL = ("FULL", "FEEDBACK_OFF", "PHASE_OFF")


def freeze(reg: Path = REG, original: Path = MAP) -> None:
    require(sha256(reg.read_bytes()).hexdigest() == PIN, "EA registration mismatch")
    require(sha256(original.read_bytes()).hexdigest() == ORIGINAL, "map registration mismatch")
    xb.freeze()
    require(CAP == 136 and MODES == (0, 1, 2), "runner version")


@dataclass(frozen=True)
class Case:
    name: str
    n: int
    mx: int
    my: int
    s: int
    target: float

    @property
    def k(self) -> tuple[float, float]:
        return 2 * pi * self.mx / self.n, 2 * pi * self.my / self.n

    @property
    def tile(self) -> tuple[int, int]:
        return tuple(lcm(4, self.n // gcd(j, self.n)) for j in (self.mx, self.my))

    def passes(self, rate: float) -> bool:
        return 0.9 * self.target <= rate <= 1.1 * self.target if self.target else rate < 0.005


CASES = (
    Case("U1", 48, 4, 0, 2, 0.05391),
    Case("U2", 32, 2, 0, 2, 0.04619),
    Case("U3", 32, 4, 0, 3, 0.07133),
    Case("C1", 32, 4, 2, 2, 0.0),
)


def launch(c: Case, mode: int, tile: bool = False) -> Light:
    w, h = c.tile if tile else (c.n, c.n)
    mesh = Mesh(w, h)
    pots = tuple(round((1 << 30) * xb.cosine(c.mx * x + c.my * y, c.n)) for y in range(h) for x in range(w))
    pulse = tuple(mesh.dual(pots, i) for i in range(w * h))
    require(all(mesh.div(pulse, i) == 0 for i in range(w * h)), "longitudinal seed")
    return Light.start(Setup(mesh, P, c.s, mode, ((1, 0),) * len(pulse), 1, pulse))


@dataclass(frozen=True, slots=True)
class Cycle(Mesh):
    """DB translation quotient, now also for a 48-square and disconnected feedback."""

    mx: int = 0
    my: int = 0
    size: int = field(init=False)

    def __post_init__(self):
        d = gcd(self.mx, self.my, self.w)
        n, x, y = self.w // d, self.mx // d, self.my // d
        require(self.w == self.h and self.w % 4 == 0 and n > 1, "box")
        near = tuple(((j + x) % n, (j + y) % n, (j - x) % n, (j - y) % n) for j in range(n))
        object.__setattr__(self, "near", near)
        object.__setattr__(self, "size", n)

    def index(self, x: int, y: int) -> int:
        return (self.mx * x + self.my * y) % self.w // (self.w // self.size)


def tokens(m: Cycle, s: int, B: int, psi: tuple[rp.Orbit, ...], rho: Ints) -> None:
    copies = m.w**2 // m.size
    require(copies * sum(rho) == m.w**2 * s**2 * (B >> 6), "mobile total")
    for a in (0, 2):
        weight = sum(o.weights[a] + o.weights[a + 1] for o in psi)
        require(weight * copies == m.w**2 * (B >> (P - 1)), "pair total")


def gauss(m: Cycle, mode: int, s: int, B: int, e: Edges, rho: Ints) -> None:
    for i, density in enumerate(rho):
        net = 0 if mode == FEEDBACK_OFF else density - s**2 * (B >> 6)
        require(m.div(e, i) == net, "local Gauss")


@dataclass(frozen=True, slots=True)
class Wave:
    """Carrier stripped. All extensive quantities refer to the requested N by N box."""

    cfg: Setup
    mesh: Cycle
    pulse: Edges
    t: int
    B: int
    psi: tuple[rp.Orbit, ...]
    e: Edges
    b: Ints
    v: Edges
    work: int
    stripe = 0
    rho: Ints = field(init=False)
    j: Edges = field(init=False)

    @classmethod
    def start(cls, c: Case, cfg: Setup) -> Wave:
        m = Cycle(c.n, c.n, mx=c.mx, my=c.my)
        n = m.size
        pot = tuple(round((1 << 30) * xb.cosine(j, n)) for j in range(n))
        e = tuple(m.dual(pot, i) for i in range(n))
        return cls(cfg, m, e, 0, 1 << P, (rp.Orbit(rp.REST),) * n, e, (0,) * n, ((0, 0),) * n, 0)

    @property
    def copies(self) -> int:
        return self.mesh.w**2 // self.mesh.size

    def __post_init__(self):
        c, m = self.cfg, self.mesh
        require(0 <= self.t <= LAST and c.p == P and c.F == 1 and c.q == 0, "configuration")
        require(all(len(row) == m.size for row in (self.psi, self.e, self.b, self.v, self.pulse)), "size")
        unit = c.s**2 << (P - 8)
        rho = tuple(unit * sum(o.weights) for o in self.psi)
        object.__setattr__(self, "rho", rho)
        object.__setattr__(self, "j", flux(self.psi, m, unit))
        tokens(m, c.s, self.B, self.psi, rho)
        gauss(m, c.mode, c.s, self.B, self.e, rho)
        require(sum(self.b) == 0, "magnetic flux")
        for i, pair in enumerate(self.v):
            if c.mode == PHASE_OFF:
                require(pair == self.j[i] == (0, 0), "disabled phase")
            else:
                require(m.curl(self.v, i) == 1420 * self.b[i], "circulation")
        self.energy_check()

    def energy_check(self):
        # Both cuts have vacuum E,H with denominator at most 2^(p+2t).
        # Cancel the proven common factor in this diagnostic only.
        e, b, scale = self.e, self.b, self.B >> P
        if self.cfg.mode != FULL:
            require(self.work == 0, "disconnected work")
            common, scale = scale >> (2 * self.t), 1 << (2 * self.t)

            def reduced(a):
                q, r = divmod(a, common)
                require(r == 0, "vacuum scale")
                return q

            e = tuple((reduced(x), reduced(y)) for x, y in e)
            b = tuple(reduced(z) for z in b)
        magnetic = sum(z * (4 * z - self.mesh.curl(e, i)) for i, z in enumerate(b))
        delta = dot(e, e) + magnetic - dot(self.pulse, self.pulse) * scale**2
        require(self.copies * delta + self.work == 0, "signed energy")

    def proposed(self) -> Edges:
        g = 0 if self.cfg.mode == PHASE_OFF else 355
        return tuple((a - g * x, b - g * y) for (a, b), (x, y) in zip(self.v, self.e, strict=True))

    def step(self) -> Wave:
        c, m = self.cfg, self.mesh
        h = self.proposed()
        # Divide out i^(x-y) at the arrival. Reverse travel conjugates both factors.
        links = tuple((rp.rotate(phase(0, x, self.B)[0], -1), rp.rotate(phase(0, y, self.B)[0], 1)) for x, y in h)
        if c.mode == PHASE_OFF:
            require(all(p == self.psi[0] for p in self.psi), "uniform carrier")
            psi = (transport(self.psi, links, m.near[0], 0),) * m.size
        else:
            psi = tuple(transport(self.psi, links, near, i) for i, near in enumerate(m.near))
        j = flux(psi, m, c.s**2 << (P - 8))
        b = tuple(F * z - (F // 4) * m.curl(self.e, i) for i, z in enumerate(self.b))
        work, e = F**2 * self.work, []
        for i, (a, d) in enumerate(self.e):
            x, y = F * a, F * d
            dx, dy = m.dual(b, i)
            u, v = (0, 0) if c.mode == FEEDBACK_OFF else j[i]
            nx, ny = x + dx - u, y + dy - v
            e.append((nx, ny))
            work += self.copies * ((x + nx) * u + (y + ny) * v)
        out = Wave(
            c, m, self.pulse, self.t + 1, F * self.B, psi, tuple(e), b, tuple((F * x, F * y) for x, y in h), work
        )
        # Same structural inputs used by the production transition auditor.
        audit(self, out, ((0, 0),) * m.size)
        return out

    def check_lift(self, full: Light):
        w, h = full.mesh.w, full.mesh.h
        n = self.mesh.w
        require(n % w == n % h == 0 and self.B == full.B and self.t == full.t, "lift scale")
        require(self.cfg.mode == full.cfg.mode and self.cfg.s == full.cfg.s, "lift mode")
        require(full.external == 0 and self.work == full.work * (n**2 // (w * h)), "lift work")
        for i, o in enumerate(full.psi):
            x, y = i % w, i // w
            r = self.mesh.index(x, y)
            require(tuple(rp.rotate(z, x - y) for z in self.psi[r].psi) == o.psi, "lift spinor")
            for name in ("e", "b", "v", "j", "rho"):
                require(getattr(self, name)[r] == getattr(full, name)[i], "lift " + name)


def window(end: int | None, t: int, h: int, B: int) -> tuple[int | None, bool]:
    """Consider arrival t. Compare integer ratios, including equality."""
    if end is None and 500 * h >= 904 * B:
        end = t - 1
    return end, 2000 * h >= 7 * 904 * B


def projection(c: Case, w: Wave) -> complex:
    d = xb.dual(np.exp(1j * np.array(c.k)))
    z = np.exp((-2j * pi / w.mesh.size) * np.arange(w.mesh.size))
    field = z @ np.array([(x / w.B, y / w.B) for x, y in w.e]) / w.mesh.size
    return complex(np.vdot(d, field))


@dataclass(frozen=True)
class Record:
    case: Case
    mode: int
    ticks: int
    end: int
    current: bool
    fields: str
    y: np.ndarray
    stop: str


def measure(job: tuple[Case, int]) -> Record:
    freeze()
    c, mode = job
    full, tile = launch(c, mode), launch(c, mode, True)
    w = Wave.start(c, full.cfg)
    end, current, samples = None, False, []
    digest = sha256()
    stop = "400"
    # Workers run in separate processes. The only extended storage check is
    # Orbit's bit ceiling after CAP. Never change the production clock.
    for t in range(LAST + 1):
        if t:
            peak = max(abs(x) for pair in w.proposed() for x in pair)
            end, saturated = window(end, t, peak, w.B)
            if saturated:
                stop = "range"
                break
            if t <= CAP:
                w, tile = w.step(), tile.step()
                if t <= 4:
                    full = full.step()
            else:
                with patch.object(rp, "L_BITS", LAST * (D.bit_length() + 1)):
                    w = w.step()
        require(w.t == t and w.cfg.mode == mode, "clock or mode")
        if t <= 4:
            w.check_lift(full)
        if t <= CAP:
            w.check_lift(tile)
        current |= any(x or y for x, y in w.j)
        for (x, y), b in zip(w.e, w.b, strict=True):
            for value in (x, y, b):
                digest.update(rp.encode(value))
        samples.append(projection(c, w))
    require(samples[0] != 0, "dark seed")
    return Record(
        c, mode, w.t, w.t if end is None else end, current, digest.hexdigest(), np.array(samples) / samples[0], stop
    )


@dataclass(frozen=True)
class Fit:
    gamma: float
    rms: float
    rank: int
    omega: float

    @property
    def good(self) -> bool:
        return bool(np.isfinite([self.gamma, self.rms, self.omega]).all() and self.rms <= 0.02 and self.rank > 0)


def fit(samples: np.ndarray) -> Fit:
    """Find growth from complex E, without using k, mode, density or a target."""
    y = np.asarray(samples, dtype=complex)
    require(y.ndim == 1 and np.isfinite(y).all() and np.any(y), "bad trace")
    bad = Fit(float("nan"), float("inf"), 0, 0)
    if len(y) < 33:
        return bad
    m = len(y) // 2
    h = np.lib.stride_tricks.sliding_window_view(y, m + 1).T
    u, sv, vh = np.linalg.svd(h[:-1], full_matrices=False)
    rank = min(10, int(np.sum(sv > 1e-4 * sv[0])))
    reduced = ((u[:, :rank].conj().T @ h[1:]) @ vh[:rank].conj().T) / sv[:rank]
    z = np.linalg.eigvals(reduced)
    # Normalize columns before fitting, to avoid favoring a rapidly growing pole.
    t = np.arange(len(y))[:, None]
    design = z ** (t - np.where(np.abs(z) > 1, len(y) - 1, 0))
    design /= np.linalg.norm(design, axis=0)
    a = np.linalg.lstsq(design, y, rcond=None)[0]
    sig = np.linalg.norm(y)
    rms = float(np.linalg.norm(design @ a - y) / sig)
    supported = [p for p, v in zip(z, a, strict=True) if abs(v) >= 0.02 * sig and abs(p) > 0]
    if not supported:
        return bad
    p = max(supported, key=abs)
    return Fit(log(abs(p)), rms, rank, float(abs(np.angle(p))))


def smooth(c: Case, mode: int, end: int) -> np.ndarray:
    matrix = xb.tangent(*c.k, c.s, mode)
    d = xb.dual(np.exp(1j * np.array(c.k)))
    u = np.r_[d, np.zeros(11)]
    y = []
    for _ in range(end + 1):
        y.append(np.vdot(d, u[:2]))
        u = matrix @ u
    return np.array(y) / y[0]


def controls(rows: list[Record]) -> bool:
    full, off, phase_off = rows
    return (
        off.fields == phase_off.fields
        and off.ticks == phase_off.ticks == LAST
        and full.fields != off.fields
        and [r.current for r in rows] == [True, True, False]
        and not np.array_equal(full.y[:5], off.y[:5])
    )


def check_record(r: Record):
    require(0 <= r.end <= r.ticks <= LAST and len(r.y) == r.ticks + 1, "sample count")
    require(r.stop == ("400" if r.ticks == LAST else "range"), "bad termination")
    require(len(bytes.fromhex(r.fields)) == 32 and abs(r.y[0] - 1) < 1e-12, "record header")


def score(rows: list[Record]) -> bool:
    require([(r.case, r.mode) for r in rows] == [(c, m) for c in CASES for m in MODES], "incomplete histories")
    print("ID mode last stop end peak rank rms gamma_136 gamma_linear gamma_integer |omega| target gate")
    full_ok = cuts_ok = True
    for r in rows:
        check_record(r)
        y = r.y[: r.end + 1]
        f = fit(y)
        early = fit(y[: CAP + 1])
        linear = fit(smooth(r.case, r.mode, r.end))
        if r.mode == FULL:
            ok = f.good and r.case.passes(f.gamma)
            full_ok &= ok
        else:
            ok = f.good and f.gamma < 0.005
            cuts_ok &= ok
        target = f"{r.case.target:.5f}" if r.mode == FULL and r.case.target else "<0.005"
        print(
            f"{r.case.name} {LABEL[r.mode]} {r.ticks} {r.stop} {r.end} {np.max(abs(y)):.5f} "
            f"{f.rank} {f.rms:.3e} {early.gamma:+.8f} {linear.gamma:+.8f} {f.gamma:+.8f} "
            f"{f.omega:.6f} {target} {xb.flag(ok)}"
        )
    for i in range(0, len(rows), 3):
        group = rows[i : i + 3]
        ok = controls(group)
        cuts_ok &= ok
        print(f"{group[0].case.name} controls={xb.flag(ok)} E_H_sha256 " + " ".join(r.fields for r in group))
    ticks = sum(r.ticks for r in rows)
    print(
        f"integer_ticks={ticks} checked_slices={ticks + len(rows)} production_tile_ticks="
        f"{sum(min(r.ticks, CAP) for r in rows)} full_box_ticks={4 * len(rows)}"
    )
    print(f"frozen={xb.flag(full_ok)} cuts={xb.flag(cuts_ok)} EA={xb.flag(full_ok and cuts_ok)}")
    return full_ok and cuts_ok


def raw_row(job: tuple[int, int, int]) -> np.ndarray:
    n, s, i = job
    k = np.linspace(-pi, pi, n, endpoint=False)
    return np.array([log(max(abs(np.linalg.eigvals(xb.tangent(k[i], y, s, FULL))))) for y in k])


def intervals(row: np.ndarray) -> str:
    """Inclusive signed bin endpoints, split at the displayed zone seam."""
    edges = np.diff(np.r_[0, row, 0].astype(int))
    left = np.flatnonzero(edges == 1) - len(row) // 2
    right = np.flatnonzero(edges == -1) - len(row) // 2 - 1
    return ",".join(str(a) if a == b else f"{a}:{b}" for a, b in zip(left, right, strict=True)) or "none"


def census(n: int, s: int, raw: np.ndarray, all_cuts: bool):
    from simtheory.walk_stability import stable_grid

    stable = stable_grid(n, s)
    require(raw.shape == stable.shape and np.isfinite(raw).all(), "bad map")
    hot = raw > 1e-9
    i, j = np.unravel_index(np.argmax(raw), raw.shape)
    print(
        f"n={n} s={s} raw={hot.sum()} ({hot.mean():.7f}) resolved={(~stable).sum()} "
        f"({(~stable).mean():.7f}) raw_only={(hot & stable).sum()} missed={(~hot & ~stable).sum()} "
        f"stable_raw_max={raw[stable].max():.3e} unstable_raw_min={raw[~stable].min():.3e} "
        f"max={raw[i, j]:.9f} bins=({i - n // 2},{j - n // 2}) stable_sha256={sha256(stable.tobytes()).hexdigest()}"
    )
    if n == 256:
        bins = range(-128, 128) if all_cuts else (0, 2, 4, 8, 12, 16, 24, 32, 40, 48, 64, 80, 96, 112, -128)
        for x in bins:
            print(f"stable s={s} x={x} y={intervals(stable[x + n // 2])}")


def axis_rate(k: str, s: int) -> float:
    """A positive real multiplier on the short axis interval P(2)<0."""
    from decimal import Decimal, localcontext

    from simtheory.walk_stability import _cos, quintic

    with localcontext() as ctx:
        ctx.prec = 90
        c = _cos(Decimal(k) / 2)
        p = quintic(c, c, s)

        def f(u):
            val = p[0]
            for a in p[1:]:
                val = u * val + a
            return val

        lo, hi = Decimal(2), Decimal(4)
        require(f(lo) < 0 < f(hi), "no axis bracket")
        for _ in range(220):
            u = (lo + hi) / 2
            if f(u) < 0:
                lo = u
            else:
                hi = u
        return float(((hi + (hi**2 - 4).sqrt()) / 2).ln())


def diagnostics():
    from simtheory.walk_stability import stable_at

    print("ID gamma_tangent stable_deflated")
    for c in CASES:
        gamma = log(max(abs(np.linalg.eigvals(xb.tangent(*c.k, c.s, FULL)))))
        print(f"{c.name} {gamma:.9e} {int(stable_at(*c.k, c.s))}")
    print("s=2 k axis_real_branch direct_axis stable_x stable_diag stable_anti stable_oblique")
    for k in ("0.05", "0.01", "0.001", "1e-5", "1e-7", "1e-9", "0"):
        x = float(k)
        growth = axis_rate(k, 2) if x else 0.0
        direct = log(max(abs(np.linalg.eigvals(xb.tangent(x, 0, 2, FULL)))))
        flags = " ".join(str(int(stable_at(x, y, 2))) for y in (0, x, -x, x / 2))
        print(f"s=2 {k} {growth:.9e} {direct:.9e} {flags}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all-cuts", action="store_true", help="print all 256 y interval lists at each s")
    parser.add_argument("--part", choices=("integer", "map", "both"), default="both")
    args = parser.parse_args()
    freeze()
    print("EA registration_sha256=" + PIN)
    print("map registration_sha256=" + ORIGINAL, flush=True)
    passed = True
    with ProcessPoolExecutor(max_workers=min(9, os.cpu_count() or 1)) as pool:
        if args.part != "map":
            jobs = [(c, m) for c in reversed(CASES) for m in MODES]
            rows = dict(zip(jobs, pool.map(measure, jobs), strict=True))
            passed = score([rows[c, m] for c in CASES for m in MODES])
        if args.part != "integer":
            diagnostics()
            for n in (64, 256):
                for s in (1, 2, 3):
                    raw = np.array(list(pool.map(raw_row, ((n, s, i) for i in range(n)))))
                    census(n, s, raw, args.all_cuts)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
