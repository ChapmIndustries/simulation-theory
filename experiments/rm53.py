"""RM-53 launches and the matched RM-56 charge-gather replay. See the run notes."""

from __future__ import annotations

import argparse
import ctypes as ct
import hashlib
import math
import subprocess
import tempfile
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from functools import cache
from pathlib import Path
from typing import Any, NamedTuple

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import chemistry_em_3d as law
from simtheory.contracts import reactive_bend as md
from simtheory.contracts.lattice_em_3d import RULESET_EDGE_CURL_3D, EMState3D

RUNS = Path(__file__).resolve().parents[1] / "runs"
REG56 = "ef4b8ccecf8e7acf7296b4adb8331baec13b65f8111f0b1ba43b3f06b40ab1b5"
REG = "1f2dd36267f6b2b6aae374d6020b544888f1045ed5a5878b65be2f2d34bf300e"
PREFIX = "2027-01-02_rm53"
START = F(109, 64)
A, R, BIAS, UNIT = ce.A, ce.R, -3 * ce.R // 14, law.UNIT
BAND, LIMIT = F(1, 10), F(1, 100000)
LABELS = (1, -1)
ENERGIES = (40, 60, 85, 115, 160, 240, 350)  # micro-eV
PARAMS = {
    "X": (F(), F(1), F()),
    "Y": (F(1, 64), F(1), F()),
    "Z": (F(1, 64), F(), F(1)),
    "YZ": (F(1, 32), F(3, 5), F(4, 5)),
}
SIZES = (128, 192)
GAMMA = 0.96 * 4 / (3 * math.pi)


def check(condition: bool, why: str) -> None:
    if not condition:
        raise ValueError(why)


def verify() -> None:
    check(hashlib.sha256((RUNS / f"{PREFIX}_REGISTRATION.md").read_bytes()).hexdigest() == REG, "registration")


def grid(n: int) -> list[tuple[str, int]]:
    return [(h, e) for h in PARAMS for e in ENERGIES if n == 128 or (h in ("X", "YZ") and e in (60, 115))]


class Outcome(NamedTuple):
    label: str
    hh: int
    inner: list[int]
    outer: list[int]
    cross: int
    end: int

    def event(self) -> int:
        return min(self.outer + ([self.cross] if self.cross >= 0 else []) + [self.end])


def classify(r2: Sequence[Any], hh: Sequence[bool], rb2: Any) -> Outcome:
    """Caller supplies exact squared distance on the lattice, doubles only in the forecast."""
    end = next((i for i in range(1, len(r2)) if r2[i] >= r2[0]), len(r2) - 1)
    entry = next((i for i in range(end + 1) if hh[i]), -1)
    inner: list[int] = []
    outer: list[int] = []
    direction = -1
    for t in range(end):
        sign = 1 if r2[t + 1] > r2[t] else -1 if r2[t + 1] < r2[t] else 0
        if sign and sign != direction:
            (inner if sign > 0 else outer).append(t)
            direction = sign
    cross = next((t for t in range(inner[0], end + 1) if r2[t] >= rb2), -1) if inner else -1
    label = "other"
    if inner and r2[inner[0]] < rb2 and entry >= 0:
        if cross >= 0:
            label = "E"
        elif end == 720 and len(inner) > 1 and outer and inner[0] < outer[0] < inner[1] and entry < outer[0]:
            label = "C"
    return Outcome(label, entry, inner, outer, cross, end)


def bracket(labels: Sequence[str]) -> tuple[int, int] | None:
    i = labels.count("C")
    if 0 < i < len(ENERGIES) and list(labels) == ["C"] * i + ["E"] * (len(ENERGIES) - i):
        return ENERGIES[i - 1], ENERGIES[i]
    return None


@cache
def projected(n: int) -> float:
    import numpy as np

    x = np.sin(np.pi * np.arange(n) / n) ** 2
    yz = x[:, None] + x[None, :]
    form = (1 - x[:, None]) * (1 - x[None, :])
    return (1 + math.fsum(float(np.sum(v * form / (v + yz))) for v in x[1:])) / n**3


DISS = 4.7446
ALPHA = 2 * math.pi * 2.99792458 * 4401.21 * math.sqrt(0.50397 * 1.66053906660e-27 / (2 * DISS * 1.602176634e-19))


