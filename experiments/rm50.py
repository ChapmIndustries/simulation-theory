"""Frozen RM-50 forecast and exact lattice measurements. Run from the project root."""

from __future__ import annotations

import hashlib
import math
from pathlib import Path

import ctypes as ct
import subprocess
import tempfile
from fractions import Fraction as F
from typing import Any, NamedTuple

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import chemistry_em_3d as law
from simtheory.contracts import reactive_bend as md
from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.lattice_em_3d import EMState3D

A, R = ce.A, ce.R
LABELS = (1, -1)
BIAS, START = -3 * R // 14, F(109, 64)
UNIT = law.UNIT
BAND = F(1, 10)

REG = "7102396e7e230743e1a40e36c011b8ab7c611ab9adbbf43a88f3631e68491a71"
PLAN = Path(__file__).resolve().parents[1] / "runs/2027-01-02_rm50_REGISTRATION.md"


def check(ok: bool, what: str) -> None:
    if not ok:
        raise ValueError(what)


def verify() -> None:
    check(hashlib.sha256(PLAN.read_bytes()).hexdigest() == REG, "registration")
    print("registration", REG, flush=True)


def forecast(excess: float, n: int = 192) -> tuple[int, int]:
    """Smooth 1D continuum quadratures only. No call to the lattice."""
    import numpy as np
    from scipy.optimize import brentq
    from numpy.polynomial.legendre import leggauss

    x = np.sin(np.pi * np.arange(n) / n) ** 2
    yz = x[:, None] + x[None, :]
    form = (1 - x[:, None]) * (1 - x[None, :])
    k = (1 + sum(float(np.sum(v * form / (v + yz))) for v in x[1:])) / n**3
    d = 4.7446
    alpha = 2 * math.pi * 2.99792458 * 4401.21 * math.sqrt(0.50397 * 1.66053906660e-27 / (2 * d * 1.602176634e-19))

    def surface(s: float) -> tuple[float, float]:
        y = math.exp(-alpha * (s - 0.74144))
        t = min(1.0, max(0.0, (s - 1.1) / 0.6))
        w = 1 - t**3 * (10 - 15 * t + 6 * t * t)
        v = d * y * (y - 2)
        return (
            w * v + 0.5 * k * s * s - 1.5 * s,
            2 * alpha * d * y * (1 - y) * w - 50 * t * t * (1 - t) ** 2 * v + k * s - 1.5,
        )

    b = brentq(lambda s: surface(s)[1], 1.4, 1.7)
    top = surface(b)[0]
    e = top + excess / 1000
    # Split at the taper and saddle. Map each interval with a cosine to
    # remove square root endpoint singularities before Gauss integration.
    nodes, weights = leggauss(128)

    def integrals(energy: float, end: float) -> tuple[float, float]:
        a = brentq(lambda s: surface(s)[0] - energy, 0.0, 0.75, xtol=1e-15)
        bounds = [a, 1.1, *(v for v in (b, 1.7) if v < end), end]
        time = loss = 0.0
        for l, r in zip(bounds, bounds[1:]):
            for u, weight in zip(nodes, weights):
                theta = (u + 1) * math.pi / 2
                v, slope = surface(l + (r - l) * (1 - math.cos(theta)) / 2)
                dt = (r - l) * math.pi / 4 * math.sin(theta) * weight * math.sqrt(4128 / (energy - v))
                time += dt
                loss += 4 / (3 * math.pi) * (slope / 8256) ** 2 * dt
        return float(time), float(loss)

    def outward(w: float) -> float:
        stop = b if w > top else brentq(lambda s: surface(s)[0] - w, 1.1, b, xtol=1e-15)
        return integrals(w, stop)[0]

    loss = 2 * integrals(e, b)[1]
    approach = integrals(e, 109 / 64)[0]
    t0 = approach + outward(e - loss)
    depth = max(0.000175, top - e + loss)
    times = [approach + outward(top - depth - j * loss) for j in (0, 2)]
    window = math.floor(0.85 * min(times)), math.ceil(1.15 * max(times))
    print(
        f"analytic n={n} k={k:.12g} saddle={b:.12g} top={top:.12g} excess_meV={excess} "
        f"L_meV={1000 * loss:.10g} inner={approach:.8f} T0={t0:.8f}",
        "escape" if e - loss > top else "turn",
        "conditional",
        times,
        window,
        flush=True,
    )
    return window


