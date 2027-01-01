"""Native driver for the mixed-chemistry chamber (laws 23 and 27).

Shared by experiments/mixed_box.py (RM-36) and experiments/nature_chamber.py:
the exact 2000 K bath contact, the accelerated kernel experiments/_rm36.so
(build line in runs/2026-12-31_rm36.md), and the block energy audit.
"""

from __future__ import annotations

import ctypes as ct
import sys
from dataclasses import replace
from functools import cache
from math import lcm
from pathlib import Path
from typing import Any

from simtheory.contracts import heat_bath, reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    MIXED_CHEMISTRY,
    carbon,
    coordination,
    hoco_path,
    hoco_saddle,
    mixed,
    transfer,
    valence,
    zeldovich_surfaces,
)

ROOT = Path(__file__).resolve().parents[2]
SIDE, PERIOD, TEMP = 18, 2048, 2000
Q, MASS, DEN = b.Q, carbon.MASS, carbon.DEN
BASE = lcm(*MASS)
FAC = tuple(BASE // m for m in MASS)
BATH = heat_bath.SpeciesRadialLaw(361232, PERIOD, TEMP, TEMP)
V = b.Vector
L, I, P = ct.c_int64, ct.c_int, ct.c_void_p
LP = ct.POINTER(L)
FALLBACK = ct.CFUNCTYPE(I, LP, LP, P)

def check(ok: bool, message: str) -> None:
    if not ok:
        raise ArithmeticError(message)



def energy(f: mixed.Frame, ev: b.Evaluation) -> int:
    return 1024 * BASE * ev.potential + sum(
        FAC[e] * (b.dot(r, r) + 2 * b.dot(r, k)) for e, r, k in zip(f.species, f.p, ev.kick, strict=True)
    )


def add(a: V, c: V, sign: int = 1) -> V:
    return sub.vector(*(a[k] + sign * c[k] for k in range(3)))


def contact(f: mixed.Frame, ev: b.Evaluation) -> tuple[mixed.Frame, int, V, list[int]]:
    p: list[V] = []
    heat = 0
    recoil = b.ZERO
    ke = [0] * 4
    check(f.tick % PERIOD == 0, "contact clock")
    for i, (s, r, k) in enumerate(zip(f.species, f.p, ev.kick, strict=True)):
        u = add(r, k)
        v = BATH.synced_mass(f.tick, i, MASS[s], TEMP, u)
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
    lib = ct.CDLL(str(ROOT / "experiments" / "_rm36.so"))
    lib.rm36.argtypes = [I, L, I, ct.POINTER(I), ct.POINTER(I), LP, LP, LP, LP, LP, LP, P, LP, FALLBACK, LP]
    lib.rm36.restype = ct.c_char_p
    flat: list[int] = []
    for t in range(10):
        rows = carbon.table(t)
        flat.extend(v for row in rows for v in row)
        flat.extend([0] * (4 * (401 - len(rows))))
    fit = [v for row in hoco_saddle.COEFFICIENTS for v in row] + list(hoco_path.PATH_COEFF)
    heights = [zeldovich_surfaces.height(s) for s in (2, 4)]
    return lib, (L * len(flat))(*flat), (L * 70)(*fit), (L * 2)(*heights)


def valence_params() -> Any:
    """Law 27 constants for the native kernel: alpha per kind, beta_N, beta_C, kappa."""
    alphas = [valence.alpha(k) if valence.NU[k] else 1 for k in range(10)]
    return (L * 13)(*alphas, valence.BETA[valence.N], valence.BETA[valence.C], valence.KAPPA)


def advance(f: mixed.Frame, ticks: int) -> tuple[mixed.Frame, b.Evaluation, bytes, list[int]]:
    """Native ticks for law 23, or law 27 when ``f`` is a valence.Frame."""
    lib, tab, params, h = library()
    law = valence.VALENCE_CHEMISTRY if type(f) is valence.Frame else MIXED_CHEMISTRY
    n = len(f.x)
    check(0 < n <= 256 and 0 <= ticks <= PERIOD, "native extent")
    sp = (I * n)(*f.species)
    marks = (I * n)(*mixed.marks(f.species, f.seed, f.temperature))
    x = (L * (3 * n))(*(v for row in f.x for v in row))
    p = (L * (3 * n))(*(v for row in f.p for v in row))
    kick = (L * (3 * n))()
    wire = ct.create_string_buffer((ticks + 1) * 32)
    stat = (L * 6)()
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

    vp = valence_params() if law is valence.VALENCE_CHEMISTRY else None
    msg = lib.rm36(n, f.box, ticks, sp, marks, tab, params, h, x, p, kick, wire, stat, fallback, vp)
    if errors:
        raise errors[0]
    if msg:
        raise ArithmeticError((f.tick, msg))
    child = replace(f, x=vectors(x, n), p=vectors(p, n), tick=f.tick + ticks)
    check(tuple(sp) == child.species == f.species and child.momentum() == f.momentum(), "atom or momentum mismatch")
    expected = law.forces(child)
    check(vectors(kick, n) == expected.kick, f"accelerated kick at {child.tick}")
    raw = wire.raw
    check(
        int.from_bytes(raw[-32:-16], "little", signed=True) == energy(child, expected),
        f"accelerated energy at {child.tick}",
    )
    return child, expected, raw, list(stat)


def audit(raw: bytes, start: int, heat: int, defect: int, origin: int) -> tuple[int, int, int]:
    """All endpoints, with independently accumulated work on each drift."""
    check(len(raw) >= 32 and len(raw) % 256 == 32, "short block")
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
