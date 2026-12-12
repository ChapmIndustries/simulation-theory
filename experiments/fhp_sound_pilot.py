"""Pilot (not the preregistered Phase 1 test): FHP-I sound speed from a standing density wave.

Kind of correctness: (d) physical fidelity. CONTRACT_LatticeGas_v0.1 predicts c_s = 1/sqrt(2)
at any density for FHP-I; this pilot uses d = 1/4, one small box and a few seeds, to check the
engine and measurement pipeline before the full protocol (CONTRACT section 6) is run.

Method: initial occupation probability d * (1 + A cos(2 pi m q / W)) with zero mean momentum;
the density Fourier mode then oscillates as cos(omega t) * exp(-gamma t). In the 60-degree
embedding a mode varying only in axial q has |k| = (2 pi m / W) * 2/sqrt(3). Fit omega by
least squares on the damped cosine; c_s = omega / |k|.

Usage: python experiments/fhp_sound_pilot.py [W] [seeds] [ticks]
"""

import hashlib
import math
import sys

import numpy as np

sys.path.insert(0, "src")
from simtheory import fast  # noqa: E402


def init(seed: bytes, W: int, H: int, d: float, A: float, m: int) -> np.ndarray:
    rng = np.random.default_rng(int.from_bytes(hashlib.blake2b(seed, digest_size=8).digest(), "little"))
    q = np.arange(W)[None, :].repeat(H, axis=0)
    p = d * (1 + A * np.cos(2 * math.pi * m * q / W))
    cells = np.zeros((H, W), dtype=np.uint8)
    for i in range(6):
        cells |= ((rng.random((H, W)) < p).astype(np.uint8) << i)
    return cells


def mode_amplitude(cells: np.ndarray, m: int) -> float:
    W = cells.shape[1]
    dens = sum(((cells >> i) & 1).astype(np.int64) for i in range(6)).sum(axis=0)  # per q column
    q = np.arange(W)
    return float((dens * np.cos(2 * math.pi * m * q / W)).sum())


def fit_omega(a: np.ndarray) -> float:
    t = np.arange(len(a))
    best = None
    for omega in np.linspace(0.01, 0.4, 3901):
        for gamma in np.linspace(0, 0.05, 51):
            basis = np.cos(omega * t) * np.exp(-gamma * t)
            amp = (basis @ a) / (basis @ basis)
            err = ((a - amp * basis) ** 2).sum()
            if best is None or err < best[0]:
                best = (err, omega, gamma)
    return best[1]


def main():
    W = int(sys.argv[1]) if len(sys.argv) > 1 else 128
    nseeds = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    ticks = int(sys.argv[3]) if len(sys.argv) > 3 else 240
    H, d, A, m = W, 0.25, 0.1, 2
    k = 2 * math.pi * m / W * 2 / math.sqrt(3)
    speeds = []
    for j in range(nseeds):
        seed = j.to_bytes(32, "little")
        cells = init(seed, W, H, d, A, m)
        amps = [mode_amplitude(cells, m)]
        for t in range(ticks):
            cells, _ = fast.step(cells, fast.tie_bits(seed, t, W, H))
            amps.append(mode_amplitude(cells, m))
        omega = fit_omega(np.array(amps))
        speeds.append(omega / k)
        print(f"seed {j}: omega = {omega:.4f}, c_s = {omega / k:.4f}", flush=True)
    s = np.array(speeds)
    half = 2.0 * s.std(ddof=1) / math.sqrt(len(s)) if len(s) > 1 else float("nan")
    print(f"W = {W}, d = {d}, m = {m}, seeds = {len(s)}: c_s = {s.mean():.4f} +/- {half:.4f} "
          f"(theory {1 / math.sqrt(2):.4f}, deviation {100 * (s.mean() * math.sqrt(2) - 1):+.1f}%)")


if __name__ == "__main__":
    main()
