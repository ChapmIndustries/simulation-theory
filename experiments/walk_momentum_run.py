"""One command for the phase-sensitive walk witness: the frozen momentum registration, recorded as quantum blocks.

Runs the v2 registration by default or v1 with --registration v1. Each walk circuit
has two readout-calibration circuits. The v2 batch also includes phase checks. The
runner writes the chained records and calibration, verifies them and prints the verdict.

Use an IBM calibration snapshot such as fake_fez or fake_torino. Both registrations
are closed to further hardware jobs.

Usage: python experiments/walk_momentum_run.py --backend fake_fez [--registration v1|v2] [--out runs/quantum/x.jsonl]
Needs numpy, qiskit, qiskit-aer, qiskit-ibm-runtime (pip install simtheory[hardware-plan]).
"""

from __future__ import annotations

import argparse
import os
import sys
import time
import warnings

from simtheory.quantum import momentum_record as MR
from simtheory.quantum import record as R
from simtheory.quantum.momentum_run import dry_run

warnings.filterwarnings("ignore")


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
    ok = dry_run(args.backend, dict(prereg), None, out=out, hardware=args.backend == "ibm")
    print(f"run verdict: {'PASS' if ok else 'FAIL'}  ({out})")


if __name__ == "__main__":
    main()
