"""Genesis schedule grinding against chain 5 (design B).

Chain 5 leaves the producer no per-block choice, but somebody chooses
start_pulse and stride once. If that choice is made after the candidate pulses
are public, the chooser can try R schedules and keep the one whose first block
lands on a target. Predicted by ChatGPT (finding P1-Q5-01) as 1 - (1 - p)^R;
this script measures it on the real chain code.

The second half measures the remedy: the schedule must start after a public
registration, so every candidate schedule the chooser can still pick uses
pulses that do not exist yet. Then the chooser's pick is blind and the share
returns to the baseline.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simtheory.ledger import H  # noqa: E402
from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_chain5 as c5  # noqa: E402

_spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(demo)

TRIALS = 2000
CANDIDATES = (1, 4, 16, 64)
OUT = ROOT / "runs" / "2026-12-16_qblock_genesis_grind_v5.json"


def pulse(trial: int, index: int) -> bytes:
    d = H(b"st-exp-grind5", trial.to_bytes(4, "little") + index.to_bytes(8, "little"))
    return d + d


def first_basis(trial: int, start_pulse: int, stride: int) -> int:
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, lambda i: pulse(trial, i), start_pulse, stride)
    return chain.append_fail().basis


def schedules(n: int) -> list[tuple[int, int]]:
    """n distinct (start_pulse, stride) pairs with distinct first selecting pulses."""
    return [(1000 + 7 * k, 1 + k) for k in range(n)]


def grind(trial: int, target: int, n: int) -> int:
    """Chooser sees the pulses, tries n schedules, keeps the first that hits the target."""
    cands = schedules(n)
    for start_pulse, stride in cands:
        if first_basis(trial, start_pulse, stride) == target:
            return target
    return first_basis(trial, *cands[0])


def blind(trial: int, n: int) -> int:
    """Chooser must pick before the pulses exist: the pick cannot depend on them."""
    start_pulse, stride = schedules(n)[H(b"st-exp-blind5", trial.to_bytes(4, "little"))[0] % n]
    return first_basis(trial, start_pulse, stride)


def main() -> None:
    weights = qb.reference_weights(qb.VACUUM)
    target = min((b for b in qb.NEUTRAL if b != qb.VACUUM), key=lambda b: abs(weights[b] / qb.DENOMINATOR - 0.25))
    p = weights[target] / qb.DENOMINATOR
    rows = []
    for n in CANDIDATES:
        seen = sum(1 for t in range(TRIALS) if grind(t, target, n) == target) / TRIALS
        unseen = sum(1 for t in range(TRIALS) if blind(t, n) == target) / TRIALS
        rows.append(
            {"schedules": n, "grinding_share": seen, "predicted": round(1 - (1 - p) ** n, 4), "blind_share": unseen}
        )
        print(f"schedules {n:3d}: grinding {seen:.4f} predicted {1 - (1 - p) ** n:.4f} blind {unseen:.4f}")
    result = {"trials": TRIALS, "target": target, "exact_share": round(p, 4), "rows": rows}
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
