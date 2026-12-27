"""XB-6. Predict a discrete transverse line, measure it and follow a packet."""

from __future__ import annotations

import hashlib
import os
from concurrent.futures import ProcessPoolExecutor
from math import sqrt

from simtheory.contracts.walk_light import FEEDBACK_OFF, FULL
from simtheory.contracts.walk_light import PHASE_OFF as PHASE_OFF, Light as Light, Mesh as Mesh, Setup as Setup
from simtheory.contracts.walk_waves import Edges as Edges
from simtheory.contracts.walk_waves import require
from simtheory.walk_light_xb6 import (
    CASES,
    DIGEST,
    LABELS,
    MODES,
    PLANES,
    STRIPES,
    Case,
    History,
    Prediction,
    flag,
    freeze,
    moment,
    packet,
    packet_gate,
    pole,
    predict,
    project,
    residual,
    scaling_gate,
    spectral,
    speed,
    split_gate,
    start,
    track,
)

# Keep the original runner interface for callers and independent checks.
from simtheory.walk_light_xb6 import (
    G as G,
    REG as REG,
    Line as Line,
    Residual as Residual,
    cosine as cosine,
    dual as dual,
    ideal_trace as ideal_trace,
    np as np,
    plasma as plasma,
    reference as reference,
    secular as secular,
    smooth as smooth,
    stripe as stripe,
    tangent as tangent,
    vacuum as vacuum,
)


def predictions() -> dict[tuple[str, int], Prediction]:
    freeze()
    print("XB-6 registration_sha256=" + DIGEST)
    print("case mode pole F_linear bracket_low bracket_high")
    table = {}
    for case in CASES:
        for mode in MODES:
            pred = predict(case, mode)
            table[case.tag, mode] = pred
            a, b = pred.bounds
            print(f"{case.tag} {LABELS[mode]} {pred.omega:.9f} {pred.ref.frequency:.9f} {a:.9f} {b:.9f}")
    print(f"packet predictions full={speed(FULL):.9f} vacuum={speed(FEEDBACK_OFF):.9f}", flush=True)
    return table


def measure(case: Case | None) -> History:
    """One triplet in lockstep. Only production Light ever propagates contract state."""
    freeze()
    grids = [start(case, mode) for mode in MODES]
    steps = case.steps if case else 64
    h = History(case.tag if case else "packet", 0, [], [], [[], [], []], [False] * 3, [False] * 3, True, False, b"")
    samples: list[list[tuple[complex, complex]]] = [[], [], []]
    digest = hashlib.sha256()
    for t in range(steps + 1):
        if t:
            source = None if case else packet(t)
            grids = [grid.step(source) for grid in grids]
            h.ticks += len(grids)
        full, off, phase = grids
        h.equal &= off.e == phase.e and off.b == phase.b and off.work == phase.work == 0
        h.different |= full.e != off.e or full.b != off.b
        for mode, grid in enumerate(grids):
            require(grid.t == t and grid.cfg.mode == mode, "mode or time")
            digest.update(grid.state_root())
            h.current[mode] |= any(a != 0 or b != 0 for a, b in grid.j)
            h.magnetic[mode] |= any(grid.b)
            if case:
                samples[mode].append(project(case, grid))
            elif t >= 14:
                h.centers[mode].append(moment([a / grid.B for a, _ in grid.e]))
    if case:
        for row in samples:
            norm = row[0][0]
            require(norm != 0 and len(row) == steps + 1, "missing transverse signal")
            h.traces.append([(a / norm).real for a, _ in row])
            h.mixing.append(sqrt(sum(abs(b) ** 2 for _, b in row) / sum(abs(a) ** 2 for a, _ in row)))
    h.roots = digest.digest()
    return h


def score(rows: list[History], table: dict[tuple[str, int], Prediction]) -> bool:
    require([h.tag for h in rows] == [c.tag for c in CASES] + ["packet"], "incomplete or unordered jobs")
    ticks = sum(h.ticks for h in rows)
    require(ticks == 1920 and all(len(h.roots) == 32 for h in rows), "incomplete records")
    ok = True
    frequencies = {}
    print("case mode F_actual rel_pole rel_window rms amp modulus L_over_T gate")
    for case, row in zip(CASES, rows[:-1], strict=True):
        require(len(row.traces) == len(row.mixing) == 3 and row.ticks == 3 * case.steps, "missing history")
        for mode in MODES:
            pred = table[case.tag, mode]
            require(len(row.traces[mode]) == case.steps + 1, "sample count")
            fit = spectral(row.traces[mode])
            f = fit.frequency
            frequencies[case.tag, mode] = f
            err = abs(f - pred.omega) / pred.omega
            window = abs(f - pred.ref.frequency) / pred.ref.frequency
            passed = pred.accepts(fit)
            ok &= passed
            print(
                f"{case.tag} {LABELS[mode]} {f:.9f} {err:.8f} {window:.8f} {fit.rms:.7f} "
                f"{fit.amplitude:.6f} {fit.modulus:.7f} {row.mixing[mode]:.6f} {flag(passed)}"
            )

    delta = frequencies["SE", FULL] - frequencies["NE", FULL]
    target = pole(PLANES[3]) - pole(PLANES[2])
    print(
        f"SE-NE predicted={target:.9f} measured={delta:.9f} rel={abs(delta - target) / target:.7f} {flag(split_gate(delta))}"
    )
    ok &= split_gate(delta)
    print("packet mode speed min_resultant rel gate")
    speeds = []
    for mode in MODES:
        v, r = track(rows[-1].centers[mode])
        speeds.append(v)
        passed = packet_gate(v, r, mode)
        ok &= passed
        print(f"packet {LABELS[mode]} {v:.9f} {r:.7f} {abs(v - speed(mode)) / speed(mode):.7f} {flag(passed)}")
    slower = speeds[0] < min(speeds[1:])
    print(f"packet slower={int(slower)} {flag(slower)}")
    ok &= slower
    print("case rms_smooth rms_ternary rms_total dw_smooth dw_ternary")
    errors = {}
    for case, row in zip(STRIPES, rows[len(PLANES) : -1], strict=True):
        r0 = residual(case, row.traces[FULL])
        errors[case.s, case.scale] = r0
        print(
            f"{case.tag} {r0.finite:.6e} {r0.quantized:.6e} {r0.total:.6e} {r0.dw_finite:+.3e} {r0.dw_quantized:+.3e}"
        )
    for s in (2, 3):
        a, b = errors[s, 1], errors[s, 2]
        ratio = b.finite / a.finite
        passed = scaling_gate(ratio)
        ok &= passed
        print(f"double s={s} smooth={ratio:.5f} ternary={b.quantized / a.quantized:.6f} {flag(passed)}")
    for h in rows:
        passed = h.controls()
        ok &= passed
        jbits = "".join(str(int(b)) for b in h.current)
        mbits = "".join(str(int(b)) for b in h.magnetic)
        print(f"controls {h.tag} equal={int(h.equal)} different={int(h.different)} J={jbits} B={mbits} {flag(passed)}")
    digest = hashlib.sha256(b"".join(h.roots for h in rows)).hexdigest()
    print(f"exact_ticks={ticks} roots_sha256={digest}")
    print("XB-6=" + flag(ok))
    return ok


def main() -> int:
    table = predictions()
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        rows = list(pool.map(measure, (*CASES, None)))
    return 0 if score(rows, table) else 1


if __name__ == "__main__":
    raise SystemExit(main())
