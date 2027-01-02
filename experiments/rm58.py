"""RM-58. First-pass free-field energy versus asymptotic impact parameter.

See runs/2027-01-02_rm58.md. The native path uses the unchanged RM-50/53
field kernel. NumPy and a C++ compiler are needed only for the campaign.
"""

from __future__ import annotations

import argparse
import csv
import ctypes as ct
import hashlib
import itertools
import json
import math
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from pathlib import Path
from typing import Any, NamedTuple

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import chemistry_em_3d as law
from simtheory.contracts import reactive_bend as md
from simtheory.contracts.lattice_em_3d import RULESET_EDGE_CURL_3D, EMState3D

REG = "d5fd4982a3cb6ae1e260dc1da5bb0421051cd45b577df85c59efb7293cab7692"
ROOT = Path(__file__).resolve().parents[1]
PRED = {32: F("1220.627075012"), 64: F("751.384313700"), 128: F("462.531497484")}
SEEDS = {5801: (3, 4, 5), 5802: (5, 12, 13)}
GRID = [F(i, 6) for i in range(7)] + [F(5, 4)]
HINF = F("4.410469756235482")
MU = md.MASS[0] * md.Q**2 // (4 * md.U)
KAPPA = ce.G * (ce.A / md.Q) / (4 * math.pi)
GAMMA = 0.96 * 2 * KAPPA / (3 * (ce.A / md.Q / 2) ** 3)
LABELS = (1, -1)
DEN = 2 * md.MASS[0] * md.U * ce.P_SCALE**2
BAND = F(1, 10)
LIMIT = 1 << 54
ZERO = md.ZERO
Vec = tuple[int, int, int]


def check(ok: bool, why: str) -> None:
    if not ok:
        raise ValueError(why)


def verify() -> None:
    data = (ROOT / "runs/2027-01-02_rm58_REGISTRATION.md").read_bytes()
    check(hashlib.sha256(data).hexdigest() == REG and law.EDGE_CURL == 0x454D000B, "registration")


def loss(energy: float, rho: float) -> float:
    """Infinite, attractive, unperturbed orbit. Arguments in eV and Å."""
    check(energy > 0 and rho > 0, "positive scattering labels")
    z = 2 * energy * rho / KAPPA
    integral = (3 + z * z) * (math.pi - math.atan(z)) + 3 * z
    return GAMMA * (KAPPA / MU) ** 4 * integral / (rho * math.sqrt(2 * energy / MU)) ** 5


def prediction(energy: float) -> float:
    lo, hi = 0.0, 1.0
    while loss(energy, hi) > energy:
        hi *= 2
    for _ in range(80):
        mid = (lo + hi) / 2
        if loss(energy, mid) > energy:
            lo = mid
        else:
            hi = mid
    return hi


def slope(radii: list[float]) -> float:
    x = [math.log(u / 64) for u in PRED]  # already centred
    return math.fsum(a * math.log(math.pi * b**2) for a, b in zip(x, radii, strict=True)) / math.fsum(a**2 for a in x)


def bracket(labels: dict[F, str]) -> tuple[F, F] | None:
    qs = sorted(labels)
    seq = [labels[q] for q in qs]
    i = seq.count("C")
    if 0 < i < len(qs) and qs[i - 1] > 0 and seq == ["C"] * i + ["S"] * (len(qs) - i):
        return qs[i - 1], qs[i]
    return None


def frame(n: int, p: Vec) -> md.State:
    c = n // 2 * ce.A + ce.A // 2
    a = 3 * md.Q
    return md.State(n * ce.A, (0, 0), ((c - a, c, c), (c + a, c, c)), (p, (-p[0], -p[1], -p[2])))


