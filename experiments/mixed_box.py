"""RM-36 and RM-36b. See runs/2026-12-31_rm36.md and runs/2026-12-31_rm36b.md."""

from __future__ import annotations

import argparse
import csv
import ctypes as ct
import json
import math
import random
import sys
import time
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from functools import cache
from hashlib import blake2b, sha256
from itertools import product
from math import isqrt, lcm
from pathlib import Path
from typing import Any

from simtheory import mixed_reference as ref, mixed_paths as paths, qct
from simtheory.contracts import heat_bath, reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    DT_FS,
    MIXED_CHEMISTRY,
    carbon,
    coordination,
    hoco_path,
    hoco_saddle,
    mixed,
    screened_oxidation as so,
    transfer,
    zeldovich_surfaces,
)

REG = "1673efefd3cad27ba179be4000a3701b400073f725f555a6c23a47d932258613"
ROOT = Path(__file__).resolve().parents[1]
REG_FILE = ROOT / "runs/2026-12-31_rm36_REGISTRATION.md"
INITIAL = {"H2": 22, "O2": 24, "CO": 24, "N2": 8, "OH": 23, "N": 16, "O": 8}
POINTS = (262144, 524288, 786432)
SIDE, PERIOD, TEMP = 18, 2048, 2000
Q, MASS, DEN = b.Q, carbon.MASS, carbon.DEN
BASE = lcm(*MASS)
FAC = tuple(BASE // m for m in MASS)
SYMBOLS = "HONC"
BATH = heat_bath.SpeciesRadialLaw(361232, PERIOD, TEMP, TEMP)
FRESH = "1c0f87f3ea33bc60ae3f1c2035503fd8b47b96e377e14f2394d37b0248906cd5"
EARLY = (32768, 65536, 131072, 196608)
NEW_BATH = heat_bath.SpeciesRadialLaw(362232, PERIOD, TEMP, TEMP)
V = tuple[int, int, int]
L, I, P = ct.c_int64, ct.c_int, ct.c_void_p
LP = ct.POINTER(L)
FALLBACK = ct.CFUNCTYPE(I, LP, LP, P)


def check(ok: bool, message: str) -> None:
    if not ok:
        raise ArithmeticError(message)


def canonical(data: object) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def write_table(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf8", newline="") as out:
        writer = csv.DictWriter(out, list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def prepare(*, fresh: bool = False, screened: bool = False) -> mixed.Frame:
    rng = random.Random(362231 if fresh else 361231)
    box = SIDE * Q
    coord = [b.nearest((2 * i + 1) * box, 10) for i in range(5)]
    centers = list(product(coord, repeat=3))
    rng.shuffle(centers)
    x: list[V] = []
    sp: list[int] = []

    def dist(a: V, z: V) -> int:
        return sum(((i - j + box // 2) % box - box // 2) ** 2 for i, j in zip(a, z, strict=True))

    for name, count in INITIAL.items():
        pair = [SYMBOLS.index(c) for c in name if not c.isdigit()]
        if name.endswith("2"):
            pair *= 2
        for _ in range(count):
            center = centers.pop()
            sites: list[V] = [sub.vector(*center)]
            if len(pair) == 2:
                re = Fraction(carbon.PARAM[carbon.KINDS[pair[0]][pair[1]]][1])
                for _attempt in range(10000):
                    axis = sub.vector(*(rng.randint(-Q, Q) for _ in range(3)))
                    sq = b.dot(axis, axis)
                    if not 0 < sq <= Q * Q:
                        continue
                    d = [b.nearest(v * re.numerator * Q, 2 * re.denominator * isqrt(sq)) for v in axis]
                    sites = [sub.vector(*((center[k] + s * d[k]) % box for k in range(3))) for s in (-1, 1)]
                    if all(dist(a, z) > hoco_saddle.HALO**2 for a in sites for z in x):
                        break
                else:
                    raise ArithmeticError("placement")
            sp.extend(pair)
            x.extend(sites)
    check(not centers and len(sp) == 226, "inventory")
    cls = so.ScreenedFrame if screened else mixed.Frame
    return cls(box, tuple(sp), tuple(x), (b.ZERO,) * len(sp), seed=362233 if fresh else 361233, temperature=TEMP)


def census(f: mixed.Frame, ev: b.Evaluation) -> dict[str, int]:
    # Isolated connected components. A water chain centered at H is not water.
    neighbors: list[set[int]] = [set() for _ in f.species]
    for i, j in ev.bonds:
        neighbors[i].add(j)
        neighbors[j].add(i)
    counts = dict.fromkeys((*ref.SPECIES, "C", "other_atoms"), 0)
    singles = {
        (0,): "H",
        (1,): "O",
        (2,): "N",
        (3,): "C",
        (0, 0): "H2",
        (1, 1): "O2",
        (2, 2): "N2",
        (0, 1): "OH",
        (1, 2): "NO",
        (1, 3): "CO",
    }
    seen: set[int] = set()
    for i in range(len(f.species)):
        if i in seen:
            continue
        part: set[int] = set()
        stack = [i]
        while stack:
            a = stack.pop()
            if a not in part:
                part.add(a)
                stack.extend(neighbors[a] - part)
        seen.update(part)
        group = tuple(sorted(f.species[j] for j in part))
        name = singles.get(group)
        if group in ((0, 0, 1), (1, 1, 3), (0, 1, 1)):
            center = 3 if 3 in group else 1
            if any(f.species[j] == center and len(neighbors[j]) == 2 for j in part):
                name = {(0, 0, 1): "H2O", (1, 1, 3): "CO2", (0, 1, 1): "HO2"}[group]
        if name is None:
            counts["other_atoms"] += len(part)
        else:
            counts[name] += 1
    return counts


def energy(f: mixed.Frame, ev: b.Evaluation) -> int:
    return 1024 * BASE * ev.potential + sum(
        FAC[e] * (b.dot(r, r) + 2 * b.dot(r, k)) for e, r, k in zip(f.species, f.p, ev.kick, strict=True)
    )


def add(a: V, c: V, sign: int = 1) -> V:
    return sub.vector(*(a[k] + sign * c[k] for k in range(3)))


def contact(
    f: mixed.Frame, ev: b.Evaluation, bath: heat_bath.SpeciesRadialLaw = BATH
) -> tuple[mixed.Frame, int, V, list[int]]:
    p: list[V] = []
    heat = 0
    recoil = b.ZERO
    ke = [0] * 4
    check(f.tick % PERIOD == 0, "contact clock")
    for i, (s, r, k) in enumerate(zip(f.species, f.p, ev.kick, strict=True)):
        u = add(r, k)
        v = bath.synced_mass(f.tick, i, MASS[s], TEMP, u)
        p.append(add(v, k, -1))
        ke[s] += FAC[s] * b.dot(u, u)
        heat += FAC[s] * (b.dot(u, u) - b.dot(v, v))
        recoil = add(recoil, add(u, v, -1))
    child = replace(f, p=tuple(p))
    check(energy(f, ev) - energy(child, ev) == heat, "bath energy")
    check(add(child.momentum(), recoil) == f.momentum(), "bath recoil")
    return child, heat, recoil, ke


def vectors(arr: Any, n: int) -> sub.Vecs:
    return tuple((arr[i], arr[i + 1], arr[i + 2]) for i in range(0, 3 * n, 3))


@cache
def library() -> tuple[Any, Any, Any, Any]:
    if sys.byteorder != "little":
        raise RuntimeError("little-endian audit wire required")
    # Load only when explicitly checking or running the native driver.
    lib = ct.CDLL(str(Path(__file__).with_name("_rm36.so")))
    lib.mixed_segment.argtypes = [I, L, I, ct.POINTER(I), ct.POINTER(I), LP, LP, LP, LP, LP, LP, P, LP, FALLBACK]
    lib.mixed_segment.restype = ct.c_char_p
    lib.rm36_graphs.argtypes = [ct.POINTER(I)]
    lib.rm36_graphs.restype = ct.POINTER(I)
    flat: list[int] = []
    for t in range(10):
        rows = carbon.table(t)
        flat.extend(v for row in rows for v in row)
        flat.extend([0] * (4 * (401 - len(rows))))
    fit = [v for row in hoco_saddle.COEFFICIENTS for v in row] + list(hoco_path.PATH_COEFF)
    heights = [zeldovich_surfaces.height(s) for s in (2, 4)]
    return lib, (L * len(flat))(*flat), (L * 70)(*fit), (L * 3)(*heights, so.SCREEN_HEIGHT)


def advance(f: mixed.Frame, ticks: int, *, vacuum: bool = False) -> tuple[mixed.Frame, b.Evaluation, bytes, list[int]]:
    lib, tab, params, h = library()
    n = len(f.x)
    check(0 < n <= 256 and 0 <= ticks <= PERIOD, "native extent")
    sp = (I * n)(*f.species)
    marks = (I * n)(*mixed.marks(f.species, f.seed, f.temperature))
    x = (L * (3 * n))(*(v for row in f.x for v in row))
    p = (L * (3 * n))(*(v for row in f.p for v in row))
    kick = (L * (3 * n))()
    wire = ct.create_string_buffer((ticks + 1) * 32)
    stat = (L * 9)()
    stat[8] = int(type(f) is so.ScreenedFrame)
    stat[6] = int(vacuum)
    errors: list[Exception] = []

    @FALLBACK
    def fallback(pos: Any, out: Any, val: Any) -> int:
        try:
            ho = {e: d for e, d in mixed.neighbours(f.box, vectors(pos, n)).items() if all(f.species[i] < 2 for i in e)}
            model = coordination._Stencil8(f.species, ho)
            ev = transfer.correct_edges(f.species, ho, b.Evaluation(model.energy(), model.gradient(), ()))
            ct.memmove(val, ev.potential.to_bytes(16, "little", signed=True), 16)
            for a, row in enumerate(ev.kick):
                for k, v in enumerate(row):
                    check(-(1 << 63) <= v < 1 << 63, "fallback kick")
                    out[3 * a + k] = v
            return 1
        except Exception as exc:
            errors.append(exc)
            return 0

    msg = lib.mixed_segment(n, f.box, ticks, sp, marks, tab, params, h, x, p, kick, wire, stat, fallback)
    if errors:
        raise errors[0]
    if msg:
        raise ArithmeticError((f.tick, msg))
    check(0 <= stat[6] <= ticks and (stat[6] == ticks or (vacuum and bool(stat[7]))), "segment length")
    ticks = stat[6]
    child = replace(f, x=vectors(x, n), p=vectors(p, n), tick=f.tick + ticks)
    check(tuple(sp) == child.species == f.species and child.momentum() == f.momentum(), "atom or momentum mismatch")
    expected = (so.SCREENED_OXIDATION if stat[8] else MIXED_CHEMISTRY).forces(child)
    check(vectors(kick, n) == expected.kick, f"accelerated kick at {child.tick}")
    raw = wire.raw[: 32 * (ticks + 1)]
    check(
        int.from_bytes(raw[-32:-16], "little", signed=True) == energy(child, expected),
        f"accelerated energy at {child.tick}",
    )
    return child, expected, raw, list(stat[:6]) + ([stat[7]] if vacuum else [])


def audit(
    raw: bytes, start: int, heat: int, defect: int, origin: int, *, partial: bool = False
) -> tuple[int, int, int]:
    """All endpoints, with independently accumulated work on each drift."""
    check(len(raw) >= 32 and len(raw) % 32 == 0 and (partial or len(raw) % 256 == 32), "short block")
    prev, peak = start, 0
    for i in range(0, len(raw), 32):
        gas = int.from_bytes(raw[i : i + 16], "little", signed=True)
        work = int.from_bytes(raw[i + 16 : i + 32], "little", signed=True)
        check((i > 0 or work == 0) and gas - prev == work, "cross work")
        defect -= work
        check(gas + heat + defect == origin, "ledger joint energy")
        peak = max(peak, abs(defect))
        prev = gas
    return prev, defect, peak


def graphs() -> list[tuple[int, tuple[b.Edge, ...]]]:
    lib = library()[0]
    size = I()
    buf = lib.rm36_graphs(ct.byref(size))
    result: list[tuple[int, tuple[b.Edge, ...]]] = []
    offset = 0
    while offset < size.value:
        t, n = buf[offset : offset + 2]
        offset += 2
        check(n >= 0 and offset + n <= size.value, "trace extent")
        result.append((t, tuple(sorted(divmod(i, 256) for i in buf[offset : offset + n]))))
        offset += n
    return result


def simulate(out: Path, *, fresh: bool = False, screened: bool = False) -> None:
    start = time.process_time()
    out.mkdir(parents=True, exist_ok=False)
    f = prepare(fresh=fresh, screened=screened)
    bath = NEW_BATH if fresh else BATH
    registration = FRESH if fresh else REG
    ev = f.forces()
    counts = census(f, ev)
    check({k: v for k, v in counts.items() if v} == INITIAL, "genesis census")
    f, q0, r0, _ = contact(f, ev, bath)
    first, origin, momentum = f.root(), energy(f, ev), f.momentum()
    labels = mixed.marks(f.species, f.seed, TEMP)
    check(advance(f, 0)[0] == f, "accelerated genesis")
    chain = blake2b(digest_size=32, person=b"st-rm36-box")
    chain.update(canonical([registration, first, bath.seed, PERIOD, TEMP, labels, q0, r0, origin, momentum]))
    history: list[dict[str, object]] = []
    series: list[dict[str, object]] = [{"tick": 0, **counts}]
    heat = defect = peak = 0
    recoil = b.ZERO
    counters = [0] * 6
    ke = [0] * 4
    while f.tick < POINTS[-1] and time.process_time() - start < 6300:
        if f.tick:
            f, q, r, _ = contact(f, ev, bath)
            heat += q
            recoil = add(recoil, r)
        old = energy(f, ev)
        with (out / "starts.jsonl").open("ab") as stream:
            stream.write(canonical([f.tick, f.x, f.p, ev.kick]) + b"\n")
        before = ev.bonds
        f, ev, raw, stat = advance(f, PERIOD)
        events = graphs()
        check(events[0] == (0, before) and events[-1][1] == ev.bonds, "native bonds")
        with (out / "links.jsonl").open("ab") as stream:
            for t, links in events:
                if t or f.tick == PERIOD:
                    stream.write(canonical([f.tick - PERIOD + t, links]) + b"\n")
        check(len(raw) == 32 * (PERIOD + 1), "audit length")
        gas, defect, part = audit(raw, old, heat, defect, origin)
        check(add(f.momentum(), recoil) == momentum, "ledger momentum")
        peak = max(peak, part)
        counters = [a + c for a, c in zip(counters, stat, strict=True)]
        # Pre-draw centered kinetic numerator, also at the final observation.
        for s, u in zip(f.species, b.plus(f.p, ev.kick), strict=True):
            ke[s] += FAC[s] * b.dot(u, u)
        chain.update(raw)
        chain.update(canonical([f.root(), heat, recoil, defect]))
        history.append(
            {
                "tick": f.tick,
                "gas": gas,
                "heat": heat,
                "defect": defect,
                "peak_abs_segment": part,
                "recoil_x": recoil[0],
                "recoil_y": recoil[1],
                "recoil_z": recoil[2],
                "wire_sha256": sha256(raw).hexdigest(),
                "root": chain.hexdigest(),
            }
        )
        if f.tick % 4096 == 0:
            series.append({"tick": f.tick, **census(f, ev)})
        if f.tick % 32768 == 0:
            print(f.tick, round(time.process_time() - start, 3), "cpu s", counters, chain.hexdigest(), flush=True)
    write_table(out / "audit.tsv", history)
    write_table(out / "census.tsv", series)
    temps = {
        s: 2 * ke[e] * heat_bath.KB_DEN / (3 * DEN * heat_bath.KB_NUM * f.species.count(e) * len(history))
        for e, s in enumerate(SYMBOLS)
    }
    data = dict(
        initial_root=first,
        frame_root=f.root(),
        root=chain.hexdigest(),
        tick=f.tick,
        max_residual=peak,
        energy0=origin,
        initial_heat=q0,
        initial_recoil=r0,
        den=DEN,
        temperature_samples=len(history),
        temperatures=temps,
        registration=registration,
        marks=dict(Counter(m for m in labels if m > 0)),
        counters=counters,
        blocks=f.tick // 8,
        element_counts={s: f.species.count(i) for i, s in enumerate(SYMBOLS)},
    )
    if fresh:
        data["law"] = f.identity[2]
    (out / "metadata.json").write_bytes(canonical(data) + b"\n")
    print(data, "CPU s", time.process_time() - start, flush=True)


def _census(path: Path, ticks: list[int]) -> dict[int, dict[str, int]]:
    fields = (*ref.SPECIES, "C", "other_atoms")
    sizes = {"H": 1, "O": 1, "N": 1, "C": 1, "other_atoms": 1, "CO2": 3, "H2O": 3, "HO2": 3}
    total = sum(sizes.get(s, 2) * n for s, n in INITIAL.items())
    counts: dict[int, dict[str, int]] = {}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        check(sorted(reader.fieldnames or []) == sorted(("tick", *fields)), "census columns")
        for row in reader:
            t = int(row["tick"])
            check(t not in counts and None not in row, "duplicate tick or extra column")
            snapshot = {s: int(row[s]) for s in fields}
            check(min(snapshot.values()) >= 0, "negative population")
            check(sum(sizes.get(s, 2) * n for s, n in snapshot.items()) == total, "census lost atoms")
            counts[t] = snapshot
    check(list(counts) == ticks, "incomplete or unordered census")
    check(counts[0] == {s: INITIAL.get(s, 0) for s in fields}, "census differs from reference start")
    return counts


def analyze(first: Path, replay: Path, out: Path, *, fresh: bool = False) -> None:
    """Score the registered pre-refresh snapshots without feedback to the box."""
    check(first.resolve() != replay.resolve(), "a second run directory is required")
    out.mkdir(parents=True, exist_ok=True)
    registration = FRESH if fresh else REG
    stem = paths.STEM if fresh else "2026-12-31_rm36_"
    files = ("audit.tsv", "census.tsv", "metadata.json")
    identical = all((first / name).read_bytes() == (replay / name).read_bytes() for name in files)
    energy_ok = True
    receipts: list[dict[str, object]] = []
    for label, folder in (("first", first), ("replay", replay)):
        meta = json.loads((folder / "metadata.json").read_bytes())
        check(meta["registration"] == registration, "wrong registration")
        check(meta["tick"] == POINTS[-1] and meta["blocks"] == POINTS[-1] // 8, "incomplete run")
        check(all(meta[k] for k in ("root", "frame_root", "initial_root")), "missing root")
        residual, den = int(meta["max_residual"]), int(meta["den"])
        check(residual >= 0 and den > 0, "invalid energy units")
        within = 10 * residual <= den
        energy_ok = energy_ok and within
        receipts.append(
            {
                "run": label,
                "tick": meta["tick"],
                "blocks": meta["blocks"],
                "registration": registration,
                "initial_root": meta["initial_root"],
                "frame_root": meta["frame_root"],
                "root": meta["root"],
                "energy0": meta["energy0"],
                "initial_heat": meta["initial_heat"],
                "initial_recoil": json.dumps(meta["initial_recoil"], separators=(",", ":")),
                "max_residual": residual,
                "den": den,
                "max_residual_eV": residual / den,
                "energy_band": "PASS" if within else "FAIL",
                "identical": int(identical),
                **{f"{Path(name).stem}_sha256": sha256((folder / name).read_bytes()).hexdigest() for name in files},
            }
        )
    write_table(out / (stem + "replay.tsv"), receipts)
    (out / (stem + "audit.tsv")).write_bytes((first / "audit.tsv").read_bytes())
    ticks = list(range(0, POINTS[-1] + 1, 4096))
    counts = _census(first / "census.tsv", ticks)
    primary = ref.integrate(INITIAL, SIDE, ticks)
    grid = [0, *POINTS]
    fine = ref.integrate(INITIAL, SIDE, grid, subdivisions=2)
    no_capture = ref.integrate(INITIAL, SIDE, grid, retain=False)
    old_air = ref.integrate(INITIAL, SIDE, grid, air=31)
    error = max(abs(fine[t][s] - primary[t][s]) for t in POINTS for s in ref.SPECIES)
    rate_table: list[dict[str, object]] = []
    for r in (*ref.rates(), *ref.rates(air=31)[-2:]):
        rate_table.append(
            {
                "source": r.source,
                "channel": r.channel,
                "T_K": 2000,
                "reactants": "+".join(r.reactants),
                "products": "+".join(r.products),
                "k_cm3_molecule_s": r.k,
                "use": "RM31 sensitivity only"
                if "rm31" in r.source
                else "retention proxy, zero in no-capture sensitivity"
                if r.products == ("HO2",)
                else "primary",
            }
        )
    write_table(out / (stem + "rates.tsv"), rate_table)
    scores: list[dict[str, object]] = []
    passed = 0
    for t in POINTS:
        for s in ("H2O", "OH", "CO2", "NO"):
            mu = primary[t][s]
            lo, hi = ref.band(mu)
            ok = lo <= counts[t][s] <= hi
            passed += int(ok)
            scores.append(
                {
                    "tick": t,
                    "time_fs": t * DT_FS / 8,
                    "species": s,
                    "observed": counts[t][s],
                    "expected": mu,
                    "halfstep_abs_error": abs(fine[t][s] - mu),
                    "without_retention": no_capture[t][s],
                    "with_RM31": old_air[t][s],
                    "band": "Poisson95" if mu < 10 else "factor2",
                    "lo": lo,
                    "hi": hi,
                    "status": "PASS" if ok else "FAIL",
                }
            )
    write_table(out / (stem + "scores.tsv"), scores)
    verdict = "PASS" if passed == 12 and error <= 1e-6 and identical and energy_ok else "FAIL"
    series = {
        "run": "RM-36",
        "registration_sha256": registration,
        "root": receipts[0]["root"],
        "side_angstrom": SIDE,
        "bath_K": 2000,
        "fine_tick_fs": DT_FS / 8,
        "checkpoints": POINTS,
        "sampling": "Instantaneous component counts before refresh. other_atoms counts unassigned atoms.",
        "reference": "Expected molecule counts from 2000 K mass action, RM-15/27e/34 with HO2 retention proxy.",
        "snapshots": [
            {"tick": t, "time_fs": t * DT_FS / 8, "counts": counts[t], "expected": primary[t]} for t in ticks
        ],
    }
    data = (json.dumps(series, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()
    check(len(data) < 2_000_000, "explorer file too large")
    (out / (stem + "series.json")).write_bytes(data)
    print(
        f"{stem} original gates {verdict} | count gates {passed}/12 | max halfstep error {error:.12g} | "
        f"energy band {energy_ok} | byte-identical replay {identical} | root {receipts[0]['root']}"
    )


def exposure(trace: paths.Trace, folder: Path, label: str) -> None:
    """Descriptive integrated means on observed piecewise-constant populations."""
    f = prepare()
    check(f.species == trace.sp, "exposure inventory")
    rates = {"CO+" + k: reference(k) for k in CELLS}
    rates["CO+OH_model"] = ref.rates()[7].k
    rates["N+O2"] = ref.rates()[-1].k
    sums = dict.fromkeys(rates, 0)
    for a, z, g in zip(trace.t, [*trace.t[1:], paths.END], trace.g, strict=True):
        edges = tuple((i, j) for i, v in enumerate(g) for j in v if i < j)
        counts = census(f, b.Evaluation(0, f.p, edges))
        for key in sums:
            x, y = key.removesuffix("_model").split("+")
            sums[key] += counts[x] * counts[y] * (z - a)
    rows: list[dict[str, object]] = [
        dict(
            pair=k,
            k=rates[k],
            pair_phases=sums[k],
            integral=sums[k] * qct.DT * 1e9 / SIDE**3,
            mean=rates[k] * sums[k] * qct.DT * 1e9 / SIDE**3,
        )
        for k in rates
    ]
    write_table(folder / (paths.STEM + label + "_exposure.tsv"), rows)


def summarize(source: Path, out: Path, label: str) -> None:
    meta = json.loads((source / "metadata.json").read_bytes())
    check(meta["tick"] == paths.END and label in ("original", "fresh", "control"), "run or label")
    if label != "original":
        check(meta["registration"] == FRESH and meta["law"] == (24 if label == "fresh" else 23), "mislabeled trace")
    if label == "original":
        with (ROOT / "runs/2026-12-31_rm36_replay.tsv").open() as file:
            expected = next(csv.DictReader(file, delimiter="\t"))
        for name in ("audit.tsv", "census.tsv", "metadata.json"):
            digest = sha256((source / name).read_bytes()).hexdigest()
            check(digest == expected[Path(name).stem + "_sha256"], name)
            print(name, digest)
        check(all(meta[k] == expected[k] for k in ("frame_root", "root")), "original roots")
    frame = prepare()
    trace = paths.read(source / "links.jsonl", frame.species)
    series = _census(source / "census.tsv", list(range(0, paths.END + 1, 4096)))
    for tick, counts in series.items():
        g = trace.g[trace.at(tick)]
        edges = tuple((i, j) for i, v in enumerate(g) for j in v if i < j)
        check(counts == census(frame, b.Evaluation(0, frame.p, edges)), "component reconstruction")
    rows = trace.entries()
    exposure(trace, out, label)
    nitrogen = trace.nitrogen_events()
    target = out / (paths.STEM + label + ".tsv")
    if rows:
        write_table(target, rows)
    else:
        target.write_text("tick\tC\tO1\tO2\n")
    print(label, len(trace.t), "graphs sha256", sha256((source / "links.jsonl").read_bytes()).hexdigest())
    print("N+O2", nitrogen)
    for key in ("all", "first", "first_C", "final_spell"):
        selected = [row for row in rows if key == "all" or row[key]]
        print(
            key,
            len(selected),
            *(
                Counter(str(r[k]) for r in selected)
                for k in ("first_route", "precursor", "src_1fs", "src_10fs", "continuous_200fs", "at_200fs")
            ),
        )
    print("first entries")
    for row in rows:
        if row["first"]:
            print(*row.values())


# Incident ensembles use floating point off-ledger only. Once sampled,
# centered momenta are integers and the same mixed dispatch advances them.
CELLS = {"O": (1,), "O2": (1, 1), "OH": (1, 0), "HO2": (0, 1, 1)}
RADIUS = {"O": 4.0, "O2": 4.8, "OH": 4.8, "HO2": 5.6}
VAC = 26 * Q
KT = qct.KB * TEMP
QCT_PIN = "b550b67c83b2c3dda3a8577154ccd93f69330391591d46d635551ad6df03b560"


def reduced(name: str) -> float:
    m, n = MASS[3] + MASS[1], sum(MASS[k] for k in CELLS[name])
    return m * n / (1024 * (m + n))


def sample_arm(rng: random.Random) -> V:
    depth, _, _, inner, _ = carbon.PARAM[carbon.CO]
    while True:
        r = inner * Q / 100 * rng.random() ** (1 / 3)
        u, az = rng.uniform(-1, 1), math.tau * rng.random()
        rho = r * math.sqrt(1 - u * u)
        d = round(rho * math.cos(az)), round(rho * math.sin(az)), round(r * u)
        square = b.dot(d, d)
        if not 0 < 10000 * square < (inner * Q) ** 2:
            continue
        v, a, _, _ = carbon.radial(carbon.CO, isqrt(square))
        if qct._accept(rng, (v - a) / carbon.F + float(depth) + 1e-6, KT):
            return d


def launch(name: str, seed: int, cls: type[mixed.Frame] = mixed.Frame) -> tuple[mixed.Frame, float, float]:
    rng = random.Random(seed)
    sp = (3, 1, *CELLS[name])
    mu = reduced(name)
    radius = RADIUS[name]
    impact = radius * math.sqrt(rng.random())
    energy_ev = -KT * (math.log1p(-rng.random()) + math.log1p(-rng.random()))
    phi = math.tau * rng.random()
    mid = VAC // 2
    center = (
        mid - round(Q * math.sqrt(radius**2 - impact**2)),
        mid + round(Q * impact * math.cos(phi)),
        mid + round(Q * impact * math.sin(phi)),
    )
    arm = sample_arm(rng)
    a, d = MASS[3], MASS[1]
    base = sub.vector(*(z - b.nearest(a * v, a + d) for z, v in zip(center, arm, strict=True)))
    unit = 16 * Q * DT_FS
    beam = round(1024 * unit * math.sqrt(2 * energy_ev * mu / qct.AMU))
    sigma = unit * math.sqrt(1024 * KT * a * d / ((a + d) * qct.AMU))
    p = sub.vector(*(round(rng.gauss(0, sigma) + (beam * a / (a + d) if k == 0 else 0)) for k in range(3)))
    y, w = qct._fragment(rng, KT, 9, CELLS[name], (mid, mid, mid), -beam / (unit * sum(MASS[k] for k in CELLS[name])))
    w[-1] = sub.vector(*((-beam if k == 0 else 0) - sum(u[k] for u in w[:-1]) for k in range(3)))
    x = (add(base, arm), base, *y)
    check(not any(i < 2 <= j for i, j in mixed.neighbours(VAC, x)), "incident overlap")
    f = cls(VAC, sp, x, (p, (beam - p[0], -p[1], -p[2]), *w))
    check(f.momentum() == b.ZERO, "launch momentum")
    return replace(f, p=b.plus(f.p, f.forces().kick, -1)), impact, energy_ev


def outgoing(f: mixed.Frame, left: tuple[int, ...], radius: float) -> bool:
    """Unwrapped coordinates, intact fragments, no cross forces, increasing COM distance."""
    right = tuple(i for i in range(len(f.x)) if i not in left)
    if not right:
        return False
    if any(b.dot(d := add(f.x[i], f.x[j], -1), d) <= hoco_saddle.HALO**2 for i in left for j in right):
        return False
    m = [MASS[s] for s in f.species]
    a, z = sum(m[i] for i in left), sum(m[i] for i in right)
    delta = sub.vector(
        *(z * sum(m[i] * f.x[i][k] for i in left) - a * sum(m[i] * f.x[i][k] for i in right) for k in range(3))
    )
    rel = sub.vector(*(z * sum(f.p[i][k] for i in left) - a * sum(f.p[i][k] for i in right) for k in range(3)))
    return b.dot(delta, delta) >= (a * z * round(radius * Q)) ** 2 and b.dot(delta, rel) > 0


def residue(g: paths.Graph, left: tuple[int, ...], name: str) -> bool:
    rest = [i for i in range(len(g)) if i not in left]
    if len(rest) <= 1:
        return True
    if len(rest) == 2:
        return g[rest[0]] == (rest[1],)
    # HOO, either oxygen can carry the H.
    h, u, v = rest
    return name == "HO2" and len(g[h]) == 1 and v in g[u]


def encounter(f: mixed.Frame, name: str, target: paths.Triple | None = None, lag: int = 0) -> dict[str, object]:
    """Follow every bond change. A matched cluster uses the supplied target and no exit classifier."""
    origin = energy(f, f.forces())
    defect = peak = 0
    first = since = at_lag = -1
    held = ever_hoco = 0
    current = None
    limit = lag + paths.WAIT + math.ceil(50 / qct.DT) if target else math.ceil(1200 / qct.DT)
    limit = (limit + 7) // 8 * 8
    status = "open"
    g: paths.Graph = ()
    while f.tick < limit:
        start = f.tick
        old = origin - defect
        f, ev, wire, stat = advance(f, min(PERIOD, limit - start), vacuum=True)
        # The final guard can interrupt a block. Keep all completed phases.
        _, defect, part = audit(wire, old, 0, defect, origin, partial=True)
        peak = max(peak, part)
        events = graphs()
        check(events[-1][1] == ev.bonds, "scatter bonds")
        for idx, (dt, links) in enumerate(events):
            g = paths.adjacency(len(f.species), links)
            hit = paths.product(f.species, g, 0)
            if target is not None and hit != target:
                hit = None
            if name == "OH":
                ever_hoco |= int(paths.hoco(f.species, g, (0, 1, 2)))
            tick = start + dt
            last = start + events[idx + 1][0] - 1 if idx + 1 < len(events) else f.tick
            if tick <= lag <= last:
                at_lag = int(hit is not None)
            if hit is not None:
                if first < 0:
                    first = tick
                if hit != current:
                    since = tick
                held |= int(last - since >= paths.WAIT)
            current = hit
        if target is None:
            if name == "O" and held:
                status = "retained"
                break
            if current and residue(g, current, name) and outgoing(f, current, RADIUS[name]):
                status = "product"
                break
            if len(g[0]) == 1 and f.species[g[0][0]] == 1 and g[g[0][0]] == (0,):
                pair = 0, g[0][0]
                if residue(g, pair, name) and outgoing(f, pair, RADIUS[name]):
                    status = "return"
                    break
        if stat[-1]:
            status = "guard"
            break
    check(10 * peak <= DEN, "isolated drift")
    return dict(
        status=status,
        tick=f.tick,
        ever=int(first >= 0),
        first=first,
        retained200=held,
        via_HOCO=ever_hoco,
        at_lag=at_lag,
        peak_eV=peak / DEN,
        end=f.root(),
    )


def extracted(source: Path, original: Path, out: Path) -> None:
    for name in ("audit.tsv", "metadata.json", "census.tsv", "links.jsonl"):
        check((source / name).read_bytes() == (original / name).read_bytes(), "extraction replay")
    parent = prepare()
    trace = paths.read(source / "links.jsonl", parent.species)
    states = {t: (x, p, j) for t, x, p, j in map(json.loads, (source / "starts.jsonl").read_bytes().splitlines())}
    rows: list[dict[str, object]] = []
    for r in trace.entries():
        if not r["first"]:
            continue
        c, a, d, t = (int(str(r[k])) for k in ("C", "O1", "O2", "tick"))
        start = max(0, (t - math.ceil(10 / qct.DT)) // PERIOD * PERIOD)
        x, p, j = states[start]
        keep = {c, a, d}
        for graph in trace.g[trace.at(start) : trace.at(t) + 1]:
            keep.update(partner for atom in (c, a, d) for partner in graph[atom])
        g = trace.g[trace.at(start)]
        while True:
            old = set(keep)
            keep.update(other for atom in old for other in g[atom])
            if keep == old:
                break
        ids = (c, a, d, *sorted(keep - {c, a, d}))
        sp = tuple(parent.species[i] for i in ids)
        marks = mixed.marks(sp, parent.seed, TEMP, ids)
        seed = next(z for z in range(1000000) if mixed.marks(sp, z, TEMP) == marks)
        side = parent.box
        pos = tuple(
            sub.vector(*(VAC // 2 + (u - v + side // 2) % side - side // 2 for u, v in zip(x[i], x[c], strict=True)))
            for i in ids
        )
        u = tuple(add(p[i], j[i]) for i in ids)
        f = mixed.Frame(VAC, sp, pos, u, seed=seed)
        f = replace(f, p=b.plus(u, f.forces().kick, -1))
        result = encounter(f, "local", (0, 1, 2), t - start)
        rows.append(
            dict(
                entry=t,
                start=start,
                ids=",".join(SYMBOLS[s] + str(i) for s, i in zip(sp, ids, strict=True)),
                route=r["first_route"],
                initial=f.root(),
                **result,
            )
        )
    write_table(out / (paths.STEM + "extract.tsv"), rows)
    print(
        "extracted",
        len(rows),
        Counter(str(r["status"]) for r in rows),
        "ever, at lag, sustained",
        *[Counter(str(r[k]) for r in rows) for k in ("ever", "at_lag", "retained200")],
    )
    print("starts sha256", sha256((source / "starts.jsonl").read_bytes()).hexdigest())


PLAN = {"O": 1024, "O2": 1024, "OH": 1024, "HO2": 512}


def coefficient(name: str) -> float:
    return math.pi * RADIUS[name] ** 2 * math.sqrt(8 * KT / (math.pi * qct.AMU * reduced(name))) * 1e-9


def reference(name: str) -> float:
    t, r, na = TEMP, 8.31446261815324 / 4.184, 6.02214076e23
    return {
        "O2": 4.2e-12 * math.exp(-24000 / t),
        "O": 1.880e11 * math.exp(-2430 / (r * t)) / na,
        "OH": 1.17e-19 * t**2.053 * math.exp(139 / t) + 9.56e-12 * t ** (-0.664) * math.exp(-167 / t),
        "HO2": 1.57e5 * t**2.18 * math.exp(-9030 / t) / na,
    }[name]


def interval(hits: int, n: int) -> tuple[float, float]:
    z = 1.959963984540054
    a = hits + z * z / 2
    radius = z * math.sqrt(hits * (n - hits) / n + z * z / 4)
    return max(0.0, (a - radius) / (n + z * z)), min(1.0, (a + radius) / (n + z * z))


def trial(job: tuple[str, int, int]) -> dict[str, object]:
    began = time.process_time()
    name, i, law = job
    seed = 36202612310000 + 100000 * list(CELLS).index(name) + i
    cls = mixed.Frame if law == 23 else so.ScreenedFrame
    initial, impact, energy_ev = launch(name, seed, cls)
    result = encounter(initial, name)
    return dict(
        cpu=time.process_time() - began,
        law=law,
        reactant=name,
        i=i,
        seed=seed,
        b_A=impact,
        energy_eV=energy_ev,
        initial=initial.root(),
        **result,
    )


def qct_campaign(out: Path, law: int, workers: int) -> None:
    import multiprocessing as mp

    check(law in (23, 24), "QCT law")
    check(sha256((ROOT / "runs" / (paths.STEM + "qct_REGISTRATION.md")).read_bytes()).hexdigest() == QCT_PIN, "QCT pin")
    out.mkdir(exist_ok=False)
    library()
    table: list[dict[str, object]] = []
    charge = 0.0
    with mp.get_context("fork").Pool(workers) as pool:
        for name, n in PLAN.items():
            rows: list[dict[str, object]] = []
            for row in pool.imap(trial, ((name, i, law) for i in range(n)), chunksize=4):
                charge += float(str(row.pop("cpu")))
                check(charge < 2850, "isolated CPU budget")
                rows.append(row)
                if len(rows) % 128 == 0:
                    print(law, name, len(rows), round(charge, 2), "worker CPU s", flush=True)
            raw = out / (name + ".tsv")
            write_table(raw, rows)
            outcomes = Counter(str(row["status"]) for row in rows)
            hits = outcomes["retained" if name == "O" else "product"]
            scale, lit = coefficient(name), reference(name)
            lo, hi = interval(hits, n)
            transient = sum(int(str(row["ever"])) for row in rows)
            via = sum(int(str(row["via_HOCO"])) for row in rows)
            via_success = sum(int(str(row["via_HOCO"])) for row in rows if row["status"] == "product")
            result = dict(
                law=law,
                T=TEMP,
                route="CO+" + name,
                radius=RADIUS[name],
                N=n,
                ever=transient,
                via_HOCO=via,
                via_product=via_success,
                success=hits,
                returned=outcomes["return"],
                guard=outcomes["guard"],
                open=outcomes["open"],
                area_speed=scale,
                k=scale * hits / n,
                lo95=scale * lo,
                hi95=scale * hi,
                k_credit_all_open=scale * (hits + outcomes["open"] + outcomes["guard"]) / n,
                k_ever=scale * transient / n,
                literature=lit,
                ratio=scale * hits / n / lit,
                max_drift_eV=max(float(str(r["peak_eV"])) for r in rows),
                sha256=sha256(raw.read_bytes()).hexdigest(),
            )
            check(hits + outcomes["return"] + outcomes["open"] + outcomes["guard"] == n, "unaccounted outcome")
            table.append(result)
            print(result, flush=True)
            write_table(out / "summary.tsv", table)


def compare_flux(before: Path, after: Path, out: Path) -> None:
    table: list[dict[str, object]] = []
    for folder, law in ((before, 23), (after, 24)):
        with (folder / "summary.tsv").open() as stream:
            summary = list(csv.DictReader(stream, delimiter="\t"))
        check(len(summary) == len(PLAN), "missing ensemble")
        for row, (name, n) in zip(summary, PLAN.items(), strict=True):
            check(row["route"] == "CO+" + name and int(row["law"]) == law and int(row["N"]) == n, "ensemble identity")
            check(row["sha256"] == sha256((folder / (name + ".tsv")).read_bytes()).hexdigest(), "raw trial digest")
            table.append(dict(row))
    for j, (name, n) in enumerate(PLAN.items()):
        with (before / (name + ".tsv")).open() as a, (after / (name + ".tsv")).open() as z:
            left, right = [list(csv.DictReader(s, delimiter="\t")) for s in (a, z)]
        check(len(left) == len(right) == n, "paired launches")
        status: Counter[tuple[bool, bool]] = Counter()
        for i, (old, new) in enumerate(zip(left, right, strict=True)):
            check(
                int(old["i"]) == i and all(old[k] == new[k] for k in ("i", "seed", "reactant", "energy_eV", "b_A")),
                "unpaired",
            )
            if name in ("O", "OH"):
                check(
                    all(old[k] == new[k] for k in old if k not in ("law", "initial", "end")),
                    "unexpected off-target change",
                )
            status[(old["status"] in ("product", "retained"), new["status"] in ("product", "retained"))] += 1
        print(name, n, "old-only, both, new-only", status[True, False], status[True, True], status[False, True])
        for index in (j, j + len(PLAN)):
            table[index].update(old_only=status[True, False], both=status[True, True], new_only=status[False, True])
    write_table(out / (paths.STEM + "qct.tsv"), table)


def matched(first: Path, repeat: Path, control: Path, out: Path) -> None:
    """Make all early and original gates auditable, keeping one vote per grid cell."""
    for root, law in ((first, 24), (repeat, 24), (control, 23)):
        m = json.loads((root / "metadata.json").read_bytes())
        check(m["law"] == law and m["registration"] == FRESH and m["tick"] == paths.END, "arm")
        check(m["element_counts"] == {"H": 67, "O": 103, "N": 32, "C": 24}, "inventory")
        check(m["blocks"] == paths.END // 8 and m["den"] == DEN, "clock")
    check(len({p.resolve() for p in (first, repeat, control)}) == 3, "distinct runs")
    with (first / "starts.jsonl").open("rb") as fa, (control / "starts.jsonl").open("rb") as fb:
        check(fa.readline() == fb.readline(), "unpaired initialization")
    # Store the original twelve decisions, replay receipts, full audit and explorer series.
    analyze(first, repeat, out, fresh=True)
    prefix = paths.STEM
    file = out / (prefix + "series.json")
    payload = json.loads(file.read_bytes())
    ticks = list(range(0, paths.END + 1, 4096))
    old = _census(control / "census.tsv", ticks)
    fine = ref.integrate(INITIAL, SIDE, [0, *EARLY, *POINTS], subdivisions=2)
    error = 0.0
    rows: list[dict[str, object]] = []
    for item in payload["snapshots"]:
        t = item["tick"]
        item["paired_law23"] = old[t]
        if t not in (*EARLY, *POINTS):
            continue
        error = max(error, *(abs(fine[t][s] - item["expected"][s]) for s in ref.SPECIES))
        for s in ("CO2", "OH") if t in EARLY else ("H2O", "OH", "CO2", "NO"):
            mu = item["expected"][s]
            low, high = ref.band(mu)
            x, y = item["counts"][s], old[t][s]
            rows.append(
                dict(
                    tick=t,
                    fs=t * qct.DT,
                    gate="early" if t in EARLY else "original",
                    species=s,
                    mu=mu,
                    lo=low,
                    hi=high,
                    law23=y,
                    law24=x,
                    pass23=int(low <= y <= high),
                    pass24=int(low <= x <= high),
                    abs_error=abs(mu - fine[t][s]),
                )
            )
    write_table(out / (prefix + "gates.tsv"), rows)
    data: dict[str, object] = {}
    for folder, tag in ((control, "control"), (first, "fresh")):
        audit_meta = json.loads((folder / "metadata.json").read_bytes())
        trace = paths.read(folder / "links.jsonl", prepare().species)
        events = trace.nitrogen_events()
        if tag == "control":
            exposure(trace, out, tag)
        data[tag] = dict(
            metadata=audit_meta,
            events=events,
            hashes={
                f: sha256((folder / f).read_bytes()).hexdigest()
                for f in ("audit.tsv", "metadata.json", "links.jsonl", "census.tsv", "starts.jsonl")
            },
        )
        print(tag, "N+O2 candidates", events)
    payload.update(early=EARLY, comparison=data, gates=rows, max_ref_error=error)
    payload["run"] = "RM-36b"
    records = ("audit.tsv", "census.tsv", "metadata.json", "links.jsonl", "starts.jsonl")
    identical = all((first / n).read_bytes() == (repeat / n).read_bytes() for n in records)
    peak = json.loads((first / "metadata.json").read_bytes())["max_residual"]
    passed = sum(int(str(r["pass24"])) for r in rows)
    if not identical or error > 1e-6:
        verdict = "INCONCLUSIVE"
    else:
        verdict = "PASS" if 10 * peak <= DEN and passed == 20 else "FAIL"
    print("RM-36b", verdict, passed, "of 20, exact replay", identical, "max RK4 error", error)
    payload.update(verdict=verdict, byte_identical=identical)
    body = canonical(payload) + b"\n"
    check(len(body) < 2000000, "artifact size")
    file.write_bytes(body)


def differential() -> None:
    """Compare active path, barrier, closed, transfer and seam cases to Python."""
    q, box = Q, SIDE * Q
    sp = (3, 1, 1, 0, 2, 1, 1, 0, 0, 1)
    rng = random.Random(361234)
    stems: sub.Vecs = (
        b.ZERO,
        (box - q // 2, q, 0),
        (13 * q // 10, 0, 0),
        (15 * q // 10, q, 0),
        (5 * q, 0, 0),
        (5 * q + 13 * q // 8, 0, 0),
        (5 * q + 23 * q // 8, 0, 0),
        (0, 8 * q, 0),
        (q, 8 * q, 0),
        (2 * q, 8 * q, 0),
    )
    counters = [0] * 6
    for i in range(96):
        x = [sub.vector(*((a + rng.randint(-q // 8, q // 8)) % box for a in row)) for row in stems]
        if i % 2:
            x[2] = (2 * q + q // 12, 0, 0)
            x[3] = (2 * q + q // 6, q, 0)
        if i % 3 == 0:
            x[4] = (box - 2 * q, 2 * q, 0)
            x[5] = (box - q // 2, 2 * q, 0)
        f = mixed.Frame(box, sp, tuple(x), (b.ZERO,) * len(x), seed=i)
        g, _, raw, stat = advance(f, 8)
        native = [int.from_bytes(raw[t : t + 16], "little", signed=True) for t in range(0, len(raw), 32)]
        exact = [energy(f, f.forces())]
        for _ in range(8):
            f = f.step()
            exact.append(energy(f, f.forces()))
        check(g == f and native == exact, "differential mismatch")
        audit(raw, exact[0], 0, 0, exact[0])
        counters = [u + v for u, v in zip(counters, stat, strict=True)]
    check(all(counters[:5]), "dormant surface in fixtures")
    # High degree and a shared hydrogen must agree without callback overhead.
    x0 = (b.ZERO, (q, 0, 0), (box - q, 0, 0), (0, q, 0), (0, box - q, 0), (0, 0, q))
    g0 = mixed.Frame(box, (1, 0, 0, 0, 0, 0), x0, (b.ZERO,) * 6)
    g1 = replace(g0, species=(1, 0, 0, 0, 0, 1), x=(*x0[:-1], (0, 0, 6 * q // 5)))
    for dense in (g0, g1):
        step, _, _, stat = advance(dense, 1)
        check(step == dense.step() and stat[-1] == 0, "crowded transfer")
    f = prepare()
    f = contact(f, f.forces())[0]
    g, ev, raw, stat = advance(f, 8)
    rec = MIXED_CHEMISTRY.audit_block(MIXED_CHEMISTRY.genesis(f, Fraction(1, 10)))
    check(rec.state.frame == g and energy(g, ev) == rec.energies[-1], "genesis replay")
    print("96 mixed blocks exact, positive-phase support counts", counters, "crowded and full genesis blocks exact")


def verify() -> None:
    rng = random.Random(362234)
    active = 0
    for i in range(96):
        # Across the seam, tilted and tapering, plus competing O-O arms.
        sp = (1, 3, 1, 1, 1, 0, 2)
        site = (
            (-rng.randint(115, 194), 0, 0),
            (0, 0, 0),
            (rng.randint(201, 247), 0, 0),
            (355, 70, 0),
            (335, -120, 0),
            (420, 124, 0),
            (525, 24, 0),
        )
        xyz = tuple(sub.vector(*(b.nearest((v + rng.randint(-4, 4)) * Q, 100) % (18 * Q) for v in row)) for row in site)
        f = so.ScreenedFrame(18 * Q, sp, xyz, (b.ZERO,) * len(sp), seed=i)
        if f.forces().potential != mixed.Frame(f.box, sp, xyz, f.p, seed=i).forces().potential:
            active += 1
        new, _, wire, _ = advance(f, 8)
        graph = dict(graphs())
        links: tuple[b.Edge, ...] = ()
        for t in range(9):
            if t:
                f = f.step()
            ev = f.forces()
            links = graph.get(t, links)
            check(
                links == ev.bonds
                and int.from_bytes(wire[t * 32 : t * 32 + 16], "little", signed=True) == energy(f, ev),
                "per-phase differential",
            )
        check(f == new, "screened trajectory")
    check(active >= 80, "insufficient screen coverage")
    for flag in (False, True):
        frame = prepare(fresh=True, screened=flag)
        frame = contact(frame, frame.forces(), NEW_BATH)[0]
        result, ev, _, _ = advance(frame, 8)
        law = so.SCREENED_OXIDATION if flag else MIXED_CHEMISTRY
        receipt = law.audit_block(law.genesis(frame, Fraction(1, 10)))
        check(receipt.state.frame == result and receipt.energies[-1] == energy(result, ev), "fresh genesis")
    print("96 screened blocks exact, active starting motifs", active, "both paired genesis blocks exact")


def main() -> None:
    check(sha256(REG_FILE.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == REG, "registration")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "stage",
        choices=(
            "check",
            "run",
            "analyze",
            "trace",
            "extract",
            "qct",
            "control",
            "fresh",
            "matched",
            "verify",
            "compare",
        ),
    )
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args()
    if args.stage in ("control", "fresh", "matched", "verify", "compare") or (
        args.stage == "qct" and str(args.paths[1]) == "24"
    ):
        check(
            sha256((ROOT / "runs" / (paths.STEM + "REGISTRATION.md")).read_bytes()).hexdigest() == FRESH,
            "RM-36b freeze",
        )
    if args.stage in ("control", "fresh"):
        simulate(args.paths[0], fresh=True, screened=args.stage == "fresh")
    elif args.stage == "compare":
        compare_flux(*args.paths)
    elif args.stage == "matched":
        matched(*args.paths)
    elif args.stage == "verify":
        verify()
    elif args.stage == "check":
        differential()
    elif args.stage == "qct":
        qct_campaign(args.paths[0], int(str(args.paths[1])), int(str(args.paths[2])))
    elif args.stage == "extract":
        extracted(*args.paths)
    elif args.stage == "trace":
        summarize(args.paths[0], args.paths[1], str(args.paths[2]))
    elif args.stage == "run":
        simulate(*args.paths)
    else:
        analyze(*args.paths)


if __name__ == "__main__":
    main()
