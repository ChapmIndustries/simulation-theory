"""Hardware plan for the Hadamard walk: gate counts on IBM heavy-hex devices and noisy simulation.

For each (position qubits n, ticks t) the circuit is transpiled for fake IBM backends (calibration
snapshots shipped with qiskit-ibm-runtime, not live devices) and run on Aer with that backend's
noise model. We report two-qubit gate count and depth, and the total-variation (TV) distance of the
noisy position histogram from (a) the exact quantum walk and (b) the classical random walk with
the same number of steps. A hardware run is only informative where the noisy histogram is clearly
closer to the quantum answer than to the classical one; this picks the sizes for the first real
run and fixes the pass threshold before any hardware time is spent (CONTRACT_QuantumWalk_v0.1 5).

Deterministic: fixed transpiler and simulator seeds. Needs qiskit, qiskit-aer, qiskit-ibm-runtime.
Usage: python experiments/walk_hardware_plan.py [--quick]
"""

from __future__ import annotations

import math
import sys
import time
import warnings

from simtheory.contracts import quantum_walk as qw

warnings.filterwarnings("ignore")
SHOTS = 8192


def classical_distribution(t: int, n_pos: int) -> dict[int, float]:
    size = 2 ** n_pos
    out: dict[int, float] = {}
    for k in range(t + 1):
        x = 2 * k - t
        out[x % size] = out.get(x % size, 0.0) + math.comb(t, k) / 2 ** t
    return out


def histogram(counts: dict[str, int], n_pos: int) -> dict[int, float]:
    total = sum(counts.values())
    out: dict[int, float] = {}
    for bits, c in counts.items():
        x = int(bits.replace(" ", ""), 2) >> 1   # drop the coin (qubit 0)
        out[x] = out.get(x, 0.0) + c / total
    return out


def main(quick: bool) -> None:
    from qiskit import transpile
    from qiskit_aer import AerSimulator
    from qiskit_ibm_runtime.fake_provider import FakeFez, FakeTorino

    from simtheory.quantum import walk_circuit as wc

    t0 = time.time()
    cases = [(2, 1), (3, 1), (3, 2), (3, 3), (4, 3), (4, 5)] if quick else \
        [(2, 1), (3, 1), (3, 2), (3, 3), (4, 3), (4, 4), (4, 5), (4, 7), (5, 8)]
    steps_ticks = [3, 4, 5, 7] if quick else [3, 4, 5, 6, 7, 8, 10, 12, 15]
    backends = [FakeFez(), FakeTorino()]
    lines = []
    say = lambda s="": (print(s), lines.append(s))  # noqa: E731
    say("# Hadamard walk on IBM heavy-hex: noisy-simulation plan (symmetric start)")
    say()
    say(f"Fake backends are calibration snapshots, not live devices. {SHOTS} shots, seeds fixed.")
    say()
    say("| backend | encoding | n | t | qubits | 2q gates | depth | TV to quantum | TV to classical | TV quantum vs classical (ideal) | verdict |")
    say("|---|---|---|---|---|---|---|---|---|---|---|")
    jobs = [("cycle", n, t) for n, t in cases] + [("steps", wc.steps_register_size(t), t) for t in steps_ticks]
    for be in backends:
        sim = AerSimulator.from_backend(be, seed_simulator=7)
        for enc, n, t in jobs:
            if enc == "cycle":
                qc = wc.walk_circuit(n, t, "sym", measure=True)
                quantum = wc.reference_distribution(n, t, "sym")
                classical = classical_distribution(t, n)
            else:
                qc = wc.walk_circuit_steps(t, "sym", measure=True)
                quantum = {x: float(p) for x, p in qw.run(t, (1, 0), (0, 1)).distribution().items()}
                classical = classical_distribution(t, 6)  # 64 sites, re-centred below
            tq = transpile(qc, be, optimization_level=3, seed_transpiler=11)
            ops = tq.count_ops()
            two_q = sum(v for k, v in ops.items() if k in ("cz", "ecr", "cx"))
            counts = sim.run(tq, shots=SHOTS).result().get_counts()
            h = histogram(counts, n)
            if enc == "steps":
                h = {wc.steps_to_position(y, t): p for y, p in h.items()}
                classical = {(x if x < 32 else x - 64): p for x, p in classical.items()}
            tvq, tvc = wc.total_variation(h, quantum), wc.total_variation(h, classical)
            gap = wc.total_variation(quantum, classical)
            ok = tvq < 0.5 * tvc if gap > 0 else False
            verdict = "informative" if ok else ("no position-marginal difference for this start" if gap < 1e-12 else "noise-dominated")
            say(f"| {be.name} | {enc} | {n} | {t} | {n + 1} | {two_q} | {tq.depth()} | {tvq:.3f} | {tvc:.3f} | "
                f"{gap:.3f} | {verdict} |")
    say()
    say(f"Runtime {time.time() - t0:.0f} s.")
    if not quick:
        with open("runs/2026-12-12_walk_hardware_plan.md", "w") as fh:
            fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main("--quick" in sys.argv)
