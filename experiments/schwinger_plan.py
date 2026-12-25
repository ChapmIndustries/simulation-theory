"""Second quantum contract, planned before any hardware time: the lattice Schwinger model on 4 qubits.

What this script does, in order:

  1. Exact tables from the integer contract (simtheory.contracts.schwinger): particle density per tick for
     the model and for the same model with the electric field switched off, and how far the discrete
     automaton is from the continuous-time Hamiltonian (dense diagonalisation, NumPy) for four time steps.
  2. Four-site half-field diagnostic and six-site exploration on IBM snapshots.
     These tables use no pass rule and write no records. See docs/ARCHIVE.md for the
     original bootstrap experiment and experiments/schwinger_run.py for registered runs.

Usage: python experiments/schwinger_plan.py [--quick] [--backends fake_fez,fake_torino]
       --quick uses 1024 shots and one backend.
Needs numpy, qiskit, qiskit-aer, qiskit-ibm-runtime (pip install simtheory[hardware-plan]).
"""

from __future__ import annotations

import argparse
import math
import sys
import warnings

import numpy as np

from simtheory.contracts import schwinger as sw
from simtheory.quantum import hardware as hw
from simtheory.quantum import record as R
from simtheory.quantum import schwinger_v1 as V

warnings.filterwarnings("ignore")
TRIPLES = [(12, 5, 13), (40, 9, 41), (180, 19, 181), (760, 39, 761)]


def hamiltonian(n: int, w: float, m: float, j: float) -> np.ndarray:
    dim = 1 << n
    h = np.zeros((dim, dim))
    for z in range(dim):
        h[z, z] = m * sw.particles(z, n) + j * sw.field_energy(z, n)
        for b in range(n - 1):
            mask = (1 << b) | (1 << (b + 1))
            if (z & mask) not in (0, mask):
                h[z ^ mask, z] += w
    return h


def continuous_density(n: int, times: list[float], m: float, j: float) -> list[float]:
    ev, vec = np.linalg.eigh(hamiltonian(n, 1.0, m, j))
    v0 = vec.T[:, sw.vacuum(n)]
    parts = np.array([sw.particles(z, n) for z in range(1 << n)])
    return [float((np.abs(vec @ (np.exp(-1j * ev * t) * v0)) ** 2) @ parts) / n for t in times]


def exact_tables(n: int, ticks: int) -> None:
    p = sw.Params(n)
    dt = 2 * math.atan2(9, 40)
    cont = continuous_density(n, [dt * t for t in range(ticks + 1)], 0.5, 1.0)
    print(f"\n== 1. Exact tables, {n} sites, m/w = 1/2, J/w = 1, w dt = {dt:.4f} ==")
    print("tick  w*t    density(automaton)  density(continuous H)  density(no field)  TV(model, no field)")
    for t in range(ticks + 1):
        s, f = sw.run(t, p, final_diagonal=False), sw.run(t, p.free(), final_diagonal=False)
        assert s.weight() == s.den ** 2 and s.charges() == {0}
        print(f"{t:4d}  {dt * t:5.3f}  {float(s.density()):18.6f}  {cont[t]:21.6f}  {float(f.density()):17.6f}  "
              f"{float(R.tv_exact(s.distribution(), f.distribution())):19.6f}")
    print("\nTime-step error (largest |automaton - continuous| in density for w*t <= 3.1):")
    print("triple (cos, sin = a/c, b/c)   w*dt     ticks   max error   error / (w*dt)   error / (w*dt)^2")
    for a, b, c in TRIPLES:
        q = sw.Params(n, (a, b, c))
        step = 2 * math.atan2(b, a)
        k = int(3.1 / step)
        cont_q = continuous_density(n, [step * t for t in range(k + 1)], 0.5, 1.0)
        err = max(abs(float(sw.run(t, q, final_diagonal=False).density()) - cont_q[t]) for t in range(k + 1))
        print(f"({a}, {b}, {c})".ljust(30) + f" {step:6.4f}  {k:5d}   {err:9.5f}   {err / step:14.4f}   {err / step ** 2:16.4f}")


