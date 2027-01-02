"""Constrained static paths for RM-55. No optimizer or float enters a frame."""

from __future__ import annotations

import math
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import Any

from simtheory import mixed_box_core as box
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import mixed, nitrogen_competition as nc, nitrogen_recombination as nr

KCAL = 23.060548867
Q = b.Q
OUT = Path(__file__).resolve().parents[1] / "runs"
NHH = (2, 0, 0)
NNN = (2, 2, 2)


@cache
def potential(law: int, sp: tuple[int, ...], r: float, s: float = 4.0, angle: float = 180.0) -> float:
    a = math.radians(angle)
    x = (
        (round((10 + r) * Q), 10 * Q, 10 * Q),
        (10 * Q,) * 3,
        (round((10 + s * math.cos(a)) * Q), round((10 + s * math.sin(a)) * Q), 10 * Q),
    )
    fn = nc.evaluate if law == 30 else nr.evaluate
    return fn(sp, mixed.neighbours(26 * Q, x[: len(sp)])).potential / b.U


def minimum(fn: Callable[[float], float], lo: float, hi: float) -> tuple[float, float]:
    """Golden search in one bracket, with a final endpoint comparison."""
    t = (math.sqrt(5) - 1) / 2
    a, z = lo, hi
    c, d = z - t * (z - a), a + t * (z - a)
    fc, fd = fn(c), fn(d)
    while z - a > 2e-6:
        if fc < fd:
            z, d, fd = d, c, fc
            c = z - t * (z - a)
            fc = fn(c)
        else:
            a, c, fc = c, d, fd
            d = a + t * (z - a)
            fd = fn(d)
    return min((fc, c), (fd, d), (fn(lo), lo), (fn(hi), hi))


def relaxed(law: int, s: float, angle: float = 180) -> tuple[float, float]:
    def along(r: float) -> float:
        return potential(law, NHH, r, s, angle)

    # Split the switching region from the compact and separated branches.
    cuts = (0.76, 1.05, 1.25, 1.35, 1.45, 1.60, 1.85)
    return min(*(minimum(along, a, z) for a, z in zip(cuts, cuts[1:])), (along(2.6), 2.6))


def survey(out: Path = OUT) -> None:
    box.freeze_55()
    path: list[dict[str, Any]] = []
    angles: list[dict[str, Any]] = []
    wells: list[dict[str, Any]] = []
    for law in (30, 33):

        def diatom(sp: tuple[int, ...], a: float, z: float, law: int = law) -> tuple[float, float]:
            return minimum(lambda rho: potential(law, sp, rho), a, z)

        h2 = diatom((0, 0), 0.6, 0.9)
        nh = diatom((2, 0), 0.90, 1.25)
        nn = diatom((2, 2), 0.9, 1.25)
        print("law", law, "H2, NH, N2 minima (eV, A)", h2, nh, nn)
        def inverted(x: float, candidate: int = law) -> float:
            return -relaxed(candidate, x)[0]

        peak, s = minimum(inverted, 1.10, 1.39)
        print("TS r,s,E", relaxed(law, s)[1], s, -peak)
        print("forward, reverse, delta kcal/mol", *[v * KCAL for v in (-peak - h2[0], -peak - nh[0], nh[0] - h2[0])])
        for h in sorted({h2[1], s, 1.18, 1.7, 2.8, *(i / 100 for i in range(75, 171))}):
            v, r = relaxed(law, h)
            path.append(
                dict(
                    law=law, HH_A=h, NH_A=r, E_eV=v, above_H2_kcal=(v - h2[0]) * KCAL, above_NH_kcal=(v - nh[0]) * KCAL
                )
            )
        # Relaxation may jump between valleys. Check the energy along a
        # connected path between all successive images, including that jump.
        images = [p for p in path if p["law"] == law]
        ceiling = -math.inf
        for left, right in zip(images, images[1:]):
            dr, ds = right["NH_A"] - left["NH_A"], right["HH_A"] - left["HH_A"]
            steps = max(1, math.ceil(max(abs(dr), abs(ds)) / 0.002))
            for k in range(steps + 1):
                ceiling = max(
                    ceiling, potential(law, NHH, left["NH_A"] + k * dr / steps, left["HH_A"] + k * ds / steps)
                )
        print("connected collinear path maximum (eV)", ceiling)
        # Necessary crossing for any abstraction. Exchange H labels so r is shortest.
        # Angular scans below also include the opposite labeling, and re-relax r.
        for theta in range(30, 181, 5):
            v, r = relaxed(law, s, float(theta))
            angles.append(dict(law=law, HH_A=s, angle_deg=theta, NH_A=r, E_eV=v, above_H2_kcal=(v - h2[0]) * KCAL))
        print("lowest sampled angle at crossing", min((p["E_eV"], p["angle_deg"]) for p in angles if p["law"] == law))
        def symmetric(x: float, candidate: int = law) -> float:
            return potential(candidate, NNN, x, x)

        mn, r0 = minimum(symmetric, 1.05, 1.45)
        print("collinear N3 symmetric (r,E,delta eV)", r0, mn, mn - nn[0])
        for r in sorted({nn[1], r0, *(i / 100 for i in range(95, 211))}):
            wells.append(
                dict(
                    law=law,
                    r_A=r,
                    NN_eV=potential(law, (2, 2), r),
                    equal_linear_eV=potential(law, NNN, r, r),
                    equal_120_eV=potential(law, NNN, r, r, 120),
                    equilateral_eV=potential(law, NNN, r, r, 60),
                    N_plus_fixed_N2_linear_eV=potential(law, NNN, r, nn[1]),
                )
            )
        print("max NN entrance energy", max(v["NN_eV"] for v in wells if v["law"] == law and v["r_A"] >= nn[1]))
    for name, rows in (("path", path), ("angles", angles), ("wells", wells)):
        box.write_table(out / f"2027-01-02_rm55_{name}.tsv", rows)


if __name__ == "__main__":
    survey()
