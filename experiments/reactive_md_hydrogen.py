"""Hydrogen recombination and dissociation under ReactiveMD v0.1 (registered RM-1).

Registration: runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md (RM-1 and the RM-1b
density sweep).

Two starts with the same total energy: all atoms (cold gas of H that recombines and
heats up) and all molecules (hot H2 that partly dissociates and cools).  Both must
reach the same mixture, and that mixture must match the ideal-gas law of mass action
computed from the contract's own pair tables (simtheory.chem_equilibrium).

    python experiments/reactive_md_hydrogen.py --start atoms --seed 1 --steps 400000 --out a1.json
"""

from __future__ import annotations

import argparse
import json
import time

import numpy as np

from simtheory import chem_equilibrium as ce
from simtheory.contracts import reactive_md as rm

N_ATOMS = 128
BOX_A = 30.0
ENERGY_EV = 40.0
MIN_SEP_A = 2.0


def _place(rng: np.random.Generator, n: int, box_a: float, min_sep: float) -> np.ndarray:
    pts: list[np.ndarray] = []
    while len(pts) < n:
        p = rng.uniform(0, box_a, 3)
        if all(np.linalg.norm(((p - q) + box_a / 2) % box_a - box_a / 2) > min_sep for q in pts):
            pts.append(p)
    return np.array(pts)


def initial_state(start: str, seed: int, n_atoms: int = N_ATOMS, box_a: float = BOX_A,
                  energy_ev: float = ENERGY_EV) -> rm.ChemState:
    """Atoms or molecules at random, then velocities scaled so that KE + PE is close to E."""
    rng = np.random.default_rng(seed)
    box = rm.x_int(box_a) // 2 * 2
    if start == "atoms":
        pos = _place(rng, n_atoms, box_a, MIN_SEP_A)
    elif start == "molecules":
        centres = _place(rng, n_atoms // 2, box_a, MIN_SEP_A + float(rm.PAIRS[0].re))
        axis = rng.normal(size=(n_atoms // 2, 3))
        axis /= np.linalg.norm(axis, axis=1)[:, None]
        half = float(rm.PAIRS[0].re) / 2
        pos = np.concatenate([centres - half * axis, centres + half * axis]) % box_a
    else:
        raise ValueError(start)
    X = np.array([[rm.x_int(c) % box for c in p] for p in pos], dtype=np.int64)
    species = np.zeros(n_atoms, dtype=np.int8)
    probe = rm.ChemState(box, species, X, np.zeros_like(X))
    pe = rm.potential_ev(probe.forces())
    ke = energy_ev - pe
    if ke <= 0:
        raise ValueError("energy below the potential energy of the start")
    v = rng.normal(size=(n_atoms, 3))
    v -= v.mean(axis=0)
    m = 1.00794 * float(rm.AMU_A2_FS2_IN_EV)            # eV fs^2 / A^2
    v *= np.sqrt(ke / (0.5 * m * (v * v).sum()))
    P = np.array([[rm.momentum_for_velocity(rm.H, c) for c in row] for row in v], dtype=np.int64)
    P[0] -= P.sum(axis=0)
    return rm.ChemState(box, species, X, P)


def run(start: str, seed: int, steps: int, every: int = 100, box_a: float = BOX_A) -> dict:
    s = initial_state(start, seed, box_a=box_a)
    n = len(s.species)
    counts0, mom0 = s.counts(), s.total_momentum()
    root0 = s.state_root().hex()
    p_old = s.P.copy()
    rows = []
    e0 = None
    exact_ok = True
    t0 = time.time()
    for k in range(steps):
        f = s.step()
        if s.total_momentum() != mom0 or s.counts() != counts0:
            exact_ok = False
        if k % every == 0:
            ke = s.kinetic_ev(p_old, s.P)
            e = ke + rm.potential_ev(f)
            if e0 is None:
                e0 = e
            c = rm.census(s, f)
            rows.append((k, ke / (1.5 * (n - 1)) / ce.KB_EV, c.get("H2", 0), c.get("H", 0),
                         n - 2 * c.get("H2", 0) - c.get("H", 0), e))
        p_old = s.P.copy()
    return {"start": start, "seed": seed, "steps": steps, "every": every, "dt_fs": rm.DT_FS,
            "n_atoms": n, "box_A": s.box / (1 << rm.POS_BITS), "E0_eV": e0,
            "root0": root0, "root_end": s.state_root().hex(), "exact_ok": exact_ok,
            "momentum": list(mom0), "seconds": time.time() - t0,
            "columns": ["step", "T_K", "N_H2", "N_H", "atoms_in_larger", "E_eV"], "rows": rows}


def block_mean(x: np.ndarray, blocks: int = 10) -> tuple[float, float]:
    b = np.array_split(x, blocks)
    m = np.array([v.mean() for v in b])
    return float(m.mean()), float(m.std(ddof=1) / np.sqrt(blocks))


def summarize(paths: list[str]) -> dict:
    runs = [json.load(open(p)) for p in paths]
    out = {}
    for r in runs:
        rows = np.array(r["rows"])
        late = rows[rows[:, 0] >= r["steps"] // 2]
        nd, nd_se = block_mean(late[:, 2])
        tm, t_se = block_mean(late[:, 1])
        pred = ce.predict(r["E0_eV"], r["n_atoms"], r["box_A"] ** 3)
        out[f'{r["start"]}-{r["seed"]}'] = {
            "N_H2": nd, "N_H2_se": nd_se, "T": tm, "T_se": t_se,
            "E_span_eV": float(rows[:, 5].max() - rows[:, 5].min()),
            "E0_eV": r["E0_eV"], "pred": pred, "exact_ok": r["exact_ok"],
            "max_in_larger": int(rows[:, 4].max())}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", choices=["atoms", "molecules"])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--steps", type=int, default=400_000)
    ap.add_argument("--box", type=float, default=BOX_A, help="box edge in A (RM-1b density sweep)")
    ap.add_argument("--out")
    ap.add_argument("--summarize", nargs="*")
    a = ap.parse_args()
    if a.summarize:
        print(json.dumps(summarize(a.summarize), indent=1))
        return
    res = run(a.start, a.seed, a.steps, box_a=a.box)
    with open(a.out, "w") as fh:
        json.dump(res, fh)
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}))


if __name__ == "__main__":
    main()
