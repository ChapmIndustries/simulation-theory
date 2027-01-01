"""RM-36. Run from a source checkout. See runs/2026-12-31_rm36.md."""

from __future__ import annotations

import argparse
import csv
import json
import random
import time
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from hashlib import blake2b, sha256
from itertools import product
from math import isqrt
from pathlib import Path

from simtheory import mixed_reference as ref
# Re-exported: tests and RM-36 replays use these as mixed_box attributes.
from simtheory.mixed_native import (
    BASE,  # noqa: F401
    BATH,  # noqa: F401
    DEN,  # noqa: F401
    FAC,  # noqa: F401
    MASS,  # noqa: F401
    PERIOD,  # noqa: F401
    SIDE,  # noqa: F401
    TEMP,  # noqa: F401
    Q,  # noqa: F401
    V,  # noqa: F401
    add,  # noqa: F401
    advance,  # noqa: F401
    audit,  # noqa: F401
    check,  # noqa: F401
    contact,  # noqa: F401
    energy,  # noqa: F401
    library,  # noqa: F401
    valence_params,  # noqa: F401
    vectors,  # noqa: F401
)
from simtheory.contracts import heat_bath, reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    DT_FS,
    MIXED_CHEMISTRY,
    carbon,
    hoco_saddle,
    mixed,
)

REG = "1673efefd3cad27ba179be4000a3701b400073f725f555a6c23a47d932258613"
ROOT = Path(__file__).resolve().parents[1]
REG_FILE = ROOT / "runs/2026-12-31_rm36_REGISTRATION.md"
INITIAL = {"H2": 22, "O2": 24, "CO": 24, "N2": 8, "OH": 23, "N": 16, "O": 8}
POINTS = (262144, 524288, 786432)
SYMBOLS = "HONC"


def canonical(data: object) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def write_table(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf8", newline="") as out:
        writer = csv.DictWriter(out, list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def prepare() -> mixed.Frame:
    rng = random.Random(361231)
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
    return mixed.Frame(box, tuple(sp), tuple(x), (b.ZERO,) * len(sp), seed=361233, temperature=TEMP)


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


def simulate(out: Path) -> None:
    start = time.process_time()
    out.mkdir(parents=True, exist_ok=False)
    f = prepare()
    ev = f.forces()
    counts = census(f, ev)
    check({k: v for k, v in counts.items() if v} == INITIAL, "genesis census")
    f, q0, r0, _ = contact(f, ev)
    first, origin, momentum = f.root(), energy(f, ev), f.momentum()
    labels = mixed.marks(f.species, f.seed, TEMP)
    check(advance(f, 0)[0] == f, "accelerated genesis")
    chain = blake2b(digest_size=32, person=b"st-rm36-box")
    chain.update(canonical([REG, first, BATH.seed, PERIOD, TEMP, labels, q0, r0, origin, momentum]))
    history: list[dict[str, object]] = []
    series: list[dict[str, object]] = [{"tick": 0, **counts}]
    heat = defect = peak = 0
    recoil = b.ZERO
    counters = [0] * 6
    ke = [0] * 4
    while f.tick < POINTS[-1] and time.process_time() - start < 6300:
        if f.tick:
            f, q, r, _ = contact(f, ev)
            heat += q
            recoil = add(recoil, r)
        old = energy(f, ev)
        f, ev, raw, stat = advance(f, PERIOD)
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
        registration=REG,
        marks=dict(Counter(m for m in labels if m > 0)),
        counters=counters,
        blocks=f.tick // 8,
        element_counts={s: f.species.count(i) for i, s in enumerate(SYMBOLS)},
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


def analyze(first: Path, replay: Path, out: Path) -> None:
    """Score the registered pre-refresh snapshots without feedback to the box."""
    check(first.resolve() != replay.resolve(), "a second run directory is required")
    out.mkdir(parents=True, exist_ok=True)
    stem = "2026-12-31_rm36_"
    files = ("audit.tsv", "census.tsv", "metadata.json")
    identical = all((first / name).read_bytes() == (replay / name).read_bytes() for name in files)
    energy_ok = True
    receipts: list[dict[str, object]] = []
    for label, folder in (("first", first), ("replay", replay)):
        meta = json.loads((folder / "metadata.json").read_bytes())
        check(meta["registration"] == REG, "wrong registration")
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
                "registration": REG,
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
        "registration_sha256": REG,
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
        f"RM-36 {verdict} | count gates {passed}/12 | max halfstep error {error:.12g} | "
        f"energy band {energy_ok} | byte-identical replay {identical} | root {receipts[0]['root']}"
    )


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


def main() -> None:
    check(sha256(REG_FILE.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == REG, "registration")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "run", "analyze"))
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args()
    if args.stage == "check":
        differential()
    elif args.stage == "run":
        simulate(*args.paths)
    else:
        analyze(*args.paths)


if __name__ == "__main__":
    main()
