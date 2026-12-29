"""Registered RM-4. Run with PYTHONPATH=src:. from repository root."""

from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from time import process_time
from typing import Any

from simtheory import chem_resolution as rm3
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import SYNCHRONIZED as law
from simtheory.contracts.reactive_md.blocks import Boundary

REG = "eb7b46f01f213110801b12797e1e91105e9889bf31e618c33cd7d1a58f152082"
PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-29_reactive_md_rm4_REGISTRATION.md"
CASES = ("H0", "H5", "H11", "water")
BLOCKS = 65536
Report = dict[str, Any]


def check(path: Path = PLAN) -> None:
    if sha256(path.read_bytes()).hexdigest() != REG:
        raise ValueError("registration mismatch")


def initial(case: str) -> Boundary:
    return law.State.genesis(rm3.genesis(case, 8), Fraction(1, 100000 if case == "water" else 10))


@dataclass
class Grid:
    size: int
    count: int = 0
    low: int = 0
    high: int = 0
    difference: int = 0

    def push(self, value: int) -> None:
        if self.count == 0:
            self.low = self.high = value
        self.low = min(self.low, value)
        self.high = max(self.high, value)
        if self.count < self.size // 8:
            self.difference -= value
        if self.count >= self.size - self.size // 8:
            self.difference += value
        self.count += 1

    def finish(self, water: bool) -> Report:
        if self.count != self.size or self.size % 8 or self.size < 8:
            raise ValueError("incomplete grid")
        span = self.high - self.low
        window = self.size // 8
        return dict(
            count=self.count,
            window=window,
            min_num=self.low,
            max_num=self.high,
            diff_num=self.difference,
            span=span / law.DEN,
            shift=self.difference / (law.DEN * window),
            G3=rm3.within(span, self.difference, window, law.DEN, water),
        )


def track(case: str) -> Report:
    begin = process_time()
    start = state = initial(case)
    tick, micro = Grid(BLOCKS), Grid(8 * BLOCKS)
    root_chain = sha256()
    maximum = max_jump = max_bound = peak_at = transitions = 0
    last = start.reference
    undone: list[int] = []
    for height in range(1, BLOCKS + 1):
        receipt = law.audit_block(state)
        state = receipt.state
        values = receipt.energies
        if len(values) != 9 or len(receipt.bounds) != 8 or values[0] != last or state.height != height:
            raise ValueError("incomplete receipt or discontinuity")
        if state.reference != start.reference or state.band != start.band:
            raise ValueError("changed policy")
        root_chain.update(bytes.fromhex(state.root()))
        tick.push(values[0])
        for i, bound in enumerate(receipt.bounds):
            micro.push(values[i])
            jump = abs(values[i + 1] - values[i])
            if jump > max_jump:
                max_jump, peak_at = jump, transitions
            maximum = max(maximum, abs(values[i + 1] - start.reference))
            max_bound = max(max_bound, bound)
            transitions += 1
        last = values[-1]
        if height in (32, 256):
            back = state.cycle
            for _ in range(8 * height):
                back = back.unstep()
            if back != start.cycle:
                raise ValueError("inverse failure")
            undone.append(8 * height)
    return dict(
        case=case,
        blocks=state.height,
        transitions=transitions,
        undo=undone,
        denominator=law.DEN,
        genesis=start.root(),
        final=state.root(),
        boundary_digest=root_chain.hexdigest(),
        sub0=start.cycle.root(),
        sub_end=state.cycle.root(),
        sync0=str(start.cycle.energy(True)),
        band=str(start.band),
        ref_num=start.reference,
        end_num=last,
        max_departure_num=maximum,
        max_jump_num=max_jump,
        peak_from=peak_at,
        max_bound8=max_bound,
        tick=tick.finish(case == "water"),
        micro=micro.finish(case == "water"),
        cpu_s=process_time() - begin,
    )


def mixed(index: int) -> Boundary:
    """32 fixed mixed starts. Alternate small tori and sparse multi-wallet seams."""
    box = (56 if index % 2 else 16) * b.Q
    x = b.nearest((index - 16) * b.Q, 1000)
    points = ((0, 0, 0), (98, 5, 0), (-28, 100, 8), (-128, -86, 4), (405, 0, 0), (503, 0, 1))
    position = tuple(sub.vector(*((b.nearest(a * b.Q, 100) + x) % box for a in row)) for row in points)
    p = tuple(((i - 2) * 1048576, (index + 1) * (i + 1) * 32768, -262144) for i in range(6))
    return law.State.start(b.State(box, (1, 0, 0, 0, 1, 0), position, p), Fraction(1, 10))


def parity() -> Report:
    fast_time = slow_time = 0.0
    digest = sha256()
    starts: set[str] = set()
    blocks = 0
    for index in range(36):
        quick = slow = initial(CASES[index]) if index < 4 else mixed(index - 4)
        frame = quick.cycle.frame
        if law.fast_forces(frame) != frame.forces():
            raise ValueError(f"initial evaluation mismatch {index}")
        starts.add(quick.root())
        digest.update(bytes.fromhex(quick.root()))
        for height in range(1, 1 + (32 if index < 4 else 8)):
            begin = process_time()
            a = law.audit_block(quick)
            fast_time += process_time() - begin
            begin = process_time()
            c = law.audit_block(slow, fast=False)
            slow_time += process_time() - begin
            quick, slow = a.state, c.state
            if a != c or quick.root() != slow.root() or quick.height != height:
                raise ValueError(f"parity mismatch {index} {height}")
            blocks += 1
            digest.update(bytes.fromhex(quick.root()))
    if len(starts) != 36 or blocks != 384:
        raise ValueError("incomplete parity set")
    return dict(starts=len(starts), blocks=blocks, digest=digest.hexdigest(), fast_s=fast_time, slow_s=slow_time)


def verdict(rows: list[Report], comparison: Report) -> bool:
    if tuple(r.get("case") for r in rows) != CASES:
        return False
    if comparison.get("starts") != 36 or comparison.get("blocks") != 384 or "error" in comparison:
        return False
    for r in rows:
        if "error" in r or r.get("blocks") != BLOCKS or r.get("transitions") != 8 * BLOCKS:
            return False
        if r.get("undo") != [256, 2048] or r.get("denominator") != law.DEN:
            return False
        water = r["case"] == "water"
        cap = 100000 if water else 10
        if r["band"] != str(Fraction(1, cap)) or r["max_departure_num"] * cap > law.DEN:
            return False
        for key, size in (("tick", BLOCKS), ("micro", BLOCKS * 8)):
            g = r[key]
            if g["count"] != size or g["window"] != size // 8 or g["G3"] is not True:
                return False
            if not rm3.within(g["max_num"] - g["min_num"], g["diff_num"], size // 8, law.DEN, water):
                return False
    return len({r["sync0"] for r in rows[:3]}) == 1


def main() -> None:
    check()
    with ProcessPoolExecutor(max_workers=5) as pool:
        jobs = [pool.submit(track, case) for case in CASES]
        control = pool.submit(parity)
        outputs: list[Report] = []
        for name, job in zip((*CASES, "parity"), [*jobs, control], strict=True):
            try:
                outputs.append(job.result())
            except Exception as exc:
                outputs.append(dict(case=name, error=repr(exc)))
    rows, comparison = outputs[:-1], outputs[-1]
    passed = verdict(rows, comparison)
    print(
        json.dumps(
            dict(registration=REG, rows=rows, parity=comparison, passed=passed),
            allow_nan=False,
            sort_keys=True,
            indent=2,
        )
    )
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
