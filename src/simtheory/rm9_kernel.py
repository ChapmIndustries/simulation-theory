"""Shared RM-9 / RM-12 helpers: native force kernel wrapper, exact audit, encoding.

Moved verbatim from experiments/rm9.py so later experiments import a library
interface instead of a historical driver (AGENTS.md shared-helper rule).
"""
from __future__ import annotations

import json
from fractions import Fraction
from typing import Any

try:  # native kernel, built per run note; absent in CI, where only the import is checked
    import simtheory._rm9 as _rm9
except ImportError:  # pragma: no cover
    _rm9 = None
from simtheory.contracts import heat_bath as h
from simtheory.contracts import reactive_bend as b

TABLE = tuple(b.table(i) for i in range(3))
Record = dict[str, Any]
Rows = tuple[b.Vector, ...]


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ArithmeticError(reason)


def temperature(v: int, n: int = 1) -> Fraction:
    return Fraction(v * h.KB_DEN, 6 * h.DEN * 384 * h.KB_NUM * n)


def plus(v: b.Vector, w: b.Vector) -> b.Vector:
    return v[0] + w[0], v[1] + w[1], v[2] + w[2]


def force(sp: tuple[int, ...], x: Rows, fast: int = 1) -> b.Evaluation:
    return b.Evaluation(*_rm9.run(TABLE, sp, x, fast))


def audit(old: int, before: int, after: int, metric: tuple[int, ...]) -> tuple[int, int]:
    work, displacement, norm, raw, post, heat, _ = metric
    change = 4 * h.BASE * (before - after) - work
    potential = 4 * h.BASE * after
    residual = 4 * (after - before) + displacement
    require(old - potential - raw == change and raw - post == heat, "work or collision posting")
    require(2 * abs(change) <= h.BASE * (2 * abs(residual) + norm), "step bound")
    return change, potential + post


def encode(doc: Record) -> bytes:
    return (json.dumps(doc, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
