"""Mixed chemistry. See runs/2026-12-31_rm36{,b}.md and runs/2027-01-01_rm36{c,d,e}.md."""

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
    activated_oxidation as ao,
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


def prepare(*, fresh: bool = False, screened: bool = False, draw: int | None = None) -> mixed.Frame:
    base = 362231 if fresh else 361231
    if draw is not None:
        check(type(draw) is int and draw in range(8) and not fresh, "RM-36c/e draw")
        check(draw < 4 or not screened, "RM-36e holdout is law 25 only")
        base = 363231 + 1000 * draw
    rng = random.Random(base)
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
    cls = so.ScreenedFrame if screened else (mixed.Frame if draw is None else ao.FluxFrame)
    return cls(box, tuple(sp), tuple(x), (b.ZERO,) * len(sp), seed=base + 2, temperature=TEMP)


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
    return lib, (L * len(flat))(*flat), (L * 70)(*fit), (L * 5)(*heights, so.SCREEN_HEIGHT, *ao.PEAKS)


def advance(f: mixed.Frame, ticks: int, *, vacuum: bool = False) -> tuple[mixed.Frame, b.Evaluation, bytes, list[int]]:
    lib, tab, params, h = library()
    n = len(f.x)
    check(0 < n <= 256 and 0 <= ticks <= PERIOD, "native extent")
    sp = (I * n)(*f.species)
    flux = type(f) is ao.FluxFrame
    labels = ao.flux_marks if flux else mixed.marks
    marks = (I * n)(*labels(f.species, f.seed, f.temperature))
    x = (L * (3 * n))(*(v for row in f.x for v in row))
    p = (L * (3 * n))(*(v for row in f.p for v in row))
    kick = (L * (3 * n))()
    wire = ct.create_string_buffer((ticks + 1) * 32)
    stat = (L * 10)()
    stat[8] = 2 if flux else int(type(f) is so.ScreenedFrame)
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
    expected = (MIXED_CHEMISTRY, so.SCREENED_OXIDATION, ao.ACTIVATED_OXIDATION)[stat[8]].forces(child)
    check(vectors(kick, n) == expected.kick, f"accelerated kick at {child.tick}")
    raw = wire.raw[: 32 * (ticks + 1)]
    check(
        int.from_bytes(raw[-32:-16], "little", signed=True) == energy(child, expected),
        f"accelerated energy at {child.tick}",
    )
    return child, expected, raw, list(stat[:6]) + ([stat[9]] if flux and vacuum else []) + ([stat[7]] if vacuum else [])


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


def simulate(out: Path, *, fresh: bool = False, screened: bool = False, draw: int | None = None) -> None:
    start = time.process_time()
    if draw is not None:
        box_rates()
    out.mkdir(parents=True, exist_ok=False)
    f = prepare(fresh=fresh, screened=screened, draw=draw)
    bath = NEW_BATH if fresh else BATH
    registration = FRESH if fresh else REG
    if draw is not None:
        bath = heat_bath.SpeciesRadialLaw(f.seed - 1, PERIOD, TEMP, TEMP)
        registration = BOX_PIN
        if draw >= 4:
            freeze_e()
            registration = PIN_E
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
    if fresh or draw is not None:
        data["law"] = f.identity[2]
    if draw is not None:
        data.update(
            draw=draw,
            placement=f.seed - 2,
            bath=bath.seed,
            preparation=f.seed,
            carbon_marks=[ao.sheet(f.seed, i) for i, s in enumerate(f.species) if s == carbon.C and not screened],
        )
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


def sample_arm(rng: random.Random, kt: float = KT) -> V:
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
        if qct._accept(rng, (v - a) / carbon.F + float(depth) + 1e-6, kt):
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


def encounter(
    f: mixed.Frame,
    name: str,
    target: paths.Triple | None = None,
    lag: int = 0,
    *,
    reverse: bool = False,
    deadline_fs: int = 1200,
    checkpoint: tuple[dict[int, tuple[str, str]], dict[str, str]] | None = None,
) -> dict[str, object]:
    """Follow every bond change. A matched cluster uses the supplied target and no exit classifier."""
    origin = energy(f, f.forces())
    defect = peak = 0
    first = since = at_lag = -1
    held = ever_hoco = 0
    current = None
    limit = lag + paths.WAIT + math.ceil(50 / qct.DT) if target else math.ceil(deadline_fs / qct.DT)
    limit = (limit + 7) // 8 * 8
    status = "open"
    g: paths.Graph = ()
    while f.tick < limit:
        start = f.tick
        old = origin - defect
        panel = min(PERIOD, limit - start)
        if checkpoint:
            for boundary in checkpoint[0]:
                if start < boundary:
                    panel = min(panel, boundary - start)
        f, ev, wire, stat = advance(f, panel, vacuum=True)
        if checkpoint and f.tick in checkpoint[0]:
            expected, tag = checkpoint[0][f.tick]
            check(f.root() == expected, "followup prefix")
            checkpoint[1][tag] = json.dumps(ev.bonds, separators=(",", ":"))
        # The final guard can interrupt a block. Keep all completed phases.
        _, defect, part = audit(wire, old, 0, defect, origin, partial=True)
        peak = max(peak, part)
        events = graphs()
        check(events[-1][1] == ev.bonds, "scatter bonds")
        if reverse and stat[-2]:
            status = "recross"
            break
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
                    status = "exchange" if reverse and pair != (0, 1) else "return"
                    break
        if stat[-1]:
            status = "guard"
            break
    check(10 * peak <= DEN, "isolated drift")
    if checkpoint:
        checkpoint[1]["terminal"] = json.dumps(ev.bonds, separators=(",", ":"))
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


def verify(*, flux: bool = False) -> None:
    rng = random.Random(362234)
    active = 0
    seeds: dict[int, int] = {}
    if flux:
        for nonce in range(1000000):
            mark = ao.sheet(nonce, 1)
            seeds.setdefault(mark, nonce)
            if {0, 1, 2, 3, 4} <= seeds.keys():
                break
        check({0, 1, 2, 3, 4} <= seeds.keys(), "missing sheet")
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
        cls = ao.FluxFrame if flux else so.ScreenedFrame
        f = cls(18 * Q, sp, xyz, (b.ZERO,) * len(sp), seed=seeds[i % 5] if flux else i)
        if f.forces().potential != mixed.Frame(f.box, sp, xyz, f.p, seed=f.seed).forces().potential:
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
    if flux:
        print("96 activated blocks exact, active starting motifs", active, "seeds", seeds)
        return
    for flag in (False, True):
        frame = prepare(fresh=True, screened=flag)
        frame = contact(frame, frame.forces(), NEW_BATH)[0]
        result, ev, _, _ = advance(frame, 8)
        law = so.SCREENED_OXIDATION if flag else MIXED_CHEMISTRY
        receipt = law.audit_block(law.genesis(frame, Fraction(1, 10)))
        check(receipt.state.frame == result and receipt.energies[-1] == energy(result, ev), "fresh genesis")
    print("96 screened blocks exact, active starting motifs", active, "both paired genesis blocks exact")


STEM_C = "2027-01-01_rm36c_"
PIN_C = "85118f893a86d5bc7134bf7358cc455b90a6a14dff7ce90fb927291317a5997b"
CHANNELS = ("O2", "HO2", "O")
ATOM_MU = MASS[1] * MASS[3] / (1024 * (MASS[1] + MASS[3]))


def freeze(suffix: str, pin: str) -> None:
    path = ROOT / "runs" / (STEM_C + suffix)
    check(sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == pin, "RM-36c freeze " + suffix)


def conditioned(seed: int, name: str, pilot: bool) -> int:
    """Rejection on independent preparation nonces, never on trajectories."""
    rng = random.Random(f"sheet:{name}:{seed}")
    bit = 1 << CHANNELS.index(name)
    while True:
        nonce = rng.getrandbits(63)
        mark = ao.sheet(nonce, 0)
        if (pilot and mark == 3) or (not pilot and mark & bit):
            return nonce


