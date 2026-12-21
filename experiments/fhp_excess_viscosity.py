"""CC-v1 finite-lag FHP-I test. Run from repo root with PYTHONPATH=src."""

import argparse
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_green_kubo as gk  # noqa: E402
import fhp_tail_box as box  # noqa: E402
from simtheory.contracts import lattice_gas as lg  # noqa: E402
from simtheory.fhp_obs import CVEC, D, rng_for, sample  # noqa: E402

L, MAX = 128, 64
TICKS = 2_000_000
OFFSETS = tuple(range(512))
SMOKE = (9000, 9001)
I, J = np.triu_indices(6, 1)


def boltzmann():
    return 0.25 * (1 - 3 * D * (1 - D) ** 3) ** np.arange(MAX + 1)


def vertex():
    """Rows are output monomials, columns input. Average both fair outcomes."""
    bits = (np.arange(64)[:, None] >> np.arange(6)) & 1
    mass = bits.sum(axis=1)
    weights = D**mass * (1 - D) ** (6 - mass)
    z = (bits - D) / np.sqrt(D * (1 - D))
    basis = np.column_stack((z, z[:, I] * z[:, J]))
    post = basis[np.asarray(lg.COLLISION_TABLE)].mean(axis=1)
    return post.T @ (weights[:, None] * basis)


def prediction():
    """Propagate degree one and two, storing both orders of each separated pair."""
    v = vertex()
    a = v[:6, :6]
    stress = np.prod(CVEC, axis=1)
    single = stress.copy()
    pair = np.zeros((L, L, 6, 6))
    e = np.asarray(lg.OFFSETS)
    shifts = e[None, :, :] - e[:, None, :]
    c = [0.25]
    for _ in range(MAX):
        local = v @ np.r_[single, pair[0, 0, I, J]]
        single = local[:6]
        out = a @ pair @ a.T
        out[0, 0] = 0
        out[0, 0, I, J] = out[0, 0, J, I] = local[6:]
        for i in range(6):
            for j in range(6):
                pair[:, :, i, j] = np.roll(out[:, :, i, j], shifts[i, j], axis=(0, 1))
        c.append(stress @ single / 3)
    return np.array(c)


def seed(i):
    return f"CC-v1/{i:04d}".encode("ascii")


def initial(i):
    rng = rng_for(seed(i), L, "-", "stress")
    return sample(rng, [np.full((L, L), D)] * 6)


def measure(i):
    ticks = 100_000 if i in SMOKE else TICKS
    cells = initial(i)
    sums, _, counts = box.acf_sums(cells, gk.key_for(seed(i), "run"), ticks, MAX)
    momentum = counts @ np.asarray(lg.OFFSETS)
    if (counts.sum(), *momentum) != gk.totals(cells):
        raise RuntimeError("conservation failure")
    return i, ticks, box.kernels_from_sums(sums, ticks, L * L)


def decide(delta, half):
    margin = np.array([0.002, 0.003])
    if np.all(np.abs(delta) + half <= margin):
        return "CONFIRM"
    if np.any(np.abs(delta) - half > margin):
        return "REFUTE"
    return "INCONCLUSIVE"


def analyse(rows, theory, smoke):
    ids = SMOKE if smoke else OFFSETS
    ticks = 100_000 if smoke else TICKS
    if [(i, t) for i, t, _ in rows] != [(i, ticks) for i in ids]:
        raise ValueError("wrong job list")
    raw = np.stack([x for _, _, x in rows])
    if raw.shape != (len(ids), 2, MAX + 1) or not np.isfinite(raw).all():
        raise ValueError("invalid kernels")
    b = boltzmann()
    c = raw.mean(axis=1)
    mean = c.mean(axis=0)
    err = np.stack([(c - theory)[:, 3:k+1].sum(axis=1) for k in (16, 64)], axis=1)
    delta = err.mean(axis=0)
    half = 2.26 * err.std(axis=0, ddof=1) / np.sqrt(len(ids))
    gate = bool(np.max(np.abs(raw.mean(axis=0)[:, :3] - b[:3])) <= 0.001)
    verdict = "SMOKE" if smoke else (decide(delta, half) if gate else "INCONCLUSIVE")
    return dict(verdict=verdict, gate=None if smoke else gate, L=L, ticks=ticks, domain="CC-v1/",
                delta=delta.tolist(), half=None if smoke else half.tolist(),
                nu64=float(mean.sum() - 0.125), measured=mean.tolist(),
                boltzmann=b.tolist(), residual=(mean - b).tolist(), pair=theory.tolist(),
                records=[[i, x.tolist()] for i, _, x in rows])


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--registered", action="store_true")
    smoke = parser.parse_args().smoke
    ids = SMOKE if smoke else OFFSETS
    if len({gk.key_for(seed(i), "run") for i in OFFSETS + SMOKE}) != len(OFFSETS + SMOKE):
        raise RuntimeError("duplicate tie key")
    os.environ.pop("ST_FHP_KERNEL_BITS", None)
    box.kernel()
    theory = prediction()
    with Pool(min(4, len(ids))) as pool:
        rows = pool.map(measure, ids, chunksize=1)
    print(json.dumps(analyse(rows, theory, smoke), allow_nan=False))


if __name__ == "__main__":
    main()