def build(folder: Path) -> ct.CDLL:
    lib = folder / "rm50.so"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-fopenmp",
            "-shared",
            "-fPIC",
            str(Path(__file__).with_name("rm50_mesh.cpp")),
            "-o",
            str(lib),
        ],
        check=True,
    )
    return ct.CDLL(str(lib))


def initial(lib: ct.CDLL, n: int) -> Any:
    import numpy as np

    f = np.zeros((6, n, n, n), dtype=np.int64)
    rc = lib.prepare(n, ct.c_void_p(f.ctypes.data), ct.c_int64(BIAS), ct.c_int64(int(R * START / 28)))
    check(rc == 0, f"preparation {rc}")
    return f


class Record(NamedTuple):
    h: int
    outside: int
    rounding: int
    exterior: int
    work: int
    momentum: tuple[int, ...]
    impulse: tuple[int, ...]
    mean: int
    curl: int


class Box:
    """Compiled curl and integer reductions. Hold separate original E for detector."""

    def __init__(self, lib: ct.CDLL, origin: Any) -> None:
        import numpy as np

        n = len(origin[0])
        check(
            origin.shape == (6, n, n, n)
            and origin.dtype == np.int64
            and origin.flags.c_contiguous
            and origin.min() >= -(1 << 54)
            and origin.max() <= 1 << 54,
            "fast domain",
        )
        self.lib, self.n, self.origin, self.f = lib, n, origin, origin.copy()
        self.prev: Record | None = None
        self.flux = 0
        self.err = 0

    def field(self, axis: int, x: int, y: int, z: int) -> int:
        return int(self.f[axis, z, y, x])

    def step(self, q: int, j: int | None) -> Record:
        # A signed pair of 128-bit sums per reduction and one peak curl.
        buf = (ct.c_int64 * 62)()
        check(max(abs(q), abs(j or 0)) <= 1 << 54, "source range")
        rc = self.lib.update(
            self.n,
            ct.c_void_p(self.f.ctypes.data),
            ct.c_void_p(self.origin.ctypes.data),
            ct.c_int64(q),
            ct.c_int64(j or 0),
            int(j is not None),
            buf,
        )
        check(rc == 0, f"fast guard {rc}")
        raw = bytes(buf)
        words = [int.from_bytes(raw[i : i + 16], "little", signed=True) for i in range(0, len(raw), 16)]
        a = [(hi << 64) + lo for hi, lo in zip(words[:15], words[15:30], strict=True)]
        rec = Record(
            a[0], a[1], a[2], a[3], a[4], tuple(a[5:8]), tuple(a[i] + a[i + 3] for i in range(8, 11)), a[14], words[-1]
        )
        if self.prev is not None:
            p = self.prev
            check(rec.h - p.h == p.rounding - p.work, "Yee work")
            check(tuple(v - u for v, u in zip(rec.momentum, p.momentum)) == p.impulse, "field impulse")
            self.err += p.exterior
        self.flux = rec.outside - self.err
        self.prev = rec
        return rec

    def preview(self, links: law.Flux) -> law.Sampler:
        # Only the edges sampled by the corrector need a provisional field.
        def face(i: int, p: list[int]) -> int:
            j, k = (i + 1) % 3, (i + 2) % 3
            a, b = p.copy(), p.copy()
            a[j], b[k] = (a[j] + 1) % self.n, (b[k] + 1) % self.n
            curl = self.field(k, *a) - self.field(k, *p) - self.field(j, *b) + self.field(j, *p)
            return self.field(i + 3, *p) - md.nearest(curl, 4)

        def read(i: int, x: int, y: int, z: int) -> int:
            j, k = (i + 1) % 3, (i + 2) % 3
            p = [x, y, z]
            a, b = p.copy(), p.copy()
            a[j], b[k] = (a[j] - 1) % self.n, (b[k] - 1) % self.n
            return (
                self.field(i, x, y, z) + face(k, p) - face(k, a) - face(j, p) + face(j, b) - links.get((i, x, y, z), 0)
            )

        return read


