"""Replay the XD key set using verified RM-15 frames, with no native dynamics."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from multiprocessing import get_context
from pathlib import Path
from unittest.mock import patch

from impl import qct_ref as xd
from simtheory.contracts.reactive_bend import State

SOURCE = Path("runs/2026-12-29_rm15_primary_raw.tsv")
XD_SHA = "415c49d1bd3debc10e3d950ec89e8829a7c65ecf79f1b4bccdb2b799967eab2c"
STARTS = [*xd.FIELDS[:6], "start_sha256", "start_json"]
HEADER = xd.FIELDS + xd.EXTRA
Launches = dict[xd.Key, xd.Launch]
Rows = dict[xd.Key, list[str]]


def unpack(key: xd.Key, row: list[str], original: list[str]) -> xd.Launch:
    if row[:6] != original[:6]:
        raise ValueError(("key or incident scalars", key))
    n, box, tick, species, x, p = json.loads(row[7])
    frame = State(box, tuple(species), tuple(map(tuple, x)), tuple(map(tuple, p)), tick)
    left, right = xd.CASES[key[1]]
    if n != 8 or box != xd.BOX or tick or frame.species != left + right or any(frame.momentum()):
        raise ValueError(("launch frame", key))
    start = xd.Launch(key, float(row[4]), float(row[5]), frame)
    if start.state_text() != row[7] or start.digest() != row[6]:
        raise ValueError(("noncanonical or digest mismatch", key))
    return start


def read_starts(path: Path, selected: Rows) -> Launches:
    rows = xd.load_rows(path, STARTS)
    original = selected if rows.keys() == selected.keys() else xd.load_rows(SOURCE, xd.FIELDS)
    if rows.keys() != original.keys():
        raise ValueError("require entire XD subset or entire RM-15 table")
    return {k: unpack(k, rows[k], selected[k]) for k in selected}


def replay(start: xd.Launch) -> list[str]:
    # Change only the call that constructs the input. No expected outcome
    # enters the worker. Restore the original sampler even on failure.
    def supply(*key: int) -> xd.Launch:
        if key != start.key:
            raise ValueError("unexpected launch")
        return start

    with patch.object(xd, "launch", supply):
        return xd.trajectory(start.key)


def check(starts: Launches, actual: Rows) -> None:
    for key, row in actual.items():
        start = starts.get(key)
        if start is None or row[19] != start.digest() or (float(row[4]), float(row[5])) != (start.b, start.energy):
            raise ValueError(("wrong replay launch", key))


def run(starts: Launches, work: Path, jobs: int) -> None:
    """Resume trusted rows from the same implementation only."""
    old = xd.load_rows(work, HEADER) if work.exists() else {}
    check(starts, old)
    todo = sorted(starts.keys() - old.keys(), key=lambda k: (-k[1], k[2], k[3], k[0]))
    if not todo:
        return
    with work.open("a", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        if not stream.tell():
            writer.writerow(HEADER)
            stream.flush()
        with get_context("spawn").Pool(jobs) as pool:
            for i, row in enumerate(pool.imap_unordered(replay, [starts[k] for k in todo]), len(old) + 1):
                writer.writerow(row)
                stream.flush()
                if i % 25 == 0 or i == len(starts):
                    print("complete", i, "of", len(starts), flush=True)


def report(starts: Launches, expected: Rows, actual: Rows, detail: Path, summary: Path) -> None:
    """Compare the complete registered set without pooling primary and extra tests."""
    if actual.keys() != expected.keys() or starts.keys() != expected.keys():
        raise ValueError("missing or unexpected replay keys")
    check(starts, actual)
    changes = {k: xd.differences(expected[k], actual[k]) for k in expected}
    fate = {"status", "valid"}
    with detail.open("x", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow([*HEADER, "scope", *("rm15_" + s for s in xd.FIELDS[4:]), "different", "start_json"])
        for k in sorted(expected):
            scope = "primary" if k in xd.PRIMARY else "extra"
            writer.writerow([*actual[k], scope, *expected[k][4:], ",".join(changes[k]) or "-", starts[k].state_text()])
            if fate.intersection(changes[k]):
                print("fate mismatch", k, "RM-15, XD", [(r[7], r[12]) for r in (expected[k], actual[k])])

    primary = xd.PRIMARY.intersection(expected)
    groups = [("primary", primary), ("extra", expected.keys() - primary), ("union", set(expected))]
    groups += [(f"primary_law{i}", {k for k in primary if k[0] == i}) for i in (6, 8, 9)]
    groups += [(f"primary_case{i}", {k for k in primary if k[1] == i}) for i in range(5)]
    fields = [(f, {f}) for f in xd.FIELDS] + [("fate", fate), ("all", set(xd.FIELDS))]
    with summary.open("x", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["scope", "field", "n", "equal", "different"])
        for name, keys in groups:
            if not keys:
                continue
            n = len(keys)
            # "initial" compares XD against the regenerated manifest, never the historical table.
            writer.writerow([name, "initial_vs_regenerated", n, n, 0])
            for field, names in fields:
                count = sum(names.isdisjoint(changes[k]) for k in keys)
                writer.writerow([name, field, n, count, n - count])
                if field in fate or field == "fate":
                    print(name, field, count, "of", n)
            for ch in range(1, 8):
                applicable = {k for k in keys if ch in xd.CHANNELS[k[1]]}
                if applicable:
                    diff = sum(bool((int(actual[k][12]) ^ int(expected[k][12])) & (1 << ch)) for k in applicable)
                    writer.writerow([name, f"bit{ch}", len(applicable), len(applicable) - diff, diff])
    print("fine steps", sum(int(r[6]) for r in actual.values()))
    print("peak excursion eV", max(float(r[20]) for r in actual.values()))


def native_check(starts: Launches, expected: Rows, actual: Rows, output: Path) -> None:
    """Supplement only. Rerun each law without reuse, then compare at the same fine tick."""
    from collections import Counter

    from experiments import reactive_md_rm15 as rm

    if starts.keys() != expected.keys() or actual.keys() != expected.keys():
        raise ValueError("incomplete native comparison")
    check(starts, actual)
    lags: Counter[int] = Counter()
    own_match = same_frame = 0
    with output.open("x", encoding="ascii", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow([*rm.WITH_DIGEST, "archive_diff_except_common", "xd_tick", "native_at_xd_sha256", "equal"])
        for key in sorted(expected):
            law, case, temp, index = key
            start = starts[key]
            _, (row,), _ = rm.batch((law, case, temp, index, 1), start_digest=True)
            if row[-1] != start.digest():
                raise ValueError(("native start", key))
            diff = sorted(set(xd.differences(expected[key], list(map(str, row)))) - {"common"})
            own_match += not diff
            tick = int(actual[key][6])
            if tick <= 0:
                raise ValueError("fixed mode requires a positive step count")
            ticks, *_, x, p = rm.advance(law, case, start.frame, mode=tick)
            if ticks != tick:
                raise ValueError("wrong stop")
            digest, _ = rm.initial_state(State(start.frame.box, start.frame.species, x, p, ticks))
            same = digest == actual[key][21]
            same_frame += same
            if row[7] == 0 and actual[key][7] == "0":
                lags[int(row[6]) - tick] += 1
            writer.writerow([*row, ",".join(diff) or "-", tick, digest, int(same)])
            if diff or not same:
                print("native discrepancy", key, diff, same)
    print("native vs archive except common", own_match, "matched frame", same_frame, "of", len(starts))
    print("joint escapes, native minus XD fine ticks", sorted(lags.items()))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("starts", type=Path)
    cli.add_argument("work", type=Path)
    cli.add_argument("-j", type=int, default=1)
    cli.add_argument("--report", type=Path, nargs=2, metavar=("DETAIL", "SUMMARY"))
    cli.add_argument("--native-check", type=Path, help="additional compiled RM-15 diagnostic after XD")
    args = cli.parse_args()
    if hashlib.sha256(Path(xd.__file__).read_bytes()).hexdigest() != XD_SHA:
        raise ValueError("wrong reference")
    selected = xd.select(SOURCE)
    verified = read_starts(args.starts, selected)
    run(verified, args.work, args.j)
    if args.report:
        report(verified, selected, xd.load_rows(args.work, HEADER), *args.report)
    if args.native_check:
        native_check(verified, selected, xd.load_rows(args.work, HEADER), args.native_check)
