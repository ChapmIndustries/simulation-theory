"""Rehearse WE-AB-1 locally or audit an existing snapshot. DRAFT. No IBM path."""

from __future__ import annotations

import argparse
import gzip
import json
from fractions import Fraction
from pathlib import Path

from simtheory.quantum import gauge_walk_hw as gauge
from simtheory.quantum import record as R
from simtheory.quantum.snapshot import preflight_snapshot, write_snapshot


def load(path: str, calibration: str | None = None) -> tuple[list[gauge.Data], bytes]:
    """Accept the project's sorted JSONL writer, rejecting duplicate keys and extra rows."""
    with Path(path).open("rb") as stream:
        data = stream.read(1_000_001)
    if len(data) > 1_000_000:
        raise ValueError("oversized records")
    lines = data.decode("utf-8").splitlines()
    if len(lines) != 3:
        raise ValueError("expected three JSON lines")
    rows = [json.loads(line) for line in lines]
    if lines != [json.dumps(row, sort_keys=True, allow_nan=False) for row in rows]:
        raise ValueError("expected sorted record.dump JSONL without duplicate keys")
    with gzip.open(calibration or R.calibration_path(path), "rb") as stream:
        blob = stream.read(1_000_001)
    if len(blob) > 1_000_000:
        raise ValueError("oversized calibration")
    return rows, blob


def report(rows: list[gauge.Data], blob: bytes) -> int:
    verdict, errors = gauge.accept(rows, blob)
    if errors:
        print("INVALID", *errors, sep="\n")
        return 2
    print("WE-AB-1 DRAFT | fake_fez | Aer local | no hardware verdict")
    for row in rows:
        score, circuit = row["result"], row["circuit"]
        print(circuit["name"], "weights", score["weights"], "raw", row["raw_counts"],
              "depth", circuit["depth"], "TV", score["tv"], "U995", score["upper"],
              "guarded", score["guarded"], "PASS" if score["pass"] else "FAIL")
    ro = rows[0]["readout"]
    print("shared all0", ro["all0"], "all1", ro["all1"])
    n = gauge.PREREG["shots"]
    contrast = Fraction(rows[0]["raw_counts"].get("0", 0) - rows[1]["raw_counts"].get("0", 0), n)
    print("signed contrast", contrast, "proposed QPU seconds", f"{2 + .00035 * 5 * n:.3f}", "used 0")
    print("manifest", rows[0]["backend"]["manifest_blake2b"], "tip", rows[-1]["record_hash"])
    print("audit OK | local verdict", verdict)
    return 0 if verdict == "PASS" else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--backend", choices=["fake_fez"], help="local Aer on the pinned Fez snapshot")
    action.add_argument("--check", metavar="JSONL", help="rebuild circuits and scores without sampling")
    parser.add_argument("--out", metavar="NEW_JSONL", help="required with --backend")
    parser.add_argument("--calibration", metavar="GZ", help="audit with an explicit copy of the pinned sidecar")
    args = parser.parse_args(argv)
    if args.backend is not None:
        if not isinstance(args.out, str) or not args.out or args.calibration is not None:
            parser.error("rehearsal requires --out and uses the local snapshot calibration")
        preflight_snapshot(args.out)
    elif args.out is not None:
        parser.error("--check is read-only")
    try:
        if args.out is not None:
            rows, blob = gauge.rehearse()
            write_snapshot(args.out, rows, blob)
            saved, side = load(args.out)
            if side != blob or R.canonical(saved) != R.canonical(rows):
                raise ValueError("readback differs from the sampled batch")
            return report(saved, side)
        return report(*load(args.check, args.calibration))
    except (Exception, SystemExit) as exc:
        print(f"INVALID {type(exc).__name__}: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
