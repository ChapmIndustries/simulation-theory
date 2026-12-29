"""RM-3. Run from repo root with PYTHONPATH=src:. See the run note."""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from typing import Any

from simtheory import chem_resolution as res

REG = "63d9e30545692cfaa880be4b56d6f26dfee6216176e5a3b048acaf8c3293b872"
PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-28_reactive_md_rm3_REGISTRATION.md"


def check(path: Path = PLAN) -> None:
    if sha256(path.read_bytes()).hexdigest() != REG:
        raise ValueError("registration mismatch")


def read(path: Path | None, kind: str) -> dict[str, Any]:
    if path is None:
        raise ValueError("missing input")
    raw = path.read_bytes()
    data: dict[str, Any] = json.loads(raw)
    if data["part"] != kind or data["registration"] != REG:
        raise ValueError("wrong input")
    data["sha256"] = sha256(raw).hexdigest()
    return data


def run(part: str, workers: int, pred: Path | None = None, ladder: Path | None = None) -> dict[str, Any]:
    check()
    result: dict[str, Any] = dict(registration=REG, part=part)
    if part == "ladder":
        with ProcessPoolExecutor(max_workers=workers) as pool:
            rows = list(pool.map(res.track, res.GRID))
        result.update(rows=rows, summary=res.resolution(rows))
        return result

    from simtheory import chem_insertion as ins
    from simtheory.chem_mayer import benchmark

    if part not in ("predict", "observe"):
        raise ValueError("unknown part")
    arm = int(part == "observe")
    if arm:
        prior = read(pred, "predict")
        if ins.summarize(prior["rows"], 0) != prior["summary"]:
            raise ValueError("prediction mismatch")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(ins.chain, ins.jobs(arm)))
    result.update(rows=rows, summary=ins.summarize(rows, arm))
    if not arm:
        result["controls"] = {str(box): benchmark(box) for box in ins.BOXES}
        result["correction"] = {
            l: ins.correction(int(l), s["n"], result["controls"][l]["ideal_I"]) for l, s in result["summary"].items()
        }
    else:
        result["prediction_sha256"] = prior["sha256"]
        result["B"] = ins.compare(prior["summary"], result["summary"], prior["controls"])
        if ladder is not None:
            dyn = read(ladder, "ladder")
            a = res.resolution(dyn["rows"])
            if a != dyn["summary"]:
                raise ValueError("ladder mismatch")
            result["ladder_sha256"] = dyn["sha256"]
            gates = {k: a[k] for k in ("A1", "A2", "A3")}
            gates.update({k: result["B"][k] for k in ("B1", "B2")})
            result["gates"] = gates
            result["RM-3"] = "PASS" if all(gates.values()) else "FAIL"
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("part", choices=("ladder", "predict", "observe"))
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--pred", type=Path)
    parser.add_argument("--ladder", type=Path)
    a = parser.parse_args()
    result = run(a.part, a.workers, a.pred, a.ladder)
    print(json.dumps(result, sort_keys=True, allow_nan=False, indent=1))


if __name__ == "__main__":
    main()
