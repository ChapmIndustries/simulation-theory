"""One command for the phase-sensitive walk witness: the frozen momentum registration, recorded as quantum blocks.

Runs simtheory.quantum.momentum_record.PREREG (id hwalk-momentum-L-v1: walk for t = 2..6 ticks, Fourier
transform of the position register, 8192 shots each) plus two readout-calibration circuits per walk
circuit, writes one chained record per circuit and the backend's calibration data beside it, re-verifies
the file with the pure-Python checker and prints the verdict.

Backends:
  fake_fez, fake_torino   calibration snapshots on Aer with their noise model (dry run, no account)
  ibm                     the least busy operational IBM Heron r2+ device (the registered rule) through
                          qiskit-ibm-runtime SamplerV2; a hand-picked device is refused. Needs
                          QISKIT_IBM_TOKEN in the environment (never written anywhere).
                          Budget: 15 circuits x 8192 shots, about half a minute of processor time.
                          One job. The first completed job is the result, whatever it shows.

Usage: python experiments/walk_momentum_run.py --backend fake_fez|fake_torino|ibm [--out runs/quantum/x.jsonl]
Needs numpy, qiskit, qiskit-aer, qiskit-ibm-runtime (pip install simtheory[hardware-plan]).
"""

from __future__ import annotations

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walk_momentum_plan as plan  # noqa: E402

from simtheory.quantum import momentum_record as MR  # noqa: E402
from simtheory.quantum import record as R  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="fake_fez")
    ap.add_argument("--out", default=None)
    ap.add_argument("--registration", choices=("v1", "v2"), default="v2",
                    help="v2 (default): hwalk-momentum-L-v2, the open registration; v1: the first one, snapshots only")
    args = ap.parse_args()
    prereg = MR.PREREG_V2 if args.registration == "v2" else MR.PREREG
    if args.backend == "ibm":
        sys.exit("both registrations have been used once (v1: ibm_kingston, FAIL; v2: ibm_fez, PASS) and are "
                 "closed; a further hardware job needs a new registration with a new id")
    print(f"registration {prereg['id']}, hash {R.blake(R.canonical(prereg))}")
    tag = "ibm" if args.backend == "ibm" else args.backend
    out = args.out or f"runs/quantum/{time.strftime('%Y-%m-%d')}_walk_momentum_{args.registration}_run_{tag}.jsonl"
    if os.path.exists(out):
        sys.exit(f"{out} exists: a recorded run is never overwritten")
    ok = plan.dry_run(args.backend, dict(prereg), None, out=out, hardware=args.backend == "ibm")
    print(f"run verdict: {'PASS' if ok else 'FAIL'}  ({out})")


if __name__ == "__main__":
    main()
