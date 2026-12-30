"""RM-23. Compile experiments/zeldovich.cpp as experiments/_air.so (see run note)."""

from __future__ import annotations

import argparse
import csv
import ctypes as ct
import hashlib
import math
import multiprocessing as mp
from collections import Counter
from collections.abc import Sequence
from functools import cache
from pathlib import Path
from typing import Any

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as air

PIN = "aec9259a206a9cf6d8be761be16fbadbae5c01650d4c0ed5ba546c089de65b81"
PREFIX = Path("runs/2026-12-30_rm23")
COUNTS = {6: 90000, 7: 30000}
PROPOSAL = {6: 10500, 7: 2500}
TEMPS = (2000, 2500, 3000)
WAIT, LIMIT = math.ceil(200 / qct.DT), math.floor(300 / qct.DT)
RAW = "case index b E K gap ticks fate contact seen started pair dE root".split()
Row = tuple[int | float | str, ...]


def save(path: Path, header: list[str], rows: list[Row]) -> None:
    with path.open("x", encoding="ascii", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)
    print(path, hashlib.sha256(path.read_bytes()).hexdigest())
    print(path.read_text(), end="")


def statics(prefix: Path) -> None:
    rows: list[Row] = []
    for name, sp, re, freq, d0, zero in (
        ("N2", (2, 2), 1.097685, 2358.57, 78691.09, 1175.7037175),
        ("NO", (2, 1), 1.15077, 1904.204, 52396.92, 948.58325),
    ):

        def energy(r: int, species: tuple[int, int] = sp) -> int:
            frame = air.Frame(16 * b.Q, species, (b.ZERO, (r, 0, 0)), (b.ZERO, b.ZERO))
            return frame.forces().potential

        lo, hi = round(0.8 * b.Q), round(1.4 * b.Q)
        while hi - lo > 4096:
            a, c = lo + (hi - lo) // 3, hi - (hi - lo) // 3
            if energy(a) <= energy(c):
                hi = c
            else:
                lo = a
        radii = range(lo, hi + 1, 8)
        best = min(map(energy, radii))
        minima = [v for v in radii if energy(v) == best]
        r = (minima[0] + minima[-1]) // 2
        de = (energy(3 * b.Q) - best) / b.U
        m, n = (air.MASS[e] for e in sp)
        mu = m * n / (1024 * (m + n))

        def harmonic(h: int, center: int = r, reduced: float = mu) -> float:
            k = (energy(center + h) + energy(center - h) - 2 * energy(center)) / b.U / (h / b.Q) ** 2
            return math.sqrt(k / (qct.AMU * reduced)) * 1e15 / (math.tau * 2.99792458e10)

        ev = 100 * 6.62607015e-34 * 299792458 / 1.602176634e-19
        for label, measured, reference in (
            ("re_A", r / b.Q, re),
            ("De_eV", de, (d0 + zero) * ev),
            ("D0_proxy_eV", de - zero * ev, d0 * ev),
            ("omega_cm-1", harmonic(round(0.0005 * b.Q)), freq),
            ("omega_check_cm-1", harmonic(round(0.001 * b.Q)), freq),
        ):
            rows.append((name, label, measured, reference, 100 * (measured / reference - 1)))
    save(Path(f"{prefix}_statics.tsv"), "species quantity model reference signed_pct".split(), rows)


def check_pin() -> None:
    if hashlib.sha256(Path(f"{PREFIX}_REGISTRATION.md").read_bytes()).hexdigest() != PIN:
        raise ValueError("RM-23 registration mismatch")


def launch(case: int, i: int) -> tuple[air.Frame, float, float, float, float]:
    if case not in COUNTS or not 0 <= i < COUNTS[case]:
        raise ValueError("index")
    return qct.sample_air(case, PROPOSAL[case], 23020261230 * 10000000 + case * 1000000 + i)


@cache
def _library() -> Any:
    fn = ct.CDLL(str(Path(__file__).resolve().with_name("_air.so"))).integrate
    ptr = ct.POINTER(ct.c_int64)
    fn.argtypes = [ct.c_int, ptr, ptr, ptr, ptr, ct.c_int, ct.c_int, ct.c_int, ptr]
    fn.restype = ct.c_int
    return fn


@cache
def _knots(kind: int) -> Any:
    flat = [v for row in air.table(kind) for v in row]
    if len(flat) != 1604 or any(abs(v) >= 2**56 for v in flat):
        raise ValueError("native table")
    return (ct.c_int64 * len(flat))(*flat)


