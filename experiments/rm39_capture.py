"""RM-39. Two-body specialization of ChemistryEM, with a passive square detector.

Run PYTHONPATH=src python3 -S experiments/rm39_capture.py from the repository.
The full experiment uses a temporary C++17 integer mesh accelerator. The scalar
path uses production State.step directly and needs only the standard library.
"""

from __future__ import annotations

import argparse
import ctypes as ct
import json
import subprocess
import tempfile
import time
from array import array
from dataclasses import dataclass, replace
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from math import isqrt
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


def check(ok: bool, what: str) -> None:
    if not ok:
        raise ValueError(what)


def verify() -> None:
    check(sha256(PLAN.read_bytes()).hexdigest() == REG, "registration")


def build(folder: Path) -> ct.CDLL:
    path = folder / "mesh.so"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-O3",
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
    return lib


def sgrid(frame: md.State) -> F:
    return F((frame.x[1][0] // 256 - frame.x[0][0] // 256) * 256, Q)


def separation(frame: md.State) -> F:
    return F(frame.x[1][0] - frame.x[0][0], Q)


def charge(s: F) -> int:
    c = R * s / 14
    check(c.denominator == 1, "fractional token")
    return int(c)


def binding(frame: md.State) -> int:
    """Reconstruct both sign grids sparsely. All other vertices are zero."""
    h = (frame.box // A) // 2
    mid = h * A + A // 2
    check(
        frame.species == (0, 0)
        and frame.momentum() == md.ZERO
        and frame.x[0][0] + frame.x[1][0] == 2 * mid
        and frame.x[0][0] < mid,
        "pair symmetry",
    )
    rows: list[tuple[int, int]] = []
    for (x, y, z), (_, py, pz) in zip(frame.x, frame.p, strict=True):
        check(y == mid and x // A == h and z == py == pz == 0, "left horizontal cell")
        u = x // 256 % ce.D
        rows.append(((ce.D - u) * ce.D, u * ce.D))
        check(2 * sum(rows[-1]) == R and min(rows[-1]) >= 0, "sign total")
    c = charge(sgrid(frame))
    check(tuple(a - b for a, b in zip(*rows, strict=True)) == (c, -c), "binding")
    return c


def relax(n: int, a: array, sweeps: int) -> None:
    m = n * n
    j = n // 2 * (n + 1)
    a[:m] = array("q", [BIAS]) * m
    for k in (j, j + n):
        a[k] += charge(START)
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
    def __init__(self, n: int, radius: int, lib: ct.CDLL | None = None):
        check(8 <= n <= 1024 and not n % 2 and 1 <= radius <= n // 2 - 2, "geometry")
        self.n, self.radius, self.lib = n, radius, lib
        m, h = n * n, n // 2
        a = self.a = array("q", [0]) * (6 * m)
        check(a.itemsize == 8, "expected signed 64-bit storage")
        if lib is None:
            relax(n, a, 6 * n)
        else:
            check(lib.prepare(n, a.buffer_info()[0], charge(START), BIAS, 6 * n) == 0, "preparation")
        check(a[: 2 * m] == a[3 * m : 5 * m] and not any(a[2 * m : 3 * m]), "initial fields")
        peak = total = tail = 0
        c = charge(START)
        for j in range(n):
            for i in range(n):
                k = j * n + i
                rho = (c if i == h else -c if i == h + 1 else 0) if h <= j <= h + 1 else 0
                div = a[k] - a[j * n + (i - 1) % n] + a[m + k] - a[m + (k - n) % m]
                check(div == rho, "initial Gauss")
                peak = max(peak, abs(a[k] - a[(k + n) % m] + a[m + j * n + (i + 1) % n] - a[m + k]))
                sq = (a[k] - BIAS) ** 2 + a[m + k] ** 2
                total += sq
                if max(abs(i - h), abs(j - h)) > radius:
                    tail += sq
        check(sum(a[:m]) == m * BIAS + 2 * c and sum(a[m : 2 * m]) == 0, "harmonic mode")
        self.curl = F(peak, R)
        self.tail, self.dipole, self.background = UNIT * tail, UNIT * total, UNIT * m * BIAS**2
        self.k = 2 * self.dipole / START**2
        self.f0 = self.background + static(self.k, START)
        self.origin = self.snapshot() if lib is None else None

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


def turns(data: list[Sample]) -> tuple[list[int], list[int]]:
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


def score(mesh: Mesh, rows: dict[str, list[Sample]]) -> dict[str, bool]:
    low, hot, quiet = (rows[k] for k in ("low", "hot", "static"))
    rb, top = barrier(mesh.k)
    inner, outer = turns(low)
    t = outer[0] if outer else 0
    at, end = low[t], low[-1]
    return dict(
        preparation=mesh.curl < F(1, 10**7),
        start=low[0].r > F(17, 10) and low[0].pair > top and low[0].v == 0 and low[0].p == quiet[0].p,
        entry=any(x.bonded for x in low[:t]),
        first_turn=bool(inner and outer and inner[0] < t and at.r < rb and at.pair < top - LOW / 2),
        timing=87 <= t <= 780,
        retention=end.tick == LIMIT and len(inner) >= 2 and all(x.r < rb for x in low[inner[0] :]),
        transfer=all(abs(x.drift) < LOW / 4 and x.rad > LOW for x in (at, end)),
        detector=max(x.fluence for x in low[: t + 81]) > LOW
        and end.fluence > LOW
        and max(x.mag for x in low) > LOW / 2,
        static_escape=bool(turns(quiet)[0] and quiet[-1].r >= START and quiet[-1].tick <= LIMIT),
        hot_escape=bool(turns(hot)[0] and any(x.bonded for x in hot) and hot[-1].r >= START and hot[-1].tick <= LIMIT),
    )


def trace(data: list[Sample]) -> bytes:
    """Exact, stable ASCII. No timings or floats in the transcript."""
    names = tuple(Sample.__annotations__)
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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace-dir", type=Path, help="write exact per-tick TSVs to an existing directory")
    parser.add_argument("--scalar", action="store_true", help="production small-box cross-check only")
    args = parser.parse_args()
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
