"""Shared Zeldovich (laws 15, 21 and 22) sampling and optional native _air kernel.

Moved from experiments/zeldovich.py so other experiments import them from the package.
Compile experiments/zeldovich.cpp as experiments/_air.so.
"""

from __future__ import annotations

import ctypes as ct
import hashlib
import math
from dataclasses import replace
from functools import cache
from pathlib import Path
from typing import Any

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md import zeldovich_saddle as saddle
from simtheory.contracts.reactive_md import zeldovich_surfaces as surfaces

PIN = "aec9259a206a9cf6d8be761be16fbadbae5c01650d4c0ed5ba546c089de65b81"
PREFIX = Path("runs/2026-12-30_rm23")
COUNTS = {6: 90000, 7: 30000}
PROPOSAL = {6: 10500, 7: 2500}
WAIT, LIMIT = math.ceil(200 / qct.DT), math.floor(300 / qct.DT)


def check_pin() -> None:
    if hashlib.sha256(Path(f"{PREFIX}_REGISTRATION.md").read_bytes()).hexdigest() != PIN:
        raise ValueError("RM-23 registration mismatch")


def launch(case: int, i: int) -> tuple[air.Frame, float, float, float, float]:
    if case not in COUNTS or not 0 <= i < COUNTS[case]:
        raise ValueError("index")
    return qct.sample_air(case, PROPOSAL[case], 23020261230 * 10000000 + case * 1000000 + i)


@cache
def _library(law21: bool = False, *, law22: bool = False) -> Any:
    library = ct.CDLL(str(Path(__file__).resolve().parents[2] / "experiments" / "_air.so"))
    fn = library.integrate_surface if law22 else library.integrate_saddle if law21 else library.integrate
    ptr = ct.POINTER(ct.c_int64)
    fn.argtypes = [ct.c_int, ptr, ptr, ptr, ptr, ct.c_int, ct.c_int, ct.c_int, ptr]
    if law22:
        fn.argtypes = [*fn.argtypes, ct.c_int64]
    fn.restype = ct.c_int
    return fn


@cache
def _knots(kind: int) -> Any:
    flat = [v for row in air.table(kind) for v in row]
    if len(flat) != 1604 or any(abs(v) >= 2**56 for v in flat):
        raise ValueError("native table")
    return (ct.c_int64 * len(flat))(*flat)


def native(
    case: int, frame: air.Frame, mode: int = 0, *, reverse: bool = False,
) -> tuple[tuple[int, ...], air.Frame]:
    if (
        type(case) is not int
        or case not in COUNTS
        or type(frame) not in (air.Frame, saddle.Frame, surfaces.Frame)
        or (type(frame) is surfaces.Frame and frame.sheet in (0, 6))
        or type(reverse) is not bool
        or frame.species != (qct.REVERSE_AIR if reverse else qct.AIR_SPECIES)[case]
        or frame.box != qct.BOX
        or type(mode) is not int
        or not -1 <= mode <= 500000
        or frame.momentum() != b.ZERO
    ):
        raise ValueError("native input")
    x, p = ((ct.c_int64 * 9)(*(v for row in data for v in row)) for data in (frame.x, frame.p))
    out = (ct.c_int64 * 6)()
    channel = -case if reverse else case
    if type(frame) is surfaces.Frame:
        fn = _library(law22=True)
    else:
        fn = _library(True) if type(frame) is saddle.Frame else _library()
    extra = (surfaces.height(frame.sheet),) if type(frame) is surfaces.Frame else ()
    err = fn(channel, x, p, _knots(4), _knots(5 if case == 6 else 2), mode, LIMIT, WAIT, out, *extra)
    if err:
        raise ArithmeticError(f"native error {err}")
    pos, mom = (tuple((v[k], v[k + 1], v[k + 2]) for k in (0, 3, 6)) for v in (x, p))
    end = replace(frame, x=pos, p=mom, tick=frame.tick + out[0])
    if end.momentum() != frame.momentum():
        raise ArithmeticError("momentum")
    return tuple(out), end
