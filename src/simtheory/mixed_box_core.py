"""Shared RM-36 box accounting, segment interface and frozen inputs.

The calling experiment supplies the accelerator path. Reading tables and
checking a ledger require neither a compiled extension nor a running box.
"""

from __future__ import annotations

import csv
import json
import random
import ctypes as ct
import math
import sys
from dataclasses import replace
from functools import cache
from hashlib import sha256
from math import lcm
from pathlib import Path
from typing import Any

from simtheory import mixed_reference as ref, qct
from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    DT_FS,
    MIXED_CHEMISTRY,
    activated_oxidation as ao,
    carbon,
    coordination,
    hoco_path,
    hoco_saddle,
    mixed,
    nitrogen_competition as nc,
    nitrogen_recombination as nr,
    nitrogen_three_body as nt,
    screened_oxidation as so,
    transfer,
    zeldovich_surfaces,
)

ROOT = Path(__file__).resolve().parents[2]
INITIAL = {"H2": 22, "O2": 24, "CO": 24, "N2": 8, "OH": 23, "N": 16, "O": 8}
POINTS = (262144, 524288, 786432)
SIDE, PERIOD, TEMP = 18, 2048, 2000
Q, MASS, DEN = b.Q, carbon.MASS, carbon.DEN
BASE = lcm(*MASS)
FAC = tuple(BASE // m for m in MASS)
VAC = 26 * Q
KT = qct.KB * TEMP
V = tuple[int, int, int]
L, I, P = ct.c_int64, ct.c_int, ct.c_void_p
LP = ct.POINTER(L)
FALLBACK = ct.CFUNCTYPE(I, LP, LP, P)


def check(ok: bool, message: str) -> None:
    if not ok:
        raise ArithmeticError(message)


def write_table(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf8", newline="") as out:
        writer = csv.DictWriter(out, list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def energy(f: mixed.Frame, ev: b.Evaluation) -> int:
    if nr.AR in f.species:
        unit = MASS[2] * nr.MASS[nr.AR]
        check(f.species == (2, 2, nr.AR) and type(f) in (nr.Frame, nt.Frame), "Ar wire")
        return 1024 * unit * ev.potential + sum(
            (unit // nr.MASS[e]) * (b.dot(r, r) + 2 * b.dot(r, k))
            for e, r, k in zip(f.species, f.p, ev.kick, strict=True)
        )
    return 1024 * BASE * ev.potential + sum(
        FAC[e] * (b.dot(r, r) + 2 * b.dot(r, k)) for e, r, k in zip(f.species, f.p, ev.kick, strict=True)
    )


def add(a: V, c: V, sign: int = 1) -> V:
    return sub.vector(*(a[k] + sign * c[k] for k in range(3)))


def vectors(arr: Any, n: int) -> sub.Vecs:
    return tuple((arr[i], arr[i + 1], arr[i + 2]) for i in range(0, 3 * n, 3))


@cache
def library(path: Path) -> tuple[Any, Any, Any, Any]:
    if sys.byteorder != "little":
        raise RuntimeError("little-endian audit wire required")
    # Load only when explicitly checking or running the native driver.
    lib = ct.CDLL(str(path))
    lib.mixed_segment.argtypes = [I, L, I, ct.POINTER(I), ct.POINTER(I), LP, LP, LP, LP, LP, LP, P, LP, FALLBACK]
    lib.mixed_segment.restype = ct.c_char_p
    lib.rm36_graphs.argtypes = [ct.POINTER(I)]
    lib.rm36_graphs.restype = ct.POINTER(I)
    lib.rm36_audit.argtypes = [P, I, P, P]
    lib.rm36_audit.restype = I
    flat: list[int] = []
    for t in range(10):
        rows = carbon.table(t)
        flat.extend(v for row in rows for v in row)
        flat.extend([0] * (4 * (401 - len(rows))))
    flat.extend(v for rows in (nr.bridge(), nr.argon()) for row in rows for v in row)
    fit = [v for row in hoco_saddle.COEFFICIENTS for v in row] + list(hoco_path.PATH_COEFF)
    heights = [zeldovich_surfaces.height(s) for s in (2, 4)]
    return lib, (L * len(flat))(*flat), (L * 70)(*fit), (L * 5)(*heights, so.SCREEN_HEIGHT, *ao.PEAKS)


def advance(
    path: Path, f: mixed.Frame, ticks: int, *, vacuum: bool = False
) -> tuple[mixed.Frame, b.Evaluation, bytes, list[int]]:
    lib, tab, params, h = library(path)
    n = len(f.x)
    check(0 < n <= 256 and 0 <= ticks <= PERIOD, "native extent")
    sp = (I * n)(*f.species)
    three_body = type(f) is nt.Frame
    repair = type(f) is nr.Frame or three_body
    competition = type(f) is nc.Frame or repair
    flux = type(f) is ao.FluxFrame or competition
    labels = nc.marks if competition else ao.flux_marks if flux else mixed.marks
    tags = nr.marks(f.species, f.seed, f.temperature) if repair else labels(f.species, f.seed, f.temperature)
    marks = (I * n)(*tags)
    x = (L * (3 * n))(*(v for row in f.x for v in row))
    p = (L * (3 * n))(*(v for row in f.p for v in row))
    kick = (L * (3 * n))()
    wire = ct.create_string_buffer((ticks + 1) * 32)
    stat = (L * 10)()
    stat[8] = 5 if three_body else 4 if repair else 3 if competition else 2 if flux else int(type(f) is so.ScreenedFrame)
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
    laws = (MIXED_CHEMISTRY, so.SCREENED_OXIDATION, ao.ACTIVATED_OXIDATION, nc.NITROGEN_COMPETITION,
            nr.NITROGEN_RECOMBINATION, nt.NITROGEN_THREE_BODY)
    expected = laws[stat[8]].forces(child)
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


def vacuum_audit(path: Path, raw: bytes, origin: int, defect: int) -> tuple[int, int, int]:
    """Same invariant as audit(partial=True), with zero heat and bounded segments."""
    check(32 <= len(raw) <= 32 * (PERIOD + 1) and not len(raw) % 32, "vacuum wire")
    check(int.from_bytes(raw[:16], "little", signed=True) + defect == origin, "vacuum start")
    out = ct.create_string_buffer(16)
    pin = origin.to_bytes(16, "little", signed=True)
    check(library(path)[0].rm36_audit(raw, len(raw) // 32, pin, out) == 1, "vacuum work")
    end = int.from_bytes(raw[-32:-16], "little", signed=True)
    return end, origin - end, int.from_bytes(out.raw, "little")


def graphs(path: Path) -> list[tuple[int, tuple[b.Edge, ...]]]:
    lib = library(path)[0]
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


STEM_C = "2027-01-01_rm36c_"
PIN_C = "85118f893a86d5bc7134bf7358cc455b90a6a14dff7ce90fb927291317a5997b"
CHANNELS = ("O2", "HO2", "O")


def freeze(suffix: str, pin: str) -> None:
    path = ROOT / "runs" / (STEM_C + suffix)
    check(sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == pin, "RM-36c freeze " + suffix)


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


PIN_55 = "30c919c311bd5794e8c53d0703543d01c5d8aab6de46f2281cccb330d211af60"


def freeze_55() -> None:
    freeze_g()
    parent = "64211777bec7eb860af329c06b1ffb4e4ce7307415e42f2717f3af6707bce883"
    for key, expected in (("", parent), ("surface_", PIN_55)):
        path = ROOT / f"runs/2027-01-02_rm55_{key}REGISTRATION.md"
        check(sha256(path.read_bytes()).hexdigest() == expected, "RM-55 pin")


PIN_57 = "b680868d8a2e11c27c98ddea0d8989ef054a9b46cd5bb96c19651d8d477ca79a"
PARENT_57 = "a9766fa0dfd577f257b076e01723a5214ecc6908418eff83788908a0596ffe16"


def freeze_57() -> None:
    freeze_55()
    for key, expected in (("", PARENT_57), ("surface_", PIN_57)):
        path = ROOT / f"runs/2027-01-02_rm57_{key}REGISTRATION.md"
        check(sha256(path.read_bytes()).hexdigest() == expected, "RM-57 pin")


PIN_G = "5eb83b1bde0e987b2afff6447b84a3f64a73e2eb7c87b88272e75717ccf09d51"
PIN_G_PARENT = "19a6b1abb2ec19b3fd00ef0e27aa3567b7b36ae2c5d3eea57fe3fe549978c902"


def freeze_g() -> None:
    freeze_e()
    for key, expected in (("", PIN_G_PARENT), ("surface_", PIN_G)):
        path = ROOT / "runs" / f"2027-01-01_rm36g_{key}REGISTRATION.md"
        check(sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == expected, "RM-36g registration")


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


def hashes(folder: Path) -> dict[str, str]:
    files = ("audit.tsv", "census.tsv", "metadata.json", "starts.jsonl", "links.jsonl")
    return {Path(name).stem + "_sha256": sha256((folder / name).read_bytes()).hexdigest() for name in files}


def read_box(
    source: Path, law: int, draw: int, ticks: list[int], audits: list[dict[str, object]], *, repaired: bool
) -> tuple[dict[int, dict[str, int]], dict[str, object]]:
    """Shared RM-36c/e checks and summaries. Recompute every stream digest."""
    folder = source / f"law{law}_{draw}"
    meta = json.loads((folder / "metadata.json").read_bytes())
    check(
        (meta["registration"], meta["tick"], meta["blocks"], meta["law"], meta["draw"])
        == (PIN_57 if law == nt.LAW else PIN_55 if law == nr.LAW else PIN_G if law == nc.LAW else BOX_PIN if draw < 4 else PIN_E,
            POINTS[-1], POINTS[-1] // 8, law, draw),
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
    if repaired and draw < 4 and law not in (nc.LAW, nr.LAW, nt.LAW):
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
    if repaired and draw < 4 and law not in (nc.LAW, nr.LAW, nt.LAW):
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


BEAM = 4.0
DEADLINE = 5000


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
