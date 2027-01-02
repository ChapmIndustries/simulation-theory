"""RM-39, RM-39b, RM-40, RM-42, RM-45, RM-45b and RM-45c. Two-body ChemistryEM with a passive square detector.

Run PYTHONPATH=src python3 -S experiments/rm39_capture.py from the repository.
The full experiment uses a temporary C++17 integer mesh accelerator. The scalar
path uses production State.step directly and needs only the standard library.
"""

from __future__ import annotations

import argparse
import csv
import ctypes as ct
import json
import subprocess
import tempfile
import time
from array import array
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from math import asin, cos, fsum, isqrt, pi, sin, sqrt
from pathlib import Path
from typing import NamedTuple

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import reactive_bend as md
from simtheory.contracts.lattice_em import EMState

REG = "d942e43d0934d80da439747b0cb56fdd5ed9981d488ccece97f9e785d973afc4"
PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-31_rm39_REGISTRATION.md"
Q, A, R = md.Q, ce.A, ce.R
N, LIMIT, RADIUS = 768, 720, 24
BAND, LOW, HOT = F(1, 10), F(7, 20000), F(1, 50)
BIAS, START, DEN = -3 * R // 14, F(109, 64), 2 * md.MASS[0] * md.U
UNIT = F(ce.G, ce.SCALE)
PLAN_B = PLAN.with_name("2027-01-01_rm39b_REGISTRATION.md")
REG_B = "7807d072795c1d1cd82091cb3dcc38c260f4f820cd8ced55f0fb01fb60727470"


PLAN_40 = PLAN.with_name("2027-01-01_rm40_REGISTRATION.md")
REG_40 = "a2c62a8a0e7f3f24997032422067cadbec0c119beafd960c5cfa21f220e1ead4"
DRAWS = 48
DEPTH = LOW / 2
LOSS_2D = F(141, 100000)
FORECAST = F(247, 400)


def check(ok: bool, what: str) -> None:
    if not ok:
        raise ValueError(what)


def verify() -> None:
    check(sha256(PLAN.read_bytes()).hexdigest() == REG, "registration")


def build(folder: Path, *, parallel: bool = False) -> ct.CDLL:
    path = folder / "mesh.so"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            *(["-fopenmp"] if parallel else []),
            "-Wall",
            "-Wextra",
            "-Werror",
            "-fPIC",
            "-shared",
            str(Path(__file__).with_name("rm39_mesh.cpp")),
            "-o",
            str(path),
        ],
        check=True,
    )
    lib = ct.CDLL(str(path.resolve()))
    i, q, p = ct.c_int, ct.c_int64, ct.c_void_p
    lib.prepare.argtypes = [i, p, q, q, i]
    lib.advance.argtypes = [i, p, q, q, q, i, p]
    lib.prepare.restype = lib.advance.restype = i
    lib.prepare_pair.argtypes = [i, p, q, q, i, i]
    lib.advance_pair.argtypes = [i, p, q, q, q, i, p, i]
    lib.prepare_pair.restype = lib.advance_pair.restype = i
    lib.advance_absorbing.argtypes = [i, p, q, q, q, i, p, i]
    lib.advance_centered.argtypes = lib.advance_absorbing.argtypes
    lib.advance_centered.restype = i
    lib.advance_absorbing.restype = i
    lib.advance_resistive.argtypes = [i, p, q, q, q, i, p, p]
    lib.advance_resistive.restype = i
    return lib


