"""Classical control for the four-site Schwinger registrations. No quantum imports."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

from simtheory.quantum import hardware as hw
from simtheory.quantum import schwinger_v1 as V

# Inherit the whole scientific protocol, including the manifest and the exact test family.
_LOCAL = {"id", "status", "device", "selection", "runtime", "retry"}
_SHARED = V.PREREG.keys() - _LOCAL
PREREG_NOISE: dict[str, Any] = {
    **deepcopy({k: V.PREREG[k] for k in _SHARED}),
    "id": "schwinger-n4-noise-v1",
    "status": "FROZEN 2026-12-24 after two outside reads (Grok QA: freeze; Gemini QB: freeze with three wording edits to the note, applied)",
    "device": "local Aer only",
    "selection": "all snapshots in order, then all CZ rates in increasing order",
    "snapshots": ["fake_fez", "fake_torino", "fake_marrakesh", "fake_kingston"],
    "calibration_blake2b": {
        "fake_fez": "ccf95cffc004d888107d7edf7c3380629c5445b4e4a506159bba603aa40fc185",
        "fake_torino": "d33dcf06d32abeac0e2da4c5c73cb4504d1a33bf2f254e6c2022c02aa4ddd86c",
        "fake_marrakesh": "81b7cddd050b8142c59e546500d572c64fb2253ae7016df22d706dae70aaf3d7",
        "fake_kingston": "226fcf51b86c0476bd1175d5428e754aaacd3e3bc1d8cbb5ec14413e8c243ca5",
    },
    "runtime": "AerSimulator.from_backend on each snapshot, no mitigation beyond charge selection",
    "aer_version": "0.18.4",
    "seed_simulator": hw.SEED_SIMULATOR,
    "snapshot_2q": "mean reported CZ error over physical gate occurrences in the science circuits",
    "sweep_layout": "fake_fez",
    "rates": ["0.002", "0.004", "0.008"],
    "channel": ("Reuse the Fez circuits. Replace all snapshot noise with independent two-qubit "
                "depolarization after every CZ, average infidelity r, Aer lambda = 4r/3. "
                "Density matrix simulation, ideal single-qubit gates and readout."),
    "retry": "one batch per model with the same seed, publish every row, no reseeding or selective repeats",
    "question": "What is the lowest tested CZ average infidelity at which the registered rule fails?",
    "decision": ("First FAIL on the ordered synthetic grid, or NONE if all pass. Snapshots are descriptive. "
                 "Incomplete or invalid data give no decision. Report later passes even after a failure."),
}


def check_shared(p: dict[str, Any]) -> None:
    for key in sorted(_SHARED):
        if p.get(key) != V.PREREG[key] or p.get(key) != V.PREREG_V2[key]:
            raise ValueError(f"hardware protocol mismatch in {key}")
    if p["seed_simulator"] != hw.SEED_SIMULATOR:
        raise ValueError("snapshot sampler seed mismatch")


def models(p: dict[str, Any]) -> list[tuple[str, str | None]]:
    return [(name, None) for name in p["snapshots"]] + [("depol_" + r, r) for r in p["rates"]]


def first_failure(p: dict[str, Any], rows: list[tuple[str, str]]) -> str:
    """Accept only a complete ordered set of verified model verdicts."""
    plan = models(p)
    if [name for name, _ in rows] != [name for name, _ in plan] or any(
        verdict not in ("PASS", "FAIL") for _, verdict in rows
    ):
        raise ValueError("invalid or incomplete control, no decision")
    for (_, rate), (_, verdict) in zip(plan, rows, strict=True):
        if rate is not None and verdict == "FAIL":
            return rate
    return "NONE"