def snapshot(name: str):
    if not name.startswith("fake_"):
        sys.exit("only calibration snapshots are allowed")
    return hw.get_backend(name)


def half_field(name: str, shots: int) -> None:
    from qiskit import QuantumCircuit, transpile

    from simtheory.quantum import schwinger_circuit as sc

    backend, kind = snapshot(name)
    prereg = V.PREREG
    params = V.params_of(prereg)
    circuits, layouts = [], []
    for t in prereg["ticks"]:
        logical = sc.schwinger_circuit(t, params, measure=True)
        tc = transpile(logical, backend, optimization_level=3, seed_transpiler=hw.SEED_TRANSPILER)
        layout = tc.layout.final_index_layout() if tc.layout else list(range(logical.num_qubits))
        circuits.append(tc)
        layouts.append(layout)
    # Preserve the original batch order and seeded simulation for the diagnostic.
    for phys in layouts:
        for fill in (0, 1):
            qc = QuantumCircuit(len(phys), len(phys), name=f"readout_{fill}")
            if fill:
                qc.x(range(len(phys)))
            qc.measure(range(len(phys)), range(len(phys)))
            circuits.append(transpile(qc, backend, initial_layout=phys, optimization_level=0))
    counts, _ = hw.sample(backend, kind, circuits, shots)
    print(f"\n-- {backend.name}: {params.sites} sites, {shots} shots --")
    half = sw.Params(params.sites, params.triple, params.hop, params.mass, params.field // 2)
    print("diagnostic, not part of the rule: TV(kept, model) against TV(kept, model with half the field)")
    for t, raw in zip(prereg["ticks"], counts):
        c = V.basis_counts(raw)
        kept = {z: v for z, v in c.items() if sw.charge(z, params.sites) == 0}
        tq = float(R.tv(kept, sw.run(t, params, final_diagonal=False).distribution()))
        th = float(R.tv(kept, sw.run(t, half, final_diagonal=False).distribution()))
        print(f"{t:4d}  {tq:.3f}  {th:.3f}  {'closer to the model' if tq < th else 'CLOSER TO HALF FIELD'}")


def six_sites(name: str, shots: int) -> None:
    from qiskit import transpile

    from simtheory.quantum import schwinger_circuit as sc

    backend, kind = snapshot(name)
    p = sw.Params(6)
    ticks = list(range(1, 8))
    tcs = [transpile(sc.schwinger_circuit(t, p, measure=True), backend, optimization_level=3,
                     seed_transpiler=hw.SEED_TRANSPILER) for t in ticks]
    counts, _ = hw.sample(backend, kind, tcs, shots)
    print(f"\n-- {backend.name}: 6 sites (exploration only, not registered) --")
    print("tick  2q gates  discarded  density kept/exact   TV(kept, model)  TV(model, no field)")
    for t, tc, raw in zip(ticks, tcs, counts):
        c = V.basis_counts(raw)
        kept = {z: v for z, v in c.items() if sw.charge(z, 6) == 0}
        q, f = sw.run(t, p, final_diagonal=False), sw.run(t, p.free(), final_diagonal=False)
        twoq = sum(v for k, v in tc.count_ops().items() if k in ("cz", "ecr", "cx"))
        print(f"{t:4d}  {twoq:8d}  {1 - sum(kept.values()) / shots:9.3f}  "
              f"{float(sw.density_of_counts(kept, 6)):.3f}/{float(q.density()):.3f}          "
              f"{float(R.tv(kept, q.distribution())):.3f}            "
              f"{float(R.tv_exact(q.distribution(), f.distribution())):.3f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--backends", default="fake_fez,fake_torino")
    args = ap.parse_args()
    backends = args.backends.split(",")
    shots = 1024 if args.quick else 8192
    if args.quick:
        backends = backends[:1]
    exact_tables(4, 8)
    print("\n== 2. Dry runs on calibration snapshots (never to be read as hardware) ==")
    for b in backends:
        half_field(b, shots)
    for b in backends:
        six_sites(b, shots)


if __name__ == "__main__":
    main()
