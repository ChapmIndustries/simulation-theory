"""Demonstration (not a registered test): a hot mix of H and O atoms forms H2, OH, O2, H2O.

ReactiveMD v0.1, 2 H per O like a stoichiometric hydrogen-oxygen flame.  Records the
molecule census over time plus exact-invariant checks, and saves snapshots of positions
for the figure.

    python experiments/reactive_md_water.py --steps 300000 --out water.json
"""

from __future__ import annotations

import argparse
import json
import time

import numpy as np

from simtheory import chem_equilibrium as ce
from simtheory.contracts import reactive_md as rm

N_O = 32
BOX_A = 20.0
T0_K = 1500.0


def initial_state(seed: int, n_o: int = N_O, box_a: float = BOX_A, t0: float = T0_K) -> rm.ChemState:
    rng = np.random.default_rng(seed)
    n = 3 * n_o
    box = rm.x_int(box_a) // 2 * 2
    pts: list[np.ndarray] = []
    while len(pts) < n:
        p = rng.uniform(0, box_a, 3)
        if all(np.linalg.norm(((p - q) + box_a / 2) % box_a - box_a / 2) > 2.0 for q in pts):
            pts.append(p)
    species = np.array([rm.O] * n_o + [rm.H] * (2 * n_o), dtype=np.int8)
    masses = np.where(species == rm.O, 15.9994, 1.00794)
    v = rng.normal(size=(n, 3)) * np.sqrt(ce.KB_EV * t0 / (masses * float(rm.AMU_A2_FS2_IN_EV)))[:, None]
    v -= (masses[:, None] * v).sum(axis=0) / masses.sum()
    P = np.array([[rm.momentum_for_velocity(int(sp), c) for c in row] for sp, row in zip(species, v)],
                 dtype=np.int64)
    P[0] -= P.sum(axis=0)
    X = np.array([[rm.x_int(c) % box for c in p] for p in pts], dtype=np.int64)
    return rm.ChemState(box, species, X, P)


def run(seed: int, steps: int, every: int = 500, snaps: tuple[int, ...] = ()) -> dict:
    s = initial_state(seed)
    n = len(s.species)
    mom0, counts0 = s.total_momentum(), s.counts()
    p_old = s.P.copy()
    rows, snapshots = [], {}
    exact_ok = True
    t0 = time.time()
    for k in range(steps):
        f = s.step()
        if s.total_momentum() != mom0 or s.counts() != counts0:
            exact_ok = False
        if k % every == 0:
            ke = s.kinetic_ev(p_old, s.P)
            rows.append({"step": k, "ps": k * rm.DT_FS / 1000, "T_K": ke / (1.5 * (n - 1)) / ce.KB_EV,
                         "E_eV": ke + rm.potential_ev(f), "census": rm.census(s, f)})
        if k in snaps:
            snapshots[k] = {"X_A": (s.X / (1 << rm.POS_BITS)).round(4).tolist(),
                            "bonds": rm.bonds(s, f)}
        p_old = s.P.copy()
    return {"seed": seed, "steps": steps, "dt_fs": rm.DT_FS, "box_A": s.box / (1 << rm.POS_BITS),
            "species": s.species.tolist(), "exact_ok": exact_ok, "seconds": time.time() - t0,
            "root_end": s.state_root().hex(), "rows": rows, "snapshots": snapshots}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--steps", type=int, default=300_000)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    snaps = (0, a.steps // 10, a.steps - 1)
    res = run(a.seed, a.steps, snaps=snaps)
    with open(a.out, "w") as fh:
        json.dump(res, fh)
    last = res["rows"][-1]
    print(json.dumps({"exact_ok": res["exact_ok"], "seconds": res["seconds"], "final": last}))


if __name__ == "__main__":
    main()
