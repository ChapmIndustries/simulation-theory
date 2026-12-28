"""Figures for the ReactiveMD v0.1 run note (RM-1, RM-1b, water demo).

    python experiments/reactive_md_figures.py --rm1 a1.json a2.json m1.json m2.json \
        --rm1b b38-1.json ... --water w1.json --flame c1.json --out docs/figures
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from simtheory import chem_equilibrium as ce  # noqa: E402

COL = {"atoms": "#1f6feb", "molecules": "#d1495b"}
SPECIES_ORDER = ["H2O", "OH", "H2", "O2", "HO2", "H2O2", "H", "O"]
SPECIES_COL = {"H2O": "#1f6feb", "OH": "#7fb3ff", "H2": "#2a9d8f", "O2": "#d1495b",
               "HO2": "#f4a261", "H2O2": "#9b5de5", "H": "#8d99ae", "O": "#e9c46a"}


def rm1(paths: list[str], out: Path) -> None:
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    for p in paths:
        r = json.load(open(p))
        rows = np.array(r["rows"])
        ps = rows[:, 0] * r["dt_fs"] / 1000
        k = 50
        sm = np.convolve(rows[:, 2], np.ones(k) / k, mode="valid")
        ax[0].plot(ps[k - 1:], sm, color=COL[r["start"]], lw=1, alpha=0.8,
                   label=f'start: all {r["start"]}' if r["seed"] == 1 else None)
        smt = np.convolve(rows[:, 1], np.ones(k) / k, mode="valid")
        ax[1].plot(ps[k - 1:], smt, color=COL[r["start"]], lw=1, alpha=0.8)
    pred = ce.predict(40.0, 128, 30.0 ** 3)
    ax[0].axhline(pred["N_H2"], color="k", ls="--", lw=1, label="ideal-gas law of mass action")
    ax[1].axhline(pred["T"], color="k", ls="--", lw=1)
    ax[0].set(xlabel="time (ps)", ylabel="H2 molecules (of 64 possible)", title="Molecules form and break")
    ax[1].set(xlabel="time (ps)", ylabel="temperature (K)", title="Bonding heats the gas")
    ax[0].legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(out / "reactive_md_rm1.png", dpi=150)


def rm1b(rm1_paths: list[str], paths: list[str], out: Path) -> list[tuple[float, float, float, float]]:
    by_box: dict[float, list[float]] = {}
    for p in [q for q in rm1_paths if "molecules" in q or "atoms" in q] + paths:
        r = json.load(open(p))
        rows = np.array(r["rows"])
        late = rows[rows[:, 0] >= r["steps"] // 2]
        pred = ce.predict(r["E0_eV"], r["n_atoms"], r["box_A"] ** 3)
        by_box.setdefault(r["box_A"], []).append(late[:, 2].mean() / pred["N_H2"] - 1)
    pts = []
    for box, devs in sorted(by_box.items()):
        dens = 128 / box ** 3
        pts.append((box, dens, float(np.mean(devs)), float(np.std(devs, ddof=1) / np.sqrt(len(devs)))))
    fig, ax = plt.subplots(figsize=(5, 3.6))
    d = np.array(pts)
    ax.errorbar(d[:, 1], 100 * d[:, 2], yerr=200 * d[:, 3], fmt="o", color="#1f6feb")
    ax.axhline(0, color="k", lw=0.8)
    ax.set(xlabel="atoms per cubic angstrom", ylabel="molecules vs ideal-gas law (%)",
           title="Shortfall vs density", xlim=(0, d[:, 1].max() * 1.15))
    fig.tight_layout()
    fig.savefig(out / "reactive_md_rm1b.png", dpi=150)
    return pts


def census_plot(path: str, out: Path, name: str, title: str) -> None:
    r = json.load(open(path))
    ps = np.array([row["ps"] for row in r["rows"]])
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    seen = [s for s in SPECIES_ORDER if any(row["census"].get(s, 0) for row in r["rows"])]
    k = 10
    for sp in seen:
        y = np.array([row["census"].get(sp, 0) for row in r["rows"]], dtype=float)
        ax[0].plot(ps[k - 1:], np.convolve(y, np.ones(k) / k, mode="valid"), label=sp,
                   color=SPECIES_COL.get(sp), lw=1.4)
    ax[0].set(xlabel="time (ps)", ylabel="count", title=title)
    ax[0].legend(fontsize=8, frameon=False, ncol=2)
    snap = r["snapshots"][max(r["snapshots"], key=int)]
    X = np.array(snap["X_A"])
    sp = np.array(r["species"])
    box = r["box_A"]
    ax3 = fig.add_subplot(1, 2, 2, projection="3d")
    ax[1].axis("off")
    for a, b in snap["bonds"]:
        d = X[b] - X[a]
        if np.all(np.abs(d) < box / 2):
            ax3.plot(*zip(X[a], X[b]), color="#444", lw=1.5)
    ax3.scatter(*X[sp == 1].T, s=60, color="#d1495b", label="O", depthshade=True)
    ax3.scatter(*X[sp == 0].T, s=18, color="#cfd8e3", edgecolors="#555", label="H", depthshade=True)
    ax3.set_title(f"last frame, {ps[-1]:.0f} ps")
    ax3.set_xticks([])
    ax3.set_yticks([])
    ax3.set_zticks([])
    ax3.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(out / name, dpi=150)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rm1", nargs=4, required=True)
    ap.add_argument("--rm1b", nargs="+", required=True)
    ap.add_argument("--water", required=True)
    ap.add_argument("--flame", required=True)
    ap.add_argument("--out", default="docs/figures")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rm1(a.rm1, out)
    for row in rm1b(a.rm1, a.rm1b, out):
        print("box {:.0f} density {:.5f} dev {:+.3f} +- {:.3f}".format(*row))
    census_plot(a.water, out, "reactive_md_water.png", "Hot H + O atoms, closed box")
    census_plot(a.flame, out, "reactive_md_flame.png", "Same, losing heat like a flame (to 3000 K)")


if __name__ == "__main__":
    main()