def surface_pair(
    name: str, seed: int, nonce: int, temperature: int = TEMP
) -> tuple[ao.FluxFrame, ao.FluxFrame] | None:
    """Sample positive atomic normal flux and its centered momentum reverse."""
    rng = random.Random(f"{name}:{seed}")
    sp = (3, 1, *CELLS[name])
    kt = qct.KB * temperature
    offset = qct._geometry(rng, kt, 9, CELLS[name])
    arm = sample_arm(rng, kt)
    j = len(sp) - 1 - rng.randrange(2)
    mid = (VAC // 2,) * 3
    hit = add(mid, (9 * Q // 4, 0, 0))
    shift = add(hit, offset[j - 2], -1)
    x = (mid, add(mid, arm), *(add(shift, d) for d in offset))
    far = 2 * len(sp) - 3 - j
    delta = add(x[far], mid, -1)
    if b.dot(delta, delta) <= (5 * Q // 2) ** 2:
        return None
    graph = mixed.neighbours(VAC, x)
    internal = {e: d for e, d in graph.items() if not e[0] < 2 <= e[1]}
    expected = mixed.evaluate(sp, internal)
    ev = ao.activated(sp, graph, seed=nonce, temperature=temperature)
    peak = ao.PEAKS[CHANNELS.index(name)]
    if ev.potential != expected.potential + (peak << 19) or ev.kick != expected.kick or ev.bonds != expected.bonds:
        return None
    mass = [MASS[s] for s in sp]
    vel = [[rng.gauss(0, math.sqrt(kt * 1024 / (w * qct.AMU))) for _ in range(3)] for w in mass]
    midpoint = (vel[0][0] * mass[0] + vel[j][0] * mass[j]) / (mass[0] + mass[j])
    speed = math.sqrt(2 * kt * rng.expovariate(1) / (qct.AMU * ATOM_MU))
    vel[0][0] = midpoint + speed * mass[j] / (mass[0] + mass[j])
    vel[j][0] = midpoint - speed * mass[0] / (mass[0] + mass[j])
    com = [sum(w * v[k] for w, v in zip(mass, vel, strict=True)) / sum(mass) for k in range(3)]
    p = [
        sub.vector(*(round(16 * Q * DT_FS * w * (v[k] - com[k])) for k in range(3)))
        for w, v in zip(mass, vel, strict=True)
    ]
    p[1] = sub.vector(*(-sum(v[k] for i, v in enumerate(p) if i != 1) for k in range(3)))

    def frame(sign: int) -> ao.FluxFrame:
        g = ao.FluxFrame(
            VAC, sp, x, b.plus(sub.scale(tuple(p), sign), ev.kick, -1), seed=nonce, temperature=temperature
        )
        check(g.momentum() == b.ZERO, "surface momentum")
        return g

    return frame(1), frame(-1)


def flux_trial(job: tuple[str, int, bool, int]) -> dict[str, Any]:
    name, i, pilot, temperature = job
    seed = (370100000 if pilot else 370200000) + 100000 * CHANNELS.index(name) + i
    if temperature != TEMP:
        check(name == "O2" and not pilot, "off-design channel")
        seed = 371000000 + 1000 * temperature + i
    nonce = conditioned(seed, name, pilot)
    row: dict[str, Any] = dict(
        i=i,
        seed=seed,
        nonce=nonce,
        mark=ao.sheet(nonce, 0),
        reverse="na",
        forward="na",
        success=0,
        retained=0,
        drift=0.0,
        back_root="",
        end_root="",
    )
    if name == "O":
        f = replace(launch(name, seed, ao.FluxFrame)[0], seed=nonce)
    else:
        pair = surface_pair(name, seed, nonce, temperature)
        if pair is None:
            row["reverse"] = "excluded"
            return row
        f, rev = pair
        back = encounter(rev, name, reverse=True)
        row.update(reverse=back["status"], drift=back["peak_eV"], back_root=back["end"])
        if back["status"] != "return":
            return row
    result = encounter(f, name)
    row.update(
        forward=result["status"],
        success=result["ever"] if name == "O" else int(result["status"] == "product"),
        retained=result["retained200"],
        drift=max(row["drift"], float(str(result["peak_eV"]))),
        end_root=result["end"],
    )
    return row


def incident_scale(name: str, temperature: int = TEMP) -> float:
    if name == "O":
        return coefficient(name)
    height = ao.PEAKS[CHANNELS.index(name)] / carbon.F
    kt = qct.KB * temperature
    return 2 * math.pi * 2.25**2 * math.sqrt(8 * kt / (math.pi * qct.AMU * ATOM_MU)) * math.exp(-height / kt) * 1e-9


def lindemann(high: float) -> float:
    r = 8.31446261815324 / 4.184
    low = 1.4e21 * TEMP**-2.1 * math.exp(-5500 / (r * TEMP)) / 6.02214076e23**2
    limit = low * (sum(INITIAL.values()) + 1.5 * INITIAL["H2"] + 0.9 * INITIAL["CO"]) * 1e24 / SIDE**3
    return high * limit / (high + limit)


def flux_campaign(out: Path, pilot: bool, workers: int, temperature: int = TEMP) -> None:
    import multiprocessing as mp

    freeze("qct_REGISTRATION.md", PIN_C)
    if not pilot:
        freeze("fit_REGISTRATION.md", FIT_PIN)
    out.mkdir(exist_ok=False)
    library()
    table: list[dict[str, object]] = []
    with mp.get_context("fork").Pool(workers) as pool:
        for j, name in enumerate(CHANNELS[:2] if pilot else CHANNELS if temperature == TEMP else ("O2",)):
            rows: list[dict[str, Any]] = []
            for stop in (512, 2048) if pilot else ((512,) if name == "O" or temperature != TEMP else (1536,)):
                for row in pool.imap(
                    flux_trial, ((name, i, pilot, temperature) for i in range(len(rows), stop)), chunksize=4
                ):
                    rows.append(row)
                    if len(rows) % 256 == 0:
                        print(name, len(rows), sum(a["success"] for a in rows), flush=True)
                hits = sum(a["success"] for a in rows)
                if hits >= 8:
                    break
            n = len(rows)
            raw = out / (name + ".tsv")
            write_table(raw, rows)
            opened = incident_scale(name, temperature)
            unthinned = opened * hits / n
            target = reference(name) if temperature == TEMP else 4.2e-12 * math.exp(-24000 / temperature)
            width = (
                min(ao.BINS, round(ao.BINS * target / unthinned))
                if pilot and hits
                else (ao.BINS if pilot else ao.WIDTHS[j])
            )
            scale = opened * width / ao.BINS
            k = scale * hits / n
            lo, hi = interval(hits, n)
            backwards = Counter(a["reverse"] for a in rows)
            forward = Counter(a["forward"] for a in rows)
            censored = sum(
                not a["success"] and any(a[d] in ("open", "guard") for d in ("reverse", "forward")) for a in rows
            )
            summary = dict(
                channel=name,
                N=n,
                width=width,
                success=hits,
                retained200=sum(a["retained"] for a in rows),
                reverse=json.dumps(backwards, sort_keys=True),
                forward=json.dumps(forward, sort_keys=True),
                max_drift_eV=max(a["drift"] for a in rows),
                surface_scale=opened,
                unthinned=unthinned,
                k=k,
                lo95=lo * scale,
                hi95=hi * scale,
                k_all_censored=scale * (hits + censored) / n,
                target=target,
                ratio=k / target,
                ode_k=lindemann(k) if name == "O" else k,
                sha256=sha256(raw.read_bytes()).hexdigest(),
            )
            print(summary, flush=True)
            table.append(summary)
            write_table(out / "summary.tsv", table)


FIT_PIN = "cf95f9c905972f3f18fd6e451f83a1985f9e10f39ff9519df310934fc1d14139"

BOX_PIN = "9b7e2088b1e1928a447b4ab4c2ebfdc0d0bb5f1e8ca6dde1e7510bbe76e77da1"
RATE_PIN = "2f39c32870f792e25018bc704b0b6cd5d34ad8c5bc73235a9b95952414925e51"


def box_rates() -> dict[str, float]:
    freeze("REGISTRATION.md", BOX_PIN)
    freeze("fit_REGISTRATION.md", FIT_PIN)
    freeze("qct_REGISTRATION.md", PIN_C)
    freeze("qct.tsv", RATE_PIN)
    with (ROOT / "runs" / (STEM_C + "qct.tsv")).open(encoding="utf8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    check(tuple(r["channel"] for r in rows) == CHANNELS, "missing channel")
    check(tuple(int(r["width"]) for r in rows) == ao.WIDTHS, "changed calibration")
    for r in rows:
        check(
            1 / 3 <= float(r["k"]) / reference(r["channel"]) <= 3 and float(r["max_drift_eV"]) <= 0.1,
            "failed isolated gate",
        )
    return {r["channel"]: float(r["ode_k"]) for r in rows}


def pair_check(draw: int) -> None:
    box_rates()
    left = prepare(draw=draw, screened=True)
    right = prepare(draw=draw)
    check(left.species == right.species and left.x == right.x and left.seed == right.seed, "unpaired placement")
    check(left.root() != right.root(), "domain separation")
    check(left.forces() == right.forces(), "genesis potential")
    bath = heat_bath.SpeciesRadialLaw(left.seed - 1, PERIOD, TEMP, TEMP)
    for f in (left, right):
        frame = contact(f, f.forces(), bath)[0]
        check(frame.p == contact(left, left.forces(), bath)[0].p, "unpaired momentum")
        law = ao.ACTIVATED_OXIDATION if type(f) is ao.FluxFrame else so.SCREENED_OXIDATION
        child, ev, wire, _ = advance(frame, 8)
        rec = law.audit_block(law.genesis(frame, Fraction(1, 10)))
        check(child == rec.state.frame and rec.energies[-1] == energy(child, ev), "genesis verification")
        check(
            tuple(int.from_bytes(wire[i : i + 16], "little", signed=True) for i in range(0, len(wire), 32))
            == rec.energies,
            "genesis energies",
        )
    print("initial pair exact", draw, flush=True)


def hashes(folder: Path) -> dict[str, str]:
    files = ("audit.tsv", "census.tsv", "metadata.json", "starts.jsonl", "links.jsonl")
    return {Path(name).stem + "_sha256": sha256((folder / name).read_bytes()).hexdigest() for name in files}


STEM_E = "2027-01-01_rm36e_"
PIN_E = "75b3f6555c81d5023e4954abd9e4b089706da3f620052e3def28c2025ae14964"
RATES_E = "f45732d7dfe6334bec8e49b900ab06fa7396a6cba66c38d513829318d7457d1b"
RECEIPTS_C = "eb8f026e7b741c804e56952147e7065499d24c0da1d39ec3107294cba52dedf8"
GATES_C = "814f10bea908d8a1524719e98c318d52a5698acf4bb263d91ef3f67b48a87dfc"


def freeze_e() -> None:
    for suffix, pin in (("REGISTRATION.md", PIN_E), ("rates_REGISTRATION.md", RATES_E)):
        path = ROOT / "runs" / (STEM_E + suffix)
        check(sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == pin, "RM-36e " + suffix)
    freeze("receipts.tsv", RECEIPTS_C)
    freeze("gates.tsv", GATES_C)


def read_box(
    source: Path, law: int, draw: int, ticks: list[int], audits: list[dict[str, object]], *, repaired: bool
) -> tuple[dict[int, dict[str, int]], dict[str, object]]:
    """Shared RM-36c/e checks and summaries. Recompute every stream digest."""
    folder = source / f"law{law}_{draw}"
    meta = json.loads((folder / "metadata.json").read_bytes())
    check(
        (meta["registration"], meta["tick"], meta["blocks"], meta["law"], meta["draw"])
        == (BOX_PIN if draw < 4 else PIN_E, POINTS[-1], POINTS[-1] // 8, law, draw),
        "identity or duration",
    )
    check(meta["element_counts"] == dict(H=67, O=103, N=32, C=24), "inventory")
    check(
        (meta["placement"], meta["bath"], meta["preparation"]) == tuple(363231 + 1000 * draw + i for i in range(3)),
        "seeds",
    )
    counts = _census(folder / "census.tsv", ticks)
    with (folder / "audit.tsv").open(encoding="utf8") as f:
        log = list(csv.DictReader(f, delimiter="\t"))
    check([int(r["tick"]) for r in log] == list(range(PERIOD, POINTS[-1] + 1, PERIOD)), "missing receipt")
    check(log[-1]["root"] == meta["root"] and meta["den"] == DEN, "chain")
    for r in log:
        check(sum(int(r[a]) for a in ("gas", "heat", "defect")) == meta["energy0"], "energy closure")
        check(10 * abs(int(r["defect"])) <= 10 * int(r["peak_abs_segment"]) <= DEN, "energy band")
        audits.append(dict(law=law, draw=draw, **r))
    check(max(int(r["peak_abs_segment"]) for r in log) == meta["max_residual"], "peak")
    digest = hashes(folder)
    if repaired and draw < 4:
        with (ROOT / "runs" / (STEM_C + "receipts.tsv")).open(encoding="utf8") as stream:
            (old,) = (
                r for r in csv.DictReader(stream, delimiter="\t") if (int(r["law"]), int(r["draw"])) == (law, draw)
            )
        check(all(meta[k] == old[k] for k in ("initial_root", "frame_root", "root")), "original roots")
        check(all(v == old[k] for k, v in digest.items()), "original streams")
    repeat = source / f"repeat{law}_{draw}"
    replay = "unrequested"
    if repeat.exists():
        check(hashes(repeat) == digest, "replay")
        replay = "identical"
    if law == 25 and draw == (4 if repaired else 0):
        check(replay == "identical", "missing primary repeat")
    if repaired and draw < 4:
        replay = "pinned"
    keys = (
        "placement",
        "bath",
        "preparation",
        "initial_root",
        "frame_root",
        "root",
        "energy0",
        "initial_heat",
        "initial_recoil",
        "tick",
        "blocks",
        "element_counts",
        "marks",
        "carbon_marks",
        "max_residual",
        "den",
        "counters",
    )
    temp = sum(meta["temperatures"][s] * n for s, n in meta["element_counts"].items()) / 226
    receipt = dict(
        law=law,
        draw=draw,
        **{k: meta[k] for k in keys},
        peak_eV=meta["max_residual"] / DEN,
        temperature=temp,
        replay=replay,
        **digest,
    )
    return counts, receipt


def replication(source: Path, out: Path) -> None:
    rates = box_rates()
    ticks = list(range(0, POINTS[-1] + 1, 4096))
    means = ref.integrate(INITIAL, SIDE, ticks, oxidation=rates)
    fine = ref.integrate(INITIAL, SIDE, [0, *POINTS], oxidation=rates, subdivisions=2)
    plain = ref.integrate(INITIAL, SIDE, [0, *POINTS])
    no_capture = ref.integrate(INITIAL, SIDE, [0, *POINTS], oxidation=rates, retain=False)
    old_air = ref.integrate(INITIAL, SIDE, [0, *POINTS], oxidation=rates, air=31)
    error = max(abs(means[t][s] - fine[t][s]) for t in POINTS for s in ref.SPECIES)
    check(error <= 1e-6, "ODE convergence")
    print("RK4 maximum change", error)
    rate_rows: list[dict[str, object]] = [
        dict(source=r.source, channel=r.channel, reactants="+".join(r.reactants), products="+".join(r.products), k=r.k)
        for r in ref.rates(oxidation=rates)
    ]
    write_table(out / (STEM_C + "rates.tsv"), rate_rows)
    series: list[dict[str, object]] = []
    gates: list[dict[str, object]] = []
    receipts: list[dict[str, object]] = []
    audits: list[dict[str, object]] = []
    histories: list[dict[str, object]] = []
    identities: list[dict[str, object]] = []
    for law in (24, 25):
        draws = []
        for draw in range(4):
            folder = source / f"law{law}_{draw}"
            counts, receipt = read_box(source, law, draw, ticks, audits, repaired=False)
            receipts.append(receipt)
            draws.append(counts)
            histories.append(retention(folder, law, draw, counts, identities))
            for t in ticks:
                series.append(dict(law=law, draw=draw, tick=t, **counts[t]))
        for t in POINTS:
            for s in ("CO2", "OH", "H2O", "NO"):
                values = [counts[t][s] for counts in draws]
                gate = ref.pooled_gate(means[t][s], values)
                gates.append(
                    dict(
                        law=law,
                        tick=t,
                        ps=t * qct.DT / 1000,
                        species=s,
                        pooled_without_new_channels=4 * plain[t][s],
                        pooled_without_ho2_proxy=4 * no_capture[t][s],
                        pooled_with_old_air=4 * old_air[t][s],
                        halfstep_error=abs(fine[t][s] - means[t][s]),
                        **{f"d{i}": n for i, n in enumerate(values)},
                        **gate,
                    )
                )
        print("law", law, sum(r["status"] == "PASS" for r in gates if r["law"] == law), "/12")
    for name, rows in (
        ("series", series),
        ("audit", audits),
        ("receipts", receipts),
        ("gates", gates),
        ("history", histories),
        ("identities", identities),
    ):
        write_table(out / (STEM_C + name + ".tsv"), rows)
    write_table(out / (STEM_C + "means.tsv"), [dict(tick=t, **means[t]) for t in ticks])


def retention(
    folder: Path, law: int, draw: int, counts: dict[int, dict[str, int]], identities: list[dict[str, object]]
) -> dict[str, object]:
    """Diagnostic only. Reconstruct all exported snapshots from independent bond streams."""
    frame = prepare(draw=draw, screened=law == 24)
    trace = paths.read(folder / "links.jsonl", frame.species)
    for t, row in counts.items():
        graph = trace.g[trace.at(t)]
        edges = tuple((i, j) for i, v in enumerate(graph) for j in v if i < j)
        check(census(frame, b.Evaluation(0, frame.p, edges)) == row, "reconstructed graph")
    starts: dict[paths.Triple, int] = {}
    seen: dict[paths.Triple, tuple[int, str]] = {}
    routes: Counter[str] = Counter()
    total = longest = entries = survive = 0
    for i, (t, current) in enumerate(zip(trace.t, trace.co2, strict=True)):
        if i:
            total += (t - trace.t[i - 1]) * len(starts)
        for key in starts.keys() - current:
            span = t - 1 - starts.pop(key)
            longest = max(longest, span)
            survive += int(span >= paths.WAIT)
        for key in current - starts.keys():
            entries += 1
            starts[key] = t
            if key not in seen:
                source, _, via = trace.source(i, key, 5)
                route = "HOCO" if via else source[0]
                seen[key] = (t, route)
                routes[route] += 1
        # The bond stream is piecewise constant. Include a checkpoint
        # exactly on a change in its new interval.
        stop = trace.t[i + 1] if i + 1 < len(trace.t) else paths.END + 1
        for point in POINTS:
            if t <= point < stop:
                check(len(starts) == counts[point]["CO2"], "checkpoint CO2")
                for key, start in sorted(starts.items()):
                    c, a, z = key
                    born, origin = seen[key]
                    identities.append(
                        dict(
                            law=law,
                            draw=draw,
                            tick=point,
                            C=c,
                            O1=a,
                            O2=z,
                            mark=ao.sheet(frame.seed, c) if law == 25 else "NA",
                            first_tick=born,
                            first_source=origin,
                            spell_start=start,
                            continuous_fs=(point - start) * qct.DT,
                        )
                    )
    total += (paths.END - trace.t[-1]) * len(starts)
    for start in starts.values():
        span = paths.END - start
        longest = max(longest, span)
        survive += int(span >= paths.WAIT)
    check(len(starts) == counts[paths.END]["CO2"], "final triples")
    return dict(
        law=law,
        draw=draw,
        graphs=len(trace.t),
        checked=len(counts),
        CO2_phase_mean=total / paths.END,
        distinct=len(seen),
        entries=entries,
        spells_200fs=survive,
        longest_fs=longest * qct.DT,
        first_routes=json.dumps(routes, sort_keys=True),
        final_ages_fs=json.dumps(sorted((paths.END - t) * qct.DT for t in starts.values())),
    )


def predictions_e(out: Path) -> tuple[dict[int, dict[str, float]], dict[int, dict[str, float]]]:
    """The reference is independent of the trajectory directory."""
    rates = box_rates()
    old = ref.rates(oxidation=rates)
    net = ref.rm36e_rates(rates)
    times = [0, *POINTS]
    measured = ref.integrate(INITIAL, SIDE, times, oxidation=rates)
    y, flux = ref.solve(INITIAL, SIDE, times, net)
    fine, fine_flux = ref.solve(INITIAL, SIDE, times, net, subdivisions=2)
    check(len(net) == len({(r.reactants, r.products) for r in net}) == 17, "network")
    means: list[dict[str, object]] = []
    inputs: list[dict[str, object]] = []
    tests: list[dict[str, object]] = []
    baseline = {(r.reactants, r.products): r for r in old}
    variants: dict[str, tuple[ref.Rate, ...]] = {}
    for i, term in enumerate(net):
        prior = baseline.get((term.reactants, term.products))
        if prior != term:
            reverted = prior if prior else replace(term, k=0.0)
            variants["revert_" + term.channel] = (*net[:i], reverted, *net[i + 1 :])
        if term.channel == "N+O+M":
            variants["all_air"] = (*net[:i], replace(term, k=term.k * 125 / 56), *net[i + 1 :])
        inputs.append(
            dict(
                source=term.source,
                channel=term.channel,
                reactants="+".join(term.reactants),
                products="+".join(term.products),
                old_k=prior.k if prior else "absent",
                k=term.k,
                **{f"extent4_{t}": 4 * flux[t][i] for t in POINTS},
            )
        )
    check(len(variants) == 7, "sensitivity list")
    for t in POINTS:
        for s in ref.SPECIES:
            value = INITIAL.get(s, 0) + math.fsum(
                (r.products.count(s) - r.reactants.count(s)) * v for r, v in zip(net, flux[t], strict=True)
            )
            check(math.isclose(value, y[t][s], rel_tol=0, abs_tol=1e-9), "flux closure " + s)
            means.append(
                dict(
                    tick=t,
                    species=s,
                    old=measured[t][s],
                    mean=y[t][s],
                    fine=fine[t][s],
                    error=abs(y[t][s] - fine[t][s]),
                    closure_error=abs(value - y[t][s]),
                )
            )
    error = max(abs(y[t][s] - fine[t][s]) for t in POINTS for s in ref.SPECIES)
    change = max(abs(v - w) for t in POINTS for v, w in zip(flux[t], fine_flux[t], strict=True))
    print("max count and extent changes", error, change, flush=True)
    check(max(error, change) <= 1e-6, "convergence")
    for label, network in variants.items():
        alt, _ = ref.solve(INITIAL, SIDE, times, network)
        for t in POINTS:
            tests.append(dict(scenario=label, tick=t, **{s: 4 * v for s, v in alt[t].items()}))
    for name, rows in (("rates", inputs), ("means", means), ("sensitivity", tests)):
        write_table(out / (STEM_E + name + ".tsv"), rows)
    return measured, y


def settled(age: float) -> bool:
    """Continuous age in fs at the vote. No credit at exactly 200 fs."""
    check(math.isfinite(age) and age >= 0, "spell age")
    return age > 200.0


def score_e(source: Path, out: Path, *, holdout: bool) -> None:
    """Reproduce all 24 original gates, then apply the two separate changes."""
    freeze_e()
    measured, y = predictions_e(out)
    with (ROOT / "runs" / (STEM_C + "gates.tsv")).open(encoding="utf8") as stream:
        original = {(int(r["law"]), int(r["tick"]), r["species"]): r for r in csv.DictReader(stream, delimiter="\t")}
    ticks = list(range(0, POINTS[-1] + 1, 4096))
    receipts: list[dict[str, object]] = []
    identities: list[dict[str, object]] = []
    audits: list[dict[str, object]] = []
    history: list[dict[str, object]] = []
    votes: list[dict[str, object]] = []
    gates: list[dict[str, object]] = []
    arms = [("replay24", 24, 0), ("replay25", 25, 0)]
    if holdout:
        arms.append(("held25", 25, 4))
    for arm, law, start in arms:
        for d in range(start, start + 4):
            folder = source / f"law{law}_{d}"
            counts, receipt = read_box(source, law, d, ticks, audits, repaired=True)
            receipts.append(dict(arm=arm, registration=PIN_E if start else BOX_PIN, **receipt))
            live: list[dict[str, object]] = []
            history.append(retention(folder, law, d, counts, live))
            for row in live:
                row["settled"] = int(settled(float(str(row["continuous_fs"]))))
            identities.extend(live)
            for t in POINTS:
                chosen = [r for r in live if r["tick"] == t]
                check(len(chosen) == counts[t]["CO2"], "occupancy")
                kept = sum(r["settled"] == 1 for r in chosen)
                votes.append(
                    dict(arm=arm, law=law, draw=d, tick=t, **counts[t], transient=len(chosen) - kept, settled=kept)
                )
        for t in POINTS:
            rows = [r for r in votes if r["arm"] == arm and r["tick"] == t]
            check([r["draw"] for r in rows] == list(range(start, start + 4)), "pool")
            for species in ("CO2", "OH", "H2O", "NO"):
                raw = [int(str(r[species])) for r in rows]
                primary = [int(str(r["settled"])) for r in rows] if species == "CO2" else raw
                before = ref.pooled_gate(measured[t][species], raw)
                if not start:
                    old = original.pop((law, t, species))
                    check(raw == [int(old[f"d{i}"]) for i in range(4)], "prior samples")
                    check(all(str(before[k]) == old[k] for k in ("observed", "band", "status", "draws")), "prior gate")
                    check(
                        all(
                            math.isclose(float(str(before[k])), float(old[k]), rel_tol=1e-12, abs_tol=1e-12)
                            for k in ("expected", "lo", "hi")
                        ),
                        "prior bounds",
                    )
                gates.append(
                    dict(
                        arm=arm,
                        law=law,
                        tick=t,
                        ps=t * qct.DT / 1000,
                        species=species,
                        raw=sum(raw),
                        old_expected=before["expected"],
                        old_lo=before["lo"],
                        old_hi=before["hi"],
                        old_raw=before["status"],
                        old_residence=ref.pooled_gate(measured[t][species], primary)["status"],
                        new_raw=ref.pooled_gate(y[t][species], raw)["status"],
                        **ref.pooled_gate(y[t][species], primary),
                    )
                )
        print(
            arm,
            "passed /12",
            {
                key: sum(r[key] == "PASS" for r in gates if r["arm"] == arm)
                for key in ("old_raw", "old_residence", "new_raw", "status")
            },
            flush=True,
        )
    check(not original, "incomplete prior gates")
    for suffix, rows in (
        ("receipts", receipts),
        ("identities", identities),
        ("history", history),
        ("votes", votes),
        ("gates", gates),
    ):
        write_table(out / (STEM_E + suffix + ".tsv"), rows)
    if holdout:
        write_table(out / (STEM_E + "audit.tsv"), [r for r in audits if int(str(r["draw"])) >= 4])

        # Diagnostic only, after all gates are fixed.
        exposure_e(source, out, receipts)


EXPOSURE_E = "169a3abcbeba6e947ce7be035818dba6332e4b0c7c36e33e6ec10b74a7b28d52"
PRIOR_EXPOSURE = "d1de716d5f3c798c60657898906397147a1ed2801f7fba804f960dd23b718e81"


def pair_phases(trace: paths.Trace, frame: mixed.Frame, net: tuple[ref.Rate, ...]) -> dict[int, list[int]]:
    """Integrate simultaneous isolated populations, excluding the vote phase itself."""
    totals = {t: [0] * len(net) for t in POINTS}
    for i, (tick, graph) in enumerate(zip(trace.t, trace.g, strict=True)):
        until = trace.t[i + 1] if i + 1 < len(trace.t) else POINTS[-1]
        bonds = tuple((u, v) for u, row in enumerate(graph) for v in row if u < v)
        counts = census(frame, b.Evaluation(0, frame.p, bonds))
        for t in POINTS:
            span = min(t, until) - tick
            if span > 0:
                for j, r in enumerate(net):
                    left, right = r.reactants
                    totals[t][j] += span * counts[left] * counts[right]
    return totals


def exposure_e(source: Path, out: Path, receipts: list[dict[str, object]]) -> None:
    """Secondary diagnostic only. Always run after emitting the gates."""

    def pin(path: Path, expected: str) -> None:
        check(sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == expected, "exposure pin")

    pin(ROOT / "runs" / (STEM_E + "exposure_REGISTRATION.md"), EXPOSURE_E)
    prior = ROOT / "runs" / "2027-01-01_rm36d_exposure.tsv"
    pin(prior, PRIOR_EXPOSURE)
    with prior.open(encoding="utf8") as f:
        known = {(int(r["tick"]), r["route"]): int(r["pair_phases"]) for r in csv.DictReader(f, delimiter="\t")}
    check(len(known) == 24, "RM-36d exposure rows")
    net = ref.rm36e_rates(box_rates())
    results: list[dict[str, object]] = []
    for arm in ("replay24", "replay25", "held25"):
        draws = [r for r in receipts if r["arm"] == arm]
        check(len(draws) == 4, "exposure pool")
        data: list[dict[int, list[int]]] = []
        for row in draws:
            law, d = int(str(row["law"])), int(str(row["draw"]))
            frame = prepare(draw=d, screened=law == 24)
            path = source / f"law{law}_{d}" / "links.jsonl"
            check(sha256(path.read_bytes()).hexdigest() == row["links_sha256"], "links changed")
            data.append(pair_phases(paths.read(path, frame.species), frame, net))
        for t in POINTS:
            for j, term in enumerate(net):
                pair = "+".join(term.reactants)
                name = "CO+O(+M)" if pair == "CO+O" else pair
                samples = [x[t][j] for x in data]
                total = sum(samples)
                if arm == "replay25" and (t, name) in known:
                    check(total == known.pop((t, name)), "historical pair exposure")
                results.append(
                    dict(
                        arm=arm,
                        tick=t,
                        term=j + 1,
                        reactants=pair,
                        products="+".join(term.products),
                        **{f"box{i}": n for i, n in enumerate(samples)},
                        pair_phases=total,
                        conditioned=total * qct.DT * 1e9 / SIDE**3 * term.k,
                    )
                )
    check(not known, "incomplete RM-36d comparison")
    write_table(out / (STEM_E + "exposure.tsv"), results)
    print("matched all 24 prior pair sums", flush=True)


def proximity(source: Path, out: Path) -> None:
    """Post hoc physical distances for the scored CO2 graph components."""
    box_rates()
    with (out / (STEM_C + "identities.tsv")).open(encoding="utf8") as stream:
        identities = list(csv.DictReader(stream, delimiter="\t"))
    rows: list[dict[str, object]] = []
    for law in (24, 25):
        for draw in range(4):
            folder = source / f"law{law}_{draw}"
            base = prepare(draw=draw, screened=law == 24)
            with (folder / "audit.tsv").open(encoding="utf8") as stream:
                wire = {int(r["tick"]): r["wire_sha256"] for r in csv.DictReader(stream, delimiter="\t")}
            with (folder / "starts.jsonl").open(encoding="utf8") as stream:
                for t, x, p, k in map(json.loads, stream):
                    if t + PERIOD not in POINTS:
                        continue
                    parent = replace(base, x=tuple(map(tuple, x)), p=tuple(map(tuple, p)), tick=t)
                    check(parent.forces().kick == tuple(map(tuple, k)), "restart kick")
                    frame, ev, raw, _ = advance(parent, PERIOD)
                    check(sha256(raw).hexdigest() == wire[frame.tick], "checkpoint replay")
                    graph = paths.adjacency(len(frame.x), ev.bonds)
                    for row in identities:
                        if (int(row["law"]), int(row["draw"]), int(row["tick"])) != (law, draw, frame.tick):
                            continue
                        triple = tuple(int(row[k]) for k in ("C", "O1", "O2"))
                        check(paths.product(frame.species, graph, triple[0]) == triple, "checkpoint product")
                        pairs = []
                        for i in triple:
                            for j in range(len(frame.x)):
                                if j in triple:
                                    continue
                                dist2 = sum(
                                    ((frame.x[i][a] - frame.x[j][a] + frame.box // 2) % frame.box - frame.box // 2) ** 2
                                    for a in range(3)
                                )
                                pairs.append((dist2, i, j))
                        near, u, v = min(pairs)
                        h, o, z = min(a for a in pairs if a[1] != triple[0] and frame.species[a[2]] == 0)
                        rows.append(
                            dict(
                                law=law,
                                draw=draw,
                                tick=frame.tick,
                                C=triple[0],
                                O1=triple[1],
                                O2=triple[2],
                                nearest_inside=u,
                                nearest_outside=v,
                                outside_species=SYMBOLS[frame.species[v]],
                                nearest_A=math.sqrt(near) / Q,
                                clear_halo=int(near > hoco_saddle.HALO**2),
                                nearest_O=o,
                                nearest_H=z,
                                OH_A=math.sqrt(h) / Q,
                                OH_inner=int(h * 10000 < (130 * Q) ** 2),
                            )
                        )
    check(len(rows) == len(identities), "missing checkpoint")
    write_table(out / (STEM_C + "proximity.tsv"), rows)
    print("24 pre-checkpoint segments replayed exactly,", len(rows), "snapshot triples")


STEM_D = "2027-01-01_rm36d_"
GEOM_PIN = "83a4e39770d550ee3f629a4d2f85e2845b9e606772d2c9943f8d9d0879a057d0"


def freeze_d(suffix: str, pin: str) -> None:
    data = (ROOT / "runs" / (STEM_D + suffix)).read_bytes().replace(b"\r\n", b"\n")
    check(sha256(data).hexdigest() == pin, "RM-36d freeze " + suffix)


def image_sq(x: sub.Vecs, i: int, j: int, side: int) -> int:
    return sum(((a - b + side // 2) % side - side // 2) ** 2 for a, b in zip(x[i], x[j], strict=True))


def describe_at(
    trace: paths.Trace, f: mixed.Frame, x: sub.Vecs, key: tuple[int, ...], tick: int, incident: int
) -> dict[str, object]:
    """Distances use original IDs, even when census bonds have disappeared."""
    sp = f.species
    g = trace.g[trace.at(tick)]
    outside = [j for j in range(len(sp)) if j not in key]

    def nearest(sites: tuple[int, ...], species: int) -> tuple[int, int, int]:
        return min((image_sq(x, i, j, f.box), i, j) for i in sites for j in outside if sp[j] == species)

    dist, owner, h = nearest(key[1:], 0)
    data: dict[str, object] = dict(
        tick=tick,
        incident=incident,
        near_O=owner,
        near_H=h,
        OH_A=f"{math.sqrt(dist) / Q:.7f}",
        inner=int(100 * dist <= 169 * Q**2),
        center_bonds=trace.partners(g, key[0]),
        donor_bonds=trace.partners(g, incident) if incident >= 0 else "-",
    )
    for s, symbol in enumerate(SYMBOLS):
        if incident >= 0:
            d, _, j = nearest((incident,), s)
            data[symbol] = j
            data["to_" + symbol + "_A"] = f"{math.sqrt(d) / Q:.7f}"
            if s == 0:
                data["intact"] = int(100 * d <= 169 * Q**2)
        else:
            data[symbol] = -1
            data["to_" + symbol + "_A"] = "NA"
            if s == 0:
                data["intact"] = "NA"
    return data


def observe_draw(folder: Path, out: Path, draw: int) -> None:
    """Replay the union of the 200 fs windows and scored segments exactly once."""
    freeze_d("geometry_REGISTRATION.md", GEOM_PIN)
    freeze_d("REGISTRATION.md", "524e39a80336967fa57e6fad704b94a5879b360e6a693ba57bf49415543c9d5c")
    freeze("receipts.tsv", "eb8f026e7b741c804e56952147e7065499d24c0da1d39ec3107294cba52dedf8")
    with (ROOT / "runs" / (STEM_C + "receipts.tsv")).open(encoding="utf8") as stream:
        (receipt,) = (r for r in csv.DictReader(stream, delimiter="\t") if r["law"] == "25" and int(r["draw"]) == draw)
    check(all(receipt[k] == v for k, v in hashes(folder).items()), "source streams")
    base = prepare(draw=draw)
    trace = paths.read(folder / "links.jsonl", base.species)
    with (folder / "audit.tsv").open(encoding="utf8") as stream:
        wire = {int(r["tick"]): r["wire_sha256"] for r in csv.DictReader(stream, delimiter="\t")}
    with (out / (STEM_D + "events.tsv")).open(encoding="utf8") as stream:
        events = [r for r in csv.DictReader(stream, delimiter="\t") if int(r["draw"]) == draw]
    schedules: dict[int, list[tuple[int, tuple[int, ...], int, int]]] = {}
    route: dict[tuple[int, tuple[int, ...]], str] = {}
    look = math.floor(200 / qct.DT)
    for r in events:
        t, ep, end = (int(r[k]) for k in ("tick", "episode", "exit_excl"))
        key = tuple(int(w[1:]) for w in r["ids"].split(","))
        check(r["ids"] == ",".join(SYMBOLS[base.species[j]] + str(j) for j in key), "site order")
        if t == ep:
            route[ep, key] = r["route"]
            first = max(1, t - look)
            for index in range((first - 1) // PERIOD, (t - 1) // PERIOD + 1):
                start = index * PERIOD
                schedules.setdefault(start, []).append((ep, key, max(first, start + 1), min(t, start + PERIOD)))
        for point in POINTS:
            if t <= point < end:
                schedules.setdefault(point - PERIOD, []).append((ep, key, 0, point))
    lib = library()[0]
    lib.rm36_observe.argtypes = [I]
    lib.rm36_observe.restype = None
    lib.rm36_positions.argtypes = [ct.POINTER(I)]
    lib.rm36_positions.restype = LP
    crossings: dict[tuple[int, tuple[int, ...]], dict[str, object]] = {}
    rows: list[dict[str, object]] = []
    n = len(base.species)
    marks = ao.flux_marks(base.species, base.seed, TEMP)
    audited = 0
    lib.rm36_observe(1)
    try:
        with (folder / "starts.jsonl").open(encoding="utf8") as stream:
            for t, x, p, k in map(json.loads, stream):
                if t not in schedules:
                    continue
                parent = replace(base, x=tuple(map(tuple, x)), p=tuple(map(tuple, p)), tick=t)
                check(parent.forces().kick == tuple(map(tuple, k)), "observer kick")
                child, _, raw, _ = advance(parent, PERIOD)
                check(sha256(raw).hexdigest() == wire[child.tick], "observer wire")
                size = I()
                buf = lib.rm36_positions(ct.byref(size))
                check(
                    size.value == 3 * n * (PERIOD + 1)
                    and vectors(buf, n) == parent.x
                    and vectors(buf[3 * n * PERIOD : 3 * n * (PERIOD + 1)], n) == child.x,
                    "position tape",
                )
                audited += 1
                for ep, key, lo, hi in schedules[t]:
                    if lo:
                        for tick in range(hi, lo - 1, -1):
                            offset = (tick - t) * 3 * n
                            o = crossing(buf, offset, 3 * n, key, base.box)
                            if o >= 0:
                                at = vectors(buf[offset : offset + 3 * n], n)
                                crossings[ep, key] = describe_at(trace, base, at, key, tick, o)
                                break
                        if hi < ep:
                            continue
                    cross = crossings.get((ep, key))
                    incident = int(str(cross["incident"])) if cross else -1
                    offset = (hi - t) * 3 * n
                    state = describe_at(trace, base, vectors(buf[offset : offset + 3 * n], n), key, hi, incident)
                    fixed = dict(
                        draw=draw,
                        episode=ep,
                        ids=",".join(SYMBOLS[base.species[j]] + str(j) for j in key),
                        route=route[ep, key],
                        mark=marks[key[0]],
                        cross_tick=cross["tick"] if cross else -1,
                    )
                    if lo and cross:
                        rows.append(dict(**fixed, stage="cross", **cross))
                    rows.append(dict(**fixed, stage="entry" if lo else "vote", **state))
    finally:
        lib.rm36_observe(0)
    check(audited == len(schedules) and sum(r["stage"] == "entry" for r in rows) == len(route), "observer extent")
    write_table(out / (STEM_D + f"geometry{draw}.tsv"), rows)
    print(draw, audited, "matched wires", len(route), "episodes", len(crossings), "crossings", len(rows), "rows")


def crossing(buf: Any, offset: int, stride: int, key: tuple[int, ...], side: int) -> int:
    """Return the ID of the O crossing inward. Ties use increasing ID."""
    a = 3 * key[0] + offset
    h = side // 2
    r2 = (9 * Q // 4) ** 2
    for j in key[1:]:
        b0 = 3 * j + offset
        now = sum(((buf[a + k] - buf[b0 + k] + h) % side - h) ** 2 for k in range(3))
        if now <= r2:
            past = sum(((buf[a + k - stride] - buf[b0 + k - stride] + h) % side - h) ** 2 for k in range(3))
            if past > r2:
                return j
    return -1


# Direct law-25 checks. These streams do not influence the four box draws.
PROBES = {"CO+OH": 12288, "N+O2": 6144, "N+OH": 3072}
PROBE_PIN = "d8b3d2231c5894c0b86cbafecaa421001b8db53b7c6f2f1228402517e8452969"
BEAM = 4.0
DEADLINE = 5000


def probe_target(route: str) -> float:
    if route == "CO+OH":
        return reference("OH")
    if route == "N+O2":
        return 9.7e-15 * TEMP**1.01 * math.exp(-3120 / TEMP)
    check(route == "N+OH", "probe route")
    return 1.8e-10 * TEMP ** (-0.2)


def nitrogen_mass(route: str) -> float:
    check(route in ("N+OH", "N+O2"), "N entrance")
    left = MASS[2]
    right = MASS[1] + MASS[int(route == "N+O2")]
    return left * right / (1024 * (left + right))


def atom_launch(route: str, seed: int) -> tuple[mixed.Frame, float, float]:
    mu = nitrogen_mass(route)
    rng = random.Random(seed)
    impact = BEAM * math.sqrt(rng.random())
    ev = -KT * (math.log1p(-rng.random()) + math.log1p(-rng.random()))
    phi = math.tau * rng.random()
    mid = VAC // 2
    center = (
        mid - round(Q * math.sqrt(BEAM**2 - impact**2)),
        mid + round(Q * impact * math.cos(phi)),
        mid + round(Q * impact * math.sin(phi)),
    )
    unit = 16 * Q * DT_FS
    beam = round(1024 * unit * math.sqrt(2 * ev * mu / qct.AMU))
    pair = (1, int(route == "N+O2"))
    y, w = qct._fragment(rng, KT, 9, pair, (mid, mid, mid), -beam / (unit * sum(MASS[j] for j in pair)))
    w[-1] = (-beam - w[0][0], -w[0][1], -w[0][2])
    f = ao.FluxFrame(VAC, (2, *pair), (center, *y), ((beam, 0, 0), *w), seed=seed)
    check(f.momentum() == b.ZERO and not any(i == 0 for i, j in mixed.neighbours(VAC, f.x)), "N launch")
    return replace(f, p=b.plus(f.p, f.forces().kick, -1)), impact, ev


def scatter_n(f: mixed.Frame) -> dict[str, object]:
    origin = energy(f, f.forces())
    defect = peak = 0
    cutoff = 8 * math.ceil(DEADLINE / (8 * qct.DT))
    first = -1
    status = "open"
    while f.tick < cutoff:
        start = f.tick
        f, ev, wire, stat = advance(f, min(PERIOD, cutoff - start), vacuum=True)
        _, defect, part = audit(wire, origin - defect, 0, defect, origin, partial=True)
        peak = max(peak, part)
        states = graphs()
        check(states[-1][1] == ev.bonds, "N terminal graph")
        for dt, edges in states:
            if first < 0 and len(edges) == 1 and edges[0][0] == 0 and f.species[edges[0][1]] == 1:
                first = start + dt
        if len(ev.bonds) == 1:
            i, j = ev.bonds[0]
            if i == 0 and f.species[j] == 1 and outgoing(f, (0, j), BEAM):
                status = "product"
                break
            if i == 1 and outgoing(f, (0,), BEAM):
                status = "return"
                break
            if i == 0 and f.species[j] == 0 and outgoing(f, (0, j), BEAM):
                status = "NH+O"
                break
        if stat[-1]:
            status = "guard"
            break
    check(10 * peak <= DEN, "N drift")
    return dict(status=status, tick=f.tick, ever=int(first >= 0), first=first, peak_eV=peak / DEN, end=f.root())


def probe_trial(job: tuple[str, int]) -> tuple[float, dict[str, Any]]:
    began = time.process_time()
    route, i = job
    seed = 34020261231 * 10000000 + 1000000 * list(PROBES).index(route) + i
    if route == "CO+OH":
        f, impact, ev = launch("OH", seed, ao.FluxFrame)
        # Separated fragments. An independent immutable C mark does not
        # change the stagger correction in the absence of cross edges.
        f = replace(f, seed=seed)
        result = encounter(f, "OH", deadline_fs=DEADLINE)
    else:
        f, impact, ev = atom_launch(route, seed)
        result = scatter_n(f)
    mark = ao.flux_marks(f.species, f.seed, TEMP)[0]
    row = dict(route=route, i=i, seed=seed, mark=mark, b_A=impact, E_eV=ev, initial=f.root(), **result)
    return time.process_time() - began, row


def probe_summary(route: str, rows: list[dict[str, Any]], raw_hash: str) -> dict[str, object]:
    n = len(rows)
    check(n == PROBES[route] and all(r["route"] == route and r["i"] == i for i, r in enumerate(rows)), "probe order")
    counts = Counter(r["status"] for r in rows)
    hits = counts["product"]
    unresolved = counts["guard"] + counts["open"]
    check(n == hits + unresolved + counts["return"] + counts["NH+O"], "outcomes")
    factor = (
        coefficient("OH")
        if route == "CO+OH"
        else math.pi * BEAM**2 * math.sqrt(8 * KT / (math.pi * qct.AMU * nitrogen_mass(route))) * 1e-9
    )
    target = probe_target(route)
    k = factor * hits / n
    lo, hi = (factor * v for v in interval(hits, n))
    upper = factor * interval(hits + unresolved, n)[1]
    return dict(
        law=25,
        T=TEMP,
        route=route,
        N=n,
        flux=factor,
        graph=sum(r["ever"] for r in rows),
        product=hits,
        returned=counts["return"],
        NH_O=counts["NH+O"],
        guard=counts["guard"],
        open=counts["open"],
        k=k,
        lo95=lo,
        hi95=hi,
        all_open_k=factor * (hits + unresolved) / n,
        all_open_hi95=upper,
        target=target,
        ratio=k / target,
        point="inside" if 1 / 3 <= k / target <= 3 else "outside",
        flag="high" if lo > 3 * target else "low" if upper < target / 3 else "none",
        peak_eV=max(r["peak_eV"] for r in rows),
        sha256=raw_hash,
    )


def probe_campaign(out: Path, workers: int) -> None:
    import multiprocessing as mp

    freeze_d("qct_REGISTRATION.md", PROBE_PIN)
    check(1 <= workers <= 8, "workers")
    out.mkdir(exist_ok=False)
    library()
    results: list[dict[str, object]] = []
    charge = 0.0
    with mp.get_context("fork").Pool(workers) as pool:
        for route, n in PROBES.items():
            rows: list[dict[str, Any]] = []
            for elapsed, row in pool.imap(probe_trial, ((route, i) for i in range(n)), chunksize=4):
                rows.append(row)
                charge += elapsed
                check(charge < 6000, "probe budget")
                if len(rows) % 1024 == 0:
                    print(route, len(rows), "cumulative shot CPU", round(charge, 3), flush=True)
            path = out / (route + ".tsv")
            write_table(path, rows)
            summary = probe_summary(route, rows, sha256(path.read_bytes()).hexdigest())
            results.append(summary)
            print(summary, flush=True)
    write_table(out / "summary.tsv", results)


FOLLOW_PIN = "d1fac6fc768217d7fc35c1c2722a31f0fc0ca527360f9601a98d1e885fcf2619"
RAW_CO = "ee1048abc7eefd7c17cde279f551122e9343d4ff0664f0bd5c620738d542ca9b"


TAIL_PIN = "2a81f462d006002ab53feeae9cccb05c9a7d9a9c194156481a59457d293d478b"
FOLLOW_DATA = "6a95820f9e58611f52a89894f12a62ada32622b408a9adee374fd235f76a3329"


def extend_open(r: dict[str, str]) -> tuple[float, dict[str, Any]]:
    start = time.process_time()
    seed = int(r["seed"])
    f, _, _ = launch("OH", seed, ao.FluxFrame)
    f = replace(f, seed=seed)
    check(f.root() == r["initial"] and r["status"] == "open", "followup start")
    proof: dict[str, str] = {}
    previous = {int(r["tick"]): (r["end"], "at5")}
    tail = "tick20" in r
    if tail:
        previous[int(r["tick20"])] = (r["end20"], "at20")
    outcome = encounter(f, "OH", deadline_fs=100000 if tail else 20000, checkpoint=(previous, proof))
    check(set(proof) == {"terminal", *(v[1] for v in previous.values())}, "followup coverage")
    if tail:
        proof["end20"] = r["end20"]
        check(time.process_time() - start < 220, "tail budget")
    return time.process_time() - start, dict(
        i=int(r["i"]), seed=seed, end5=r["end"], ever5=r["ever"], **proof, **outcome
    )


def continuation(source: Path, out: Path, workers: int, *, tail: bool = False) -> None:
    import multiprocessing as mp

    freeze_d("followup_REGISTRATION.md", FOLLOW_PIN)
    freeze_d("qct_REGISTRATION.md", PROBE_PIN)
    data = (source / "CO+OH.tsv").read_bytes()
    check(sha256(data).hexdigest() == RAW_CO, "pilot raw pin")
    rows = list(csv.DictReader(data.decode().splitlines(), delimiter="\t"))
    todo = [r for r in rows if r["status"] == "open"]
    check(len(todo) == 61 and len(rows) == PROBES["CO+OH"] and 1 <= workers <= 8, "followup set")
    if tail:
        freeze_d("tail_REGISTRATION.md", TAIL_PIN)
        prev = (out / (STEM_D + "followup.tsv")).read_bytes()
        check(sha256(prev).hexdigest() == FOLLOW_DATA, "20 ps prefix")
        todo = []
        for old in csv.DictReader(prev.decode().splitlines(), delimiter="\t"):
            orig = rows[int(old["i"])]
            check(orig["end"] == old["end5"], "prior launch")
            if old["status"] == "open":
                todo.append(dict(orig, tick20=old["tick"], end20=old["end"]))
            for key in ("status", "ever", "peak_eV"):
                orig[key] = old[key]
        check(len(todo) == 8, "tail set")
    library()
    charge = 0.0
    results: list[dict[str, Any]] = []
    with mp.get_context("fork").Pool(workers) as pool:
        for elapsed, record in pool.imap(extend_open, todo):
            charge += elapsed
            check(charge < 3000, "followup budget")
            results.append(record)
            if tail or len(results) % 10 == 0:
                print(len(results), "shot CPU", round(charge, 3), flush=True)
    path = out / (STEM_D + ("tail.tsv" if tail else "followup.tsv"))
    write_table(path, results)
    for record in results:
        original = rows[record["i"]]
        check(original["end"] == record["end5"], "address match")
        for key in ("status", "ever", "peak_eV"):
            original[key] = str(record[key])
    full = [
        dict(route=r["route"], i=int(r["i"]), status=r["status"], ever=int(r["ever"]), peak_eV=float(r["peak_eV"]))
        for r in rows
    ]
    summary = probe_summary("CO+OH", full, sha256(path.read_bytes()).hexdigest())
    print(
        len(results),
        "prefixes match. Cumulative through",
        100 if tail else 20,
        "ps, hash of extension table",
        summary,
        flush=True,
    )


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
            "pilot",
            "holdout",
            "hot",
            "fluxcheck",
            "paircheck",
            "replicate",
            "pool",
            "rescore",
            "confirm",
            "proximity",
            "observe",
            "probes",
            "followup",
            "tail",
        ),
    )
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args()
    if args.stage in ("followup", "tail"):
        continuation(args.paths[0], args.paths[1], int(str(args.paths[2])), tail=args.stage == "tail")
        return
    if args.stage == "probes":
        probe_campaign(args.paths[0], int(str(args.paths[1])))
        return
    if args.stage == "observe":
        observe_draw(args.paths[0], args.paths[1], int(str(args.paths[2])))
        return
    if args.stage == "pilot":
        # Reproduce pre-fit pilot nonces in the isolated worker processes.
        original = ao.WIDTHS
        try:
            ao.WIDTHS = (ao.BINS, ao.BINS, 1109)
            flux_campaign(args.paths[0], True, int(str(args.paths[1])))
        finally:
            ao.WIDTHS = original
        return
    if args.stage in ("holdout", "hot"):
        t = TEMP if args.stage == "holdout" else int(str(args.paths[2]))
        check(t in (TEMP, 2500, 3000), "temperature")
        flux_campaign(args.paths[0], False, int(str(args.paths[1])), t)
        return
    if args.stage == "fluxcheck":
        verify(flux=True)
        return
    if args.stage == "paircheck":
        for i in range(4):
            pair_check(i)
        return
    if args.stage == "replicate":
        law = int(str(args.paths[1]))
        check(law in (24, 25), "replicate law")
        simulate(args.paths[0], draw=int(str(args.paths[2])), screened=law == 24)
        return
    if args.stage in ("rescore", "confirm"):
        score_e(args.paths[0], args.paths[1], holdout=args.stage == "confirm")
        return
    if args.stage == "pool":
        replication(*args.paths)
        return
    if args.stage == "proximity":
        proximity(*args.paths)
        return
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