def packet(old: md.State, new: md.State | None, links: law.Flux) -> list[int]:
    """Eight signed densities, then the 3x8 link slots of compact()."""
    n = old.box // ce.A
    h = n // 2

    def corner(x: int, y: int, z: int) -> int:
        check(0 <= ((x - h) | (y - h) | (z - h)) <= 1, "outside central cell")
        return x - h + 2 * (y - h) + 4 * (z - h)

    def charge(f: md.State) -> list[int]:
        density = [0] * 8
        for pos, sign in zip(f.x, LABELS, strict=True):
            total = 0
            for node, amount in law.cloud(pos, n):
                check(0 <= amount <= ce.R, "cloud")
                total += amount
                density[corner(*node)] += sign * amount
            check(total == ce.R, "sign total")
        return density

    before = charge(old)
    residual = [b - a for a, b in zip(before, charge(new) if new else before, strict=True)]
    data = before + [0] * 24
    for (i, x, y, z), v in links.items():
        j = corner(x, y, z)
        check(0 <= i < 3 and not j & (1 << i), "link")
        data[8 + 8 * i + j] = v
        residual[j] += v
        residual[j + (1 << i)] -= v
    check(not any(residual), "continuity")
    check(max(map(abs, data)) <= LIMIT, "packet range")
    return data


def green(n: int) -> Any:
    """Neighbour-only damped wave solve of -ΔG=δ−DC, centred at h,h,h."""
    import numpy as np

    verify()
    check(n in (16, 96, 144), "volume")
    h = n // 2
    scale = 1 << 50
    p = np.zeros((n, n, n), dtype=np.int64)
    old = p.copy()
    for _ in range(8 * n):
        lap = -6 * p - md.nearest(scale, n**3)
        for axis in range(3):
            lap += np.roll(p, 1, axis)
            lap += np.roll(p, -1, axis)
        lap[h, h, h] += scale
        change = (4 * (n - 6)) * (p - old) + n * lap
        old, p = p, p + (change + 2 * n) // (4 * n)
        check(p.max() <= scale and p.min() >= -scale, "relaxation range")
    return (p + (1 << 18)) >> 19


def curl(v: Any, forward: bool) -> Any:
    import numpy as np

    def diff(i: int, a: int) -> Any:
        if forward:
            return np.roll(v[i], -1, 2 - a) - v[i]
        return v[i] - np.roll(v[i], 1, 2 - a)

    return np.stack([diff((i + 2) % 3, (i + 1) % 3) - diff((i + 1) % 3, (i + 2) % 3) for i in range(3)])


def vector_potential(g: Any, src: list[int]) -> Any:
    """Sum translated Green templates of the twelve local links. Integer Q31."""
    import numpy as np

    a = np.zeros((3, *g.shape), dtype=np.int64)
    for k, q in enumerate(src):
        if not q:
            continue
        i, u = divmod(k, 8)
        check(not (u & (1 << i)) and abs(q) < (1 << 57), "source")
        t = np.roll(g, (u >> 2, (u >> 1) & 1, u & 1), axis=(0, 1, 2))
        high, low = divmod(q, 1 << 26)
        a[i] += (t * high + ((t * low) >> 26) + 16) >> 5
    return a


