"""XB-10 frozen experiment. Run PYTHONPATH=src:. python -m experiments.walk_slab."""
from __future__ import annotations

import cmath
import hashlib
import math
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from simtheory.contracts.walk_slab import Setup, State, accounts, check, initial, step

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-27_walk_slab_REGISTRATION.md"
PIN = "26282e80a9e8e6b54ad4e4e77906c47f3353a013282c7f40b8bb7a1c1a41240f"
PERIODS = (20, 16, 10, 8)
LENGTHS = (0, 3, 5, 7)
FIRST, END = 240, 640
LEFT, RIGHT = -5, 9


def freeze() -> str:
    pin = hashlib.sha256(PLAN.read_bytes()).hexdigest()
    check(pin == PIN, "registration changed")
    return pin


def digest(g: Setup, s: State) -> str:
    # Fixed field order and unambiguous, LF-terminated decimal records.
    h = hashlib.sha256()
    for row in (tuple(vars(g).values()), (s.tick, s.phase, s.x, s.y, s.k), s.ex, s.ey, s.b, s.p):
        h.update((" ".join(map(str, row)) + "\n").encode("ascii"))
    return h.hexdigest()


@dataclass
class Trace:
    label: str
    fingerprint: str
    energies: tuple[float, ...]
    kinetic_peak: float
    hops: list[tuple[int, int]]
    field: dict[int, list[float]]
    magnetic: dict[int, list[float]]
    pair: dict[int, list[float]]


def evolve(job: tuple[int, int, int, int]) -> Trace:
    freeze()
    period, length, fuel, ticks = job
    g = Setup(period, length, fuel)
    s = initial(g)
    hops = []
    field: dict[int, list[float]] = {i: [] for i in (LEFT + 1, -1, *range(8), RIGHT + 1)}
    magnetic: dict[int, list[float]] = {i: [] for i in (LEFT, RIGHT)}
    pair: dict[int, list[float]] = {i: [] for i in (LEFT, RIGHT)}
    peak = 0.0
    for n in range(ticks):
        t = step(g, s)
        check(all(not any(v[:2] + v[-2:]) for v in (t.b, t.ey, t.ex, t.p)), "guard")
        dx = t.x - s.x
        dy = (t.y - s.y + 16) % 32 - 16
        hops.append((dx, dy))
        if not fuel:
            check(not t.k and not t.phase and all(not any(v) for v in (t.b, t.ex, t.ey, t.p)), "dark")
        if fuel == 4096:
            check((dx, dy) != (0, 0), "stall")
            if (n + 1) % period == 0:
                loop = hops[-period:]
                check((t.phase, t.x, t.y) == (0, g.origin, 0), "orbit return")
                check(all(x * v - y * u == -1 for (x, y), (u, v) in
                          zip(loop, loop[1:] + loop[:1], strict=True) if (x, y) != (u, v))
                      and sum(loop[j] != loop[j - 1] for j in range(period)) == 4, "corners")
            if n >= FIRST:
                for offset, series in field.items():
                    series.append(s.ey[g.start + offset] / s.d)
                for offset in magnetic:
                    i = g.start + offset
                    magnetic[offset].append(t.b[i] / t.d)
                    pair[offset].append((4 * s.ey[i + 1] + t.ey[i + 1]) / t.d)
        peak = max(peak, sum(v * v for v in t.p[g.start:g.start + length]) / (4 * t.d**2))
        s = t
    check((peak > 0) == bool(length and fuel), "plasma response")
    raw = accounts(s)
    check(sum(raw) == 4 * s.d**2 * fuel, "independent terminal sum")
    return Trace(f"P{period}-L{length}-K{fuel}", digest(g, s),
                 tuple(v / (4 * s.d**2) for v in raw), peak, hops, field, magnetic, pair)


def lock(values: list[float], period: int, harmonic: int = 1) -> complex:
    check(len(values) == END - FIRST, "window")
    w = math.tau * harmonic / period
    weights = [math.sin(math.pi * n / len(values))**8 for n in range(len(values))]
    return 2 * sum(v * a * cmath.exp(1j * w * (n + FIRST))
                   for n, (v, a) in enumerate(zip(values, weights, strict=True))) / math.fsum(weights)


def flux(t: Trace, p: int, j: int, reference: Trace | None = None) -> float:
    b, y = lock(t.magnetic[j], p), lock(t.pair[j], p)
    if reference is not None:
        b -= lock(reference.magnetic[j], p)
        y -= lock(reference.pair[j], p)
    return (b * y.conjugate()).real / 2


def forecast(p: int, length: int) -> tuple[float, float, float, float, bool]:
    w = math.tau / p
    d = 4 * math.sin(w / 2)**2
    k0 = 2 * math.asin(math.sqrt(d))
    gap = 0.25 - d
    stop = gap > 0
    k = 2 * (math.asinh(math.sqrt(gap)) if stop else math.asin(math.sqrt(-gap)))
    sine, cosine = (math.sinh, math.cosh) if stop else (math.sin, math.cos)
    factor = (1 - (1 + 2 * gap) * math.cos(k0)) / math.sin(k0)
    t = 1 / (cosine(length * k) - 1j * factor * sine(length * k) / sine(k))
    return k0, k if stop else k / k0, abs(t)**2, cmath.phase(t * cmath.exp(-1j * k0 * length)), stop


