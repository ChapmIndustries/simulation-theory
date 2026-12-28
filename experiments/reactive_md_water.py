"""Demonstration (not a registered test): a hot mix of H and O atoms forms H2, OH, O2, H2O.

ReactiveMD v0.1, 2 H per O like a stoichiometric hydrogen-oxygen flame.  Records the
molecule census over time plus exact-invariant checks, and saves snapshots of positions
for the figure.

    python experiments/reactive_md_water.py --steps 300000 --out water.json
    python experiments/reactive_md_water.py --steps 600000 --cool-to 3000 --out flame.json

With --cool-to the gas also loses heat to its surroundings, as a real flame does; the
energy removed is reported (surroundings_eV) so KE + PE + surroundings stays constant.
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


def cool(s: rm.ChemState, target_k: float, tau_ticks: float, every: int, ke_ev: float) -> None:
    """Heat loss to the surroundings (experiment harness, not the contract).

    Weak-coupling (Berendsen) rescale of all momenta toward target_k, in integers:
    P = round(P * num / 2^20).  Rounding leftovers go to atom 0 so total momentum stays
    exactly zero.  The caller books the kinetic energy removed to a surroundings account.
    """
    n = len(s.species)
    t_now = ke_ev / (1.5 * (n - 1)) / ce.KB_EV
    lam = np.sqrt(max(0.0, 1 + (every / tau_ticks) * (target_k / t_now - 1)))
    num = int(round(min(lam, 1.0) * (1 << 20)))
    total = s.P.sum(axis=0)
    s.P = (s.P * num + (1 << 19)) >> 20
    s.P[0] += total - s.P.sum(axis=0)


def run(seed: int, steps: int, every: int = 500, snaps: tuple[int, ...] = (),
        cool_to: float | None = None, tau_ps: float = 2.0) -> dict:
    s = initial_state(seed)
    n = len(s.species)
    mom0, counts0 = s.total_momentum(), s.counts()
    p_old = s.P.copy()
    rows, snapshots = [], {}
    exact_ok = True
    surroundings_ev = 0.0
    cool_every = 200
    tau_ticks = tau_ps * 1000 / rm.DT_FS
    t0 = time.time()
    for k in range(steps):
        if cool_to is not None and k and k % cool_every == 0:
            ke_before = s.kinetic_ev(s.P, s.P)
            cool(s, cool_to, tau_ticks, cool_every, ke_before)
            surroundings_ev += ke_before - s.kinetic_ev(s.P, s.P)
            p_old = s.P.copy()            # KE at the next sample brackets only the force kick
        f = s.step()
        if s.total_momentum() != mom0 or s.counts() != counts0:
            exact_ok = False
        if k % every == 0:
            ke = s.kinetic_ev(p_old, s.P)
            rows.append({"step": k, "ps": k * rm.DT_FS / 1000, "T_K": ke / (1.5 * (n - 1)) / ce.KB_EV,
                         "E_eV": ke + rm.potential_ev(f), "surroundings_eV": surroundings_ev,
                         "census": rm.census(s, f)})
        if k in snaps:
            snapshots[k] = {"X_A": (s.X / (1 << rm.POS_BITS)).round(4).tolist(),
                            "bonds": rm.bonds(s, f)}
        p_old = s.P.copy()
    return {"seed": seed, "steps": steps, "cool_to_K": cool_to, "tau_ps": tau_ps, "dt_fs": rm.DT_FS, "box_A": s.box / (1 << rm.POS_BITS),
            "species": s.species.tolist(), "exact_ok": exact_ok, "seconds": time.time() - t0,
            "root_end": s.state_root().hex(), "rows": rows, "snapshots": snapshots}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--steps", type=int, default=300_000)
    ap.add_argument("--cool-to", type=float, default=None, help="heat-loss target temperature (K)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    snaps = (0, a.steps // 10, a.steps - 1)
    res = run(a.seed, a.steps, snaps=snaps, cool_to=a.cool_to)
    with open(a.out, "w") as fh:
        json.dump(res, fh)
    last = res["rows"][-1]
    print(json.dumps({"exact_ok": res["exact_ok"], "seconds": res["seconds"], "final": last}))


if __name__ == "__main__":
    main()