SOURCE = [ce.R * 6 // 28 if k in (0, 2, 4, 6) else 0 for k in range(24)]


def electrostatic(g: Any, src: list[int]) -> Any:
    """S−curl− curl+ G S plus the fixed genesis DC offset."""
    n = len(g)
    h = n // 2
    e = -curl(curl(vector_potential(g, src), True), False)
    e[0] -= md.nearest(sum(SOURCE), n**3)
    for k, q in enumerate(src):
        i, u = divmod(k, 8)
        e[i, h + (u >> 2), h + ((u >> 1) & 1), h + (u & 1)] += q
    return e


def comoving(g: Any, f: md.State) -> Any:
    """Use the mean current of two opposite, force-free one-tick probes."""

    def probe(sign: int) -> list[int]:
        def drift(pos: Vec, p: Vec) -> Vec:
            dx, dy, dz = (sign * md.nearest(v, ce.P_SCALE * md.MASS[0]) for v in p)
            return pos[0] + dx, pos[1] + dy, pos[2] + dz

        x = tuple(drift(pos, p) for pos, p in zip(f.x, f.p, strict=True))
        other = md.State(f.box, f.species, x, f.p)
        return packet(f, other, law.current(f, other, LABELS))[8:]

    j = [md.nearest(a - b, 2) for a, b in zip(probe(1), probe(-1), strict=True)]
    return curl(vector_potential(g, j), True)


class Sample(NamedTuple):
    h: int
    p: Vec
    curl_max: int


def read(lib: ct.CDLL, a: Any, data: list[int]) -> Sample:
    """Direct staggered energy, P_field/C and simultaneous divergence scan."""
    import numpy as np

    n = len(a[0])
    check(a.flags.c_contiguous and a.dtype == np.int64 and a.shape == (6, n, n, n), "layout")
    check(a.min() >= -LIMIT and a.max() <= LIMIT and len(data) == 32, "direct range")
    ptr = ct.c_void_p(a.ctypes.data)
    buf = (ct.c_int64 * 62)()
    rc = lib.update_xyz(n, ptr, ptr, (ct.c_int64 * 32)(*data), 0, buf)
    check(rc == 0, f"Gauss or div B {rc}")
    raw = bytes(buf)
    w = [int.from_bytes(raw[i : i + 16], "little", signed=True) for i in range(0, len(raw), 16)]

    def value(i: int) -> int:
        return (w[i] << 64) + w[i + 15]

    return Sample(value(0), (value(5), value(6), value(7)), w[30])


def advance(lib: ct.CDLL, a: Any, start: Any, data: list[int]) -> tuple[int, int, Vec]:
    buf = (ct.c_int64 * 12)()
    rc = lib.compact(
        len(a[0]), ct.c_void_p(a.ctypes.data), ct.c_void_p(start.ctypes.data), (ct.c_int64 * 32)(*data), buf
    )
    check(rc == 0, f"compact range/Gauss/div B {rc}")
    b = bytes(buf)
    w = [int.from_bytes(b[i : i + 16], "little", signed=True) for i in range(0, len(b), 16)]
    return w[0], w[1], (w[2], w[3], w[4])


def move(f: md.State, a: Any) -> tuple[md.State, F, F, ce.Vectors]:
    """Provisional update only on the gather stencil, then the accepted flight."""

    def sample(i: int, x: int, y: int, z: int) -> int:
        return int(a[i, z, y, x])

    base = law.gather(f, LABELS, sample)
    trial = law.subcycle(f, base)[0]
    links = law.current(f, trial, LABELS)
    packet(f, trial, links)

    def shifted(p: Vec, axis: int, sign: int) -> Vec:
        x, y, z = p
        return x + sign * (axis == 0), y + sign * (axis == 1), z + sign * (axis == 2)

    def face(i: int, p: Vec) -> int:
        j, k = (i + 1) % 3, (i + 2) % 3

        def diff(b: int, d: int) -> int:
            return md.nearest(sample(b, *shifted(p, d, 1)), 4) - md.nearest(sample(b, *p), 4)

        return sample(3 + i, *p) + diff(j, k) - diff(k, j)

    def forecast(i: int, x: int, y: int, z: int) -> int:
        p = (x, y, z)
        j, k = (i + 1) % 3, (i + 2) % 3
        de = face(k, p) - face(k, shifted(p, j, -1)) - face(j, p) + face(j, shifted(p, k, -1))
        return sample(i, *p) + de - links.get((i, x, y, z), 0)

    kick = law.corrected(base, law.gather(f, LABELS, forecast))
    nxt, we, wm = law.subcycle(f, kick)
    return nxt, we, wm, kick


def kinetic(f: md.State) -> F:
    return ce._products(f, f.p, f.p) / ce.P_SCALE**2


def rounded_root(x: F) -> int:
    i = math.isqrt(int(x))
    return i + int(4 * x > (2 * i + 1) ** 2)


def launch(lib: ct.CDLL, g: Any, static: Any, u: int, seed: int, q: F) -> tuple[md.State, Any, Sample]:
    import numpy as np

    n = len(g)
    target = F(u, 10**6)
    y, z, d = SEEDS[seed]
    transverse = DEN * target * (q * PRED[u] / (6 * d)) ** 2
    py, pz = rounded_root(transverse * y**2), rounded_root(transverse * z**2)
    a = np.zeros((6, n, n, n), dtype=np.int64)
    a[:3] = static
    data = packet(frame(n, ZERO), None, {})
    initial = read(lib, a, data)
    for _ in range(8):
        rem = DEN * (target + HINF - initial.h * law.UNIT) - py**2 - pz**2
        check(rem > 0, "infeasible launch")
        f = frame(n, (rounded_root(rem), -py, -pz))
        a[3:] = comoving(g, f)
        initial = read(lib, a, data)
        if abs(kinetic(f) + initial.h * law.UNIT - HINF - target) <= F(1, 10**9):
            check(initial.curl_max * 10**6 < ce.R, "initial curl")
            return f, a, initial
    raise ValueError("launch tolerance")


def differential(lib: ct.CDLL) -> None:
    n = 16
    g = green(n)
    f, start, header = launch(lib, g, electrostatic(g, SOURCE), 64, 5801, F(1, 3))
    a = start.copy()
    em = EMState3D.vacuum(n, n, n, RULESET_EDGE_CURL_3D)
    for grid, v in zip(em.grids()[:6], a, strict=True):
        grid[:] = v.tolist()
    em.pos, em.neg = law.deposit(f, LABELS)
    state = law.State(f, LABELS, em, BAND, steps=32, ruleset=law.EDGE_CURL)
    for _ in range(6):
        nxt, we, wm, kick = move(f, a)
        data = packet(f, nxt, law.current(f, nxt, LABELS))
        r, w, dp = advance(lib, a, start, data)
        old = state
        state, work = old.step()
        after = read(lib, a, packet(nxt, None, {}))
        check(
            state.frame == nxt
            and tuple(a.tolist()) == state.em.grids()[:6]
            and work == ce.Work(we, wm, w * law.UNIT, r * law.UNIT)
            and after.h == header.h + r - w
            and after.h * law.UNIT == state.energy.field
            and all(
                after.p[i] == header.p[i] + dp[i]
                and state.support[i] - old.support[i] == -ce.IMPULSE * dp[i] - ce.SCALE * sum(k[i] for k in kick)
                for i in range(3)
            ),
            "scalar comparison",
        )
        f, header = nxt, after
    for i in (0, 3):
        a[i, 0, 0, 0] += 1
        try:
            read(lib, a, packet(f, None, {}))
        except ValueError as err:
            check(str(err).endswith(" 2" if i == 0 else " 16"), "negative control")
        else:
            raise AssertionError("missed divergence fault")
        a[i, 0, 0, 0] -= 1
    print("scalar differential and both negative controls", state.root(), flush=True)


def flight(lib: ct.CDLL, g: Any, static: Any, u: int, seed: int, q: F) -> dict[str, Any]:
    """One closed trajectory. Evaluate the wave diagnostic after the last step."""
    verify()
    n = len(g)
    f, start, header = launch(lib, g, static, u, seed, q)
    a = start.copy()
    h, p = header.h, list(header.p)
    support = [0, 0, 0]
    src = SOURCE.copy()
    k0, p0 = kinetic(f), f.p[0]
    h0 = k0 + h * law.UNIT
    peak = we = wm = F()
    rounding = work = 0
    min2 = (6 * md.Q) ** 2
    closest = first_bond = -1
    extent = [0, 0, 0]
    digest = hashlib.sha256()
    for t in range(721):
        check(t == f.tick, "clock")
        d = [y - x for x, y in zip(*f.x, strict=True)]
        for i in range(3):
            extent[i] = max(extent[i], abs(d[i] - (0 if i else 6 * md.Q)))
        r2 = sum(x * x for x in d)
        if r2 < min2:
            closest, min2 = t, r2
        surface = f.forces()
        if first_bond < 0 and surface.bonds:
            first_bond = t
        kin, pot = kinetic(f), F(surface.potential, md.U)
        drift = h * law.UNIT + kin + pot - h0
        peak = max(peak, abs(drift))
        check(kin == k0 + we + wm and h == header.h + rounding - work, "work")
        check(drift == (rounding - work) * law.UNIT + we + wm + pot and peak <= BAND, "energy")
        check(
            all(
                ce.SCALE * v + ce.P_SCALE * (support[i] + ce.IMPULSE * (p[i] - header.p[i])) == 0
                for i, v in enumerate(f.momentum())
            ),
            "momentum",
        )
        if not t or t % 64 == 0 or t == 720 or r2 >= (6 * md.Q) ** 2:
            ref = read(lib, a, packet(f, None, {}))
            check(ref.h == h and ref.p == tuple(p), "direct field reduction")
        digest.update(f"{t} {f.x} {f.p} {h} {p} {support} {we} {wm} {work} {rounding} {pot}\n".encode())
        if t == 720 or (t and r2 >= (6 * md.Q) ** 2):
            break
        nxt, je, jm, kick = move(f, a)
        data = packet(f, nxt, law.current(f, nxt, LABELS))
        dr, dw, dp = advance(lib, a, start, data)
        for i in range(3):
            p[i] += dp[i]
            support[i] -= ce.IMPULSE * dp[i] + ce.SCALE * sum(k[i] for k in kick)
        h += dr - dw
        we += je
        wm += jm
        rounding += dr
        work += dw
        src = [s - j for s, j in zip(src, data[8:], strict=True)]
        f = nxt

    # At launch E and B equal their dressing exactly. The terminal
    # divergence-free remainder has its own staggered field norm.
    start[:3] = electrostatic(g, src)
    start[3:] = comoving(g, f)
    a -= start
    wave = read(lib, a, [0] * 32).h
    if n == 144:
        # Additional diagnostic only. The staggered quadratic form is not
        # additive for an arbitrary split into dressing and free waves.
        dressing = read(lib, start, packet(f, None, {})).h
        cross = h - dressing - wave
        print(
            "partition n u q dressing_units cross_units cross_ueV",
            n,
            u,
            q,
            dressing,
            cross,
            float(cross * law.UNIT * 10**6),
            flush=True,
        )
    check(wave >= 0 and closest > 0, "wave norm or entry")
    radiation = wave * law.UNIT
    excess = h0 - HINF
    call = "C" if radiation > F(u, 10**6) else "S"
    adjusted = "C" if radiation > excess + drift else "S"
    if r2 < (6 * md.Q) ** 2:
        call = adjusted = "?"
    return dict(
        n=n,
        ueV=u,
        seed=seed,
        q=str(q),
        rho_A=str(q * PRED[u]),
        call=call,
        adjusted=adjusted,
        end=t,
        closest=closest,
        rmin2=min2,
        rmin_A=f"{math.sqrt(min2) / md.Q:.9f}",
        bond=first_bond,
        excursion_Q=",".join(map(str, extent)),
        P64=",".join(map(str, p0)),
        loss_ueV=f"{float(radiation * 10**6):.9f}",
        drift_ueV=f"{float(drift * 10**6):.9f}",
        peak_ueV=f"{float(peak * 10**6):.9f}",
        excess_eV=str(excess),
        Hf0_units=header.h,
        K0_eV=str(k0),
        Hf_units=h,
        K_eV=str(kin),
        V_eV=str(pot),
        We_eV=str(we),
        Wm_eV=str(wm),
        W_units=work,
        L_units=rounding,
        D_units=wave,
        drift_eV=str(drift),
        peak_eV=str(peak),
        divB_max=0,
        trace=digest.hexdigest(),
    )


def refinements(labels: dict[F, str]) -> list[F]:
    """One midpoint per current transition, with the registered open-grid fallback."""
    qs = sorted(labels)
    changes = [(lo + hi) / 2 for lo, hi in itertools.pairwise(qs) if {labels[lo], labels[hi]} == {"C", "S"}]
    if changes or "?" in labels.values():
        return changes
    if labels[qs[0]] == "S":
        return [(qs[0] + qs[1]) / 2]
    return [(qs[-2] + qs[-1]) / 2]


def get_key(u: int, seed: int, q: F) -> tuple[int, int, F]:
    return u, seed if q else 5801, q


def show(row: dict[str, Any]) -> None:
    print(*(row[k] for k in "n ueV seed q call adjusted end rmin_A loss_ueV drift_ueV peak_ueV".split()), flush=True)


def run_grid(folder: Path, u: int) -> list[dict[str, Any]]:
    import numpy as np

    verify()
    g = np.load(folder / "g96.npy", mmap_mode="r")
    lib = ct.CDLL(str((folder / "m.so").resolve()))
    static = electrostatic(g, SOURCE)
    rows: dict[tuple[int, int, F], dict[str, Any]] = {}
    for seed in SEEDS:
        labels: dict[F, str] = {}
        points = GRID
        for _ in range(5):
            for q in points:
                key = get_key(u, seed, q)
                if key not in rows:
                    row = flight(lib, g, static, u, seed, q)
                    rows[key] = row
                    show(row)
                    with (folder / f"primary-{u}.jsonl").open("a") as out:
                        print(json.dumps(row), file=out)
                labels[q] = rows[key]["call"]
            points = refinements(labels)
    return list(rows.values())


def by_seed(rows: list[dict[str, Any]], u: int, seed: int, field: str = "call") -> dict[F, str]:
    return {
        F(row["q"]): row[field]
        for row in rows
        if row["n"] == 96 and row["ueV"] == u and (row["seed"] == seed or row["q"] == "0")
    }


def volume(folder: Path, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    import numpy as np

    verify()
    g = np.load(folder / "g144.npy", mmap_mode="r")
    static = electrostatic(g, SOURCE)
    lib = ct.CDLL(str((folder / "m.so").resolve()))
    result: list[dict[str, Any]] = []
    for u in PRED:
        for q in bracket(by_seed(rows, u, 5801)) or (F(0), F(1)):
            row = flight(lib, g, static, u, 5801, q)
            result.append(row)
            show(row)
            with (folder / "volume.jsonl").open("a") as out:
                print(json.dumps(row), file=out)
    return result


def validate_grid(rows: list[dict[str, Any]]) -> None:
    required: set[tuple[int, int, int, F]] = set()
    for u, seed in itertools.product(PRED, SEEDS):
        labels = by_seed(rows, u, seed)
        subset: dict[F, str] = {}
        points = GRID
        for _ in range(5):
            for q in points:
                required.add((96, *get_key(u, seed, q)))
                subset[q] = labels[q]
            points = refinements(subset)
        if seed == 5801:
            for q in bracket(labels) or (F(0), F(1)):
                required.add((144, u, seed, q))
    seen = {(row["n"], row["ueV"], row["seed"], F(row["q"])) for row in rows}
    check(len(seen) == len(rows) and seen == required, "coverage")


def score(rows: list[dict[str, Any]], field: str = "call") -> bool:
    bounds: list[tuple[float, float]] = []
    ok = True
    for u in PRED:
        pairs: list[tuple[F, F]] = []
        for seed in SEEDS:
            labels = by_seed(rows, u, seed, field)
            pair = bracket(labels)
            print(field, u, seed, " ".join(f"{q}:{labels[q]}" for q in sorted(labels)), pair)
            if pair is not None:
                pairs.append(pair)
        if len(pairs) != len(SEEDS):
            ok = False
            continue
        lo = min(pair[0] for pair in pairs)
        hi = max(pair[1] for pair in pairs)
        within = F(2, 3) <= lo and hi <= F(3, 2)
        ok &= within
        bounds.append((float(PRED[u] * lo), float(PRED[u] * hi)))
        print("envelope", u, bounds[-1], "factor", float(max(hi, 1 / lo)), "within", within)
    print("all brackets", ok)
    if len(bounds) != len(PRED):
        print("slope unavailable")
        return False
    target = slope([prediction(u / 1e6) for u in PRED])
    fit = slope([math.sqrt(a * b) for a, b in bounds])
    slopes = [slope(list(r)) for r in itertools.product(*bounds)]
    passes = abs(fit - target) <= abs(target) / 4
    print("slope", fit, "range", min(slopes), max(slopes), "target", target, "within", passes)
    return ok and passes


def report(rows: list[dict[str, Any]], output: Path) -> None:
    verify()
    validate_grid(rows)
    rows.sort(key=lambda a: (a["n"], a["ueV"], a["seed"], F(a["q"])))
    with output.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print("summary sha256", hashlib.sha256(output.read_bytes()).hexdigest())
    print("trajectories", len(rows), "ticks", sum(a["end"] for a in rows))
    passed = score(rows)
    print("drift sensitivity")
    score(rows, "adjusted")
    print("RM-58", "PASS" if passed else "FAIL")


def main() -> None:
    import numpy as np

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("2027-01-02_rm58_summary.tsv"))
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    verify()
    print("registration", REG, flush=True)
    for u, rho in PRED.items():
        b = prediction(u / 10**6)
        check(math.isclose(b, float(rho), abs_tol=1e-9, rel_tol=0), "prediction")
        print("forecast", u, b, math.pi * b**2, flush=True)
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)
        lib = path / "m.so"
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
                str(ROOT / "experiments/rm50_mesh.cpp"),
                "-o",
                str(lib),
            ],
            check=True,
        )
        differential(ct.CDLL(str(lib)))
        np.save(path / "g96.npy", green(96))
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            groups = [pool.submit(run_grid, path, u) for u in PRED]
            rows = [row for job in groups for row in job.result()]
        np.save(path / "g144.npy", green(144))
        rows.extend(volume(path, rows))
        report(rows, args.out)


if __name__ == "__main__":
    main()
