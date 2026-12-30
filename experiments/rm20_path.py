"""Post-registration geometric diagnostic, independent of rate outcomes.

Two continuation sweeps over q, then solve for unconstrained stationary
points starting at each sweep's extrema. Fixed law. No fit. Requires the
optional scipy/numpy dependencies. Run from root with PYTHONPATH=src:.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np
from scipy.optimize import minimize, root

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub


def evaluate(z: np.ndarray) -> tuple[float, np.ndarray]:
    # Internal chart. Remove translation with Ht=0, fix Oa on +x,
    # fix spectator in negative y half-plane. The two bend coordinates
    # stay nonsingular at collinearity. All three distal coordinates vary.
    q, r, theta, phi = z[:4]
    x, y = (r + q) / 2, (r - q) / 2
    c, s, a, d = math.cos(theta), math.sin(theta), math.cos(phi), math.sin(phi)
    axis = np.array([-c * a, s * a, d])
    oa = np.array([y, 0, 0])
    od = x * axis
    xyz = (oa, oa + [z[4], z[5], 0], np.zeros(3), od, od + z[6:9])
    pos = tuple(sub.vector(*(qct.BOX // 2 + round(float(t) * b.Q) for t in u)) for u in xyz)
    f = md.HO2OH_SADDLE.forces(b.State(qct.BOX, qct.SP[4], pos, (b.ZERO,) * 5))
    ga, gs, _, gd, gb = np.asarray(f.kick, dtype=float) * (-b.Q / (2 * b.U))
    radial_x, radial_y = (gd + gb) @ axis, ga[0] + gs[0]
    grad = np.array(
        [
            (radial_x - radial_y) / 2,
            (radial_x + radial_y) / 2,
            x * (gd + gb) @ [s * a, c * a, 0],
            x * (gd + gb) @ [c * d, -s * d, a],
            gs[0],
            gs[1],
            *gb,
        ]
    )
    return f.potential / b.U + 11.611, grad


def hessian(z: np.ndarray, step: float) -> np.ndarray:
    cols = [(evaluate(z + e)[1] - evaluate(z - e)[1]) / (2 * step) for e in step * np.eye(9)]
    h = np.stack(cols, axis=1)
    return (h + h.T) / 2


def validate() -> None:
    z = np.array([-0.24, 2.48, 0.1, 0.06, 0.25, -0.92, -0.30, 1.25, 0.12])
    gradient = evaluate(z)[1]
    step = 2.0e-5
    check = np.array([(evaluate(z + e)[0] - evaluate(z - e)[0]) / (2 * step) for e in step * np.eye(9)])
    error = max(abs(check - gradient))
    print("chart max finite-difference error", error)
    if error > 1.0e-3:
        raise ArithmeticError("chart")


def limits(q: float) -> list[tuple[float, float]]:
    # Local bent-transfer chart, at least one short OH. No angular
    # restriction is applied to the force law or the subsequent root solve.
    return [
        (1.50 + abs(q), 3.00 + abs(q)),
        (-1.0, 1.0),
        (-1.0, 1.0),
        (-0.7, 0.9),
        (-1.5, -0.45),
        (-1.15, 0.8),
        (0.35, 1.8),
        (-1.4, 1.4),
    ]


def sweep(direction: int) -> list[np.ndarray]:
    u = 0.250380004
    v = math.sqrt(1 - u * u)
    l = 1.331 if direction == 1 else 1.20752
    w = np.array([3.5, 0.0, 0.0, u * 0.96966, -v * 0.96966, -u * l, v * l, 0.0 if direction == 1 else 0.25])
    points: list[np.ndarray] = []
    for k in range(-31, 32):
        q = direction * k / 20

        def objective(trial: np.ndarray, level: float = q) -> tuple[float, np.ndarray]:
            energy, grad = evaluate(np.r_[level, trial])
            return energy, grad[1:]

        res = minimize(
            objective,
            w,
            method="L-BFGS-B",
            jac=True,
            bounds=limits(q),
            options={"gtol": 1e-6, "ftol": 1e-12, "maxiter": 100},
        )
        w = res.x
        points.append(np.r_[q, w])
    return points


def diagnose() -> None:
    validate()
    target = Path("runs/2026-12-30_rm20_path.tsv")
    with target.open("w") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow("sweep kind q R theta phi Hsx Hsy Obx Oby Obz Erel dEdq max_other active_bounds inertia".split())
        for sign in (1, -1):
            points = sweep(sign)
            levels = [evaluate(z)[0] for z in points]
            # Sample interpolants as a continuity check on abrupt branch changes.
            bridge = [evaluate(u + (v - u) * (k / 10))[0] for u, v in zip(points, points[1:]) for k in range(1, 10)]
            print("sweep", sign, "grid max", max(levels), "max with bridges", max(levels + bridge))
            for i, z in enumerate(points):
                energy, grad = evaluate(z)
                active = sum(min(t - a, c - t) < 1.0e-6 for t, (a, c) in zip(z[1:], limits(z[0]), strict=True))
                out.writerow(
                    [sign, "grid", *(f"{v:.9g}" for v in (*z, energy, grad[0], max(abs(grad[1:])))), active, "."]
                )
                if i == 0 or i == len(points) - 1 or (levels[i] - levels[i - 1]) * (levels[i + 1] - levels[i]) >= 0:
                    continue
                trial = root(lambda x: evaluate(x)[1], z, jac=lambda x: hessian(x, 1e-4), options={"maxfev": 100})
                w = trial.x
                energy, grad = evaluate(w)
                tag = "unresolved"
                if (
                    max(abs(grad)) <= 1e-5
                    and abs(w[0]) < 1.55
                    and all(a < t < c for t, (a, c) in zip(w[1:], limits(w[0]), strict=True))
                ):
                    spectra = [np.linalg.eigvalsh(hessian(w, h)) for h in (1e-4, 2e-4)]
                    signs = [(int(sum(s < -1.0e-3)), int(sum(abs(s) <= 1.0e-3))) for s in spectra]
                    if signs[0] == signs[1]:
                        tag = f"{signs[0][0]}neg_{signs[0][1]}flat"
                    print("spectra", *spectra)
                print("root", sign, "from", z[0], "to", w[0], "E", energy, "residual", max(abs(grad)), tag)
                out.writerow([sign, "root", *(f"{v:.9g}" for v in (*w, energy, grad[0], max(abs(grad[1:])))), ".", tag])


if __name__ == "__main__":
    diagnose()