def native(case: int, frame: air.Frame, mode: int = 0) -> tuple[tuple[int, ...], air.Frame]:
    if (
        type(case) is not int
        or case not in COUNTS
        or type(frame) is not air.Frame
        or frame.species != qct.AIR_SPECIES[case]
        or frame.box != qct.BOX
        or type(mode) is not int
        or not -1 <= mode <= 500000
        or frame.momentum() != b.ZERO
    ):
        raise ValueError("native input")
    x, p = ((ct.c_int64 * 9)(*(v for row in data for v in row)) for data in (frame.x, frame.p))
    out = (ct.c_int64 * 6)()
    err = _library()(case, x, p, _knots(4), _knots(5 if case == 6 else 2), mode, LIMIT, WAIT, out)
    if err:
        raise ArithmeticError(f"native error {err}")
    pos, mom = (tuple((v[k], v[k + 1], v[k + 2]) for k in (0, 3, 6)) for v in (x, p))
    end = air.Frame(frame.box, frame.species, pos, mom, frame.tick + out[0])
    if end.momentum() != frame.momentum():
        raise ArithmeticError("momentum")
    return tuple(out), end


def one(key: tuple[int, int]) -> Row:
    c, i = key
    frame, impact, E, K, gap = launch(c, i)
    obs, end = native(c, frame)
    return c, i, impact, E, K, gap, *obs, float(end.energy() - frame.energy()), frame.root()


def campaign(path: Path, workers: int) -> None:
    keys = [(c, i) for c in COUNTS for i in range(COUNTS[c])]
    for kind in (2, 4, 5):
        _knots(kind)
    _library()
    digest = hashlib.sha256()
    with path.open("x", encoding="ascii", newline="") as f, mp.get_context("fork").Pool(workers) as pool:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(RAW)
        for n, row in enumerate(pool.imap(one, keys, chunksize=64), 1):
            out.writerow(row)
            digest.update(f"{row[0]} {row[1]} {row[-1]}\n".encode("ascii"))
            if n % 10000 == 0:
                f.flush()
                print(n, "completed", flush=True)
    print("starts", digest.hexdigest())
    print("raw", path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest())


def reference(c: int, temp: int) -> float:
    if c not in COUNTS or temp not in TEMPS:
        raise ValueError("reference range")
    return 3e-10 * math.exp(-38400 / temp) if c == 6 else 9.7e-15 * temp**1.01 * math.exp(-3120 / temp)


def weights(tp: int, t: int, gap: float, kinetic: float) -> tuple[float, float]:
    delta = (1 / t - 1 / tp) / qct.KB
    return math.exp(-gap * delta), (tp / t) ** 3.5 * math.exp(-kinetic * delta)


def activation(rates: list[float]) -> float | None:
    if len(rates) != 3 or any(not math.isfinite(k) or k <= 0 for k in rates):
        return None
    x = [1 / t for t in TEMPS]
    dx = [v - sum(x) / 3 for v in x]
    return -sum(d * math.log(y) for d, y in zip(dx, rates, strict=True)) / sum(d * d for d in dx)


def passes(a: float, d: float, slope: float | None) -> bool:
    return 1 / 3 <= a <= 3 and 1 / 3 <= d <= 3 and slope is not None and abs(slope - 38400) <= 5760


def jackknife(values: Sequence[float | None]) -> float | None:
    a = [v for v in values if v is not None]
    if len(a) != 30:
        return None
    mean = math.fsum(a) / 30
    return math.sqrt(29 / 30 * math.fsum((x - mean) ** 2 for x in a))


def read(path: Path) -> dict[int, list[dict[str, str]]]:
    raw: dict[int, list[dict[str, str]]] = {c: [] for c in COUNTS}
    with path.open(encoding="ascii") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != RAW:
            raise ValueError("header")
        for c, n in COUNTS.items():
            for i in range(n):
                r = next(reader, None)
                if r is None or None in r or (int(r["case"]), int(r["index"])) != (c, i):
                    raise ValueError("trajectory key")
                if len(bytes.fromhex(r["root"])) != 32 or not all(
                    math.isfinite(float(r[k])) for k in ("b", "E", "K", "gap", "dE")
                ):
                    raise ValueError("corrupt trajectory")
                t, fate, contact, seen, started, pair = (int(r[k]) for k in RAW[6:12])
                if (
                    not 0 <= float(r["b"]) <= 3
                    or min(float(r[k]) for k in ("E", "K", "gap")) < 0
                    or fate not in range(4)
                    or not -1 <= contact <= t
                    or seen not in (0, 1)
                    or started not in (0, 1)
                    or started > seen
                    or pair not in (0, 1, 2)
                    or not 0 <= t <= 10 * LIMIT + LIMIT + WAIT
                    or (
                        fate == 1
                        and (contact < 0 or not started or not pair or not WAIT <= t - contact <= LIMIT + WAIT)
                    )
                    or (fate == 2 and (contact < 0 or not LIMIT <= t - contact <= LIMIT + WAIT))
                    or (fate == 3 and (contact != -1 or t != 10 * LIMIT))
                ):
                    raise ValueError("outcome")
                raw[c].append(r)
        if next(reader, None) is not None:
            raise ValueError("trailing row")
    return raw