def radial(r: float, k: float) -> tuple[float, float]:
    y = math.exp(-ALPHA * (r - 0.74144))
    t = min(1.0, max(0.0, (r - 1.1) / 0.6))
    w = 1 - t**3 * (10 - 15 * t + 6 * t * t)
    v = DISS * y * (y - 2)
    return w * v + k * r * r / 2, 2 * ALPHA * DISS * y * (1 - y) * w - 50 * t * t * (1 - t) ** 2 * v + k * r


@cache
def model(n: int, heading: str, micro: float, gamma: float) -> tuple[str, int, float]:
    import numpy as np
    from scipy.integrate import solve_ivp
    from scipy.optimize import brentq

    k = projected(n)
    rb = brentq(lambda r: radial(r, k)[1] - 1.5, 1.4, 1.7)
    top = radial(rb, k)[0] - 1.5 * rb
    s = float(START)
    b, y, z = PARAMS[heading]
    sine = float(b / START)
    v = math.sqrt((top + micro / 1e6 - radial(s, k)[0] + 1.5 * s) / 4128)
    initial = [s, 0.0, 0.0, -math.sqrt(1 - sine**2) * v, float(y) * sine * v, float(z) * sine * v, 0.0]

    def rhs(t: float, q: Any) -> list[float]:
        x, y, z, u, v, w, _ = q
        r = math.sqrt(x * x + y * y + z * z)
        f = -radial(r, k)[1] / (8256 * r)
        ax, ay, az = f * x + 1.5 / 8256, f * y, f * z
        d = gamma / 8256
        return [u + d * ax, v + d * ay, w + d * az, ax, ay, az, gamma * (ax * ax + ay * ay + az * az)]

    sol = solve_ivp(rhs, (0, 720), initial, method="DOP853", t_eval=np.arange(721), max_step=1, rtol=1e-10, atol=1e-13)
    check(bool(sol.success), "integration")
    r2 = np.sum(sol.y[:3] ** 2, axis=0)
    result = classify(r2.tolist(), (r2 < 1.1**2).tolist(), rb**2)
    t = result.event()
    return result.label, t, float(sol.y[6, t] * 1000)


def forecast() -> tuple[dict[tuple[int, str, int], tuple[str, int, float, str]], dict[str, float]]:
    verify()
    print("registration", REG, flush=True)
    guesses: dict[tuple[int, str, int], tuple[str, int, float, str]] = {}
    bounds: dict[str, float] = {}
    for n in SIZES:
        print("model n, k", n, projected(n))
        for h, e in grid(n):
            call, tick, loss = model(n, h, e, GAMMA)
            off = model(n, h, e, 0.0)[0]
            guesses[n, h, e] = (call, tick, loss, off)
            print("predict n heading ueV class t L_meV off", n, h, e, call, tick, f"{loss:.9f}", off, flush=True)
    for h in PARAMS:
        pair = bracket([guesses[128, h, e][0] for e in ENERGIES])
        if pair:
            lo, hi = map(float, pair)
            for _ in range(14):
                mid = (lo + hi) / 2
                call = model(128, h, mid, GAMMA)[0]
                if call == "C":
                    lo = mid
                elif call == "E":
                    hi = mid
                else:
                    break
            else:
                bounds[h] = (lo + hi) / 2000
        print("boundary_meV", h, bounds.get(h), flush=True)
    return guesses, bounds


def build(path: Path) -> None:
    source = Path(__file__).with_name("rm50_mesh.cpp")
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            "-march=native",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-fopenmp",
            "-shared",
            "-fPIC",
            str(source),
            "-o",
            str(path),
        ],
        check=True,
    )


def prepared(lib: ct.CDLL, n: int) -> Any:
    import numpy as np

    f = np.zeros((6, n, n, n), dtype=np.int64)
    rc = lib.prepare(n, ct.c_void_p(f.ctypes.data), ct.c_int64(BIAS), ct.c_int64(int(R * START / 28)))
    check(rc == 0 and f.min() >= -(1 << 54) and f.max() <= 1 << 54, f"initial field {rc}")
    return f