def spatial(y: dict[int, complex], length: int, stop: bool, k0: float) -> float:
    denom = sum(abs(y[j])**2 for j in range(length))
    if denom == 0:
        return math.nan
    c = sum((y[j].conjugate() * (y[j - 1] + y[j + 1])).real for j in range(length)) / (2 * denom)
    if stop:
        return math.acosh(c) if c > 1 else math.nan
    return math.acos(c) / k0 if -1 < c < 1 else math.nan


def evaluate(traces: dict[tuple[int, int, int], Trace]) -> list[str]:
    failed = []

    def gate(ok: bool, name: str) -> None:
        if not ok:
            failed.append(name)

    a, b = (traces[16, length, 224].hops for length in (0, 7))
    diffs = [i for i, (u, v) in enumerate(zip(a, b, strict=True)) if (u == (0, 0)) != (v == (0, 0))]
    print("Feedback first decision difference, total, vacuum/slab waits:",
          diffs[0] if diffs else None, len(diffs), a.count((0, 0)), b.count((0, 0)))
    gate(bool(diffs) and diffs[0] >= 38, "feedback")
    print("VAC P |J1| max_other Fleft Fright transfer_error")
    print("SLAB P L T R phase alpha_or_index relT absR absPhase relSpatial netMinusT balance")
    for p in PERIODS:
        vac = traces[p, 0, 4096]
        k0 = forecast(p, 0)[0]
        drive = [dy for _, dy in vac.hops[FIRST:END]]
        spec = [abs(lock(drive, p, h)) for h in range(1, p // 2 + 1)]
        left, right = flux(vac, p, LEFT), flux(vac, p, RIGHT)
        y0 = lock(vac.field[RIGHT + 1], p)
        transfer = abs(y0 / lock(vac.field[LEFT + 1], p) - cmath.exp(14j * k0))
        print("VAC", p, *(f"{x:.12g}" for x in (spec[0], max(spec[1:]), left, right, transfer)))
        gate(spec[0] > max(0.5, *spec[1:]), f"P{p} source")
        gate(min(left, right) > 0.01 and abs(right / left - 1) <= 0.002 and transfer <= 0.002,
             f"P{p} vacuum")
        powers = []
        for length in LENGTHS[1:]:
            t = traces[p, length, 4096]
            tag = t.label
            gate(t.hops == vac.hops, tag + " unmatched current")
            k0, expected, target, phi, stop = forecast(p, length)
            y = {i: lock(v, p) for i, v in t.field.items()}
            trans = flux(t, p, RIGHT) / right
            ref = -flux(t, p, LEFT, vac) / left
            net = flux(t, p, LEFT) / left
            phase = cmath.phase(y[RIGHT + 1] / y0)
            value = spatial(y, length, stop, k0)
            et = abs(trans / target - 1)
            er = abs(ref - (1 - target))
            ep = abs(math.remainder(phase - phi, math.tau))
            ev = abs(value / expected - 1)
            row = (trans, ref, phase, value, et, er, ep, ev, net - trans, 1 - ref - trans)
            print("SLAB", p, length, *(f"{x:.12g}" for x in row))
            for name, ok in (
                ("power", trans > 0 and et <= 0.01), ("reflection", er <= 0.002),
                ("phase", ep <= 0.005), ("spatial", ev <= 0.005),
                ("net", abs(net - trans) <= 0.003), ("balance", abs(1 - ref - trans) <= 0.003),
                ("band", ref > 0.90 if stop else trans > 0.65),
            ):
                gate(ok, tag + " " + name)
            powers.append(trans)
        if stop:
            thick = powers[0] > powers[1] > powers[2] > 0
            ell = 4 / math.log(powers[0] / powers[2]) if thick else math.nan
            print("DECAY", p, "power length", f"{ell:.12g}", "relerr", f"{abs(2*ell*expected-1):.12g}")
            gate(thick and abs(2 * ell * expected - 1) <= 0.02, f"P{p} decay")
    return failed


def main() -> int:
    print("registration", freeze(), flush=True)
    jobs = [(p, length, 4096, END) for p in PERIODS for length in LENGTHS]
    jobs.extend([(16, 7, 0, END), (16, 0, 224, 320), (16, 7, 224, 320)])
    traces = {}
    print("TRACE id ticks K field kinetic stagger peak_kinetic final_sha256", flush=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        for job, trace in zip(jobs, pool.map(evolve, jobs), strict=True):
            traces[job[:3]] = trace
            print("TRACE", trace.label, len(trace.hops),
                  *(f"{v:.12g}" for v in (*trace.energies, trace.kinetic_peak)), trace.fingerprint, flush=True)
    print("audited transitions", sum(len(t.hops) for t in traces.values()))
    failures = evaluate(traces)
    print("physics and controls", "FAIL" if failures else "PASS", failures)
    print("Overall verdict also requires the separate mutant suite.")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
