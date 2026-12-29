"""RM-8. Run one registered case per process, then combine its five JSON records."""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from time import perf_counter_ns, process_time_ns
from typing import Any

from simtheory import chem_resolution, mixture_shell
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import ADAPTIVE as rb
from simtheory.contracts.reactive_md import SYNCHRONIZED as law
from simtheory.contracts.reactive_md.blocks import AdaptiveReceipt, BlockAudit, Boundary

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-29_reactive_md_rm8_REGISTRATION.md"
REG = "93e093f4e5a9ee9199687f68f4b72be7a3303208fbfcad1d0f2efd228dfcfdff"
# SHA-256 of the ordered raw v0.4 child roots, from the RM-4 report.
HISTORY = {
    "H0": "9f442cd5a81fdf0fb503a72a6d1c8185bde1bcbe365ff0b067341455151200d4",
    "H5": "3f1d46f6fad7ae2bc180337e4845b1fbd979fbaf38d409e2c5569dfa66f959db",
    "H11": "29f8c9524253dbf6623518ffa71748cb74b21183140a609a3e09690e51239cb4",
    "water": "a81dae1a1a99f8a151bcb96d49941500c6537a8fbbaab95fcb86cd7543875f54",
}
CASES = (*HISTORY, "M384")
PREFIX = 16
STRIDE = 2048
LENGTH = 32
Row = dict[str, Any]
Result = BlockAudit | AdaptiveReceipt


def check(path: Path = PLAN) -> None:
    if sha256(path.read_bytes()).hexdigest() != REG:
        raise ValueError("RM-8 registration mismatch")


def initial(case: str) -> Boundary:
    if case == "M384":
        cycle = sub.Subcycle.start(mixture_shell.genesis(), 8)
    else:
        cycle = chem_resolution.genesis(case, 8)
    return law.State.genesis(cycle, Fraction(1, 100000 if case == "water" else 10))


def decimal(a: int, b: int) -> str:
    """For display only. All decisions use integers."""
    return format(Decimal(a) / b, ".12g")


@dataclass
class Grid:
    size: int
    count: int = 0
    low: int = 0
    high: int = 0
    first: int = 0
    last: int = 0

    def push(self, a: int) -> None:
        if not self.count:
            self.low = self.high = a
        self.low = min(self.low, a)
        self.high = max(self.high, a)
        if self.count < self.size // 8:
            self.first += a
        if self.count >= self.size - self.size // 8:
            self.last += a
        self.count += 1

    def finish(self) -> Row:
        if self.count != self.size or self.size < 8 or self.size % 8:
            raise ValueError("incomplete grid")
        w = self.size // 8
        return dict(
            count=self.count, window=w, min_num=self.low, max_num=self.high,
            first_sum=self.first, last_sum=self.last,
            span_eV=decimal(self.high - self.low, law.DEN),
            shift_eV=decimal(self.last - self.first, law.DEN * w),
        )


def within(grid: Row, size: int, water: bool) -> bool:
    w = size // 8
    scale = 1000000 if water else 100
    span = grid["max_num"] - grid["min_num"]
    diff = grid["last_sum"] - grid["first_sum"]
    return (
        grid["count"] == size and grid["window"] == w
        and 0 <= span * scale <= 10 * law.DEN
        and abs(diff) * scale <= w * law.DEN
    )


def same(a: Result, b: Result) -> bool:
    return a.state == b.state and a.energies == b.energies and a.bounds == b.bounds


def timed(start: Boundary, step: Callable[[Boundary], Result]) -> tuple[int, list[Result]]:
    series: list[Result] = []
    s = start
    begin = perf_counter_ns()
    for _ in range(LENGTH):
        receipt = step(s)
        series.append(receipt)
        s = receipt.state
    return perf_counter_ns() - begin, series


def benchmark(starts: list[Boundary], ends: list[Boundary]) -> Row:
    segments: list[Row] = []
    saved: list[list[Result]] = []
    for i, (start, end) in enumerate(zip(starts, ends, strict=True)):
        if i % 2 == 0:
            base_ns, base = timed(start, law.audit_block)
            adaptive_ns, adaptive = timed(start, rb.audit_block)
        else:
            adaptive_ns, adaptive = timed(start, rb.audit_block)
            base_ns, base = timed(start, law.audit_block)
        if adaptive[-1].state != end or not all(same(a, b) for a, b in zip(base, adaptive, strict=True)):
            raise ArithmeticError(f"timed replay mismatch at {start.height}")
        saved.append(adaptive)
        segments.append(dict(
            t=start.height, first="v04" if i % 2 == 0 else "v06",
            start=start.root(), end=end.root(), base_ns=base_ns, adaptive_ns=adaptive_ns,
        ))
    # Keep the ablation outside all primary timing windows.
    for s, row, reference in zip(starts, segments, saved, strict=True):
        elapsed, fine = timed(s, rb.forced_fine)
        if not all(same(a, b) for a, b in zip(reference, fine, strict=True)):
            raise ArithmeticError(f"forced-fine mismatch at {s.height}")
        row["forced_ns"] = elapsed
    v04 = sum(x["base_ns"] for x in segments)
    v06 = sum(x["adaptive_ns"] for x in segments)
    forced = sum(x["forced_ns"] for x in segments)
    return dict(
        segments=segments, blocks=len(segments) * LENGTH, base_ns=v04, adaptive_ns=v06,
        forced_ns=forced, speedup=decimal(v04, v06), forced_over_adaptive=decimal(forced, v06),
    )