def packet(frame: md.State, nxt: md.State | None, links: law.Flux) -> list[int]:
    n = frame.box // A
    h = n // 2

    def index(p: law.Vec) -> int:
        x, y, z = (u - h for u in p)
        check(0 <= (x | y | z) <= 1, "cloud outside central cell")
        return x + 2 * y + 4 * z

    def charges(f: md.State) -> list[int]:
        rho = [0] * 8
        for pos, sign in zip(f.x, LABELS, strict=True):
            total = 0
            for (x, y, z), q in law.cloud(pos, n):
                check(0 <= q <= R, "unsigned cloud")
                total += q
                rho[index((x, y, z))] += sign * q
            check(total == R, "token total")
        return rho

    old = charges(frame)
    residual = [q - p for p, q in zip(old, charges(nxt) if nxt else old, strict=True)]
    j = [0] * 24
    for (axis, x, y, z), value in links.items():
        i = index((x, y, z))
        check(0 <= axis < 3 and not (i & (1 << axis)), "outgoing current")
        j[axis * 8 + i] = value
        residual[i] += value
        residual[i + (1 << axis)] -= value
    check(not any(residual), "continuity")
    data = old + j
    check(max(map(abs, data)) <= 1 << 54, "packet overflow")
    return data


class Reading(NamedTuple):
    h: int
    out: int
    rounding: int
    exterior: int
    work: int
    momentum: tuple[int, ...]
    impulse: tuple[int, ...]
    mean: int
    curl: int


class Mesh:
    def __init__(self, lib: ct.CDLL, start: Any, *, cic: bool = False):
        self.cic = cic
        self.lib = lib
        self.start, self.f, self.n = start, start.copy(), len(start[0])
        self.t = 0
        self.h = self.flux = self.mean = 0
        self.p: tuple[int, ...] = (0, 0, 0)

    def sample(self, i: int, x: int, y: int, z: int) -> int:
        return int(self.f[i, z, y, x])

    def forecast_field(self, links: law.Flux) -> law.Sampler:
        # The current uses 12 central edges. CIC also reads the exterior
        # incident links. Both stencils fit well inside this central box.
        @cache
        def face(i: int, x: int, y: int, z: int) -> int:
            j, k = (i + 1) % 3, (i + 2) % 3
            a, b = [x, y, z], [x, y, z]
            a[j] += 1
            b[k] += 1
            return (
                self.sample(i + 3, x, y, z)
                - md.nearest(self.sample(k, *a), 4)
                + md.nearest(self.sample(k, x, y, z), 4)
                + md.nearest(self.sample(j, *b), 4)
                - md.nearest(self.sample(j, x, y, z), 4)
            )

        def gathered(i: int, x: int, y: int, z: int) -> int:
            j, k = (i + 1) % 3, (i + 2) % 3
            a, b = [x, y, z], [x, y, z]
            a[j] -= 1
            b[k] -= 1
            return (
                self.sample(i, x, y, z)
                + face(k, x, y, z)
                - face(k, *a)
                - face(j, x, y, z)
                + face(j, *b)
                - links.get((i, x, y, z), 0)
            )

        return gathered

    def move(self, frame: md.State) -> tuple[md.State, F, F, ce.Vectors]:
        gather = law.gather_cic if self.cic else law.gather
        old = gather(frame, LABELS, self.sample)
        trial = law.subcycle(frame, old)[0]
        links = law.current(frame, trial, LABELS)
        packet(frame, trial, links)
        predicted = gather(frame, LABELS, self.forecast_field(links))
        applied = law.corrected(old, predicted)
        nxt, we, wm = law.subcycle(frame, applied)
        return nxt, we, wm, applied

    def measure(self, data: list[int], advance: bool) -> Reading:
        # Signed row accumulators separately reduce high and low 64-bit limbs.
        buf = (ct.c_int64 * 62)()
        rc = self.lib.update_xyz(
            self.n,
            ct.c_void_p(self.f.ctypes.data),
            ct.c_void_p(self.start.ctypes.data),
            (ct.c_int64 * 32)(*data),
            int(advance),
            buf,
        )
        check(rc == 0, f"Gauss/range/divB guard {rc}")
        raw = bytes(buf)
        parts = [int.from_bytes(raw[i : i + 16], "little", signed=True) for i in range(0, len(raw), 16)]
        a = [(parts[i] << 64) + parts[i + 15] for i in range(15)]
        return Reading(
            a[0], a[1], a[2], a[3], a[4], tuple(a[5:8]), tuple(a[i] + a[i + 3] for i in range(8, 11)), a[14], parts[-1]
        )

    def commit(self, data: list[int], advance: bool) -> Reading:
        # out records the cumulative signed six-face flux for this path.
        # Recompute the full sums at launch, every 64 ticks and at stop.
        if not self.t or self.t % 64 == 0 or not advance:
            ref = self.measure(data, False)
            if not self.t:
                self.h, self.p, self.mean = ref.h, ref.momentum, ref.mean
            check((self.h, self.p, self.mean) == (ref.h, ref.momentum, ref.mean), "direct reduction")
        buf = (ct.c_int64 * 12)()
        if advance:
            rc = self.lib.compact(
                self.n,
                ct.c_void_p(self.f.ctypes.data),
                ct.c_void_p(self.start.ctypes.data),
                (ct.c_int64 * 32)(*data),
                buf,
            )
            check(rc == 0, f"compact guard {rc}")
        raw = bytes(buf)
        a = [int.from_bytes(raw[i : i + 16], "little", signed=True) for i in range(0, len(raw), 16)]
        old = Reading(self.h, self.flux, a[0], 0, a[1], self.p, tuple(a[2:5]), self.mean, 0)
        self.h += a[0] - a[1]
        self.flux += a[5]
        self.p = tuple(u + v for u, v in zip(self.p, old.impulse, strict=True))
        self.mean -= sum(data[8:16])
        self.t += int(advance)
        return old


