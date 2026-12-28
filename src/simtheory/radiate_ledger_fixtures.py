"""Shared fixtures for the radiating-walker ledger checks (HD) and the IC differential."""

from pathlib import Path

import numpy as np

from simtheory import radiate_ledger as R

PLAN = Path(__file__).resolve().parents[2] / "runs/2026-12-27_radiate_ledger_REGISTRATION.md"
PIN = "6cdfa53f92df043b10ded1c50fb901e2bfa41095fcc29d34ad8cf310245b0daf"
# Supplemental comparison derived from the archived GC integer worksheet.
# See CONTRACT_RadiatingWalkLedger_v0.1 for the reconstruction.
ACCOUNTS = {
    16: "215e0a96473e221be16ae2d1569c93bc5253bf33effddc05cb02120b511a7d65",
    32: "7f575d7b1863eb5e235266d5b66e78b47efd6c4a4474154518ff693de8d2527f",
}


def seam() -> R.State:
    launch = np.zeros((4, 16, 16, 8), dtype=object)
    launch[:, 15, 15, 0] = (-5, 5, 5, 5)
    launch[2, 15, 1, 4] = 2
    launch[0, 0, 14, 0] = -1
    return R.State.start(16, 16, 1, True, launch)
