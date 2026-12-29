"""Shared XB-15/XB-16 transcript encoder (moved from experiments/free_recoil.py; bytes unchanged)."""

from __future__ import annotations

from typing import Any

from simtheory.contracts import free_recoil as law


def record(digest: Any, s: law.State) -> None:
    """Append one ASCII hex row of the full state to a running hash."""
    row = [s.t, s.h, s.D, s.F, *s.psi]
    for v in (*s.X, *s.P, s.T, s.k, s.H, s.work, s.exterior, *s.field_p, s.support):
        row.extend((v.numerator, v.denominator))
    for key, value in sorted(s.j.items()):
        row.extend((*key, value))
    digest.update((" ".join(map(hex, row))+"\n").encode("ascii"))