def pair(n: int, p: law.Vec) -> md.State:
    c = (n // 2) * A + A // 2
    d = int(START * md.Q / 2)
    return md.State(n * A, (0, 0), ((c - d, c, c), (c + d, c, c)), (p, (-p[0], -p[1], -p[2])))


def differential(lib: ct.CDLL, *, cic: bool = False) -> None:
    n = 16
    box = Mesh(lib, prepared(lib, n), cic=cic)
    fast = Mesh(lib, box.start, cic=cic)
    f = pair(n, (1 << 39, -(1 << 35), 1 << 36))
    em = EMState3D.vacuum(n, n, n, RULESET_EDGE_CURL_3D)
    for g, a in zip(em.grids()[:6], box.f, strict=True):
        g[:] = a.tolist()
    em.pos, em.neg = law.deposit(f, LABELS)
    state = law.State(f, LABELS, em, BAND, steps=32, ruleset=law.CIC if cic else law.EDGE_CURL)
    seen: set[int] = set()
    for _ in range(16):
        nxt, we, wm, kick = box.move(f)
        j = law.current(f, nxt, LABELS)
        seen.update(key[0] for key in j)
        data = packet(f, nxt, j)
        rec = box.measure(data, True)
        stream = fast.commit(data, True)
        check(stream == rec._replace(curl=0) and (fast.f == box.f).all(), "compact delta")
        old = state
        state, w = old.step()
        check(
            state.frame == nxt
            and tuple(box.f.tolist()) == state.em.grids()[:6]
            and old.energy.field == rec.h * UNIT
            and w == ce.Work(we, wm, rec.work * UNIT, rec.rounding * UNIT),
            "scalar delta",
        )
        check(
            all(
                v - u == -ce.IMPULSE * i - ce.SCALE * sum(j[a] for j in kick)
                for a, (u, v, i) in enumerate(zip(old.support, state.support, rec.impulse, strict=True))
            ),
            "scalar impulse",
        )
        f = nxt
    end = packet(f, None, {})
    fast.commit(end, False)
    check(seen == {0, 1, 2} and box.measure(end, False).h * UNIT == state.energy.field, "xyz end")
    for slot, kind in ((0, "Gauss"), (3, "divB")):
        box.f[slot, 0, 0, 0] += 1
        try:
            box.measure(end, False)
        except ValueError as err:
            check(str(err).endswith(" 2" if slot == 0 else " 16"), kind)
        else:
            raise AssertionError(kind)
        box.f[slot, 0, 0, 0] -= 1
    print("16 xyz transitions + Gauss/divB negative controls", state.root(), flush=True)


def quiet(k: F, r: F) -> F:
    return k * r * r / 2 - 3 * r / 2


@cache
def barrier(k: F) -> tuple[F, F]:
    best = (F(), F(-100))
    for i in range((14 * 65536 + 9) // 10, 17 * 65536 // 10 + 1):
        r = F(i, 65536)
        v = md.potential((0, 0), {(0, 1): (-i * (md.Q // 65536), 0, 0)})
        u = quiet(k, r) + F(v, md.U)
        if u > best[1]:
            best = r, u
    return best


def launch(n: int, k: F, top: F, h: str, e: int) -> md.State:
    b, y, z = PARAMS[h]
    energy = top + F(e, 10**6) - quiet(k, START)
    den = 2 * md.MASS[0] * md.U * ce.P_SCALE**2
    target = energy * den

    def transverse(a: F) -> int:
        v = target * (a * b / START) ** 2
        i = math.isqrt(int(v))
        return i + int(4 * v > (2 * i + 1) ** 2)

    py, pz = transverse(y), transverse(z)
    remaining = target - py**2 - pz**2
    i = math.isqrt(int(remaining))
    px = min((i, i + 1), key=lambda j: abs(j * j - remaining))
    check(abs(remaining - px**2) * 10**9 <= den, "launch tolerance")
    return pair(n, (px, -py, -pz))


def preparation(lib: ct.CDLL, n: int, path: Path) -> tuple[F, F, F, int]:
    import numpy as np

    box = Mesh(lib, prepared(lib, n))
    old = box.measure(packet(pair(n, md.ZERO), None, {}), False)
    check(old.curl * 10**7 < R and old.mean == n**3 * BIAS + int(R * START / 7), "preparation")
    k = 2 * UNIT * (old.h - 2 * BIAS * old.mean + n**3 * BIAS**2) / START**2
    rb, top = barrier(k)
    np.save(path, box.start)
    print(
        "prep n curl/R k rb top sha256",
        n,
        old.curl / R,
        float(k),
        float(rb),
        float(top),
        hashlib.sha256(box.start).hexdigest(),
        flush=True,
    )
    return k, rb, top, old.h


def run_case(
    folder: Path, n: int, h: str, e: int, setup: tuple[F, F, F, int], *, cic: bool = False
) -> dict[str, Any]:
    import numpy as np

    k, rb, top, h0 = setup
    start = np.load(folder / f"initial{n}.npy", mmap_mode="r")
    box = Mesh(ct.CDLL(str(folder / "rm53.so")), start, cic=cic)
    rejected = False
    frame = launch(n, k, top, h, e)
    initial_p = frame.p[0]
    radii: list[int] = []
    bonds: list[bool] = []
    energies: list[F] = []
    drift: list[F] = []
    fluence: list[F] = []
    excursions = [0, 0, 0]
    we = wm = work = rounding = F()
    exterior = 0
    support = [0, 0, 0]
    last: Reading | None = None
    trace = hashlib.sha256()
    anchor = ce._products(frame, frame.p, frame.p) / ce.P_SCALE**2
    for t in range(721):
        check(frame.tick == t, "tick")
        left, right = frame.x
        d = [b - a for a, b in zip(left, right, strict=True)]
        dq = [F((b // 256 - a // 256) * 256, md.Q) for a, b in zip(left, right, strict=True)]
        for i in range(3):
            excursions[i] = max(excursions[i], abs(d[i] - (int(START * md.Q) if not i else 0)))
        radii.append(sum(u * u for u in d))
        stop = t == 720 or (t > 0 and radii[t] >= radii[0])
        # Catch a rejected boundary before using it for another proposal.
        # Recompute its full field sums at stop and keep it out of C/E scoring.
        if cic and t:
            energy = ce._products(frame, frame.p, frame.p) / ce.P_SCALE**2 + F(frame.forces().potential, md.U)
            rejected = abs(energy - anchor + (box.h - h0) * UNIT) > BAND
            stop |= rejected
        if not stop:
            nxt, je, jm, kick = box.move(frame)
            data = packet(frame, nxt, law.current(frame, nxt, LABELS))
        else:
            data = packet(frame, None, {})
        rec = box.commit(data, not stop)
        if last is not None:
            check(rec.h - last.h == last.rounding - last.work, "field receipt")
            check(tuple(v - u for u, v in zip(last.momentum, rec.momentum, strict=True)) == last.impulse, "impulse")
        else:
            check(rec.h == h0 and rec.out == 0, "initial H")
        check(rec.mean == n**3 * BIAS + R * dq[0] / 7, "harmonic x")
        check(
            all(
                ce.SCALE * p + ce.P_SCALE * (ce.IMPULSE * a + s) == 0
                for p, a, s in zip(frame.momentum(), rec.momentum, support, strict=True)
            ),
            "momentum",
        )
        f = frame.forces()
        kin = ce._products(frame, frame.p, frame.p) / ce.P_SCALE**2
        pot = F(f.potential, md.U)
        dh = kin - anchor + pot + (rec.h - h0) * UNIT
        check(kin - anchor == we + wm and dh == we + wm + pot + rounding - work and (abs(dh) > BAND) == rejected, "closed ledger")
        bonds.append(bool(f.bonds))
        drift.append(dh)
        energies.append(kin + pot + k * sum(u * u for u in dq) / 2 - 3 * dq[0] / 2)
        fluence.append(UNIT * (rec.out - exterior))
        trace.update(f"{t} {frame.x} {frame.p} {data} {rec} {we} {wm} {support} {pot}\n".encode())
        if stop:
            break
        for i in range(3):
            support[i] -= ce.IMPULSE * rec.impulse[i] + ce.SCALE * sum(p[i] for p in kick)
        we += je
        wm += jm
        rounding += rec.rounding * UNIT
        work += rec.work * UNIT
        exterior += rec.exterior
        last = rec
        frame = nxt
    result = classify(radii, bonds, (rb * md.Q) ** 2)
    event = result.event()
    peak = max(range(len(drift)), key=lambda t: abs(drift[t]))
    row: dict[str, Any] = dict(
        n=n,
        heading=h,
        ueV=e,
        P64=initial_p,
        label="invalid" if rejected else result.label,
        hh=result.hh,
        inner=result.inner,
        outer=result.outer,
        cross=result.cross,
        end=result.end,
        event=event,
        depth_meV=float(1000 * (top - energies[event])),
        loss_meV=float(1000 * (energies[0] - energies[event])),
        fluence_meV=float(1000 * fluence[event]),
        drift_meV=float(1000 * drift[event]),
        peak_meV=float(1000 * abs(drift[peak])),
        peak_t=peak,
        final_meV=float(1000 * drift[-1]),
        rounding_meV=float(1000 * rounding),
        excursion_A=[a / md.Q for a in excursions],
        ledger=abs(drift[peak]) <= LIMIT,
        sha256=trace.hexdigest(),
    )
    if cic:
        row.update(min_A=math.sqrt(min(radii)) / md.Q, accepted=t - int(rejected),
                   mismatch_meV=float(1000 * (we - work)), chemical_meV=float(1000 * (wm + pot)))
    return row


def batch(
    folder: Path, launches: list[tuple[int, str, int]], setups: dict[int, tuple[F, F, F, int]], jobs: int,
    *, cic: bool = False
) -> list[dict[str, Any]]:
    import json
    from concurrent.futures import as_completed
    from multiprocessing import get_context

    rows: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=jobs, mp_context=get_context("spawn")) as pool:
        tasks = {pool.submit(run_case, folder, n, h, e, setups[n], cic=cic): (n, h, e) for n, h, e in launches}
        for job in as_completed(tasks):
            n, h, e = tasks[job]
            try:
                row = job.result()
            except Exception:
                print("failure", n, h, e, flush=True)
                raise
            line = json.dumps(row, sort_keys=True)
            (folder / f"{n}-{h}-{e}.json").write_text(line + "\n")
            if cic:
                print("CIC", h, e, row["label"], row["end"], row["peak_meV"], row["sha256"], flush=True)
            else:
                print(line, flush=True)
            rows.append(row)
    return rows


def detector(lib: ct.CDLL) -> None:
    """Six-face flux versus volume balance on a nonsymmetric exterior."""
    import numpy as np

    n = 56
    z, y, x = np.indices((n, n, n))
    start = np.zeros((6, n, n, n), dtype=np.int64)
    start[0] = y * z + 7 * z
    start[1] = x * x - 3 * z
    start[2] = x * y - 4 * x
    direct, stream = Mesh(lib, start), Mesh(lib, start)
    for box in (direct, stream):
        box.f[3] = 2 * z * y + z
        box.f[4] = 5 * z * x - x
        box.f[5] = y * x + x * x
    data = [0] * 32
    base = direct.measure(data, False).out
    exterior = 0
    for t in range(5):
        a = direct.measure(data, t < 4)
        b = stream.commit(data, t < 4)
        check(
            a._replace(curl=0, out=a.out - base - exterior, exterior=0) == b and (direct.f == stream.f).all(),
            "detector or field recurrence",
        )
        exterior += a.exterior
    check(stream.flux != 0, "trivial detector")
    print("independent detector and compact field check", stream.flux, flush=True)


def report(
    rows: list[dict[str, Any]],
    guesses: dict[tuple[int, str, int], tuple[str, int, float, str]],
    bounds: dict[str, float],
    planar: dict[str, Any],
    dest: Path,
) -> bool:
    import csv

    by_key = {(a["n"], a["heading"], a["ueV"]): a for a in rows}
    keys = [(n, h, e) for n in SIZES for h, e in grid(n)]
    check(len(rows) == len(keys) and set(keys) == set(by_key) == set(guesses), "coverage")
    cols = (
        "n heading ueV guess off predicted_t predicted_meV label end hh inner outer cross event "
        "depth_meV loss_meV fluence_meV drift_meV peak_meV peak_t final_meV rounding_meV "
        "P64 excursion_A ledger sha256"
    ).split()
    with dest.open("w", newline="") as fp:
        writer = csv.writer(fp, delimiter="\t", lineterminator="\n")
        writer.writerow(cols)
        for key in keys:
            guess, t, loss, off = guesses[key]
            row = dict(by_key[key], guess=guess, off=off, predicted_t=t, predicted_meV=loss)
            writer.writerow([",".join(map(str, row[k])) if isinstance(row[k], (list, tuple)) else row[k] for k in cols])
    misses = [key for key in keys if by_key[key]["label"] != guesses[key][0]]
    print("misses", misses)
    boundary = True
    for h in PARAMS:
        pair = bracket([by_key[128, h, e]["label"] for e in ENERGIES])
        forecast_meV = bounds.get(h, 0.0)
        ok = pair is not None and forecast_meV / 2 <= pair[0] / 1000 and pair[1] / 1000 <= 2 * forecast_meV
        print("bracket", h, pair, "ueV vs", 1000 * forecast_meV, ok)
        boundary &= ok
    for e, call in ((40, "C"), (350, "E")):
        boundary &= guesses[128, "X", e][0] == by_key[128, "X", e]["label"] == call
    size = all(by_key[128, h, e]["label"] == by_key[192, h, e]["label"] in ("C", "E") for h, e in grid(192))
    ledger = all(a["ledger"] and a["peak_meV"] <= 0.010 for a in rows)
    dimension = (
        planar["ok"]
        and planar["label"] == "C"
        and planar["n"] == 768
        and planar["heading"] == "X"
        and planar["ueV"] == 350
        and planar["calls"]["end"] == 720
        and planar["peak_meV"] <= 0.010
        and by_key[128, "X", 350]["label"] == "E"
    )
    print("boundaries", boundary, "sizes", size, "ledger", ledger, "dimension", dimension)
    print("summary sha256", hashlib.sha256(dest.read_bytes()).hexdigest())
    ok = boundary and size and ledger and dimension
    print("RM-53", "PASS" if ok else "FAIL", flush=True)
    return ok


def replay_cic(dest: Path, jobs: int, control: bool) -> None:
    """RM-56. No model fit. Change only the gather for the primary rows."""
    import csv

    import numpy as np

    verify()
    check(hashlib.sha256((RUNS / "2027-01-02_rm56_REGISTRATION.md").read_bytes()).hexdigest() == REG56, "RM-56")
    print("registration", REG56, flush=True)
    legacy = RUNS / f"{PREFIX}_summary.tsv"
    check(hashlib.sha256(legacy.read_bytes()).hexdigest() ==
          "ddf4c8bc1f63f166fe44e7df0b3281fbd647ee9e72a0bdf8b9b1ea6bc71604c5", "RM-53 table")
    with legacy.open() as fp:
        prior = {(a["heading"], int(a["ueV"])): a for a in csv.DictReader(fp, delimiter="\t") if a["n"] == "128"}
    n = 128
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        path = folder / "rm53.so"
        build(path)
        lib = ct.CDLL(str(path))
        differential(lib, cic=True)
        detector(lib)
        initial = folder / "initial128.npy"
        original = preparation(lib, n, initial)
        mesh = Mesh(lib, np.load(initial, mmap_mode="r"), cic=True)
        f = pair(n, md.ZERO)
        raw = [law.cic_sum(p, n, mesh.sample)[0] for p in f.x]
        # Positive and negative charges. Remove the uniform bias before
        # converting the half-difference to eV/angstrom. No kick rounding.
        kf = (F(sum(raw), 2 * ce.SCALE) - F(BIAS, R)) * 7 / START
        rf, tf = barrier(kf)
        shift = tf - quiet(kf, START) - original[2] + quiet(original[0], START)
        print("force k rb top delta_launch_meV", float(kf), float(rf), float(tf), float(1000 * shift), flush=True)
        cases = [(n, h, e) for h, e in grid(n)]
        rows = batch(folder, cases, {n: original}, jobs, cic=True)
        groups = [("primary", rows)]
        if control:
            extra = batch(folder, [(n, "X", e) for e in ENERGIES], {n: (kf, rf, tf, original[3])}, jobs, cic=True)
            groups.append(("force", extra))
    cols = ("panel n heading ueV P64 legacy label accepted end hh inner outer cross event min_A "
            "depth_meV loss_meV fluence_meV drift_meV peak_meV peak_t final_meV rounding_meV "
            "mismatch_meV chemical_meV excursion_A ledger sha256").split()
    with dest.open("w", newline="") as fp:
        writer = csv.writer(fp, delimiter="\t", lineterminator="\n")
        writer.writerow(cols)
        for name, group in groups:
            index = {(a["heading"], a["ueV"]): a for a in group}
            keys = grid(n) if name == "primary" else [("X", e) for e in ENERGIES]
            check(len(group) == len(keys) and set(index) == set(keys), "panel coverage")
            for key in keys:
                row = index[key]
                if name == "primary":
                    check(tuple(map(int, prior[key]["P64"].split(","))) == row["P64"], "matched launch")
                row.update(panel=name, legacy=prior[key]["label"] if name == "primary" else "-")
                writer.writerow([",".join(map(str, row[k])) if isinstance(row[k], (list, tuple)) else row[k] for k in cols])
            for h in dict.fromkeys(h for h, _ in keys):
                calls = [index[h, e]["label"] for e in ENERGIES]
                print(name, h, calls, "bracket ueV", bracket(calls))
            print(name, "ledger passes", sum(a["ledger"] for a in group), "/", len(group),
                  "worst drift meV", max(a["peak_meV"] for a in group))
    print("CIC TSV sha256", hashlib.sha256(dest.read_bytes()).hexdigest())


def main() -> None:
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--planar", type=Path, default=RUNS / f"{PREFIX}_planar.json")
    parser.add_argument("--out", type=Path, default=Path(f"{PREFIX}_summary.tsv"))
    parser.add_argument("--forecast-only", action="store_true")
    parser.add_argument("--cic-out", type=Path, help="run the RM-56 replay into this TSV instead")
    parser.add_argument("--force-control", action="store_true", help="also run RM-56 matched force-saddle X controls")
    args = parser.parse_args()
    if args.cic_out:
        replay_cic(args.cic_out, args.jobs, args.force_control)
        return
    guesses, bounds = forecast()
    if args.forecast_only:
        return
    planar = json.loads(args.planar.read_text())
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        path = folder / "rm53.so"
        build(path)
        lib = ct.CDLL(str(path))
        differential(lib)
        detector(lib)
        setups = {n: preparation(lib, n, folder / f"initial{n}.npy") for n in SIZES}
        rows = batch(folder, [(n, h, e) for n in SIZES for h, e in grid(n)], setups, args.jobs)
    report(rows, guesses, bounds, planar, args.out)


if __name__ == "__main__":
    main()
