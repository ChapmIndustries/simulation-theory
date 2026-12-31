"""Optional timed GD corroboration with GMP. The registered runner remains separate."""

from __future__ import annotations

import importlib.util
import subprocess
import tempfile
from functools import partial
from math import gcd
from pathlib import Path

import numpy as np

from simtheory import walk_crossed8b
from simtheory.contracts.walk_crossed import D, Crossed, shape
from simtheory.contracts.walk_waves import require

SOURCE = Path(__file__).with_suffix(".cpp")


def compact(a, stride):
    """Only powers divisible by stride can be occupied in a given history."""
    small = a[..., ::stride].astype(np.int64)
    require(np.array_equal(small, a[..., ::stride]), "launch range")
    require(np.count_nonzero(a) == np.count_nonzero(small), "unsupported power")
    return small.tobytes()


def prepare(gd, n, e, b, scale, stop, stride):
    wa = Crossed(n, e, b, 0)
    a = gd.packet(wa, scale)
    base = gd.xb.trace(a)
    d = D // stride
    ids = np.zeros(shape(n), dtype=np.int32)
    ids[..., ::stride] = np.arange(1, 4 * n * n * d + 1).reshape(4, n, n, d)
    payload = bytearray(np.array([n, d, e // stride, stop, int(bool(b))], dtype=np.int32).tobytes())
    walks = [wa]
    if b:
        walks.append(Crossed(n, e, b, 1))
    for w in walks:
        initial = w.frame()(a) if w.gauge else a
        payload.extend(w.stream(ids, 0)[..., ::stride].tobytes())
        payload.extend(compact(initial, stride))
        payload.extend(compact(w.step(initial, 0), stride))
    if b:
        payload.extend(wa.frame()(ids)[..., ::stride].tobytes())
    for k in range(0, D, stride):
        c, s = gd.xb.root(k)
        payload.extend(f"{c} {s}\n".encode("ascii"))
    return base, walks, payload


def replay(gd, exe, n, e, b, scale, stop):
    gd.freeze()
    xb = gd.xb
    stride = gcd(32, e, b // 2)
    base, walks, payload = prepare(gd, n, e, b, scale, stop, stride)
    # All requests are written before the first projection is emitted.
    with subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        assert proc.stdin is not None and proc.stdout is not None
        proc.stdin.write(payload)
        proc.stdin.close()
        norm0 = 0
        prev = None
        for t in range(stop + 1):
            for w in walks:
                xb.check_links(w, t)
            parts = []
            for _ in range(2):
                row = proc.stdout.readline().split()
                require(len(row) == 4 * n * n, "short projection")
                parts.append(np.array([int(x, 16) for x in row], dtype=object).reshape(4, n, n))
            p, r = parts
            weights = (p * p + r * r).sum(axis=(1, 2))
            total = sum(weights)
            if not t:
                norm0 = total
                require(total > 0 and base * gd.U**2 <= 1024 * total, "conditioning")
            norm = norm0 << (2 * t)
            require(abs(total - norm) * gd.F <= (gd.LIMIT - gd.GUARD) * norm, "norm")
            x, y = xb.current(weights, norm) if t else (0, 0)
            terms = ()
            if b:
                cur = xb.observe((p, r), t, e, norm)
                if t:
                    terms = xb.correction(prev, cur, e, b)
                    require(abs(sum(terms) - y) + gd.GUARD <= gd.LIMIT, "budget")
                prev = cur
                c = cur[0]
            else:
                cr, ci = xb.root(-e * t)
                c = xb.overlap(p, r, cr, ci, norm)
            yield t, x, y, terms, c
        require(not proc.stdout.read() and proc.wait() == 0, "extra output or child error")


def main():
    # Private copy for the replay only. Keep the original modules and files untouched.
    spec = importlib.util.spec_from_file_location("simtheory._gd_replay", walk_crossed8b.__file__)
    assert spec and spec.loader
    gd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gd)
    gd.freeze()
    with tempfile.TemporaryDirectory() as folder:
        exe = Path(folder) / "gd"
        subprocess.run(
            [
                "c++",
                "-O3",
                "-std=c++17",
                "-Wall",
                "-Wextra",
                "-Werror",
                str(SOURCE),
                "-o",
                str(exe),
                "-lgmpxx",
                "-lgmp",
            ],
            check=True,
        )
        gd.trajectory = partial(replay, gd, exe)  # type: ignore[attr-defined]  # private dynamic module
        return gd.main()


if __name__ == "__main__":
    raise SystemExit(main())
