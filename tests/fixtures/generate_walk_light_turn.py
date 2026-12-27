"""Regenerate Explorer 14 from the two 8 × 16 XB-6 experiments and their four controls."""

import argparse
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from simtheory import walk_light_xb6 as xb
from simtheory.contracts.rational_phase_walk import rotate
from simtheory.contracts.walk_light import Light
from simtheory.contracts.walk_waves import require

PLAN = ROOT / "runs/2026-12-26_explorer_lesson14_REGISTRATION.md"
DIGEST = "f4aecd77bd7c116a5b8adf9b6331d8d5a231daab98f4410a01cd35d4914b0056"
STDOUT = "52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64"
OUT = HERE / "walk_light_turn.json"
TICKS = 64
CHECKS = (0, 1, 2, 4, TICKS)


def compact(value: object) -> bytes:
    return json.dumps(value, separators=(",", ":")).encode("ascii") + b"\n"


def freeze() -> None:
    require(hashlib.sha256(PLAN.read_bytes()).hexdigest() == DIGEST, "DD registration mismatch")
    xb.freeze()


def published() -> tuple[dict[tuple[str, str], str], str, str]:
    """Take printed strings directly from the hash-checked capture. Never difference rounded rows."""
    note = (ROOT / "runs/2026-12-26_walk_light6.md").read_text(encoding="utf-8")
    capture = note.split("## Complete XB-6 stdout\n\n~~~text\n")[1].split("~~~")[0]
    require(hashlib.sha256(capture.encode()).hexdigest() == STDOUT, "XB-6 stdout mismatch")
    measured = capture.split("case mode F_actual rel_pole rel_window rms amp modulus L_over_T gate\n")[1]
    body, tail = measured.split("SE-NE predicted=")
    rates = {}
    for line in body.splitlines():
        tag, mode, rate, *rest = line.split()
        if tag in ("NE", "SE"):
            require(rest[-1] == "PASS" and (tag, mode) not in rates, "unusable row")
            rates[tag, mode] = rate
    pole, delta, _, gate = tail.splitlines()[0].split()
    require(len(rates) == 6 and gate == "PASS" and delta.startswith("measured="), "incomplete XB-6")
    return rates, pole, delta.removeprefix("measured=")


def words(grid: Light, r: int, sign: int) -> list[str]:
    # At x=0 choose y=sign*r modulo 16. Undo i^(x-y) here
    # so JS can compare one representative per phase class.
    y = (sign * r) % 16
    i = 8 * y
    spin = [v for z in grid.psi[i].psi for v in rotate(z, y)]
    return [format(v, "x") for v in (*grid.e[i], *grid.v[i], *grid.j[i], grid.b[i], *spin)]


def run(case: xb.Case) -> tuple[list[dict], float]:
    freeze()
    sign = {"NE": 1, "SE": -1}[case.tag]
    require((case.w, case.h, case.my, case.steps, case.s, case.scale) == (8, 16, sign, TICKS, 2, 0), "geometry")
    rates, _, _ = published()
    predictions = [xb.predict(case, mode) for mode in xb.MODES]
    grids = [xb.start(case, mode) for mode in xb.MODES]
    samples: list[list[complex]] = [[], [], []]
    rows = [dict(tag=case.tag, mode=label, digests=[], snapshots=[]) for label in xb.LABELS]
    current = [False] * 3
    magnetic = [False] * 3
    different = False
    for t in range(TICKS + 1):
        if t:
            grids = [g.step() for g in grids]
        full, off, phase = grids
        require(off.e == phase.e and off.b == phase.b and off.work == phase.work == 0, "control fields")
        different |= full.e != off.e or full.b != off.b
        for m, g in enumerate(grids):
            require(g.t == t and g.cfg.mode == m and not g.stripe and len(g.e) == 128, "history")
            current[m] |= any(x or y for x, y in g.j)
            magnetic[m] |= any(g.b)
            samples[m].append(xb.project(case, g)[0])
            if t in CHECKS:
                pieces = [words(g, r, sign) for r in range(16)]
                raw = compact([format(g.B, "x"), *(x for piece in pieces for x in piece)])
                rows[m]["digests"].append([t, hashlib.sha256(raw).hexdigest()])
                if t < TICKS:
                    rows[m]["snapshots"].append([t, 1, *pieces[1]])
    require(different and current == [True, True, False] and all(magnetic), "control response")
    frequencies = []
    for m, record in enumerate(samples):
        trace = [(z / record[0]).real for z in record]
        fit = xb.spectral(trace)
        require(predictions[m].accepts(fit), "XB-6 spectral gate")
        rate = rates[case.tag, xb.LABELS[m]]
        require(f"{fit.frequency:.9f}" == rate, "XB-6 measured rate")
        frequencies.append(fit.frequency)
        rows[m].update(rate=rate, trace=[round(v * (1 << 24)) for v in trace])
    require(rows[1]["trace"] == rows[2]["trace"], "control readout")
    return rows, frequencies[xb.FULL]


def build() -> bytes:
    freeze()
    rates, predicted, measured = published()
    ne, se = xb.PLANES[2:]
    require([ne.tag, se.tag] == ["NE", "SE"] and xb.LABELS == ("full", "feedback-off", "phase-off"), "cases")
    require(f"{xb.pole(se) - xb.pole(ne):.9f}" == predicted == "0.009516729", "pole split")
    with ProcessPoolExecutor(max_workers=2) as pool:
        (north, a), (south, b) = pool.map(run, (ne, se))
    require(xb.split_gate(b - a) and f"{b - a:.9f}" == measured == "0.009424671", "measured split")
    require(f"{100 * (b - a) / a:.2f}" == "2.04", "relative split")
    for tag, full in (("NE", "0.461620023"), ("SE", "0.471044695")):
        require(rates[tag, "full"] == full, tag)
        require(rates[tag, "feedback-off"] == rates[tag, "phase-off"] == "0.432915316", "vacuum")
    return compact(dict(ticks=TICKS, measured=measured, predicted=predicted, cases=north + south))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check the fixture without writing")
    args = parser.parse_args()
    data = build()
    if args.check:
        if not OUT.is_file() or data != OUT.read_bytes():
            parser.error(f"Missing or stale {OUT.name}")
    else:
        OUT.write_bytes(data)
    print(f"PASS {OUT.name}  {len(data)} bytes  SHA-256 {hashlib.sha256(data).hexdigest()}")
