"""XB-14. Run from repository root with PYTHONPATH=src:."""

import json
import sys
from hashlib import sha256
from pathlib import Path

from simtheory import near_far as nf


def emit(label, obj):
    raw = json.dumps(obj, sort_keys=True, allow_nan=False)
    print(label, raw, flush=True)
    return sha256((raw+"\n").encode()).hexdigest()


def run(args, pred):
    def progress(case, t, k, field, heat, outer):
        print(case, t, "K H heat outer", k, field, heat, outer, flush=True)

    if args[:1] == ["one"]:
        for case in args[1:]:
            emit("row", nf.observe(case, progress))
        return
    complete(args, pred, progress)


def complete(args, pred, progress):
    rows, legacy = {}, {}
    if args == ["all"]:
        for q in nf.LEGACY:
            legacy[q] = nf.legacy(q)
            print("XB-9", q, legacy[q], flush=True)
        for name in ("neutral", "powered", "live4", "live8", "mirror", "taper"):
            rows[name] = nf.observe(name, progress)
            emit("row", rows[name])
    elif args[:1] == ["score"]:
        # Convenience for combining the runner's own separate plain stdout files.
        # These are trusted local observations, not authenticated transcripts.
        expected = sha256((json.dumps(pred, sort_keys=True, allow_nan=False)+"\n").encode()).hexdigest()
        for name in args[1:]:
            lines = Path(name).read_text().splitlines()
            nf.require(lines[0] == "registration_sha256 "+nf.PIN and
                       lines[2] == "forecast_json_sha256 "+expected, "pin")
            for line in lines[3:]:
                if line.startswith("row "):
                    row = json.loads(line[4:])
                    nf.require(row["case"] not in rows, "duplicate case")
                    rows[row["case"]] = row
                if line.startswith("XB-9 "):
                    _, q, digest = line.split()
                    nf.require(int(q) not in legacy, "duplicate legacy")
                    legacy[int(q)] = digest
    else:
        raise SystemExit("use forecast | legacy 16 32 | one CASE... | score LOG... | all")
    emit("decision", nf.score(rows, pred, legacy))


def main(args):
    print("registration_sha256", nf.PIN, flush=True)
    pred = nf.forecast()
    print("forecast_json_sha256", emit("forecast", pred), flush=True)
    if args == ["forecast"]:
        return
    if args[:1] == ["legacy"]:
        for q in map(int, args[1:]):
            print("XB-9", q, nf.legacy(q), flush=True)
        return
    run(args, pred)


if __name__ == "__main__":
    main(sys.argv[1:])
