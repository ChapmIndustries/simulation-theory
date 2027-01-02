"""Native driver for the mixed-chemistry chamber (laws 23–25, 27 and RM-47 inventories).

Used by experiments/nature_chamber.py, RM-41 and RM-47: the exact bath
contact, the accelerated kernel experiments/_rm36.so (build line in
runs/2026-12-31_rm36.md) with the law-27 and RM-47 selectors, and the block
energy audit. Arithmetic helpers are shared with simtheory.mixed_box_core,
which drives the RM-36 family.
"""

from __future__ import annotations

import ctypes as ct
import sys
from dataclasses import replace
from functools import cache
from math import lcm
from pathlib import Path
from typing import Any

from simtheory.contracts import heat_bath, reactive_bend as b
from simtheory.contracts.reactive_md import (
    MIXED_CHEMISTRY,
    abstraction,
    bond_order,
    activated_oxidation as ao,
    carbon,
    coordination,
    hoco_path,
    hoco_saddle,
    mixed,
    nitrogen_competition as nc,
    screened_oxidation as so,
    transfer,
    valence,
    zeldovich_surfaces,
)

# Shared with the RM-36 driver; re-exported for nature_chamber and RM-41/47.
from simtheory.mixed_box_core import add, audit as audit, check, energy, vectors

ROOT = Path(__file__).resolve().parents[2]
SIDE, PERIOD, TEMP = 18, 2048, 2000
Q, MASS, DEN = b.Q, carbon.MASS, carbon.DEN
BASE = lcm(*MASS)
FAC = tuple(BASE // m for m in MASS)
BATH = heat_bath.SpeciesRadialLaw(361232, PERIOD, TEMP, TEMP)
V = tuple[int, int, int]
L, I, P = ct.c_int64, ct.c_int, ct.c_void_p
LP = ct.POINTER(L)
FALLBACK = ct.CFUNCTYPE(I, LP, LP, P)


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


@cache
def library() -> tuple[Any, Any, Any, Any]:
    if sys.byteorder != "little":
        raise RuntimeError("little-endian audit wire required")
    # Load only when explicitly checking or running the native driver.
    lib = ct.CDLL(str(ROOT / "experiments" / "_rm36.so"))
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


def valence_params() -> Any:
    """Law 27 constants for the native kernel: alpha per kind, beta_N, beta_C, kappa."""
    alphas = [valence.alpha(k) if valence.NU[k] else 1 for k in range(10)]
    return (L * 13)(*alphas, valence.BETA[valence.N], valence.BETA[valence.C], valence.KAPPA)


def advance(f: mixed.Frame, ticks: int, *, vacuum: bool = False) -> tuple[mixed.Frame, b.Evaluation, bytes, list[int]]:
    """Native ticks. For laws 28 and 29 only RM-47 inventories and endpoint census are supported."""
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
    stat[8] = 2 if flux else 4 if type(f) is valence.Frame else int(type(f) is so.ScreenedFrame)
    if type(f) in (bond_order.Frame, abstraction.Frame):
        stat[8] = 5 if type(f) is bond_order.Frame else 6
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

    vp = valence_params() if stat[8] == 4 else None
    if stat[8] in (5, 6):
        fitted = [b.nearest(z * carbon.F, 1000) for z in (*abstraction.MEV, bond_order.SIGMA, bond_order.PI)]
        vp = (L * 19)(*valence_params(), *fitted[:3], bond_order._depth(carbon.CO), *fitted[3:])
    msg = lib.mixed_segment(n, f.box, ticks, sp, marks, tab, params, h, x, p, kick, wire, stat, fallback, vp)
    if errors:
        raise errors[0]
    if msg:
        raise ArithmeticError((f.tick, msg))
    check(0 <= stat[6] <= ticks and (stat[6] == ticks or (vacuum and bool(stat[7]))), "segment length")
    ticks = stat[6]
    child = replace(f, x=vectors(x, n), p=vectors(p, n), tick=f.tick + ticks)
    check(tuple(sp) == child.species == f.species and child.momentum() == f.momentum(), "atom or momentum mismatch")
    laws = (
        MIXED_CHEMISTRY,
        so.SCREENED_OXIDATION,
        ao.ACTIVATED_OXIDATION,
        nc.NITROGEN_COMPETITION,  # selector 3, driven by mixed_box_core
        valence.VALENCE_CHEMISTRY,
        bond_order.BOND_ORDER_VALENCE,
        abstraction.ABSTRACTION,
    )
    expected = laws[stat[8]].forces(child)
    check(vectors(kick, n) == expected.kick, f"accelerated kick at {child.tick}")
    raw = wire.raw[: 32 * (ticks + 1)]
    check(
        int.from_bytes(raw[-32:-16], "little", signed=True) == energy(child, expected),
        f"accelerated energy at {child.tick}",
    )
    return child, expected, raw, list(stat[:6]) + ([stat[9]] if flux and vacuum else []) + ([stat[7]] if vacuum else [])