def score(path: Path, prefix: Path) -> None:
    raw = read(path)
    rates: list[Row] = []
    fates: list[Row] = []
    ratios: list[float] = []
    slope = slope_se = None
    for c, data in raw.items():
        counts = Counter(int(r["fate"]) for r in data)
        outer = [r for r in data if float(r["b"]) >= 2.7]
        hits = [r for r in data if int(r["fate"]) == 1]
        fates.append(
            (
                c,
                len(data),
                *(counts[i] for i in range(4)),
                sum(int(r["contact"]) >= 0 for r in data),
                sum(int(r["seen"]) for r in data),
                sum(int(r["started"]) for r in data),
                sum(int(r["pair"]) == 1 for r in hits),
                len(outer),
                sum(int(r["contact"]) >= 0 for r in outer),
                sum(int(r["fate"]) == 1 for r in outer),
                sum(int(r["ticks"]) for r in data),
                max(abs(float(r["dE"])) for r in data),
                min((float(r["E"]) + float(r["K"]) + float(r["gap"]) - 1e-6 for r in hits), default="NA"),
                math.fsum((float(r["b"]) / 3) ** 2 for r in data) / len(data),
                *(math.fsum(float(r[k]) for r in data) / (len(data) * qct.KB * PROPOSAL[c]) for k in ("E", "K")),
            )
        )
        models: list[float] = []
        leave: list[list[float]] = [[] for _ in range(30)]
        for t in TEMPS:
            area_speed = (
                math.pi * qct.AIR_RADIUS**2 * 1e-9 * math.sqrt(8 * qct.KB * t / (math.pi * qct.AMU * qct.air_mu(c)))
            )
            den: list[float] = []
            success: list[float] = []
            total: list[float] = []
            unresolved: list[float] = []
            for row in data:
                h, g = weights(PROPOSAL[c], t, float(row["gap"]), float(row["E"]) + float(row["K"]))
                den.append(h)
                total.append(h * g)
                success.append(h * g if int(row["fate"]) == 1 else 0.0)
                if int(row["fate"]) in (2, 3):
                    unresolved.append(h * g)
            norm, y = math.fsum(den), math.fsum(success)
            rate = area_speed * y / norm
            models.append(rate)
            for j in range(30):
                leave[j].append(area_speed * max(0.0, y - math.fsum(success[j::30])) / (norm - math.fsum(den[j::30])))
            se = jackknife([s[-1] for s in leave])
            ref = reference(c, t)
            ess = y * y / math.fsum(v * v for v in success) if y else 0.0
            rates.append(
                (
                    c,
                    t,
                    PROPOSAL[c],
                    len(data),
                    len(hits),
                    y / norm,
                    rate,
                    se if se is not None else "NA",
                    ref,
                    rate / ref,
                    math.fsum(total) / norm,
                    ess,
                    max(success) / y if y else "NA",
                    rate + area_speed * math.fsum(unresolved) / norm,
                )
            )
            if t == 2500:
                ratios.append(rate / ref)
        if c == 6:
            slope = activation(models)
            slope_se = jackknife([activation(group) for group in leave])
    save(
        Path(f"{prefix}_fates.tsv"),
        (
            "case n escaped retained unresolved guard contact seen started retained_01 outer outer_contact "
            "outer_hits ticks max_abs_dE min_hit_energy mean_b2_frac mean_E_kT mean_K_kT"
        ).split(),
        fates,
    )
    save(
        Path(f"{prefix}_rates.tsv"),
        "case T proposal n proposal_hits p k se ref ratio mass_check ess_hit largest_share k_all_timeouts".split(),
        rates,
    )
    save(
        Path(f"{prefix}_gate.tsv"),
        "ratio6 ratio7 Ea_over_R_K se_K reference_K relative_error verdict".split(),
        [
            (
                *ratios,
                slope if slope is not None else "NA",
                slope_se if slope_se is not None else "NA",
                38400,
                abs(slope / 38400 - 1) if slope is not None else "NA",
                "PASS" if passes(ratios[0], ratios[1], slope) else "FAIL",
            )
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("statics", "run", "score"))
    parser.add_argument("--raw", type=Path, default=Path("rm23.tsv"))
    parser.add_argument("--prefix", type=Path, default=PREFIX)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    check_pin()
    if args.mode == "statics":
        statics(args.prefix)
    elif args.mode == "run":
        campaign(args.raw, args.workers)
    else:
        score(args.raw, args.prefix)