def core(frame: md.State, *, driven: bool = False) -> int:
    """Certify all eight sign entries and their reduction to four equal link charges."""
    n = frame.box // A
    h, mid = n // 2, (n // 2) * A + A // 2
    check(all(y == z == mid and x // A == h for x, y, z in frame.x), "source cell")
    if not driven:
        check(
            frame.x[0][0] + frame.x[1][0] == 2 * mid
            and frame.momentum() == md.ZERO
            and all(p[1:] == (0, 0) for p in frame.p),
            "pair symmetry",
        )
    signs = [dict(law.cloud(p, n)) for p in frame.x]
    for cloud in signs:
        check(sum(cloud.values()) == R and min(cloud.values()) >= 0, "sign tokens")
    q = (frame.x[1][0] // 256 - frame.x[0][0] // 256) * ce.D // 2
    check(all(value - signs[1][key] == (q if key[0] == h else -q) for key, value in signs[0].items()), "binding")
    return q


def source(old: md.State, new: md.State, driven: bool = False) -> tuple[int, int, law.Flux]:
    q = core(old, driven=driven)
    j = q - core(new, driven=driven)
    links = law.current(old, new, LABELS)
    h = old.box // (2 * A)
    check(links == {(0, h, y, z): j for y in (h, h + 1) for z in (h, h + 1) if j}, "four links")
    return q, j, links


def flight(box: Box, frame: md.State) -> tuple[md.State, F, F, ce.Vectors]:
    kicks = law.gather(frame, LABELS, box.field)
    trial, _, _ = law.subcycle(frame, kicks)
    _, _, links = source(frame, trial)
    prediction = law.gather(frame, LABELS, box.preview(links))
    applied = law.corrected(kicks, prediction)
    nxt, we, wm = law.subcycle(frame, applied)
    return nxt, we, wm, applied


def pair_frame(n: int, p: int) -> md.State:
    mid = n // 2 * A + A // 2
    d = int(START * md.Q / 2)
    return md.State(n * A, (0, 0), ((mid - d, mid, mid), (mid + d, mid, mid)), ((p, 0, 0), (-p, 0, 0)))


def differential(lib: ct.CDLL) -> None:
    n = 16
    origin = initial(lib, n)
    box = Box(lib, origin)
    frame = pair_frame(n, 1 << 39)
    em = EMState3D.vacuum(n, n, n)
    for g, a in zip(em.grids()[:6], origin, strict=True):
        g[:] = a.tolist()
    em.pos, em.neg = law.deposit(frame, LABELS)
    state = law.State(frame, LABELS, em, BAND, steps=32)
    for _ in range(24):
        nxt, we, wm, _ = flight(box, frame)
        q, j, _ = source(frame, nxt)
        r = box.step(q, j)
        old = state
        state, work = old.step()
        check(
            nxt == state.frame
            and work == ce.Work(we, wm, UNIT * r.work, UNIT * r.rounding)
            and old.energy.field == UNIT * r.h
            and tuple(box.f.tolist()) == state.em.grids()[:6],
            "fast differential",
        )
        frame = nxt
    box.step(core(frame), None)
    print("differential 24 complete", state.root(), flush=True)


def detector_check(lib: ct.CDLL) -> None:
    """Compare exterior balance with direct signed products on all six faces."""
    import numpy as np

    n, h = 52, 26
    start = np.zeros((6, n, n, n), dtype=np.int64)
    z, y, x = np.indices((n, n, n))
    # Nonzero reference curl, zero divergence, asymmetric B and no sources.
    start[0] = y * z + 7 * z
    start[1] = x * x - 3 * z
    start[2] = x * y - 4 * x
    box = Box(lib, start)
    box.f[3] = 2 * x * y + z
    box.f[4] = 5 * z * x - y
    box.f[5] = y * z + x * x
    total = 0
    for t in range(4):
        before = box.f[:3].copy()
        row = box.step(0, 0)
        if t == 0:
            launch = row.outside
        check(box.flux - launch == total, "exterior balance")
        # For each normal j, add the low face and subtract the high face.
        for j in range(3):
            k, i = (j + 1) % 3, (j + 2) % 3
            for plane, sign in ((h - 25, 1), (h + 24, -1)):
                for a in range(h - 24, h + 25):
                    for b in range(h - 24, h + 25):
                        p = [0, 0, 0]
                        p[j], p[k], p[i] = plane, a, b
                        r = p.copy()
                        r[j] += 1
                        for e, f, orient in ((i, k, 1), (k, i, -1)):
                            ix = (e, r[2], r[1], r[0])
                            esum = int(before[ix]) + int(box.f[ix]) - 2 * int(start[ix])
                            total += sign * orient * esum * box.field(3 + f, *p)
    box.step(0, None)
    check(total != 0 and box.flux - launch == total, "signed detector")
    print("detector: six faces, four ticks", total, flush=True)


def regression(x: list[float], y: list[float]) -> tuple[float, float]:
    import numpy as np

    dx, dy = np.log(x), np.log(y)
    dx -= dx.mean()
    dy -= dy.mean()
    slope = float(dx @ dy / (dx @ dx))
    residual = dy - slope * dx
    return slope, float(1 - residual @ residual / (dy @ dy))


def radiation(lib: ct.CDLL) -> bool:
    import numpy as np

    n, h = 160, 80
    origin = np.zeros((6, n, n, n), dtype=np.int64)
    radii = list(range(16, 41, 2))
    scales: list[float] = []
    power: list[float] = []
    amps: list[float] = []
    for m in (1, 2, 4, 8):
        box = Box(lib, origin)
        mid = h * A + A // 2
        offsets = [m * round(32768 * math.sin(math.pi * t / 32) ** 4) if t <= 32 else 0 for t in range(161)]
        frames = [
            md.State(n * A, (0, 0), ((mid + 256 * d, mid, mid), (mid, mid, mid)), (md.ZERO, md.ZERO), t)
            for t, d in enumerate(offsets)
        ]
        acc = [offsets[t + 1] - 2 * offsets[t] + offsets[t - 1] for t in range(33)]
        scales.append(math.sqrt(sum(v * v for v in acc) / 32) / ce.D)
        trace = hashlib.sha256()
        samples: list[list[int]] = []
        for t, frame in enumerate(frames):
            samples.append([box.field(0, h, h + r, h) for r in radii])
            q = core(frame, driven=True)
            j = source(frame, frames[t + 1], True)[1] if t < 160 else None
            rec = box.step(q, j)
            check(rec.mean == 4 * q, "driven harmonic")
            trace.update(f"{t} {q} {j} {rec} {samples[-1]}\n".encode())
        check(box.flux > 0, "positive power")
        power.append(float(UNIT * box.flux / 32))
        ratio = power[-1] / (ce.G * scales[-1] ** 2 / (6 * math.pi * 0.5**3))
        print("A", m, "rms", scales[-1], "P", power[-1], "P/Larmor", ratio, "sha256", trace.hexdigest(), flush=True)
        if m == 8:
            tvec = np.arange(161)
            taper = np.where(tvec <= 120, 1, (1 + np.cos(np.pi * (tvec - 120) / 40)) / 2)
            amps = (np.abs((taper * np.exp(-1j * math.pi * tvec / 8)) @ np.array(samples)) / R).tolist()
    a, sa = regression(scales, power)
    b, sb = regression([float(x) for x in radii], amps)
    print("A amplitudes", *amps)
    ok = abs(a - 2) <= 0.1 and abs(b + 1) <= 0.1 and min(sa, sb) >= 0.98
    print("A slopes, R2", a, sa, b, sb, ok, flush=True)
    return ok


def quiet(k: F, s: F) -> F:
    return k * s * s / 2 - 3 * s / 2


def barrier(k: F) -> tuple[F, F]:
    def point(i: int) -> tuple[F, F]:
        r = F(i, 65536)
        d = i * (md.Q // 65536)
        v = md.potential((0, 0), {(0, 1): (-d, 0, 0)})
        return r, quiet(k, r) + F(v, md.U)

    return max((point(i) for i in range((14 * 65536 + 9) // 10, 17 * 65536 // 10 + 1)), key=lambda p: p[1])


class Sample(NamedTuple):
    r: F
    bond: bool
    pair: F
    drift: F
    flux: F
    kinetic: F
    potential: F
    field: F


def analyse(rows: list[Sample], rb: F, top: F, window: tuple[int, int], excess: F) -> bool:
    inner: list[int] = []
    outer: list[int] = []
    direction = -1
    for t, (v, u) in enumerate(zip(rows, rows[1:])):
        if u.r != v.r:
            sign = 1 if u.r > v.r else -1
            if sign != direction:
                (inner if sign > 0 else outer).append(t)
            direction = sign
    entry = next((t for t, r in enumerate(rows) if r.bond), None)
    cross = next((t for t, r in enumerate(rows) if inner and t >= inner[0] and r.r >= rb), None)
    peak = max(range(len(rows)), key=lambda t: abs(rows[t].drift))
    print(
        "B end",
        len(rows) - 1,
        "HH",
        entry,
        "inner",
        inner,
        "outer",
        outer,
        "cross",
        cross,
        "peak_meV",
        float(1000 * abs(rows[peak].drift)),
        "at",
        peak,
    )
    for t in sorted({0, *inner, *outer, len(rows) - 1, *([cross] if cross is not None else [])}):
        z = rows[t]
        print(
            "B event",
            t,
            "r_A",
            float(z.r),
            "meV: depth loss Phi drift K V deltaH",
            *(
                f"{float(1000 * v):.12g}"
                for v in (
                    top - z.pair,
                    rows[0].pair - z.pair,
                    z.flux,
                    z.drift,
                    z.kinetic,
                    z.potential,
                    z.field - rows[0].field,
                )
            ),
        )
    stable = abs(rows[peak].drift) <= F(1, 100000)
    held = (
        len(rows) == 721
        and len(inner) >= 2
        and bool(outer)
        and inner[0] < outer[0] < inner[1]
        and entry is not None
        and entry < outer[0]
        and cross is None
    )
    passed = (
        stable
        and held
        and window[0] <= outer[0] <= window[1]
        and top - rows[outer[0]].pair > F(7, 40000)
        and rows[outer[0]].flux > excess
    )
    print("B", float(excess * 1000), "meV", "drift_ok", stable, "held", held, "strict", passed, flush=True)
    return passed


def encounter(lib: ct.CDLL, origin: Any, excess: F, window: tuple[int, int]) -> bool:
    box = Box(lib, origin)
    n = box.n
    old = box.step(core(pair_frame(n, 0)), None)
    check(old.curl * 10**7 < R, "initial curl")
    # Subtract only the uniform component for k, retaining the dipole's DC.
    k = 2 * UNIT * (old.h - 2 * BIAS * old.mean + n**3 * BIAS**2) / START**2
    rb, top = barrier(k)
    target = (top + excess - quiet(k, START)) * 2 * md.MASS[0] * md.U * ce.P_SCALE**2
    lower = math.isqrt(int(target))
    p = min((lower, lower + 1), key=lambda t: abs(t * t - target))
    print(
        "B n",
        n,
        "curl/R",
        old.curl / R,
        "k",
        float(k),
        "rb",
        float(rb),
        "top",
        float(top),
        "excess_meV",
        float(1000 * excess),
        "P64",
        p,
        "init",
        hashlib.sha256(origin).hexdigest(),
        flush=True,
    )
    frame = pair_frame(n, p)
    rows: list[Sample] = []
    trace = hashlib.sha256()
    we = wm = work = rounding = F()
    support = [0, 0, 0]
    for t in range(721):
        r = F(frame.x[1][0] - frame.x[0][0], md.Q)
        done = t == 720 or (t > 0 and r >= START)
        q = core(frame)
        j: int | None = None
        if not done:
            nxt, je, jm, applied = flight(box, frame)
            _, j, _ = source(frame, nxt)
        rec = box.step(q, j)
        check(rec.mean == n**3 * BIAS + 4 * q, "pair harmonic")
        check(
            all(
                ce.SCALE * a + ce.P_SCALE * (ce.IMPULSE * b + s) == 0
                for a, b, s in zip(frame.momentum(), rec.momentum, support, strict=True)
            ),
            "support momentum",
        )
        f = frame.forces()
        kin = ce._products(frame, frame.p, frame.p) / ce.P_SCALE**2
        v, field = F(f.potential, md.U), UNIT * rec.h
        if not rows:
            anchor = kin
            check(v == 0, "launch potential")
        drift = kin - anchor + v + field - UNIT * old.h
        check(kin - anchor == we + wm and drift == rounding + we - work + wm + v and abs(drift) <= BAND, "closed work")
        pair = kin + v + quiet(k, F(28 * q, R))
        rows.append(Sample(r, bool(f.bonds), pair, drift, UNIT * box.flux, kin, v, field))
        trace.update(f"{t} {frame.x} {frame.p} {q} {j} {rec} {we} {wm} {support} {v}\n".encode())
        if done:
            break
        we += je
        wm += jm
        rounding += UNIT * rec.rounding
        work += UNIT * rec.work
        for i in range(3):
            support[i] -= ce.IMPULSE * rec.impulse[i] + ce.SCALE * sum(e[i] for e in applied)
        frame = nxt
        if frame.tick % 100 == 0:
            print("B committed", frame.tick, flush=True)
    print(
        "B trace sha256",
        trace.hexdigest(),
        "terminal meV: We Wm W L",
        *(float(1000 * z) for z in (we, wm, work, rounding)),
    )
    return analyse(rows, rb, top, window, excess)


def lift(steps: int) -> str:
    n = 4
    xy = ((A // 2, A // 2, 0), (3 * A // 2, A // 2, 0))
    base = md.State(n * A, (0, 1), xy, (md.ZERO, md.ZERO))
    em = EMState.vacuum(n, n)
    em.pos, em.neg = ce.deposit(base, LABELS)
    for y in range(2):
        for x in range(2):
            em.ex[y][x] = R // 4
    planar = ce.State(base, LABELS, em, BAND, ruleset=ce.RULESET if steps == 1 else ce.SUBCYCLE32)
    frame = md.State(n * A, base.species * n, tuple((x, y, z * A) for z in range(n) for x, y, _ in xy), base.p * n)
    field = EMState3D.vacuum(n, n, n)
    field.ex = [[row[:] for row in em.ex] for _ in range(n)]
    field.pos, field.neg = law.deposit(frame, LABELS * n)
    full = law.State(frame, LABELS * n, field, BAND, steps=steps)
    trace = hashlib.sha256()
    for tick in range(17):
        trace.update(f"{tick} {planar.root()} {full.root()}\n".encode())
        f = full.em
        check(
            all(
                plane == g
                for cube, g in zip((f.ex, f.ey, f.bz, f.pos, f.neg), planar.em.grids(), strict=True)
                for plane in cube
            ),
            "lift grids",
        )
        check(
            not any(v for cube in (f.bx, f.by, f.ez) for plane in cube for row in plane for v in row), "off-plane field"
        )
        check(
            full.frame.x == tuple((x, y, z * A) for z in range(n) for x, y, _ in planar.frame.x)
            and full.frame.p == planar.frame.p * n
            and full.chemical.kick == planar.chemical.kick * n
            and full.electric == planar.electric * n
            and full.support == (*[n * t for t in planar.support], 0),
            "lift matter",
        )
        check(all(v == n * getattr(planar.energy, name) for name, v in vars(full.energy).items()), "lift energy")
        if tick < 16:
            planar, w2 = planar.step()
            full, w3 = full.step()
            check(all(v == n * getattr(w2, name) for name, v in vars(w3).items()), "lift work")
    print("C", steps, "17 boundaries", trace.hexdigest(), flush=True)
    return trace.hexdigest()


def main() -> None:
    verify()
    primary, control = forecast(0.350), forecast(0.040)
    for steps in (1, 32):
        lift(steps)
    with tempfile.TemporaryDirectory() as folder:
        lib = build(Path(folder))
        differential(lib)
        detector_check(lib)
        a = radiation(lib)
        origin = initial(lib, 192)
        b = encounter(lib, origin, F(7, 20000), primary)
        encounter(lib, origin, F(1, 25000), control)
    print("RM-50", "PASS" if a and b else "FAIL")


if __name__ == "__main__":
    main()