def track(case: str) -> Row:
    check()
    if case not in CASES or not rb.native_available():
        raise ValueError("registered case and native implementation required")
    cpu = process_time_ns()
    start = state = initial(case)
    blocks = 16384 if case == "M384" else 65536
    atoms = len(start.cycle.frame.x)
    tick, micro = Grid(blocks), Grid(8 * blocks)
    projection, posted = sha256(), sha256()
    previous: tuple[int, ...] = ()
    starts: list[Boundary] = []
    ends: list[Boundary] = []
    ones = all_fine = all_free = changes = changed_blocks = 0
    departure = jump = jump_at = bound = 0
    prefix = 0
    last = start.reference
    for t in range(blocks):
        if case == "M384" and t % STRIDE == 0:
            starts.append(state)
        r = rb.audit_block(state)
        if t < PREFIX:
            if r != rb.audit_block(state, fast=False) or not same(r, law.audit_block(state)):
                raise ArithmeticError(f"{case} prefix disagreement at {t}")
            if rb.undo(r) != state:
                raise ArithmeticError(f"{case} inverse disagreement at {t}")
            prefix += 1
        if len(r.energies) != 9 or len(r.bounds) != 8 or r.energies[0] != last:
            raise ArithmeticError(f"{case} audit discontinuity at {t}")
        tick.push(last)
        for j, value in enumerate(r.energies[1:]):
            micro.push(last)
            if abs(value - last) > jump:
                jump, jump_at = abs(value - last), 8 * t + j
            departure = max(departure, abs(value - start.reference))
            last = value
        bound = max(bound, *r.bounds)
        n = r.counts.count(1)
        if len(r.counts) != atoms or n + r.counts.count(8) != atoms:
            raise ArithmeticError("invalid count vector")
        ones += n
        all_fine += int(n == 0)
        all_free += int(n == atoms)
        if previous and previous != r.counts:
            changes += sum(a != b for a, b in zip(previous, r.counts, strict=True))
            changed_blocks += 1
        previous = r.counts
        state = r.state
        projection.update(bytes.fromhex(state.root()))
        posted.update(bytes(r.counts))
        posted.update(bytes.fromhex(r.root()))
        if case == "M384" and t % STRIDE == LENGTH - 1:
            ends.append(state)
    row: Row = dict(
        case=case, registration=REG, atoms=atoms, blocks=state.height, prefix=prefix, den=law.DEN,
        genesis=start.root(), final=state.root(), projection_sha256=projection.hexdigest(),
        counts_and_posted_sha256=posted.hexdigest(), reference=start.reference, terminal=last,
        tick=tick.finish(), micro=micro.finish(), departure_num=departure, jump_num=jump,
        jump_from=jump_at, bound8_max=bound, one=ones, eight=atoms * blocks - ones,
        all_eight_blocks=all_fine, all_one_blocks=all_free, atom_changes=changes,
        blocks_with_changes=changed_blocks, trajectory_cpu_ns=process_time_ns() - cpu,
    )
    if case == "M384":
        print(json.dumps({"case": case, "phase": "timing", "blocks": blocks}), flush=True)
        row["timing"] = benchmark(starts, ends)
    row["total_cpu_ns"] = process_time_ns() - cpu
    return row


def gates(row: Row) -> dict[str, bool]:
    case = row["case"]
    size = 16384 if case == "M384" else 65536
    atoms = {"M384": 384, "water": 3}.get(case, 16)
    checks = dict(
        complete=case in CASES and row["registration"] == REG and row["den"] == law.DEN
        and row["blocks"] == size and row["atoms"] == atoms and row["prefix"] == PREFIX
        and row["one"] + row["eight"] == size * atoms,
        band=row["departure_num"] * (100000 if case == "water" else 10) <= law.DEN,
        tick=within(row["tick"], size, case == "water"),
        micro=within(row["micro"], 8 * size, case == "water"),
    )
    if case in HISTORY:
        checks["history"] = HISTORY[case] == row["projection_sha256"]
    else:
        checks["adaptive"] = row["one"] > 0 and row["eight"] > 0
        timing = row["timing"]
        segments = timing["segments"]
        checks["timed_replay"] = (
            [s["t"] for s in segments] == list(range(0, size, STRIDE))
            and timing["blocks"] == LENGTH * len(segments)
            and all(s["first"] == ("v04" if i % 2 == 0 else "v06") for i, s in enumerate(segments))
            and all(
                all(s[k] > 0 for s in segments) and sum(s[k] for s in segments) == timing[k]
                for k in ("base_ns", "adaptive_ns", "forced_ns")
            )
        )
        checks["speed"] = timing["base_ns"] >= 3 * timing["adaptive_ns"]
    return checks


def combine(paths: list[Path]) -> Row:
    check()
    records: list[Row] = []
    for p in paths:
        lines = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines()]
        if lines and lines[0] == {"case": "M384", "phase": "timing", "blocks": 16384}:
            lines = lines[1:]
        if len(lines) != 1:
            raise ValueError(f"expected one completed case in {p}")
        records.append(lines[0])
    if sorted(row["case"] for row in records) != sorted(CASES):
        raise ValueError("supply exactly one JSON record for each registered case")
    results = {row["case"]: gates(row) for row in records}
    return dict(
        registration=REG, gates=results, passed=all(all(x.values()) for x in results.values()),
        total_cpu_ns=sum(row["total_cpu_ns"] for row in records),
    )


def main() -> None:
    cli = argparse.ArgumentParser()
    cli.add_argument("case", choices=(*CASES, "combine"))
    cli.add_argument("paths", nargs="*", type=Path)
    args = cli.parse_args()
    if args.case == "combine":
        row = combine(args.paths)
    else:
        if args.paths:
            cli.error("paths apply only to combine")
        row = track(args.case)
        row["gates"] = gates(row)
        row["passed"] = all(row["gates"].values())
    print(json.dumps(row, sort_keys=True, separators=(",", ":")), flush=True)
    if not row["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
