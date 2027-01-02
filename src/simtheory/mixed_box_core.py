"""Shared RM-36 box accounting, segment interface and frozen inputs.

The calling experiment supplies the accelerator path. Reading tables and
checking a ledger require neither a compiled extension nor a running box.
"""

from __future__ import annotations

import csv
import ctypes as ct
import math
import sys
from dataclasses import replace
from functools import cache
from hashlib import sha256
from math import lcm
from pathlib import Path
from typing import Any

from simtheory import qct
from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    MIXED_CHEMISTRY,
    activated_oxidation as ao,
    carbon,
    coordination,
    hoco_path,
    hoco_saddle,
    mixed,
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
    lib.mixed_segment.argtypes = [I, L, I, ct.POINTER(I), ct.POINTER(I), LP, LP, LP, LP, LP, LP, P, LP, FALLBACK, LP]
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


def advance(
    path: Path, f: mixed.Frame, ticks: int, *, vacuum: bool = False
) -> tuple[mixed.Frame, b.Evaluation, bytes, list[int]]:
    lib, tab, params, h = library(path)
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

    msg = lib.mixed_segment(n, f.box, ticks, sp, marks, tab, params, h, x, p, kick, wire, stat, fallback, None)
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
