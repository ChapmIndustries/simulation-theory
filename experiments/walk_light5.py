"""XB-5: exact coupled histories, then fixed-point spectral measurements."""

from __future__ import annotations

import hashlib
import os
from concurrent.futures import ProcessPoolExecutor
from math import isqrt

from simtheory.contracts.walk_light import FULL, PHASE_OFF
from simtheory.contracts.walk_light import FEEDBACK_OFF as FEEDBACK_OFF, Light as Light, Mesh as Mesh, Setup as Setup
from simtheory.contracts.walk_waves import Edges as Edges
from simtheory.contracts.walk_waves import require
from simtheory.walk_light_xb5 import (
    DIGEST,
    DRIVEN,
    MODES,
    NAMES,
    PI,
    Q,
    STANDING,
    Series,
    cutoff,
    div,
    extract,
    fmt,
    freeze,
    launch,
    pattern,
    plasma,
    prediction,
    read,
    sheets,
    spatial_fit,
    standing_fit,
)

# Preserve the existing XB-5 interface for callers of the runner.
from simtheory.walk_light_xb5 import (
    History as History,
    REG as REG,
    _poly as _poly,
    _series as _series,
    _zero as _zero,
    acos as acos,
    acosh as acosh,
    cos as cos,
    cosh as cosh,
    fit as fit,
    harmonic as harmonic,
    inner as inner,
    roots as roots,
    search as search,
    sin as sin,
)


def verdict(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def standing(job: tuple[int, int, int]) -> tuple[list[str], bytes, bool]:
    s, w, m = job
    grids = [launch(s, w, m, mode) for mode in MODES]
    data: list[list[Series]] = [[], [], []]
    active, magnetic = [False] * 3, [False] * 3
    equal, different = True, False
    roots_hash = hashlib.sha256()
    for t in range(81):
        if t:
            grids = [g.step() for g in grids]
        for mode, g in enumerate(grids):
            require(g.t == t and len(g.e) == w, "standing clock")
            data[mode].append(read(g))
            active[mode] |= any(x for x, _ in g.j)
            magnetic[mode] |= any(g.b)
            roots_hash.update(g.state_root())
        full, off, plain = grids
        equal &= off.e == plain.e and off.b == plain.b and off.B == plain.B
        different |= full.e != off.e or full.b != off.b
    lines = []
    ok = equal and different
    for mode in MODES:
        pred = prediction(s, w, m, mode)
        freq, loss, leak = standing_fit(tuple(data[mode]), pattern(w, m))
        err = div(abs(freq - pred) * Q, pred)
        good = (
            200 * abs(freq - pred) <= pred
            and 400 * max(loss, leak) <= Q
            and magnetic[mode]
            and active[mode] == (mode != PHASE_OFF)
        )
        ok &= good
        lines.append(
            f"{s} {w} {m} {NAMES[mode]} {fmt(pred)} {fmt(freq)} {fmt(err)} "
            f"{fmt(isqrt(loss * Q))} {fmt(isqrt(leak * Q))} {int(active[mode])} {int(magnetic[mode])} {verdict(good)}"
        )
    lines.append(
        f"controls s={s} W={w} m={m} equal={int(equal)} different={int(different)} {verdict(equal and different)}"
    )
    return lines, roots_hash.digest(), ok


def driven(job: tuple[int, bool]) -> tuple[list[str], bytes, bool]:
    s, upper = job
    g = launch(s, 24, 0, FULL)
    roots_hash = hashlib.sha256(g.state_root())
    data = []
    for t in range(1, 129):
        g = g.step(sheets(t, upper))
        require(g.t == t, "drive clock")
        roots_hash.update(g.state_root())
        data.append(read(g))
    rate, loss, ratio, shape = spatial_fit(extract(tuple(data), s, upper), upper)
    pred = cutoff(s, upper)
    omega = div(PI, 9 if upper else 40)
    wp = plasma(s)
    ref = pred if upper else rate  # relative length error is |pred/rate - 1|
    err = div(abs(rate - pred) * Q, ref)
    good = (omega > wp if upper else omega < wp) and shape and loss * 2500 <= Q and 50 * abs(rate - pred) <= ref

    def observable(x: int) -> int:
        return x if upper else div(isqrt(Q * Q // 2) * Q, x)

    name = "k" if upper else "length"
    line = (
        f"{s} {name} {fmt(wp)} {fmt(omega)} {fmt(observable(pred))} {fmt(observable(rate))} "
        f"{fmt(err)} {fmt(isqrt(loss * Q))} {fmt(ratio)} {int(shape)} {verdict(good)}"
    )
    return [line], roots_hash.digest(), good


def main() -> int:
    freeze()
    print(f"XB-5 registration_sha256={DIGEST}", flush=True)
    digest = hashlib.sha256()
    passed = True
    with ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        drives = [pool.submit(driven, job) for job in DRIVEN]
        waves = [pool.submit(standing, job) for job in STANDING]
        for jobs, title in (
            (waves, "s W m mode omega_pred omega_fit rel_error time_rms space_rms J B gate"),
            (
                drives,
                "s observable omega_p drive predicted measured rel_error rms center/edge_or_reverse/forward shape gate",
            ),
        ):
            print(title)
            for future in jobs:
                lines, stream, ok = future.result()
                print(*lines, sep="\n", flush=True)
                passed &= ok
                digest.update(stream)
    print(f"exact_ticks={18 * 80 + 4 * 128} roots_sha256={digest.hexdigest()}")
    print("XB-5=" + verdict(passed))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