def sgrid(frame: md.State) -> F:
    return F((frame.x[1][0] // 256 - frame.x[0][0] // 256) * 256, Q)


def separation(frame: md.State) -> F:
    return F(frame.x[1][0] - frame.x[0][0], Q)


def charge(s: F) -> int:
    c = R * s / 14
    check(c.denominator == 1, "fractional token")
    return int(c)


def binding(frame: md.State, *, planar: bool = False) -> int:
    """Reconstruct both sign grids sparsely. All other vertices are zero."""
    h = (frame.box // A) // 2
    mid = h * A + A // 2
    check(
        frame.species == (0, 0)
        and (frame.momentum()[0] == 0 if planar else frame.momentum() == md.ZERO)
        and frame.x[0][0] + frame.x[1][0] == 2 * mid
        and frame.x[0][0] < mid,
        "pair symmetry",
    )
    rows: list[tuple[int, int]] = []
    for (x, y, z), (_, py, pz) in zip(frame.x, frame.p, strict=True):
        check(y == mid and x // A == h and z == pz == 0 and (planar or py == 0), "left horizontal cell")
        u = x // 256 % ce.D
        rows.append(((ce.D - u) * ce.D, u * ce.D))
        check(2 * sum(rows[-1]) == R and min(rows[-1]) >= 0, "sign total")
    c = charge(sgrid(frame))
    check(tuple(a - b for a, b in zip(*rows, strict=True)) == (c, -c), "binding")
    return c


def source(n: int, factor: int) -> dict[int, int]:
    """Source link weights in units C/max(2,factor), row-major."""
    k = n // 2 * (n + 1)
    if factor == 1:
        return {k: 2, k + n: 2}
    h = factor // 2
    return {k + j*n + i: 1 if abs(j) == h else 2
            for j in range(-h, h+1) for i in range(-h, h)}


def relax(n: int, a: array, sweeps: int, factor: int = 1, bias: int = BIAS) -> None:
    m = n * n
    a[:m] = array("q", [bias]) * m
    for k, weight in source(n, factor).items():
        a[k] += charge(START) * weight // max(2, factor)
    for _ in range(sweeps):
        for side in range(2):
            for y in range(n):
                for x in range((y + side) % 2, n, 2):
                    i, r, u = y * n + x, m + y * n + (x + 1) % n, ((y + 1) % n) * n + x
                    d = md.nearest((a[i] - a[u] + a[r] - a[m + i]) * (n - 4), 2 * n)
                    a[i] -= d
                    a[r] -= d
                    a[u] += d
                    a[m + i] += d
    a[3 * m : 5 * m] = a[: 2 * m]


class Receipt(NamedTuple):
    field: int
    raw: int
    px: int
    py: int
    lx: int
    ly: int
    rounding: int
    delivered: int
    flux: int
    outside: int
    error: int
    perturbation: int
    magnetic: int


def scalar_receipt(s: ce.State, new: ce.State, initial: EMState, radius: int) -> Receipt:
    """Independently reduce the same observables on small production replays."""
    old, now = s.em, new.em
    n = old.width
    p, q = ce._momentum(now, new.frame, (0, 0))
    (u, v), w, z = ce._exchange(old, now, *ce.current(s.frame, new.frame, s.labels), s.electric, (0, 0))
    flux = exterior = error = perturbation = mag = 0
    lo, hi = n // 2 - radius, n // 2 + radius
    for j in range(n):
        for i in range(n):
            a, b = old.bz[j][i], now.bz[j][i]
            dx = now.ex[j][i] - initial.ex[j][i]
            dy = now.ey[j][i] - initial.ey[j][i]
            h = dx * dx + dy * dy + 4 * b * b - b * (now.curl_e(i, j) - initial.curl_e(i, j))
            perturbation += h
            if not (lo <= i <= hi and lo <= j <= hi):
                exterior += h
                error += (4 * (b - a) + old.curl_e(i, j) - initial.curl_e(i, j)) * (a + b)
                mag += b * b
    for i in range(lo, hi + 1):
        for sign, j in ((-1, lo), (1, hi + 1)):
            flux += sign * now.bz[i][j - 1] * (old.ey[i][j] + now.ey[i][j] - 2 * initial.ey[i][j])
            flux -= sign * now.bz[j - 1][i] * (old.ex[j][i] + now.ex[j][i] - 2 * initial.ex[j][i])
    return Receipt(
        int(new.energy.field / UNIT),
        now.energy2(),
        p // ce.IMPULSE,
        q // ce.IMPULSE,
        u // ce.IMPULSE,
        v // ce.IMPULSE,
        z,
        w,
        flux,
        exterior,
        error,
        perturbation,
        mag,
    )


class Mesh:
    def __init__(self, n: int, radius: int, lib: ct.CDLL | None = None, *,
                 factor: int = 1, biased: bool = True, prepared: array | None = None):
        check(8 <= n <= 3072 and not n % 2 and factor in (1, 2, 4)
              and max(1, factor//2) <= radius <= n // 2 - 2, "geometry")
        self.n, self.radius, self.lib = n, radius, lib
        self.reference = F()
        self.support: ce.Pair = (0, 0)
        m, h = n * n, n // 2
        self.factor, self.bias = factor, BIAS // factor if biased else 0
        self.links = source(n, factor)
        self.divisor = max(2, factor)
        a = self.a = array("q", [0]) * (6 * m) if prepared is None else prepared
        check(a.typecode == "q" and a.itemsize == 8 and len(a) == 6*m, "expected signed 64-bit storage")
        if prepared is not None:
            check(lib is not None, "prepared grid requires accelerator")
        elif lib is None:
            relax(n, a, 6 * n, factor, self.bias)
        else:
            check(lib.prepare_pair(n, a.buffer_info()[0], charge(START), self.bias, 6 * n, factor-1) == 0, "preparation")
        check(a[: 2 * m] == a[3 * m : 5 * m] and not any(a[2 * m : 3 * m]), "initial fields")
        peak = total = tail = 0
        c = charge(START)
        for j in range(n):
            for i in range(n):
                k = j * n + i
                rho = c * (self.links.get(k, 0) - self.links.get(k-1, 0)) // self.divisor
                div = a[k] - a[j * n + (i - 1) % n] + a[m + k] - a[m + (k - n) % m]
                check(div == rho, "initial Gauss")
                peak = max(peak, abs(a[k] - a[(k + n) % m] + a[m + j * n + (i + 1) % n] - a[m + k]))
                sq = (a[k] - self.bias) ** 2 + a[m + k] ** 2
                total += sq
                if max(abs(i - h), abs(j - h)) > radius:
                    tail += sq
        check(sum(a[:m]) == m * self.bias + 2 * factor * c and sum(a[m : 2 * m]) == 0, "harmonic mode")
        self.curl = F(peak, R)
        self.tail, self.dipole, self.background = UNIT * tail, UNIT * total, UNIT * m * self.bias**2
        self.k = 2 * self.dipole / START**2
        self.f0 = self.background + self.quiet(START)
        self.origin = self.snapshot() if lib is None else None

    def quiet(self, s: F) -> F:
        return static(self.k, s) if self.bias else self.k * s * s / 2

    def reset(self) -> None:
        m = self.n**2
        self.a[: 2 * m] = self.a[3 * m : 5 * m]
        self.a[2 * m : 3 * m] = array("q", [0]) * m

    def snapshot(self) -> EMState:
        n = self.n
        em = EMState.vacuum(n, n)
        for d, rows in enumerate(em.grids()[:3]):
            for j in range(n):
                k = (d * n + j) * n
                rows[j] = list(self.a[k : k + n])
        return em

    def gather(self, s: F, wave: bool = True) -> int:
        n, a = self.n, self.a
        j = n // 2 * (n + 1)
        check(a[n * n + j] == a[n * n + j + 1] == 0, "transverse field on axis")
        ex = F(a[j] + a[j + n], 2)
        if not wave:
            ex = BIAS + (F(a[3 * n * n + j] + a[3 * n * n + j + n], 2) - BIAS) * s / START
        return round(ce.IMPULSE * ex / R)

    def advance(self, old: md.State, new: md.State, support: ce.Pair, reference: F) -> Receipt:
        n, a = self.n, self.a
        c, cn = binding(old), binding(new)
        if self.lib is not None:
            buf = ct.create_string_buffer(4096)
            code = self.lib.advance(n, a.buffer_info()[0], c, cn - c, BIAS, self.radius, buf)
            check(code == 0, f"mesh error {code} at {old.tick}")
            return Receipt(*map(int, buf.value.split()))
        em = self.snapshot()
        em.tick = old.tick
        em.pos, em.neg = ce.deposit(old, (1, -1))
        before = ce.State(old, (1, -1), em, BAND, support=support, reference=reference if old.tick else None)
        after, _ = before.step()
        check(after.frame == new and before.reference == reference, "scalar production replay")
        assert self.origin is not None
        for k, g in enumerate(after.em.grids()[:3]):
            a[k * n * n : (k + 1) * n * n] = array("q", (u for row in g for u in row))
        return scalar_receipt(before, after, self.origin, self.radius)


def static(k: F, s: F) -> F:
    return k * s * s / 2 - 3 * s / 2


@cache
def barrier(k: F) -> tuple[F, F]:
    values: list[tuple[F, F]] = []
    for i in range((14 * 65536 + 9) // 10, 17 * 65536 // 10 + 1):
        r = F(i, 65536)
        d = i * (Q // 65536)
        v = md.potential((0, 0), {(0, 1): (-d, 0, 0)})
        values.append((r, static(k, r) + F(v, md.U)))
    return max(values, key=lambda pair: pair[1])


def launch(mesh: Mesh, excess: F) -> md.State:
    mesh.reset()
    mid = mesh.n // 2 * A + A // 2
    half = int(START * Q / 2)
    kick = mesh.gather(START)
    target = (barrier(mesh.k)[1] + excess - static(mesh.k, START)) * DEN
    # K=p(p+kick)/DEN. Find the two bracketing integers without float conversion.
    low = (isqrt(int(kick * kick + 4 * target)) - kick) // 2
    p = min((low, low + 1), key=lambda t: abs(t * (t + kick) - target))
    frame = md.State(mesh.n * A, (0, 0), ((mid - half, mid, 0), (mid + half, mid, 0)), ((p, 0, 0), (-p, 0, 0)))
    check(binding(frame) == charge(START) and frame.forces().potential == 0, "incoming pair")
    return frame


@dataclass(frozen=True)
class Sample:
    tick: int
    r: F
    bonded: bool
    p: int
    kinetic: F
    v: F
    u: F
    pair: F
    field: F
    rad: F
    cross: F
    drift: F
    raw_drift: F
    fluence: F
    exterior: F
    mag: F
    tail: F
    faraday: F
    delivered: F
    elec: F
    chem: F
    support: ce.Pair


def run(mesh: Mesh, excess: F, wave: bool, limit: int = LIMIT) -> list[Sample]:
    """Return every accepted boundary. Any failed assertion invalidates the trial."""
    frame = launch(mesh, excess)
    f = frame.forces()
    p = frame.p[0][0]
    e = mesh.gather(START, wave)
    kin = F(p * (p + e + f.kick[0][0]), DEN)
    ref = mesh.f0 + kin
    raw0 = mesh.f0 + F(p * p, DEN)
    data: list[Sample] = []
    field = raw = mesh.f0
    support = (0, 0)
    flux = outside = mag = dh = faraday = delivered = elec = chem = F()
    for t in range(limit + 1):
        s, r = sgrid(frame), separation(frame)
        v = F(f.potential, md.U)
        u = static(mesh.k, s)
        pair = kin + v + u
        rad = field - mesh.background - u
        drift = field + kin + v - ref
        raw_drift = raw + F(p * p, DEN) + v - raw0
        # Polarization identity. Measure the residual cross term with the
        # imperfectly quiet field rather than assuming orthogonality.
        a = s / START - 1
        mixed = field - mesh.background + 3 * s / 2 - mesh.dipole - dh
        free = dh + a * a * mesh.dipole - a * mixed
        if wave:
            check(abs(drift) <= BAND, f"band {t}")
            check(drift == faraday + elec - delivered + chem + v, f"drift split {t}")
            check(rad == ref - mesh.background - pair + drift, "partition")
        data.append(
            Sample(
                t,
                r,
                bool(f.bonds),
                p,
                kin,
                v,
                u,
                pair,
                field,
                rad,
                rad - free if wave else F(),
                drift,
                raw_drift,
                flux,
                outside,
                mag,
                a * a * mesh.tail,
                faraday,
                delivered,
                elec,
                chem,
                support,
            )
        )
        if t == limit or (t and (not wave or excess == HOT) and r >= START):
            break
        kick = f.kick[0][0]
        q = p + kick + e
        momenta = ((q, 0, 0), (-q, 0, 0))
        nxt = replace(frame, x=md.move(frame.x, momenta, frame.species, frame.box, 1), p=momenta, tick=t + 1)
        binding(nxt)
        check(f.kick == ((kick, 0, 0), (-kick, 0, 0)), "chemical symmetry")
        if wave:
            result = mesh.advance(frame, nxt, support, ref)
            support = (support[0] + ce.IMPULSE * result.lx, support[1] + ce.IMPULSE * result.ly)
            check((ce.IMPULSE * result.px + support[0], ce.IMPULSE * result.py + support[1]) == (0, 0), "momentum")
            check(UNIT * result.field - field == UNIT * (result.rounding - result.delivered), "Yee work")
            check(UNIT * result.outside - outside == UNIT * (result.flux + result.error), "detector")
            field, raw = UNIT * result.field, UNIT * result.raw
            faraday += UNIT * result.rounding
            delivered += UNIT * result.delivered
            flux += UNIT * result.flux
            outside, mag = UNIT * result.outside, 4 * UNIT * result.magnetic
            dh = UNIT * result.perturbation
        else:
            field = raw = mesh.background + static(mesh.k, sgrid(nxt))
        g = nxt.forces()
        ee = mesh.gather(sgrid(nxt), wave)
        next_kin = F(q * (q + ee + g.kick[0][0]), DEN)
        we, wc = F(q * (e + ee), DEN), F(q * (kick + g.kick[0][0]), DEN)
        check(next_kin - kin == we + wc, "kinetic work")
        elec += we
        chem += wc
        frame, f, e, p, kin = nxt, g, ee, q, next_kin
    return data


def turns(data: Sequence[Sample]) -> tuple[list[int], list[int]]:
    inner: list[int] = []
    outer: list[int] = []
    direction = -1
    for a, b in zip(data, data[1:], strict=False):
        if b.r != a.r:
            sign = 1 if b.r > a.r else -1
            if sign != direction:
                (inner if sign > 0 else outer).append(a.tick)
            direction = sign
    return inner, outer


def score(mesh: Mesh, rows: Mapping[str, Sequence[Sample]]) -> dict[str, bool]:
    low, hot, quiet = (rows[k] for k in ("low", "hot", "static"))
    rb, top = barrier(mesh.k)
    inner, outer = turns(low)
    t = outer[0] if outer else 0
    at, end = low[t], low[-1]
    m = mesh.factor
    return dict(
        preparation=mesh.curl < F(1, 10**7),
        start=low[0].r > F(17, 10) and low[0].pair > top and low[0].v == 0 and low[0].p == quiet[0].p,
        entry=any(x.bonded for x in low[:t]),
        first_turn=bool(inner and outer and inner[0] < t and at.r < rb and at.pair < top - LOW / 2),
        timing=87*m <= t <= 780*m,
        retention=end.tick == LIMIT*m and len(inner) >= 2 and all(x.r < rb for x in low[inner[0] :]),
        transfer=all(abs(x.drift) < LOW / 4 and x.rad > LOW for x in (at, end)),
        detector=max(x.fluence for x in low[: t + 80*m + 1]) > LOW
        and end.fluence > LOW
        and max(x.mag for x in low) > LOW / 2,
        static_escape=bool(turns(quiet)[0] and quiet[-1].r >= START and quiet[-1].tick <= LIMIT*m),
        hot_escape=bool(turns(hot)[0] and any(x.bonded for x in hot) and hot[-1].r >= START and hot[-1].tick <= LIMIT*m),
    )


def trace(data: Sequence[Sample]) -> bytes:
    """Exact, stable ASCII. No timings or floats in the transcript."""
    names = tuple(Sample.__annotations__) + (tuple(Reading.__annotations__) if isinstance(data[0], Reading) else ())
    lines = ["\t".join(names)]
    for s in data:
        lines.append("\t".join(str(getattr(s, k)) for k in names))
    return ("\n".join(lines) + "\n").encode("ascii")


def summary(data: list[Sample], top: F) -> dict[str, object]:
    inner, outer = turns(data)

    def snapshot(z: Sample) -> dict[str, float]:
        return {name: float(getattr(z, name)) for name in Sample.__annotations__ if name != "support"} | {
            "above_barrier": float(z.pair - top)
        }

    return dict(
        sha256=sha256(trace(data)).hexdigest(),
        ticks=data[-1].tick,
        census_ticks=sum(x.bonded for x in data),
        inner=inner,
        outer=outer,
        events=[snapshot(data[i]) for i in sorted({0, *inner, *outer, len(data) - 1})],
        first_detector=next((x.tick for x in data if x.fluence > LOW), None),
        first_bond=next((x.tick for x in data if x.bonded), None),
        peak={
            k: float(max(abs(getattr(x, k)) for x in data))
            for k in ("drift", "raw_drift", "cross", "mag", "tail", "rad")
        },
        peak_detector_defect=float(max(abs(x.exterior - x.fluence) for x in data)),
        last_support=data[-1].support,
    )


# RM-39b. Use the old detector and surface, with a synchronized matter clock.
@dataclass(frozen=True)
class Reading(Sample):
    full_flux: F
    inside: F
    outside_round: F


def pair_binding(frame: md.State, factor: int) -> int:
    if factor == 1:
        return binding(frame)
    mid = frame.box // 2
    check(frame.species == (0, 0) and frame.x[0][0] < mid
          and frame.x[0][0] + frame.x[1][0] == 2*mid and frame.momentum() == md.ZERO, "fine symmetry")
    signs: list[list[int]] = []
    weights = [1, *([2]*(factor-1)), 1]
    for (x, y, z), (_, py, pz) in zip(frame.x, frame.p, strict=True):
        u = x // 256 - mid // 256
        check(y == mid and z == py == pz == 0 and abs(x-mid) < A//(2*factor), "fine footprint")
        # Summed CIC cloud. Only the boundary weights change with x.
        columns = [R*w//(2*factor) for w in weights]
        columns[0] -= 2*ce.D*u
        columns[-1] += 2*ce.D*u
        row = [w*v//(2*factor) for w in weights for v in columns]
        check(min(row) >= 0 and sum(row) == R, "fine tokens")
        signs.append(row)
    c = charge(sgrid(frame))
    net = [a-b for a, b in zip(*signs, strict=True)]
    ends = [c, *([0]*(factor-1)), -c]
    check(net == [w*v//factor for w in weights for v in ends], "fine binding")
    return c


def incident(mesh: Mesh, excess: F, fixed: int | None = None, *, scale: int = ce.P_SCALE) -> md.State:
    mesh.reset()
    box = mesh.n*A // mesh.factor
    mid = box//2 + (A//2 if mesh.factor == 1 else 0)
    half = int(START*Q/2)
    kinetic = excess + (barrier(mesh.k)[1] - mesh.quiet(START) if mesh.bias else 0)
    target = kinetic * DEN * scale**2
    lower = isqrt(int(target))
    p = min((lower, lower+1), key=lambda t: abs(t*t-target)) if fixed is None else fixed
    frame = md.State(box, (0, 0), ((mid-half, mid, 0), (mid+half, mid, 0)), ((p, 0, 0), (-p, 0, 0)))
    check(pair_binding(frame, mesh.factor) == charge(START) and frame.forces().potential == 0, "start")
    return frame


class TransverseKick(ValueError):
    """The collinear solver cannot accept this step. Keep only committed readings."""

    def __init__(self, stage: str, column: int, ey: int, kick: int) -> None:
        super().__init__(f"transverse kick {stage} column={column} Ey={ey} impulse={kick}")
        self.prefix: list[Reading] = []


def local_kick(mesh: Mesh, s: F, wave: bool, delta: int | None = None) -> int:
    """Evaluate only the old or provisional gather stencil. No field reduction."""
    a, n, m = mesh.a, mesh.n, mesh.n**2

    def bn(k: int) -> int:
        curl = a[k]-a[k+n]+a[m+k+1]-a[m+k]
        return a[2*m+k]-md.nearest(curl, 4)

    # Each subcell reads its own two bounding x links after the local
    # Faraday and Ampere stages. Deposit is their reverse scatter.
    def link(k: int) -> F:
        if not wave:
            return mesh.bias + (a[3*m+k]-mesh.bias)*s/START
        if delta is None:
            return F(a[k])
        return F(a[k]+bn(k)-bn(k-n)+mesh.links[k]*delta//mesh.divisor)

    f = mesh.factor
    lo = n//2 - f//2
    # Adjacent subcells reduce to their common corner in each round.
    parts = {(i, j): link((lo+j)*n+lo+i)+link((lo+j+1)*n+lo+i)
             for i in range(f) for j in range(f)}
    side = f
    while side > 1:
        parts = {(i//2, j//2): parts[i, j]+parts[i+1, j]+parts[i, j+1]+parts[i+1, j+1]
                 for i in range(0, side, 2) for j in range(0, side, 2)}
        side //= 2
    # Reflection in y must cancel each column before interpolation.
    for i in range(lo, lo+f+1):
        ey = 0
        for j in range(lo, lo+f):
            k = j*n+i
            ey += a[m+k] + (bn(k-1)-bn(k) if wave and delta is not None else 0)
        transverse = md.nearest(ce.IMPULSE*ey, f*R)
        if transverse:
            raise TransverseKick("old" if delta is None else "provisional", i, ey, transverse)
    return round(ce.IMPULSE * parts[0, 0] / (2*f*f*R))


def flight(mesh: Mesh, frame: md.State, wave: bool, probe: Probe | None = None) -> tuple[md.State, F, F]:
    """Provisional and committed passes. No mutation of the mesh here."""
    def pass_with(kick: int) -> tuple[md.State, F, F]:
        x = mesh.factor*kick
        if probe is not None and probe.steps != ce.SUBSTEPS:
            return microflight(frame, x, probe.steps)
        return ce._subcycle(frame, ((x, 0, 0), (-x, 0, 0)), ce.SUBSTEPS//mesh.factor)

    old = local_kick(mesh, sgrid(frame), wave)
    trial, _, _ = pass_with(old)
    dc = pair_binding(trial, mesh.factor)-pair_binding(frame, mesh.factor)
    prediction = local_kick(mesh, sgrid(trial), wave, dc)
    return pass_with(md.nearest(old+prediction, 2))


def advance_b(mesh: Mesh, old: md.State, new: md.State,
              probe: Probe | None = None) -> tuple[Receipt, int, int, int]:
    """One accepted field step, including two independent surface sums."""
    if isinstance(probe, PlanarProbe):
        c = binding(old, planar=True)
        dc = binding(new, planar=True) - c
    else:
        c = pair_binding(old, mesh.factor)
        dc = pair_binding(new, mesh.factor) - c
    if mesh.lib is None:
        return scalar_b(mesh, old, new, c, dc, probe)
    buf = ct.create_string_buffer(4096)
    if isinstance(probe, Resistive):
        check(len(probe.wall) == 4*mesh.n**2, "wall size")
        code = mesh.lib.advance_resistive(mesh.n, mesh.a.buffer_info()[0], c, dc, mesh.bias,
                                         mesh.radius, buf, probe.wall.buffer_info()[0])
        check(code == 0, f"resistive mesh error {code} at {old.tick}")
        numbers = list(map(int, buf.value.split()))
        probe.book(Wall(*numbers[16:]))
        return Receipt(*numbers[:13]), numbers[13], numbers[14], numbers[15]
    func = mesh.lib.advance_pair if probe is None else mesh.lib.advance_absorbing
    if probe is not None and probe.centered:
        func = mesh.lib.advance_centered
    code = func(mesh.n, mesh.a.buffer_info()[0], c, dc, mesh.bias, mesh.radius, buf,
                mesh.factor-1 if probe is None else probe.width)
    check(code == 0, f"mesh error {code} at {old.tick}")
    numbers = list(map(int, buf.value.split()))
    if probe is not None:
        probe.absorb(numbers[16])
    return Receipt(*numbers[:13]), numbers[13], numbers[14], numbers[15]


def scalar_b(mesh: Mesh, old: md.State, new: md.State, c: int, dc: int,
             probe: Probe | None = None) -> tuple[Receipt, int, int, int]:
    """Small-mesh oracle. Use the scalar Yee solver and separate face sums."""
    n, d = mesh.n, mesh.radius
    a = mesh.snapshot()
    a.tick = old.tick
    b = a.step()
    jx = [[0]*n for _ in range(n)]
    jy = [[0]*n for _ in range(n)]
    load_work = heat = 0
    if isinstance(probe, Resistive):
        assert mesh.origin is not None
        probe.terminate(a, b, mesh.origin, jx, jy)
        heat = probe.ledger[-1].heat-probe.ledger[-2].heat
        load_work = heat+probe.ledger[-1].reference-probe.ledger[-2].reference
    elif probe is not None:
        probe.correct(a, b)
    for k, w in mesh.links.items():
        y, x = divmod(k, n)
        jx[y][x] = -w*dc//mesh.divisor
        b.ex[y][x] -= jx[y][x]
        for charge_now, field in ((c, a), (c+dc, b)):
            field.pos[y][x] += w*charge_now//mesh.divisor
            field.neg[y][x+1] += w*charge_now//mesh.divisor
    # These sparse auxiliary grids encode only rho for the field oracle.
    # pair_binding separately checked the physical per-sign reconstructions.
    check(not any(map(any, a.gauss_residuals())) and not any(map(any, b.gauss_residuals())), "Gauss")
    (sx, sy), delivered, rounding = ce._exchange(a, b, jx, jy, (), (0, 0))
    px, py = ce._momentum(b, new, (0, 0), ce.P_SCALE)
    # Match the native receipt: field alone, with matter added at audit.
    px -= ce.SCALE*new.momentum()[0]
    py -= ce.SCALE*new.momentum()[1]
    origin = mesh.origin
    assert origin is not None
    lo, hi = n//2-d, n//2+d
    inside = out_round = exterior = error = mag = perturb = field_sum = full = flux = 0

    def energy(em: EMState, i: int, j: int) -> int:
        z = em.bz[j][i]
        return em.ex[j][i]**2 + em.ey[j][i]**2 + 4*z*z - z*em.curl_e(i, j)

    for j in range(n):
        for i in range(n):
            field_sum += energy(b, i, j)
            z, prev = b.bz[j][i], a.bz[j][i]
            base = origin.curl_e(i, j)
            local = ((b.ex[j][i]-origin.ex[j][i])**2 + (b.ey[j][i]-origin.ey[j][i])**2
                     + 4*z*z - z*(b.curl_e(i, j)-base))
            perturb += local
            if lo <= i <= hi and lo <= j <= hi:
                inside += energy(b, i, j)-energy(a, i, j)
            else:
                residual = 4*(z-prev)+a.curl_e(i, j)
                out_round += residual*(z+prev)
                error += (residual-base)*(z+prev)
                exterior += local
                mag += z*z
    for i in range(lo, hi+1):
        for sign, j in ((-1, lo), (1, hi+1)):
            u, v = sign*b.bz[i][j-1], -sign*b.bz[j-1][i]
            total = u*(a.ey[i][j]+b.ey[i][j])+v*(a.ex[j][i]+b.ex[j][i])
            full += total
            flux += total-2*(u*origin.ey[i][j]+v*origin.ex[j][i])
    if mesh.factor == 1 and (probe is None or (not probe.width and probe.steps == ce.SUBSTEPS)):
        a.pos, a.neg = ce.deposit(old, (1, -1))
        state = ce.State(old, (1, -1), a, BAND, ruleset=ce.SUBCYCLE32,
                         reference=None if not old.tick else mesh.reference, support=mesh.support)
        successor, work = state.step()
        mesh.reference, mesh.support = state.reference, successor.support
        check(successor.frame == new and successor.em.grids()[:3] == b.grids()[:3], "production step")
        check(work.delivered == UNIT*delivered and work.rounding == UNIT*rounding, "production work")
    for k, g in enumerate(b.grids()[:3]):
        mesh.a[k*n*n:(k+1)*n*n] = array("q", (u for row in g for u in row))
    scale = ce.P_SCALE*ce.IMPULSE
    return (Receipt(field_sum, b.energy2(), px//scale, py//scale, sx//ce.IMPULSE, sy//ce.IMPULSE,
                    rounding, delivered, flux, exterior, error-heat, perturb, mag), full, inside, out_round-load_work)


def capture(mesh: Mesh, excess: F, wave: bool, *, fixed: int | None = None,
            limit: int | None = None, stop_return: bool = False, probe: Probe | None = None) -> list[Reading]:
    scale = ce.P_SCALE if probe is None else 2*probe.steps
    frame = incident(mesh, excess, fixed, scale=scale)
    if probe is not None:
        check(wave and mesh.factor == 1, "RM-42 requires coarse live grid")
        probe.start(mesh)
    mesh.reference, mesh.support = F(), (0, 0)
    planar = probe if isinstance(probe, PlanarProbe) else None
    anchor = F(frame.p[0][0]**2, DEN*scale**2)
    field = raw = mesh.f0
    support = (0, 0)
    flux = outside = mag = dh = faraday = delivered = elec = chem = full = inside = out_round = F()
    horizon = limit if limit is not None else LIMIT*mesh.factor
    data: list[Reading] = []
    for t in range(horizon+1):
        r, s, p = separation(frame), sgrid(frame), frame.p[0][0]
        f = frame.forces()
        v, u = F(f.potential, md.U), mesh.quiet(s)
        kin = ce._products(frame, frame.p, frame.p)/scale**2 if planar else F(p*p, DEN*scale**2)
        pair, rad = kin+v+u, field-mesh.background-u
        drift = field-mesh.f0+kin-anchor+v
        ratio = s/START - 1
        mixed = field-mesh.background+(3*s/2 if mesh.bias else F())-mesh.dipole-dh
        free = dh+ratio**2*mesh.dipole-ratio*mixed
        if wave:
            check(abs(drift + (probe.sink[t] if probe else 0)) <= BAND, f"band {t}")
            check(drift == faraday+elec-delivered+chem+v, f"drift split {t}")
            check(anchor-kin-v-full-inside == out_round-drift, f"full Poynting {t}")
            check(rad == anchor+mesh.quiet(START)-pair+drift, "partition")
        data.append(Reading(t, r, bool(f.bonds), p, kin, v, u, pair, field, rad, rad-free if wave else F(),
                            drift, raw-mesh.f0+kin-anchor+v, flux, outside, mag, ratio**2*mesh.tail,
                            faraday, delivered, elec, chem, support, full, inside, out_round))
        if t == horizon or (t and r >= START and (stop_return or not wave or excess == HOT or not mesh.bias)):
            break
        motion = None
        if planar:
            nxt, we, wm, motion = planar_flight(mesh, frame, planar)
            check(ce._products(nxt, nxt.p, nxt.p)/scale**2-kin == we+wm, "planar kinetic work")
        else:
            try:
                nxt, we, wm = flight(mesh, frame, wave, probe)
            except TransverseKick as exc:
                exc.prefix = data
                raise
            pair_binding(nxt, mesh.factor)
            check(F(nxt.p[0][0]**2-p*p, DEN*scale**2) == we+wm, "kinetic work")
        if wave:
            if probe is None:
                rec, total, change, leak = advance_b(mesh, frame, nxt)
            else:
                rec, total, change, leak = advance_b(mesh, frame, nxt, probe)
                probe.observe(mesh, t+1, rec.flux, sgrid(nxt)-s)
            support = (support[0]+ce.IMPULSE*rec.lx, support[1]+ce.IMPULSE*rec.ly)
            if planar and motion is not None:
                support = support[0], support[1]-ce.SCALE*sum(motion.applied)
                check(all(scale*(ce.IMPULSE*f+s)+ce.SCALE*q == 0 for f, s, q in zip(
                    (rec.px, rec.py), support, nxt.momentum()[:2], strict=True)), "planar momentum")
                planar.motion.append(motion)
            else:
                check((ce.IMPULSE*rec.px+support[0], ce.IMPULSE*rec.py+support[1]) == (0, 0), "momentum")
            check(UNIT*rec.field-field == UNIT*(rec.rounding-rec.delivered), "Yee work")
            check(UNIT*rec.outside-outside == UNIT*(rec.flux+rec.error), "detector")
            field, raw, dh = UNIT*rec.field, UNIT*rec.raw, UNIT*rec.perturbation
            outside, mag = UNIT*rec.outside, 4*UNIT*rec.magnetic
            faraday += UNIT*rec.rounding
            delivered += UNIT*rec.delivered
            flux += UNIT*rec.flux
            full += UNIT*total
            inside += UNIT*change
            out_round += UNIT*leak
        else:
            field = raw = mesh.background+mesh.quiet(sgrid(nxt))
        elec += we
        chem += wm
        frame = nxt
    return data


def score_b(mesh: Mesh, rows: Mapping[str, Sequence[Reading]]) -> dict[str, bool]:
    gates = score(mesh, rows)
    low = rows["low"]
    t = turns(low)[1]
    gates["saddle"] = F(14, 10) < barrier(mesh.k)[0] < F(17, 10)
    gates["poynting"] = bool(t and all(abs(low[0].pair-z.pair-z.fluence) < LOW/4
                                        for z in (low[t[0]], low[-1])))
    return gates


def similarity(coarse: Sequence[Reading], fine: Sequence[Reading]) -> dict[str, bool]:
    a, b = turns(coarse)[1], turns(fine)[1]
    if not a or not b or coarse[a[0]].fluence <= 0:
        return dict(time=False, fluence=False)
    ratio = fine[b[0]].fluence / coarse[a[0]].fluence
    print("ratios", float(F(b[0], a[0])), float(ratio))
    return dict(time=17*a[0] <= 10*b[0] <= 23*a[0], fluence=F(7, 10) <= ratio <= F(13, 10))


def report_b(name: str, box: Mesh, data: list[Reading], dest: Path | None) -> list[str]:
    raw = trace(data)
    if dest is not None:
        (dest / f"rm39b_{name}.tsv").write_bytes(raw)
    inner, outer = turns(data)
    peak = max(data, key=lambda z: abs(z.drift))
    first = next((z.tick for z in data if z.bonded), None)
    arrival = next((z.tick for z in data if z.fluence > LOW), None)
    print(name, "ticks", data[-1].tick, "entry", first, "inner", inner, "outer", outer, "detector", arrival,
          "peak_drift", peak.tick, float(peak.drift), "peak_mag", float(max(z.mag for z in data)),
          "max_outside_error", float(max(abs(z.exterior-z.fluence) for z in data)),
          "max_cross", float(max(abs(z.cross) for z in data)), "last_support", data[-1].support,
          "bytes", len(raw), "sha256", sha256(raw).hexdigest(), flush=True)
    start = data[0]
    surface = barrier(box.k)[1] if box.bias else start.u
    lines: list[str] = []
    for z in data:
        t = z.tick
        events = [key for key, yes in (
            ("start", not t), ("inner", t in inner), ("outer", t in outer), ("end", t == data[-1].tick),
            ("peak", t == peak.tick), ("entry", t == first), ("detected", t == arrival),
            ("RM39", bool(box.bias and t == 294*box.factor)),
            ("post", bool(outer and t == outer[0]+80*box.factor)),
        ) if yes]
        if not events:
            continue
        bare = start.kinetic-z.kinetic-z.v
        loss = start.pair-z.pair
        terms = (z.r, z.kinetic, z.v, z.u, z.pair-surface, z.field-start.field, z.rad, z.drift, z.raw_drift,
                 z.fluence, loss, loss-z.fluence, z.exterior, z.mag, z.tail, z.cross,
                 bare, z.full_flux, z.inside, z.outside_round, z.faraday, z.delivered, z.elec, z.chem,
                 z.elec-z.delivered, z.chem+z.v)
        line = [name, str(t), ",".join(events), str(int(z.bonded)), str(z.p), *(f"{float(x):.15g}" for x in terms)]
        lines.append("\t".join(line))
    return lines


EVENT_HEADER = ("case tick event HH p64 r_A K V U P_minus_surface delta_field Hrad drift raw_drift "
                "fluence pair_loss loss_minus_fluence exterior magnetic quiet_tail cross bare_loss full_flux "
                "delta_inside L_out L W We Wm We_minus_W Wm_plus_dV").replace(" ", "\t")


def verify_b() -> None:
    verify()
    check(sha256(PLAN_B.read_bytes()).hexdigest() == REG_B, "RM-39b registration")


def compare_small(lib: ct.CDLL, steps: int = 24) -> None:
    for factor in (1, 2):
        a, b = (Mesh(10, 2, engine, factor=factor) for engine in (None, lib))
        check(a.a == b.a, "accelerator genesis")
        u, v = (capture(box, LOW, True, limit=steps) for box in (a, b))
        check(u == v and a.a[:300] == b.a[:300], "accelerator mismatch")
        print("scalar agreement", factor, steps, sha256(trace(u)).hexdigest(), flush=True)


def run_b(lib: ct.CDLL, dest: Path | None, prepared: Mapping[int, Path] | None = None) -> bool:
    """Prepared files are optional same-host scratch arrays from prepare_pair."""
    verify_b()
    print("RM-39b registration", REG_B, flush=True)
    start = time.process_time()
    compare_small(lib)
    events = [EVENT_HEADER]
    results: list[list[Reading]] = []
    passed = True
    for m in (1, 2):
        initial = None
        if prepared is not None:
            initial = array("q")
            with prepared[m].open("rb") as fp:
                initial.fromfile(fp, 6*(N*m)**2)
            print("prepared", m, sha256(initial).hexdigest(), flush=True)
        box = Mesh(m*N, m*RADIUS, lib, factor=m, prepared=initial)
        rb, top = barrier(box.k)
        print("factor", m, "k rb barrier curl tail", *map(float, (box.k, rb, top, box.curl, box.tail)), flush=True)
        rows: dict[str, list[Reading]] = {}
        for label, excess, wave in (("static", LOW, False), ("low", LOW, True), ("hot", HOT, True)):
            rows[label] = capture(box, excess, wave)
            events.extend(report_b(f"x{m}_{label}", box, rows[label], dest))
        gates = score_b(box, rows)
        print("gates", m, json.dumps(gates, sort_keys=True), "process_cpu_s", time.process_time()-start, flush=True)
        passed &= all(gates.values())
        results.append(rows["low"])
        if m == 1:
            # A uniform offset has zero curl. Removing it commutes exactly with all
            # integer circulation sweeps. Keep the old low-row initial momentum.
            box.reset()
            for offset in (0, 3*N*N):
                for k in range(offset, offset+N*N):
                    box.a[k] -= BIAS
            bare = Mesh(N, RADIUS, lib, biased=False, prepared=box.a)
            check(bare.dipole == box.dipole and bare.curl == box.curl, "zero-bias preparation")
            for tag, fixed in (("matched", rows["low"][0].p), ("weak", None)):
                for wave in (False, True):
                    data = capture(bare, LOW, wave, fixed=fixed)
                    label = tag + ("_live" if wave else "_static")
                    events.extend(report_b(label, bare, data, dest))
                    print(label, "return", data[-1].r >= START, "second_inner", len(turns(data)[0]) >= 2, flush=True)
    scaling = similarity(*results)
    passed &= all(scaling.values())
    print("scaling", scaling, "process_cpu_s", time.process_time()-start, flush=True)
    if dest is not None:
        (dest / "2027-01-01_rm39b_summary.tsv").write_bytes(("\n".join(events)+"\n").encode("ascii"))
    print("RM-39b", "PASS" if passed else "FAIL")
    return passed


def verify_40() -> None:
    verify_b()
    check(sha256(PLAN_40.read_bytes()).hexdigest() == REG_40, "RM-40 registration")


def excess_40(index: int) -> F:
    check(0 <= index < DRAWS, "draw index")
    u = int.from_bytes(sha256(f"RM40:400037:{index}".encode("ascii")).digest()[:4], "big")
    return F(2*u+1, 1000*2**32)


def cases_40(m: int) -> dict[str, tuple[F, bool]]:
    cases = {f"x{m}_low": (LOW, True), f"x{m}_static": (LOW, False), f"x{m}_hot": (HOT, True)}
    if m == 1:
        cases.update({f"draw{i:02d}": (excess_40(i), True) for i in range(DRAWS)})
    return cases


class Observables(NamedTuple):
    tick: int
    first: F
    end: F
    rad: F


def status_40(k: F, m: int, row: Sequence[Reading]) -> str:
    """Use a fixed depth margin for all velocities. Detector is independent."""
    rb, top = barrier(k)
    inner, outer = turns(row)
    if row[-1].r >= START:
        return "returned"
    if (len(inner) < 2 or not outer or not inner[0] < outer[0] or row[-1].tick != m*LIMIT
            or not any(z.bonded for z in row[:outer[0]]) or any(z.r >= rb for z in row[inner[0]:])):
        return "other"
    return "capture" if row[outer[0]].pair < top-DEPTH else "shallow"


def bare_residual(start: Reading, z: Reading) -> F:
    return start.kinetic+start.v-z.kinetic-z.v-z.full_flux-z.inside


def scores_40(box: Mesh, rows: Mapping[str, Sequence[Reading]]) -> tuple[dict[str, bool], Observables | None]:
    gates = score_b(box, rows)
    m, a = box.factor, rows["low"]
    gates["peak_drift"] = max(abs(z.drift) for z in a) < LOW/4
    gates["captured"] = status_40(box.k, m, a) == "capture"
    first = turns(a)[1]
    gates["bare"] = bool(first and all(abs(bare_residual(a[0], z)) < LOW/4 for z in (a[first[0]], a[-1])))
    if m in (1, 2):
        pin = ("7ac701815be33621724b8ff2d167edf834ec47ed13a9d44ac8baaa053a34559b",
               "c5e9583b39eb2657709d82e470afaf28cb5c6b1654efbaed5238dbe87fc73eef")[m-1]
        gates["replay"] = sha256(trace(a)).hexdigest() == pin
    if not gates["captured"]:
        return gates, None
    at = a[first[0]]
    return gates, Observables(at.tick, at.fluence, a[-1].fluence, at.rad)


def ratios_40(a: Observables | None, b: Observables | None) -> dict[str, F]:
    if a is None or b is None:
        return {}
    old = (F(a.tick), a.first, a.end, a.rad)
    new = (F(b.tick), b.first, b.end, b.rad)
    return {key: y/x for key, x, y in zip(Observables._fields, old, new, strict=True) if x > 0 and y > 0}


def converges(values: Mapping[str, F]) -> bool:
    return all(key in values and abs(values[key] - (2 if key == "tick" else 1)) <= F(1, 10)
               for key in Observables._fields)


def wilson(hits: int, n: int) -> tuple[float, float, bool]:
    """Endpoints for display. Evaluate the inverted score test exactly."""
    check(0 <= hits <= n and n > 0, "binomial counts")
    z = F(49, 25)
    p = F(hits, n)
    centre = (hits+z*z/2)/(n+z*z)
    half = float(z/(n+z*z))*sqrt(float(n*p*(1-p)+z*z/4))
    inside = n*(p-FORECAST)**2 <= z*z*FORECAST*(1-FORECAST)
    return float(centre)-half, float(centre)+half, inside


def tsv(*fields: object) -> str:
    return "\t".join(str(f) for f in fields)


def case_line(name: str, m: int, k: F, target: F, row: Sequence[Reading]) -> str:
    start, end = row[0], row[-1]
    inner, outer = turns(row)
    raw = trace(row)
    top = barrier(k)[1]
    prediction = int(target < LOSS_2D-DEPTH) if name.startswith("draw") else "-"
    return tsv(name, m, target*1000, start.p, f"{float(1000*(start.pair-top)):.15g}",
               next((z.tick for z in row if z.bonded), "-"), ",".join(map(str, inner)) or "-",
               ",".join(map(str, outer)) or "-", end.tick, f"{float(end.r):.15g}",
               f"{float(1000*(end.pair-top)):.15g}",
               f"{float(1000*(top-row[outer[0]].pair)):.15g}" if outer else "-",
               f"{float(1000*max(abs(z.drift) for z in row)):.15g}",
               f"{float(1000*end.fluence):.15g}", prediction, status_40(k, m, row), len(raw), sha256(raw).hexdigest())


def report_40(boxes: Mapping[int, Mesh], data: Mapping[str, list[Reading]], dest: Path) -> bool:
    verify_40()
    events = [EVENT_HEADER]
    index = [("case m target_meV p64 actual_meV first_HH inner outer ticks end_A end_excess_meV "
              "first_depth_meV peak_drift_meV end_Phi_meV forecast outcome bytes sha256").replace(" ", "\t")]
    ratios = [tsv("m_from", "m_to", "tick", "Phi_first", "Phi_end", "Hrad_first", "pass")]
    observed: list[Observables | None] = []
    passed = True
    hits = shallow = tp = fp = fn = tn = 0
    for m in (1, 2, 4):
        box = boxes[m]
        check(box.factor == m, "mesh label")
        group: dict[str, list[Reading]] = {}
        for name, (target, wave) in cases_40(m).items():
            row = data[name]
            index.append(case_line(name, m, box.k, target, row))
            if name.startswith("draw"):
                status = status_40(box.k, m, row)
                yes, predicted = status == "capture", target < LOSS_2D-DEPTH
                hits += yes
                shallow += status == "shallow"
                tp += yes and predicted
                fp += not yes and predicted
                fn += yes and not predicted
                tn += not yes and not predicted
                check(max(abs(z.drift) for z in row) < LOW/4, f"draw drift {name}")
            else:
                group[name.split("_")[1]] = row
                events.extend(report_b(name, box, row, None))
            if wave:
                check(all(bare_residual(row[0], z) == z.outside_round-z.drift for z in row), "bare ledger")
        gates, values = scores_40(box, group)
        observed.append(values)
        print("mesh", m, "k rb top curl", *map(float, (box.k, *barrier(box.k), box.curl)), "gates", gates)
        passed &= all(gates.values())
    for m, a, b in zip((1, 2), observed[:-1], observed[1:], strict=True):
        ratios_now = ratios_40(a, b)
        ok = converges(ratios_now)
        fields = [f"{float(ratios_now[k]):.15g}" if k in ratios_now else "-" for k in Observables._fields]
        ratios.append(tsv(m, 2*m, *fields, int(ok)))
        print("ratio", ratios[-1])
        passed &= ok
    check(tp+fp+fn+tn == DRAWS, "sample size")
    lo, hi, inside = wilson(hits, DRAWS)
    print("hits n shallow TP FP FN TN", hits, DRAWS, shallow, tp, fp, fn, tn,
          "Wilson", lo, hi, "prediction", float(FORECAST), "inside", inside)
    for stem, lines in (("events", events), ("cases", index), ("ratios", ratios)):
        (dest/f"2027-01-01_rm40_{stem}.tsv").write_bytes(("\n".join(lines)+"\n").encode("ascii"))
    return passed and inside


def compare_40(lib: ct.CDLL) -> None:
    verify_40()
    for m in (1, 2, 4):
        n = 16
        scalar, fast = (Mesh(n, 3, engine, factor=m) for engine in (None, lib))
        check(scalar.a == fast.a, "RM-40 genesis")
        for target, ticks in ((LOW, 24), (HOT, 150*m)):
            u, v = (capture(b, target, True, limit=ticks, stop_return=True) for b in (scalar, fast))
            check(u == v and scalar.a[:3*n*n] == fast.a[:3*n*n], "RM-40 scalar mismatch")
            print("scalar agreement", m, len(u)-1, sha256(trace(u)).hexdigest(), flush=True)


def run_40(lib: ct.CDLL, dest: Path) -> bool:
    verify_40()
    print("RM-40 registration", REG_40, flush=True)
    compare_40(lib)
    boxes: dict[int, Mesh] = {}
    data: dict[str, list[Reading]] = {}
    for m in (1, 2, 4):
        box = boxes[m] = Mesh(m*N, m*RADIUS, lib, factor=m)
        print("mesh", m, sha256(box.a).hexdigest(), flush=True)
        for name, (target, wave) in cases_40(m).items():
            data[name] = capture(box, target, wave, stop_return=True)
            raw = trace(data[name])
            (dest/f"{name}.tsv").write_bytes(raw)
            print(name, sha256(raw).hexdigest(), "CPU", time.process_time(), flush=True)
    return report_40(boxes, data, dest)


# RM-42. The alternative clocks and boundary conditions are experiment-only.
PLAN_42 = PLAN.with_name("2027-01-01_rm42_REGISTRATION.md")
REG_42 = "cdbc000ef2f0fd4ce4d5ffe64aa3e7c27f3785635a13767e704c5f8c651574dc"
CLOCKS = (16, 32, 64)
BOXES = (N, 3*N//2, 2*N)
WIDTH = 128


def verify_42() -> None:
    verify_40()
    check(sha256(PLAN_42.read_bytes()).hexdigest() == REG_42, "RM-42 registration")


def microflight(frame: md.State, kick: int, steps: int) -> tuple[md.State, F, F]:
    """Horizontal two-H specialization. A unit kick is a half kick in p_(2S)."""
    check(steps in CLOCKS, "clock")
    binding(frame)
    x, p = frame.x, frame.p[0][0]
    force = frame.forces().kick
    den = 2*steps*steps*md.MASS[0]
    we = wm = 0
    for _ in range(steps):
        f = force[0][0]
        check(force == ((f, 0, 0), (-f, 0, 0)), "force symmetry")
        half = p+f+kick
        dx = md.nearest(half, den)
        check(abs(dx) <= Q//steps, "microdrift")
        x = (((x[0][0]+dx) % frame.box, x[0][1], 0),
             ((x[1][0]-dx) % frame.box, x[1][1], 0))
        force = md.local_evaluation(frame.box, frame.species, x).kick
        g = force[0][0]
        check(force == ((g, 0, 0), (-g, 0, 0)), "force symmetry")
        end = half+g+kick
        we += (p+2*half+end)*kick
        wm += (p+half)*f+(half+end)*g
        p = end
    divisor = DEN*(2*steps)**2
    return (md.State(frame.box, frame.species, x, ((p, 0, 0), (-p, 0, 0)), frame.tick+1),
            F(we, divisor), F(wm, divisor))


class Probe:
    """Local loss account and delayed face detector. No diagnostic drives the ions."""

    def __init__(self, steps: int, width: int, *, centered: bool = False):
        check(steps in CLOCKS and 0 <= width <= WIDTH, "clock or layer")
        check(not centered or width > 0, "centering requires a sponge")
        self.centered = centered
        self.steps, self.width = steps, width
        self.sink: list[F] = [F()]
        self.current: list[F] = [F()]
        self.aligned: dict[int, int] = {}
        self.faces: list[tuple[int, int, int, int, int]] = []

    def start(self, box: Mesh) -> None:
        n, h, r = box.n, box.n//2, box.radius
        check(not self.faces and (not self.width or self.width < h-r-1), "layer geometry or reused probe")
        # A face at x=j, y=i+1/2 (or transposed). The source is at (h+1/2,h+1/2).
        for i in range(h-r, h+r+1):
            for sign, j in ((-1, h-r), (1, h+r+1)):
                dsq = (2*(j-h)-1)**2 + (2*(i-h))**2
                root = isqrt(dsq)
                delay = root + int(dsq > root*root+root)
                for k, b, direction in ((n*n+i*n+j, i*n+j-1, sign), (j*n+i, (j-1)*n+i, -sign)):
                    self.faces.append((k, 2*n*n+b, direction, delay, box.a[k]))

    def observe(self, box: Mesh, tick: int, flux: int, change: F) -> None:
        self.current.append(-change/7)
        total = 0
        a = box.a
        for index, (k, b, sign, lag, old) in enumerate(self.faces):
            term = sign*a[b]*(old+a[k]-2*a[3*box.n**2+k])
            total += term
            self.aligned[tick-lag] = self.aligned.get(tick-lag, 0)+term
            self.faces[index] = (k, b, sign, lag, a[k])
        check(total == flux, "face replay")

    def absorb(self, units: int) -> None:
        check(units >= 0 and (self.width > 0 or units == 0), "sink")
        self.sink.append(self.sink[-1]+UNIT*units/max(1, self.width**2))

    def correct(self, a: EMState, b: EMState) -> None:
        """Scalar oracle. Apply the magnetic correction as a local circulation."""
        n, w = a.width, self.width
        loss = 0
        if w:
            for j in range(n):
                for i in range(n):
                    d = min(i-1, j-1, n-1-i, n-1-j) if self.centered else min(i, j, n-2-i, n-2-j)
                    if d >= w:
                        continue
                    old = a.bz[j][i]
                    if d < 0:
                        check(old == 0, "cut")
                        new = 0
                    else:
                        lam = F((w-d)**2, w*w)
                        new = round(((4-lam)*old-a.curl_e(i, j))/(4+lam))
                        loss += (w-d)**2*(old+new)**2
                    diff = new-b.bz[j][i]
                    b.bz[j][i] = new
                    b.ex[j][i] += diff
                    b.ex[(j+1) % n][i] -= diff
                    b.ey[j][i] -= diff
                    b.ey[j][(i+1) % n] += diff
        self.absorb(loss)


def compare_42(lib: ct.CDLL) -> None:
    verify_42()
    for steps in CLOCKS:
        a, b = (Mesh(24, 2, engine) for engine in (None, lib))
        p, q = Probe(steps, 4), Probe(steps, 4)
        # Stop before asymmetric echoes can reach this constrained one-axis pair.
        x, y = (capture(box, LOW, True, probe=det, limit=10) for box, det in ((a, p), (b, q)))
        check(x == y and a.a[:1728] == b.a[:1728] and p.sink == q.sink and p.sink[-1] > 0
              and p.aligned == q.aligned and p.current == q.current, "absorber differential")
        print("scalar", steps, sha256(trace(x)).hexdigest(), float(q.sink[-1]), flush=True)
    z = incident(a, LOW)
    for _ in range(210):
        k = local_kick(a, sgrid(z), True)
        ref = ce._subcycle(z, ((k, 0, 0), (-k, 0, 0)))
        check(ref == microflight(z, k, 32), "specialization")
        z = ref[0]
    print("S=32 direct microflight 210 steps OK", flush=True)


def pulse_42(lib: ct.CDLL | None = None) -> list[str]:
    """A compact magnetic pulse, no charges, dipole, drive or background."""
    n, h = 40, 20
    m = n*n
    lines = ["width\tticks\tinitial_eV\tremaining_eV\tsink_eV\tresidual_eV\tremoved_fraction"]
    remaining: list[F] = []
    for w in (0, 8):
        a = EMState.vacuum(n, n)
        for j in range(n):
            for i in range(n):
                a.bz[j][i] = (max(0, 16-(i-h)**2-(j-h)**2)**2) << 32
        g = array("q", (u for plane in a.grids()[:3] for row in plane for u in row))
        g.extend([0]*(3*m))
        p = Probe(32, w)
        initial = 4*sum(z*z for row in a.bz for z in row)
        old = initial
        for _ in range(120):
            b = a.step()
            p.correct(a, b)
            now = b.energy2()-sum(b.bz[j][i]*b.curl_e(i, j) for j in range(n) for i in range(n))
            _, delivered, defect = ce._exchange(a, b, [[0]*n for _ in range(n)], [[0]*n for _ in range(n)], (), (0, 0))
            check(not delivered and now-old == defect and not any(map(any, b.gauss_residuals())), "pulse work")
            if lib is not None:
                buf = ct.create_string_buffer(4096)
                code = lib.advance_absorbing(n, g.buffer_info()[0], 0, 0, 0, 3, buf, w)
                check(code == 0, f"pulse mesh {code}")
                values = list(map(int, buf.value.split()))
                check(g[:3*m] == array("q", (u for plane in b.grids()[:3] for row in plane for u in row))
                      and values[0] == now and UNIT*values[16]/max(1, w*w) == p.sink[-1]-p.sink[-2], "pulse fields")
            old, a = now, b
        remaining.append(UNIT*old)
        values_f = (UNIT*initial, UNIT*old, p.sink[-1], UNIT*(old-initial)+p.sink[-1], p.sink[-1]/(UNIT*initial))
        lines.append("\t".join([str(w), "120", *(f"{float(z):.15g}" for z in values_f)]))
    check(remaining[1] < remaining[0] and p.sink[-1] > 0, "pulse absorption")
    return lines


def planar_mean(current: Sequence[F], samples: int) -> float:
    """Continuum planar dipole in eV/tick. No ledger feedback or window fit."""
    check(len(current) >= 2 and current[0] == 0 and samples > 0, "current segment")
    slopes = [float(y-x) for x, y in zip(current, current[1:], strict=False)]
    means: list[float] = []
    for j in range(samples):
        offset = (j+0.5)/samples
        # Index is the age in whole ticks of each linear interpolant.
        ends = [0.0, *(sqrt(k+offset) for k in range(len(slopes)))]
        weights = [2*(y-x) for x, y in zip(ends, ends[1:], strict=False)]
        integrals = [fsum(slopes[k]*weights[i-k] for k in range(i+1)) for i in range(len(slopes))]
        means.append(fsum(v*v for v in integrals)/len(slopes))
    return ce.G*fsum(means)/(samples*8*pi*0.5**2)


def power_42(rows: Sequence[Reading], probe: Probe, t: int) -> tuple[float, ...]:
    check(0 < t <= rows[-1].tick-max(face[3] for face in probe.faces), "incomplete delayed aperture")
    measured = UNIT*sum(probe.aligned[u] for u in range(1, t+1))/t
    pred, fine = (planar_mean(probe.current[:t+1], s) for s in (16, 32))
    check(pred > 0 and fine > 0, "no radiating current")
    return (float(1000*measured), pred*1000, fine*1000, float(measured)/pred, 100*(float(measured)/pred-1),
            float(1000*rows[t].fluence/t), float(1000*rows[t].rad/t))


@dataclass(frozen=True)
class Trial:
    n: int
    k: F
    curl: F
    data: list[Reading]
    probe: Probe

    @property
    def name(self) -> str:
        return f"{self.n}_{self.probe.steps}_{self.probe.width}"

    def diagnostics(self) -> bytes:
        p = self.probe
        lines = ["tick\tJ\tD_eV\tclosed_drift_eV\taligned_flux_units"]
        last = self.data[-1].tick-max(face[3] for face in p.faces)
        for t, z in enumerate(self.data):
            value = str(p.aligned[t]) if 0 < t <= last else "-"
            lines.append(f"{t}\t{p.current[t]}\t{p.sink[t]}\t{z.drift+p.sink[t]}\t{value}")
        return ("\n".join(lines)+"\n").encode("ascii")


def spread_42(values: Sequence[F]) -> tuple[F, bool]:
    """Maximum relative difference over all ordered pairs, with a strict gate."""
    if not values or min(values) <= 0:
        return F(), False
    spread = max(values)/min(values)-1
    return spread, spread < F(1, 20)


def report_42(panel: Sequence[Trial], pulse: list[str], dest: Path) -> bool:
    verify_42()
    cases = {z.name: z for z in panel}
    anchor = f"{N}_32_{WIDTH}"
    names = [f"{n}_{s}_{WIDTH}" for n in BOXES for s in CLOCKS]
    groups = {"all": [*names, f"{N}_32_0"], "absorbing": names}
    groups.update({f"fixed_n{n}": [f"{n}_{s}_{WIDTH}" for s in CLOCKS] for n in BOXES})
    groups.update({f"fixed_S{s}": [f"{n}_{s}_{WIDTH}" for n in BOXES] for s in CLOCKS})
    check(set(cases) == set(groups["all"]) and len(panel) == len(cases), "incomplete panel")
    headline = [("case k_eV_A2 rb_A p_2S excess_meV HH inner outer depth_meV T Phi_meV T_relative Phi_relative "
                 "peak_abs_closed_meV peak_tick peak_abs_open_meV first_sink D_end_meV pass bytes sha256 diagnostic_sha256"
                 ).replace(" ", "\t")]
    events = [("case tick r_A pair_loss_meV Phi_meV loss_minus_Phi_meV Hrad_meV open_drift_meV D_meV "
               "closed_drift_meV bare_loss_meV full_flux_meV interior_change_meV bare_residual_meV").replace(" ", "\t")]
    powers = [("case ticks aligned_meV_tick planar16_meV_tick planar32_meV_tick measured_over_predicted "
               "error_pct unshifted_meV_tick Hrad_meV_tick").replace(" ", "\t")]
    spreads = ["group\tT_spread_pct\tPhi_spread_pct\tpass"]
    times: dict[str, F] = {}
    fluences: dict[str, F] = {}
    passed = True

    def fmt(v: F | float) -> str:
        return f"{float(v):.15g}"

    for name in groups["all"]:
        data = cases[name].data
        outer = turns(data)[1]
        times[name] = F(outer[0] if outer else 0)
        fluences[name] = data[int(times[name])].fluence
    for name in groups["all"]:
        trial = cases[name]
        p, data = trial.probe, trial.data
        raw, diag = trace(data), trial.diagnostics()
        digest = sha256(raw).hexdigest()
        if not p.width:
            check(digest == "7ac701815be33621724b8ff2d167edf834ec47ed13a9d44ac8baaa053a34559b", "RM-40 replay")
        (dest/f"rm42_{name}.tsv").write_bytes(raw)
        (dest/f"rm42_{name}_diagnostics.tsv").write_bytes(diag)
        first = next((z.tick for z in data if z.bonded), -1)
        touched = next((t for t, loss in enumerate(p.sink) if loss > 0), -1)
        peak, tick = max((abs(z.drift+p.sink[z.tick]), z.tick) for z in data)
        opened = max(abs(z.drift) for z in data)
        rb, top = barrier(trial.k)
        t = int(times[name])
        turns_txt = [",".join(map(str, ticks)) or "-" for ticks in turns(data)]
        ok = (trial.curl < F(1, 10**7) and status_40(trial.k, 1, data) == "capture"
              and 87 <= t <= LIMIT and fluences[name] > LOW and peak < LOW/4
              and (name != anchor or p.sink[-1] > 0))
        for z in (data[t], data[-1]):
            loss = data[0].pair-z.pair
            bare = data[0].kinetic-z.kinetic-z.v
            residual = bare_residual(data[0], z)
            ok &= abs(residual) < LOW/4 and abs(loss-z.fluence) < LOW/4
            sink = p.sink[z.tick]
            energy = (loss, z.fluence, loss-z.fluence, z.rad, z.drift, sink, z.drift+sink,
                      bare, z.full_flux, z.inside, residual)
            events.append("\t".join([name, str(z.tick), fmt(z.r), *(fmt(v*1000) for v in energy)]))
        ratios = [fmt(d[name]/d[anchor]) if d[anchor] else "-" for d in (times, fluences)]
        headline.append("\t".join([name, fmt(trial.k), fmt(rb), str(data[0].p), fmt(1000*(data[0].pair-top)),
                                   str(first), *turns_txt, fmt(1000*(top-data[t].pair)), str(t),
                                   fmt(1000*fluences[name]), *ratios, fmt(1000*peak), str(tick), fmt(1000*opened),
                                   str(touched), fmt(1000*p.sink[-1]), str(int(ok)), str(len(raw)), digest,
                                   sha256(diag).hexdigest()]))
        if t:
            powers.append("\t".join([name, str(t), *map(fmt, power_42(data, p, t))]))
        passed &= ok
        print(headline[-1], flush=True)
    for group, keys in groups.items():
        dt, t_ok = spread_42([times[key] for key in keys])
        df, f_ok = spread_42([fluences[key] for key in keys])
        passed &= t_ok and f_ok
        spreads.append("\t".join([group, fmt(100*dt), fmt(100*df), str(int(t_ok and f_ok))]))
    for tag, table in (("cases", headline), ("events", events), ("power", powers),
                       ("spreads", spreads), ("pulse", pulse)):
        (dest/f"2027-01-01_rm42_{tag}.tsv").write_bytes(("\n".join(table)+"\n").encode("ascii"))
    return passed


def run_42(lib: ct.CDLL, dest: Path) -> bool:
    verify_42()
    compare_42(lib)
    pulse = pulse_42(lib)
    panel: list[Trial] = []
    for n in BOXES:
        box = Mesh(n, RADIUS, lib)
        for steps in CLOCKS:
            for width in ((WIDTH, 0) if (n, steps) == (N, 32) else (WIDTH,)):
                print("run", n, steps, width, flush=True)
                probe = Probe(steps, width)
                panel.append(Trial(n, box.k, box.curl, capture(box, LOW, True, probe=probe), probe))
    return report_42(panel, pulse, dest)


# RM-45. Only SUBCYCLE32. Keep the offset panel and the symmetry test distinct.
PLAN_45 = PLAN.with_name("2027-01-01_rm45_REGISTRATION.md")
REG_45 = "4d339bd486f6d95e9554e8ec8fa4a913a792d539a52a927b8f652508fa9f018b"


def verify_45() -> None:
    verify_42()
    check(sha256(PLAN_45.read_bytes()).hexdigest() == REG_45, "RM-45 registration")
    check(ce.SUBSTEPS == 32 and LIMIT == 720, "RM-45 clock")


@dataclass(frozen=True)
class Echo(Trial):
    rejection: str

    @property
    def edge(self) -> str:
        if self.probe.centered:
            return "centered"
        return "offset" if self.probe.width else "periodic"

    @property
    def name(self) -> str:
        return f"{self.n}_{self.edge}"


def echo_case(box: Mesh, edge: str) -> Echo:
    verify_45()
    check(box.n in BOXES and box.factor == 1 and box.radius == RADIUS and box.bias == BIAS, "RM-45 box")
    check(edge in ("offset", "centered") or (box.n == N and edge == "periodic"), "RM-45 case")
    probe = Probe(32, 0 if edge == "periodic" else WIDTH, centered=edge == "centered")
    rejection = ""
    try:
        data = capture(box, LOW, True, probe=probe, limit=2*box.n+LIMIT)
    except TransverseKick as exc:
        rejection = str(exc)
        data = exc.prefix
    check(len(data) == len(probe.current) == len(probe.sink), "accepted steps")
    return Echo(box.n, box.k, box.curl, data, probe, rejection)


def compare_45(lib: ct.CDLL | None) -> None:
    """Run past the nominal small-box round trip at 48 ticks."""
    verify_45()
    a, p = Mesh(24, 2), Probe(32, 4, centered=True)
    x = capture(a, LOW, True, probe=p, limit=80)
    check(len(x) == 81 and p.sink[-1] > 0, "small centered return")
    if lib is not None:
        b, q = Mesh(24, 2, lib), Probe(32, 4, centered=True)
        y = capture(b, LOW, True, probe=q, limit=80)
        check(x == y and a.a[:1728] == b.a[:1728] and p.sink == q.sink
              and p.current == q.current and p.aligned == q.aligned, "centered differential")
    print("centered 24 80", sha256(trace(x)).hexdigest(), "native", lib is not None, flush=True)


def timing_45(t: int, periodic: bool) -> bool:
    return t == 293 if periodic else 100*abs(t-293) <= 2*293


def decimal_45(x: F) -> str:
    return f"{float(x):.15g}"


def contrast_45(periodic: Sequence[Reading], centered: Sequence[Reading]) -> tuple[str, bool]:
    """The two windows are fixed in absolute time. No alignment of the orbits."""
    header = "early_max_A first_unequal late_max_A late_tick late_max_abs_dE_meV dE_tick pass".replace(" ", "\t")
    if len(periodic) != 2*N+LIMIT+1 or len(centered) != len(periodic):
        return header+"\n-\t-\t-\t-\t-\t-\t0\n", False
    dr = [abs(a.r-b.r) for a, b in zip(periodic, centered, strict=True)]
    first = next((i for i, v in enumerate(dr) if v), -1)
    pre = max(dr[:1001])
    late = range(2*N, len(dr))
    t = max(late, key=dr.__getitem__)
    peak = max(late, key=lambda i: abs(periodic[i].pair-centered[i].pair))
    de = abs(periodic[peak].pair-centered[peak].pair)
    ok = dr[t] > max(F(1, 10**6), 10*pre)
    return header+"\n"+tsv(decimal_45(pre), first, decimal_45(dr[t]), t, decimal_45(1000*de), peak, int(ok))+"\n", ok


def report_45(panel: Sequence[Echo], dest: Path) -> tuple[bool, bool, bool]:
    verify_45()
    names = [f"{n}_{edge}" for edge in ("offset", "centered") for n in BOXES] + [f"{N}_periodic"]
    cases = {z.name: z for z in panel}
    check(set(names) == set(cases) and len(names) == len(panel), "RM-45 panel")
    with PLAN.with_name("2027-01-01_rm42_cases.tsv").open(encoding="ascii") as stream:
        pins = {row["case"]: row["sha256"] for row in csv.DictReader(stream, delimiter="\t")}
    rows = [("case H last rejection HH inner outer T timing_ok prefix_ok capture720 rb_A first_cross "
             "post_max_r_A post_max_tick late_outer depth_T_meV Phi_T_meV peak_abs_open_meV "
             "peak_abs_closed_meV closed_tick end_D_meV end_pair_eV end_depth_meV pass "
             "prefix_sha256 trace_sha256 diagnostics_sha256").replace(" ", "\t")]
    events = [("case tick r_A pair_eV depth_meV Phi_meV open_meV sink_meV closed_meV "
               "bare_residual_meV").replace(" ", "\t")]
    fmt = decimal_45
    primary = symmetry = True
    for name in names:
        case = cases[name]
        n, data, p = case.n, case.data, case.probe
        h, late = 2*n+LIMIT, 2*n
        check(p.steps == 32 and p.width in (0, WIDTH) and len(data) == len(p.sink)
              and all(i == z.tick for i, z in enumerate(data)), "RM-45 sample sequence")
        raw, diag = trace(data), case.diagnostics()
        (dest/f"rm45_{name}.tsv").write_bytes(raw)
        (dest/f"rm45_{name}_diagnostics.tsv").write_bytes(diag)
        prefix = data[:LIMIT+1]
        digest = sha256(trace(prefix)).hexdigest()
        if p.centered:
            original = cases[f"{n}_offset"].data[:LIMIT+1]
            prefix_ok = len(prefix) == len(original) == LIMIT+1 and all(
                (a.r, a.p) == (b.r, b.p) for a, b in zip(prefix, original, strict=True))
        else:
            prefix_ok = digest == pins[f"{n}_32_{p.width}"]
        inner, outer = turns(data)
        t = outer[0] if outer else 0
        hh = next((z.tick for z in data if z.bonded), -1)
        rb, top = barrier(case.k)
        cross = next((z.tick for z in data[inner[0]:] if z.r >= rb), -1) if inner else -1
        cap = status_40(case.k, 1, prefix)
        closed, ctick = max((abs(z.drift+p.sink[z.tick]), z.tick) for z in data)
        opened = max(abs(z.drift) for z in data)
        t_ok = timing_45(t, not p.width)
        last = data[-1]
        maximum = max(data[late:], key=lambda z: z.r, default=None)
        late_outer = [u for u in outer if late <= u <= h]
        sink_ok = p.sink[-1] > 0 if p.width else not any(p.sink)
        ok = (not case.rejection and last.tick == h and t_ok and prefix_ok and cap == "capture"
              and cross < 0 and bool(late_outer) and sink_ok and case.curl < F(1, 10**7)
              and data[t].fluence > LOW and closed < LOW/4)
        if p.centered:
            symmetry &= ok
        else:
            primary &= ok
        it, ot, lt = (",".join(map(str, group)) or "-" for group in (inner, outer, late_outer))
        rows.append(tsv(name, h, last.tick, case.rejection or "-", hh, it, ot, t, int(t_ok),
                        int(prefix_ok), cap, fmt(rb), cross, fmt(maximum.r) if maximum else "-",
                        maximum.tick if maximum else "-", lt, fmt(1000*(top-data[t].pair)),
                        fmt(1000*data[t].fluence), fmt(1000*opened), fmt(1000*closed), ctick,
                        fmt(1000*p.sink[-1]), fmt(last.pair), fmt(1000*(top-last.pair)), int(ok),
                        digest, sha256(raw).hexdigest(), sha256(diag).hexdigest()))
        print(rows[-1], flush=True)
        near = late - (512 if p.centered else 516) if p.width else late
        for u in sorted({0, t, LIMIT, near, late, *late_outer, last.tick}):
            if u <= last.tick:
                z, loss = data[u], p.sink[u]
                energy = (top-z.pair, z.fluence, z.drift, loss, z.drift+loss, bare_residual(data[0], z))
                events.append(tsv(name, u, fmt(z.r), fmt(z.pair), *(fmt(1000*x) for x in energy)))
    contrast, detected = contrast_45(cases[f"{N}_periodic"].data, cases[f"{N}_centered"].data)
    for tag, table in (("cases", "\n".join(rows)+"\n"), ("events", "\n".join(events)+"\n"),
                       ("contrast", contrast)):
        (dest/f"2027-01-01_rm45_{tag}.tsv").write_bytes(table.encode("ascii"))
    print(contrast, end="")
    print("RM-45 primary", primary, "centered", symmetry, "contrast", detected)
    return primary, symmetry, detected


def run_45(lib: ct.CDLL, dest: Path) -> tuple[bool, bool, bool]:
    compare_45(lib)
    panel: list[Echo] = []
    for n in BOXES:
        box = Mesh(n, RADIUS, lib)
        for edge in (("offset", "centered", "periodic") if n == N else ("offset", "centered")):
            print("RM-45", n, edge, flush=True)
            panel.append(echo_case(box, edge))
    return report_45(panel, dest)


# RM-45b. Keep the original absorber. Only the matter specialization changes.
PLAN_45B = PLAN.with_name("2027-01-01_rm45b_REGISTRATION.md")
REG_45B = "dffe6c2232f0a8bfb1c7e823615cd1c3f5ed93999843c8eac5ec28d91fce5b6d"
END_45B = 4000


def verify_45b() -> None:
    verify_45()
    check(sha256(PLAN_45B.read_bytes()).hexdigest() == REG_45B, "RM-45b registration")
    check((BOXES, WIDTH, RADIUS, END_45B) == ((768, 1152, 1536), 128, 24, 4000), "RM-45b geometry")


class Motion(NamedTuple):
    tick: int
    old: ce.Pair
    predicted: ce.Pair
    applied: ce.Pair
    py: ce.Pair
    peak_half: int
    predicted_ey: ce.Pair


class PlanarProbe(Probe):
    """Record two synchronous p_y components. The field sees only actual motion."""

    def __init__(self, width: int):
        super().__init__(ce.SUBSTEPS, width)
        self.motion: list[Motion] = []
        self.rejection = ""  # first legacy rejection, never a rejected planar step

    def transcript(self) -> bytes:
        lines = ["tick\told0\told1\tpred0\tpred1\tk0\tk1\tpy0\tpy1\tpeak_half\tEy0_pred\tEy1_pred"]
        lines.extend(tsv(z.tick, *z.old, *z.predicted, *z.applied, *z.py, z.peak_half,
                         *z.predicted_ey) for z in self.motion)
        return ("\n".join(lines)+"\n").encode("ascii")


def ion_gather(box: Mesh, frame: md.State, dc: int | None = None) -> tuple[ce.Vectors, ce.Pair]:
    """Exact specialization of ce._electric. Both gathers use the OLD positions."""
    n, a = box.n, box.a
    m, k = n*n, (n+1)*(n//2)
    check(box.factor == 1 and frame.box == n*A, "planar mesh")
    binding(frame, planar=True)

    def b(i: int) -> int:
        if dc is None:
            return 0
        curl = a[i]-a[i+n]+a[m+i+1]-a[m+i]
        return a[2*m+i]-md.nearest(curl, 4)

    # Vacuum stencil here: the layer may not overlap the detector or source.
    center = b(k)
    ex2 = a[k]+a[k+n]+b(k+n)-b(k-n)+2*(dc or 0)
    left, right = a[m+k]+b(k-1)-center, a[m+k+1]+center-b(k+1)
    x = md.nearest(ce.IMPULSE*ex2, 2*R)

    def y(i: int) -> int:
        f = frame.x[i][0]//256 % ce.D
        return md.nearest(ce.IMPULSE*((ce.D-f)*left+f*right), R*ce.D)

    return ((x, y(0), 0), (-x, -y(1), 0)), (left, right)


def planar_flight(box: Mesh, frame: md.State, probe: PlanarProbe) -> tuple[md.State, F, F, Motion]:
    """Execute both planar passes. Certify the sparse stencil before each use."""
    peak = 0

    def advance(kicks: ce.Vectors) -> tuple[md.State, F, F]:
        nonlocal peak
        # While y stays fixed the pair has no chemical y force. The 32
        # half-step numerators form an arithmetic progression, so endpoints
        # suffice by induction. A tie at half a coordinate unit rounds to 0.
        for p, impulse in zip(frame.p, kicks, strict=True):
            peak = max(peak, abs(p[1]+impulse[1]), abs(p[1]+(ce.P_SCALE-1)*impulse[1]))
        check(2*peak <= ce.P_SCALE*ce.SUBSTEPS*md.MASS[0], "planar stencil needs y transport")
        moved, we, wm = ce._subcycle(frame, kicks)
        binding(moved, planar=True)
        check(all(q[1]-p[1] == ce.P_SCALE*v[1] for p, q, v in zip(
            frame.p, moved.p, kicks, strict=True)), "transverse impulse")
        return moved, we, wm

    old, _ = ion_gather(box, frame)
    trial, _, _ = advance(old)
    dc = binding(trial, planar=True)-binding(frame, planar=True)
    pred, ey = ion_gather(box, frame, dc)
    kicks = tuple((md.nearest(a+c, 2), md.nearest(b+d, 2), 0)
                  for (a, b, _), (c, d, _) in zip(old, pred, strict=True))
    nxt, we, wm = advance(kicks)
    # Replay the original restriction until its first exception. Every prior
    # transition must be identical, so sharing the committed field is exact.
    if not probe.rejection:
        try:
            legacy = flight(box, frame, True, probe)
        except TransverseKick as exc:
            probe.rejection = f"{nxt.tick} {exc}"
        else:
            check(legacy == (nxt, we, wm), "legacy prefix diverged")

    def ys(v: ce.Vectors) -> ce.Pair:
        return v[0][1], v[1][1]

    return nxt, we, wm, Motion(nxt.tick, ys(old), ys(pred), ys(kicks), ys(nxt.p), peak, ey)


def return_case(box: Mesh) -> Trial:
    verify_45b()
    check(box.n in BOXES and box.factor == 1 and box.radius == RADIUS and box.bias == BIAS, "RM-45b box")
    probe = PlanarProbe(WIDTH)
    data = capture(box, LOW, True, probe=probe, limit=END_45B)
    return Trial(box.n, box.k, box.curl, data, probe)


def line_step(e: list[int], b: list[int], w: int) -> tuple[list[int], list[int]]:
    """Normal incidence. E=Ex(j), B=Bz(j). No x gradient or matter."""
    n = len(e)
    check(n == len(b) and 0 <= 2*w < n and (not w or b[-1] == 0), "pulse geometry")
    curl = [x-y for x, y in zip(e, e[1:]+e[:1], strict=True)]
    new = [z-md.nearest(c, 4) for z, c in zip(b, curl, strict=True)]
    if w:
        new[-1] = 0
        for d in range(w):
            num = (w-d)**2
            for i in (d, n-2-d):
                new[i] = md.nearest((4*w*w-num)*b[i]-w*w*curl[i], 4*w*w+num)
    return [x+new[i]-new[i-1] for i, x in enumerate(e)], new


def line_echo(n: int) -> tuple[F, F, int]:
    """Isolate the reflected field of a pulse by subtracting a vacuum run."""
    verify_45b()
    check(n in BOXES, "line size")
    pad = END_45B+2
    h = n//2
    b = [(max(0, 256-(i-h)**2)**2) << 28 for i in range(n)]
    e = [0]*n
    v, u = [0]*(n+2*pad), [0]*pad+b+[0]*pad
    initial = 4*sum(x*x for x in b)
    peak = tick = 0
    for t in range(1, END_45B+1):
        e, b = line_step(e, b, WIDTH)
        v, u = line_step(v, u, 0)
        twice = 0
        for i in range(h-RADIUS, h+RADIUS+1):
            x, y, z = e[i]-v[i+pad], e[i+1]-v[i+1+pad], b[i]-u[i+pad]
            twice += (x-z)**2+(y+z)**2+6*z*z
        if twice > peak:
            peak, tick = twice, t
    return UNIT*initial, UNIT*peak/2, tick


def inward_45b(data: Sequence[Reading], start: int) -> tuple[F, int, int]:
    """Largest signed fluence drawdown with ordered endpoints, earliest ties."""
    check(0 <= start < len(data), "missing return window")
    peak = data[start]
    result = F(), start, start
    for z in data[start:]:
        if z.fluence > peak.fluence:
            peak = z
        if peak.fluence-z.fluence > result[0]:
            result = peak.fluence-z.fluence, peak.tick, z.tick
    return result


def compare_45b(lib: ct.CDLL | None) -> None:
    verify_45b()
    a, p = Mesh(24, 2), PlanarProbe(4)
    x = capture(a, LOW, True, probe=p, limit=52)
    check(len(x) == 53 and p.motion[-1].py == (-709824, 970432), "small planar return")
    if lib is not None:
        b, q = Mesh(24, 2, lib), PlanarProbe(4)
        y = capture(b, LOW, True, probe=q, limit=52)
        check(x == y and a.a[:1728] == b.a[:1728] and p.sink == q.sink and p.motion == q.motion
              and p.current == q.current and p.aligned == q.aligned, "planar differential")
    print("planar 24 52", sha256(trace(x)).hexdigest(), "native", lib is not None, flush=True)


def report_45b(panel: Sequence[Trial], pulses: Mapping[int, tuple[F, F, int]], dest: Path) -> tuple[bool, bool, bool]:
    verify_45b()
    check(sorted(t.n for t in panel) == sorted(pulses) == list(BOXES), "RM-45b panel")
    with PLAN.with_name("2027-01-01_rm42_cases.tsv").open(encoding="ascii") as f:
        pins = {v["case"]: v for v in csv.DictReader(f, delimiter="\t")}
    with PLAN.with_name("2027-01-01_rm45_cases.tsv").open(encoding="ascii") as f:
        previous = {v["case"]: v for v in csv.DictReader(f, delimiter="\t")}
    lines = [("n last HH inner outer T capture720 Phi_T_meV first_cross late_outer end_depth_meV "
              "end_D_meV peak_open_meV peak_closed_meV closed_tick legacy_rejection Ey_pred old_y pred_y "
              "applied_y first_kick peak_abs_kick peak_abs_py peak_abs_half end_py inward_meV from to "
              "pulse_meV echo_meV echo_tick echo_fraction dynamics inward_pass pulse_pass "
              "prefix_sha256 old_prefix_sha256 trace_sha256 diagnostics_sha256 motion_sha256").replace(" ", "\t")]
    results = [True]*3
    fmt = decimal_45
    for case in sorted(panel, key=lambda z: z.n):
        n, p, data = case.n, case.probe, case.data
        if not isinstance(p, PlanarProbe):
            raise ValueError("planar probe required")
        check(p.steps == 32 and p.width == WIDTH and not p.centered and
              len(data) == len(p.sink) == len(p.current) == len(p.motion)+1 == END_45B+1 and
              all(z.tick == i for i, z in enumerate(data)) and
              all(rec.tick == i for i, rec in enumerate(p.motion, 1)), "RM-45b coverage")
        check(all(b >= a for a, b in zip(p.sink, p.sink[1:])), "negative loss")
        for prev, z, m in zip(data[:-1], data[1:], p.motion, strict=True):
            prior = p.motion[m.tick-2].py if m.tick > 1 else (0, 0)
            check(all(md.nearest(a+b, 2) == k and q+ce.P_SCALE*k == v for a, b, k, q, v in
                      zip(m.old, m.predicted, m.applied, prior, m.py, strict=True)), "impulse replay")
            check(z.kinetic == F(2*z.p**2+sum(t*t for t in m.py), 2*DEN*ce.P_SCALE**2)
                  and z.kinetic-prev.kinetic == z.elec-prev.elec+z.chem-prev.chem, "kinetic replay")
        ref = previous[f"{n}_offset"]
        last = int(ref["last"])
        check(p.rejection == f"{last+1} "+ref["rejection"], "legacy rejection")
        at = p.motion[last]
        prefix = data[:LIMIT+1]
        pin = pins[f"{n}_32_{WIDTH}"]
        short = sha256(trace(prefix)).hexdigest()
        old = sha256(trace(data[:last+1])).hexdigest()
        check(short == pin["sha256"] and old == ref["trace_sha256"], "legacy trace")
        for stop, key in ((LIMIT, pin["diagnostic_sha256"]), (last, ref["diagnostics_sha256"])):
            check(sha256(replace(case, data=data[:stop+1]).diagnostics()).hexdigest() == key, "legacy diagnostics")
        inner, outer = turns(data)
        t = outer[0] if outer else 0
        rb, top = barrier(case.k)
        cross = next((z.tick for z in data[inner[0]:] if z.r >= rb), -1) if inner else -1
        late = [u for u in outer if 2*n <= u <= 2*n+LIMIT]
        closed, ctick = max((abs(z.drift+p.sink[z.tick]), z.tick) for z in data)
        opened = max(abs(z.drift) for z in data)
        cap = status_40(case.k, 1, prefix)
        peak_half = max(m.peak_half for m in p.motion)
        dynamics = (t == 293 and cap == "capture" and case.curl < F(1, 10**7) and data[t].fluence > LOW
                    and cross == -1 and bool(late) and p.sink[-1] > 0 and closed < LOW/4
                    and 2*peak_half <= ce.P_SCALE*ce.SUBSTEPS*md.MASS[0])
        back, u, v = inward_45b(data, 2*n-516)
        base, echo, tick = pulses[n]
        check(0 <= echo and 0 < base and 0 <= tick <= END_45B, "pulse values")
        passes = dynamics, back < LOW, 20*echo < base
        results = [a and b for a, b in zip(results, passes, strict=True)]
        first_kick = next((m.tick for m in p.motion if any(m.applied)), -1)
        peak_kick = max(abs(i) for m in p.motion for i in m.applied)
        peak_py = max(abs(i) for m in p.motion for i in m.py)
        hashes: list[str] = []
        for suffix, content in (("", trace(data)), ("_diagnostics", case.diagnostics()), ("_motion", p.transcript())):
            (dest/f"rm45b_{n}{suffix}.tsv").write_bytes(content)
            hashes.append(sha256(content).hexdigest())
        groups = (inner, outer, late, at.predicted_ey, at.old, at.predicted, at.applied, p.motion[-1].py)
        a1, a2, a3, *pairs = (",".join(map(str, group)) or "-" for group in groups)
        lines.append(tsv(n, data[-1].tick, next((z.tick for z in data if z.bonded), -1), a1, a2, t,
                         cap, fmt(1000*data[t].fluence), cross, a3, fmt(1000*(top-data[-1].pair)),
                         fmt(1000*p.sink[-1]), fmt(1000*opened), fmt(1000*closed), ctick, p.rejection,
                         *pairs[:4], first_kick, peak_kick, peak_py, peak_half, pairs[-1], fmt(1000*back), u, v,
                         fmt(1000*base), fmt(1000*echo), tick, fmt(echo/base), *map(int, passes), short, old, *hashes))
        print(lines[-1], flush=True)
    (dest/"2027-01-01_rm45b_cases.tsv").write_bytes(("\n".join(lines)+"\n").encode("ascii"))
    print("RM-45b dynamics, inward, pulse", *results, "RM-45 reflected-energy ceiling: unspecified")
    return results[0], results[1], results[2]


# RM-45c. The load is a boundary option of this experiment only.
PLAN_45C = PLAN.with_name("2027-01-02_rm45c_REGISTRATION.md")
REG_45C = "623f9ff9ab2fbbe13917fe2466221635865a4b329117dbc8d34541f8f0720699"


def verify_45c() -> None:
    verify_45b()
    check(sha256(PLAN_45C.read_bytes()).hexdigest() == REG_45C, "RM-45c registration")
    check(END_45B == 4000 and BOXES == (768, 1152, 1536) and RADIUS == 24, "RM-45c geometry")


def surface_current(e: int, v: int) -> int:
    """Y=8/15 at midpoint, e'=e+v-J. Solve before rounding."""
    return md.nearest(4*(2*e+v), 19)


class Wall(NamedTuple):
    heat: int
    reference: int
    sx: int
    sy: int
    net_charge: int


class Resistive(PlanarProbe):
    """Offset cuts with local surface charge and no volumetric loss."""

    def __init__(self) -> None:
        super().__init__(1)
        self.wall = array("q")
        self.ledger: list[Wall] = [Wall(0, 0, 0, 0, 0)]

    def start(self, box: Mesh) -> None:
        super().start(box)
        self.wall = array("q", [0])*(4*box.n**2)

    def book(self, step: Wall) -> None:
        check(step.heat >= 0 and step.net_charge == 0, "surface passivity or charge")
        prev = self.ledger[-1]
        self.ledger.append(Wall(*(a+b for a, b in zip(prev, step, strict=True))))
        self.sink.append(self.sink[-1]+UNIT*(step.heat+step.reference))

    def correct(self, a: EMState, b: EMState) -> None:
        raise ValueError("resistive boundary requires reference and current grids")

    def terminate(self, a: EMState, b: EMState, origin: EMState, jx: ce.Grid, jy: ce.Grid) -> None:
        """Independent scalar path. Apply cuts, then tangential Ampere currents."""
        n = a.width
        for j in range(n):
            for i in range(n):
                if i != n-1 and j != n-1:
                    continue
                check(a.bz[j][i] == 0, "cut")
                z = b.bz[j][i]
                b.bz[j][i] = 0
                b.ex[j][i] -= z
                b.ex[(j+1) % n][i] += z
                b.ey[j][i] += z
                b.ey[j][(i+1) % n] -= z
        heat = reference = 0
        for face in (0, n-1):
            for k in range(n-1):
                for j, i, x, y, init, current in (
                    (face, k, a.ex, b.ex, origin.ex, jx), (k, face, a.ey, b.ey, origin.ey, jy)
                ):
                    u = x[j][i]-init[j][i]
                    v = y[j][i]-x[j][i]
                    load = current[j][i] = surface_current(u, v)
                    y[j][i] -= load
                    heat += load*(2*u+v-load)
                    reference += 2*load*init[j][i]
        sx = sy = total = 0
        old = self.wall[:n*n]
        for j in range(n):
            for i in range(n):
                p = j*n+i
                q = old[p]
                qn = q-jx[j][i]+jx[j][i-1]-jy[j][i]+jy[j-1][i]
                self.wall[p] = qn
                total += qn
                # Signed wall nodes are separate from the ions. Superpose
                # their densities for the scalar Gauss and support checks.
                a.pos[j][i], a.neg[j][i] = max(q, 0), max(-q, 0)
                b.pos[j][i], b.neg[j][i] = max(qn, 0), max(-qn, 0)
                r, up = (i+1) % n, (j+1) % n
                cut = a.curl_e(i, j) if i == n-1 or j == n-1 else 0
                sx += (a.ex[j][i]*(q+old[j*n+r])+4*b.bz[j][i]*(jy[j][i]+jy[j][r])
                       - cut*(a.ey[j][i]+a.ey[j][r]))
                sy += (a.ey[j][i]*(q+old[up*n+i])-4*b.bz[j][i]*(jx[j][i]+jx[up][i])
                       + cut*(a.ex[j][i]+a.ex[up][i]))
        self.book(Wall(heat, reference, sx, sy, total))

    def accounts(self) -> bytes:
        lines = ["tick\theat\treference\tsx\tsy\tnet_charge"]
        lines.extend(tsv(t, *w) for t, w in enumerate(self.ledger))
        return ("\n".join(lines)+"\n").encode("ascii")


def resistive_case(box: Mesh) -> Trial:
    verify_45c()
    check(box.n in BOXES and box.factor == 1 and box.radius == RADIUS and box.bias == BIAS, "RM-45c box")
    p = Resistive()
    data = capture(box, LOW, True, probe=p, limit=END_45B)
    return Trial(box.n, box.k, box.curl, data, p)


def compare_45c(lib: ct.CDLL | None) -> None:
    verify_45c()
    a, p = Mesh(24, 2), Resistive()
    x = capture(a, LOW, True, probe=p, limit=40)
    check(len(x) == 41 and p.ledger[-1].heat > 0 and any(p.wall[:576]), "small resistive case")
    if lib is not None:
        b, q = Mesh(24, 2, lib), Resistive()
        y = capture(b, LOW, True, probe=q, limit=40)
        check(x == y and a.a[:1728] == b.a[:1728] and p.wall[:576] == q.wall[:576]
              and p.ledger == q.ledger and p.motion == q.motion and p.sink == q.sink
              and p.aligned == q.aligned and p.current == q.current, "resistive differential")
    print("resistive 24 40", sha256(trace(x)).hexdigest(), "native", lib is not None, flush=True)


def resistive_line(e: list[int], b: list[int]) -> tuple[list[int], list[int]]:
    """Exact Ex(j), Bz(j) specialization. Offset cut, zero background."""
    check(b[-1] == 0, "line cut")
    x, z = line_step(e, b, 0)
    x[0] += z[-1]
    x[-1] -= z[-1]
    z[-1] = 0
    for i in (0, -1):
        x[i] -= surface_current(e[i], x[i]-e[i])
    return x, z


def normal_45c() -> dict[int, tuple[F, int]]:
    """The three padded references coincide over the measured stencil."""
    verify_45c()
    windows = [n//2 for n in BOXES]
    h = windows[-1]+END_45B+2
    u = [max(0, 256-(i-h)**2)**2 << 28 for i in range(2*h)]
    v = [0]*len(u)
    initial = 4*sum(z*z for z in u)
    cases = {j: ([0]*(2*j), u[h-j:h+j]) for j in windows}
    peaks = {n: (F(), 0) for n in BOXES}
    for t in range(1, END_45B+1):
        v, u = line_step(v, u, 0)
        for j in windows:
            e, b = cases[j] = resistive_line(*cases[j])
            twice = 0
            for k in range(-RADIUS, RADIUS+1):
                x, y, z = e[j+k]-v[h+k], e[j+k+1]-v[h+k+1], b[j+k]-u[h+k]
                twice += (x-z)**2+(y+z)**2+6*z*z
            ratio = F(twice, 2*initial)
            if ratio > peaks[2*j][0]:
                peaks[2*j] = ratio, t
    return peaks


def diagonal_train() -> tuple[array, array]:
    """Pure incoming Yee branch, period 256. Quantize once at launch.

    At old B, harmonic k in m=i+j evolves as exp(+i omega t).
    Ex/B = -Ey/B = exp(-ik/2) (sqrt(2-s*s)+i s), s=sin(k/2).
    Use a high precision cosine table from half-angle recurrences.
    """
    n = 256
    profile = [(max(0, 512-min(i, n-i)**2)**2) << 26 for i in range(n)]
    dc, rem = divmod(sum(profile), n)
    check(rem == 0, "mean")
    b = array("q", (x-dc for x in profile))
    with localcontext() as context:
        context.prec = 56
        c = Decimal(0)
        for _ in range(7):
            c = ((1+c)/2).sqrt()
        co = [Decimal(1), c]
        for _ in range(2, 2*n):
            co.append(2*c*co[-1]-co[-2])
        # The real Nyquist component is self-conjugate. Its group speed is zero.
        weights: list[tuple[Decimal, Decimal]] = []
        for l in range(1, n//2+1):
            a = sum((b[j]*co[2*j*l % (2*n)] for j in range(n)), Decimal(0))/n
            a *= 1 if l == n//2 else 2
            s = co[n//2-l]
            weights.append((a*(2-s*s).sqrt(), a*s))
        e = array("q")
        for i in range(n):
            value = Decimal(0)
            for l, (u, v) in enumerate(weights, 1):
                j = (2*i-1)*l
                value += u*co[j % (2*n)]-v*co[(n//2-j) % (2*n)]
            e.append(round(value))
    return e, b


class Oblique(NamedTuple):
    incident: int
    returned: int
    heat: int
    rounding: int
    sx: int
    sy: int


def oblique_45c(lib: ct.CDLL) -> Oblique:
    verify_45c()
    e, b = diagonal_train()
    buf = ct.create_string_buffer(4096)
    lib.oblique.argtypes = [ct.c_void_p]*3
    lib.oblique.restype = ct.c_int
    code = lib.oblique(e.buffer_info()[0], b.buffer_info()[0], buf)
    check(code == 0, f"oblique strip error {code}")
    row = Oblique(*map(int, buf.value.split()))
    check(row.incident > 0 and row.heat > 0, "oblique illumination")
    return row


def reflectance(k: float, angle: int, w: int = 0, grade: int = 2) -> float:
    """Power return in the linear, unrounded scheme. Preserves frequency."""
    check(0 < k < pi and angle in (0, 45), "incident mode")
    scale = 1.0 if angle == 0 else sqrt(2.0)
    s = sin(k/2)/2
    half = asin(2*s/scale)
    if not w:
        a = scale*cos(half)/2
        y = (8/15)*sqrt(1-s*s)
        return ((a-y)**2+s*s)/((a+y)**2+s*s)
    # Riccati recursion from B[-1]=0 through the physical sponge.
    re, im = cos(2*half), sin(2*half)
    ratio = 0j
    damping = 4j*s*sqrt(1-s*s)
    for j in range(w):
        ratio = 1/(2*re-damping*((w-j)/w)**grade-ratio)
    return abs((complex(re, im)-ratio)/(ratio-complex(re, -im)))**2


def spectrum_45c(count: int, angle: int, w: int = 0, grade: int = 2) -> tuple[float, float, float]:
    """Full-pulse weighted power, band mass and sampled maximum in band."""
    k = [(i+0.5)*pi/count for i in range(count)]
    weights = [fsum((256-m*m)**2*cos(m*v) for m in range(-15, 16))**2 for v in k]
    returns = [reflectance(v, angle, w, grade) for v in k]
    stop = sum(v <= 0.5 for v in k)
    mean = fsum(p*q for p, q in zip(returns, weights, strict=True))/fsum(weights)
    return mean, fsum(weights[:stop])/fsum(weights), max(returns[:stop])


def band_bound(angle: int) -> F:
    """Analytic enclosure for all k in (0,1/2], including the DC limit."""
    check(angle in (0, 45), "angle")
    # s<=1/8, 0.529 <= Y cos(omega/2) <= 0.534.
    # cos(k/2)>=31/32. For 45 use A=sqrt(2-sin(k/2)^2)/2.
    lo, hi = (F(31, 64), F(1, 2)) if angle == 0 else (F(695, 1000), F(708, 1000))
    ymin, ymax = F(529, 1000), F(534, 1000)
    return (max(abs(hi-ymin), abs(ymax-lo))**2+F(1, 64))/(lo+ymin)**2


def strict_contrast(periodic: Sequence[Reading], centered: Sequence[Reading]) -> tuple[str, bool]:
    """Supplement only. The frozen RM-45 contrast table retains its old meaning."""
    end = 2*N+LIMIT
    check(all(len(row) == end+1 and all(z.tick == t for t, z in enumerate(row))
              for row in (periodic, centered)), "contrast coverage")
    dr = [abs(x.r-y.r) for x, y in zip(periodic, centered, strict=True)]
    pre = max(range(2*N), key=dr.__getitem__)
    late = max(range(2*N, end+1), key=dr.__getitem__)
    first = next((t for t, d in enumerate(dr) if d), -1)
    ok = dr[late] > max(F(1, 10**6), 10*dr[pre])
    header = tsv("first", "pre_tick", "pre_A", "tick1328_A", "late_tick", "late_A", "pass")
    return header+"\n"+tsv(first, pre, dr[pre], dr[1328], late, dr[late], int(ok))+"\n", ok


def history_45c(dest: Path) -> bool:
    """Compare newly generated historical tables with the repository bytes."""
    check(dest.resolve() != PLAN.parent.resolve(), "use a scratch directory")
    same = True
    for tag in ("_cases", "_events", "_contrast", "b_cases"):
        ref = PLAN.with_name("2027-01-01_rm45"+tag+".tsv")
        data = (dest/ref.name).read_bytes()
        equal = data == ref.read_bytes()
        print(ref.name, sha256(data).hexdigest(), "identical", equal)
        same &= equal
    return same


def wave_report(dest: Path, pulses: Mapping[int, tuple[F, int]], strip: Oblique) -> tuple[bool, bool]:
    check(sorted(pulses) == list(BOXES) and strip.incident > 0 and strip.heat > 0, "wave coverage")
    rows = [tsv("angle", "probe", "n_or_bins", "peak_tick", "fraction", "band_weight",
                "band_sample_max", "band_bound", "pass")]
    normal = True
    for n in BOXES:
        peak, tick = pulses[n]
        check(peak >= 0 and 1 <= tick <= END_45B, "normal pulse")
        passed = 50*peak <= 1
        normal &= passed
        rows.append(tsv(0, "integer_peak", n, tick, peak, "-", "-", "-", int(passed)))
    returned = F(abs(strip.returned), strip.incident)
    diagonal = 20*returned <= 1
    rows.append(tsv(45, "integer_flux", 256, "-", returned, "-", "-", "-", int(diagonal)))
    for angle, factor in ((0, 50), (45, 20)):
        bound = band_bound(angle)
        for count in (4096, 8192):
            mean, weight, maximum = spectrum_45c(count, angle)
            passed = (0 <= mean <= 1/factor and 0 <= maximum <= float(bound)
                      and factor*bound <= 1 and 0 < weight <= 1)
            if angle:
                diagonal &= passed
            else:
                normal &= passed
            rows.append(tsv(angle, "spectral", count, "-", mean, weight, maximum, bound, int(passed)))
    print("oblique ledger", strip)
    print(*rows, sep="\n")
    (dest/"2027-01-02_rm45c_waves.tsv").write_bytes(("\n".join(rows)+"\n").encode("ascii"))
    return normal, diagonal


def dynamics_45c(panel: Sequence[Trial], dest: Path) -> bool:
    check(sorted(z.n for z in panel) == list(BOXES), "resistive panel")
    rows = [("n last HH inner outer T capture720 Phi_T_meV first_cross late_outer end_depth_meV "
             "heat_meV reference_meV net_load_meV peak_open_meV peak_closed_meV closed_tick "
             "wall_sx wall_sy peak_abs_py peak_half end_max_abs_wall_q net_wall_q pass "
             "trace_sha256 diagnostics_sha256 motion_sha256 accounts_sha256 wall_sha256").replace(" ", "\t")]
    ok = True
    fmt = decimal_45
    for case in sorted(panel, key=lambda z: z.n):
        n, data, p = case.n, case.data, case.probe
        if not isinstance(p, Resistive):
            raise ValueError("resistive boundary required")
        check(p.steps == 32 and p.width == 1 and not p.centered and len(p.wall) == 4*n*n
              and len(data) == len(p.sink) == len(p.current) == len(p.ledger) == len(p.motion)+1 == END_45B+1
              and all(z.tick == i for i, z in enumerate(data)), "resistive coverage")
        py = (0, 0)
        for i, motion in enumerate(p.motion, 1):
            w = p.ledger[i]
            check(w.heat >= p.ledger[i-1].heat and w.net_charge == 0
                  and p.sink[i] == UNIT*(w.heat+w.reference), "load replay")
            check(motion.tick == i and all(md.nearest(a+b, 2) == k and q+ce.P_SCALE*k == v
                  for a, b, k, q, v in zip(motion.old, motion.predicted, motion.applied, py, motion.py, strict=True)),
                  "kick replay")
            py = motion.py
            check(data[i].kinetic == F(2*data[i].p**2+sum(t*t for t in py), 2*DEN*ce.P_SCALE**2), "kinetic replay")
        nodes = [p.wall[j*n+i] for j in range(n) for i in (range(n) if j in (0, n-1) else (0, n-1))]
        check(sum(nodes) == 0, "final charge")
        inner, outer = turns(data)
        t = outer[0] if outer else 0
        rb, top = barrier(case.k)
        cross = next((z.tick for z in data[inner[0]:] if z.r >= rb), -1) if inner else -1
        late = [v for v in outer if 2*n <= v <= 2*n+LIMIT]
        closed, ctick = max((abs(z.drift+p.sink[z.tick]), z.tick) for z in data)
        opened = max(abs(z.drift) for z in data)
        cap = status_40(case.k, 1, data[:LIMIT+1])
        peak_half = max(m.peak_half for m in p.motion)
        last = p.ledger[-1]
        passed = (t == 293 and cap == "capture" and case.curl < F(1, 10**7) and data[t].fluence > LOW
                  and cross < 0 and bool(late) and last.heat > 0 and closed <= F(1, 100000)
                  and 2*peak_half <= ce.P_SCALE*ce.SUBSTEPS*md.MASS[0])
        ok &= passed
        hashes: list[str] = []
        for suffix, body in (("", trace(data)), ("_diagnostics", case.diagnostics()),
                             ("_motion", p.transcript()), ("_accounts", p.accounts()),
                             ("_wall", (tsv(*nodes)+"\n").encode("ascii"))):
            (dest/f"rm45c_{n}{suffix}.tsv").write_bytes(body)
            hashes.append(sha256(body).hexdigest())
        groups = [",".join(map(str, g)) or "-" for g in (inner, outer, late)]
        values = (top-data[-1].pair, UNIT*last.heat, UNIT*last.reference, p.sink[-1], opened, closed)
        rows.append(tsv(n, data[-1].tick, next((z.tick for z in data if z.bonded), -1), *groups[:2], t,
                        cap, fmt(1000*data[t].fluence), cross, groups[2], *(fmt(1000*v) for v in values),
                        ctick, last.sx, last.sy, max(abs(q) for m in p.motion for q in m.py), peak_half,
                        max(map(abs, nodes)), sum(nodes), int(passed), *hashes))
    print(*rows, sep="\n")
    (dest/"2027-01-02_rm45c_cases.tsv").write_bytes(("\n".join(rows)+"\n").encode("ascii"))
    return ok


def report_45c(panel: Sequence[Trial], legacy: Sequence[Echo], pulses: Mapping[int, tuple[F, int]],
               strip: Oblique, dest: Path) -> tuple[bool, ...]:
    verify_45c()
    baseline = history_45c(dest)
    pair = {z.edge: z.data for z in legacy if z.n == N}
    table, contrast = strict_contrast(pair["periodic"], pair["centered"])
    (dest/"2027-01-02_rm45c_contrast.tsv").write_bytes(table.encode("ascii"))
    print(table, end="")
    normal, diagonal = wave_report(dest, pulses, strip)
    dynamics = dynamics_45c(panel, dest)
    result = baseline, contrast, normal, diagonal, dynamics
    print("RM-45c preservation, contrast, normal, diagonal, dynamics", *result)
    return result


def run_45c(lib: ct.CDLL, dest: Path) -> tuple[bool, ...]:
    verify_45c()
    check(dest.resolve() != PLAN.parent.resolve(), "use a scratch directory")
    compare_45c(lib)
    legacy: list[Echo] = []
    previous: list[Trial] = []
    panel: list[Trial] = []
    for n in BOXES:
        box = Mesh(n, RADIUS, lib)
        for edge in (("offset", "centered", "periodic") if n == N else ("offset", "centered")):
            legacy.append(echo_case(box, edge))
        previous.append(return_case(box))
        panel.append(resistive_case(box))
    report_45(legacy, dest)
    report_45b(previous, {n: line_echo(n) for n in BOXES}, dest)
    return report_45c(panel, legacy, normal_45c(), oblique_45c(lib), dest)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace-dir", type=Path, help="write exact per-tick TSVs to an existing directory")
    parser.add_argument("--scalar", action="store_true", help="production small-box cross-check only")
    parser.add_argument("--rm39b", action="store_true", help="registered SUBCYCLE32 panel")
    parser.add_argument("--rm40", action="store_true", help="three meshes and seeded velocity ensemble")
    parser.add_argument("--rm42", action="store_true", help="absorbing boxes and planar power")
    parser.add_argument("--rm45", action="store_true", help="SUBCYCLE32 late returns")
    parser.add_argument("--rm45b", action="store_true", help="original cuts with planar impulses")
    parser.add_argument("--rm45c", action="store_true", help="resistive termination, pulses and historical controls")
    parser.add_argument("--parallel", action="store_true", help="use OpenMP for RM-40, RM-42 or RM-45")
    args = parser.parse_args()
    if args.rm45c:
        verify_45c()
        if args.scalar:
            compare_45c(None)
            return
        if args.trace_dir is None or not args.trace_dir.is_dir():
            parser.error("RM-45c needs an existing scratch --trace-dir")
        with tempfile.TemporaryDirectory() as tmp:
            result = run_45c(build(Path(tmp), parallel=args.parallel), args.trace_dir)
        raise SystemExit(0 if all(result) else 1)
    if args.rm45b:
        verify_45b()
        if args.scalar:
            compare_45b(None)
            return
        if args.trace_dir is None or not args.trace_dir.is_dir():
            parser.error("RM-45b needs an existing --trace-dir")
        with tempfile.TemporaryDirectory() as tmp:
            lib = build(Path(tmp), parallel=args.parallel)
            compare_45b(lib)
            panel = [return_case(Mesh(n, RADIUS, lib)) for n in BOXES]
            decisions = report_45b(panel, {n: line_echo(n) for n in BOXES}, args.trace_dir)
        raise SystemExit(0 if all(decisions) else 1)
    if args.rm45:
        verify_45()
        if args.scalar:
            compare_45(None)
            return
        if args.trace_dir is None or not args.trace_dir.is_dir():
            parser.error("RM-45 needs an existing --trace-dir")
        with tempfile.TemporaryDirectory() as tmp:
            decisions = run_45(build(Path(tmp), parallel=args.parallel), args.trace_dir)
        raise SystemExit(0 if all(decisions) else 1)
    if args.rm42:
        verify_42()
        if args.scalar:
            print(*pulse_42(), sep="\n")
            return
        if args.trace_dir is None or not args.trace_dir.is_dir():
            parser.error("RM-42 needs an existing --trace-dir")
        with tempfile.TemporaryDirectory() as tmp:
            passed = run_42(build(Path(tmp), parallel=args.parallel), args.trace_dir)
        print("RM-42 numerical panel", "PASS" if passed else "FAIL")
        raise SystemExit(0 if passed else 1)
    if args.rm40:
        verify_40()
        if args.scalar:
            for m in (1, 2, 4):
                print(m, sha256(trace(capture(Mesh(16, 3, factor=m), LOW, True, limit=24))).hexdigest())
            return
        if args.trace_dir is None or not args.trace_dir.is_dir():
            parser.error("RM-40 needs an existing --trace-dir")
        with tempfile.TemporaryDirectory() as tmp:
            passed = run_40(build(Path(tmp), parallel=args.parallel), args.trace_dir)
        print("RM-40 numerical panel", "PASS" if passed else "FAIL")
        raise SystemExit(0 if passed else 1)
    if args.rm39b:
        verify_b()
        if args.scalar:
            print("SUBCYCLE32 smoke", sha256(trace(capture(Mesh(10, 2), LOW, True, limit=16))).hexdigest())
            return
        with tempfile.TemporaryDirectory() as tmp:
            if not run_b(build(Path(tmp)), args.trace_dir):
                raise SystemExit(1)
        return
    verify()
    print("registration", REG, flush=True)
    start = time.process_time()
    if args.scalar:
        small = Mesh(10, 2)
        print("production smoke", sha256(trace(run(small, LOW, True, 16))).hexdigest())
        return
    with tempfile.TemporaryDirectory() as tmp:
        lib = build(Path(tmp))
        for n in (8, 12):
            a, b = Mesh(n, 2), Mesh(n, 2, lib)
            check(a.a == b.a, "accelerator genesis")
            one, two = run(a, LOW, True, 300), run(b, LOW, True, 300)
            check(one == two and a.a[: 3 * n * n] == b.a[: 3 * n * n], "accelerator mismatch")
            print("scalar agreement", n, len(one) - 1, sha256(trace(one)).hexdigest(), flush=True)
        mesh = Mesh(N, RADIUS, lib)
        rb, top = barrier(mesh.k)
        print(
            json.dumps(
                dict(
                    n=N,
                    k=float(mesh.k),
                    rb=float(rb),
                    barrier=float(top),
                    max_curl=float(mesh.curl),
                    tail=float(mesh.tail),
                    background=float(mesh.background),
                    bias=BIAS,
                    field0=float(mesh.f0),
                )
            ),
            flush=True,
        )
        rows: dict[str, list[Sample]] = {}
        for label, excess, wave in (("static", LOW, False), ("low", LOW, True), ("hot", HOT, True)):
            rows[label] = data = run(mesh, excess, wave)
            if args.trace_dir:
                (args.trace_dir / f"rm39_{label}.tsv").write_bytes(trace(data))
            print(label, json.dumps(summary(data, top), sort_keys=True), flush=True)
        gates = score(mesh, rows)
        print("gates", json.dumps(gates, sort_keys=True))
        print("process_cpu_s", time.process_time() - start)
        print("RM-39", "PASS" if all(gates.values()) else "FAIL")
        if not all(gates.values()):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
