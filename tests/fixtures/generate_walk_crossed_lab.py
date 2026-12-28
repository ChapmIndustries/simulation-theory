"""Generate the complete 16 × 16 slider grid for Explorer 15 using XB-8."""

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from experiments import walk_crossed8 as xb
from simtheory.contracts.walk_crossed import D, Crossed, shape
from simtheory.contracts.walk_waves import require

PLAN = ROOT / "runs/2026-12-27_explorer_fd_REGISTRATION.md"
PIN = "d50c3a45b4e350e8cb005ddd2a1fe544bdc7947de4202a1b6c67e0549e09d06b"
OUT = HERE / "walk_crossed_lab.json"
N, W, TICKS = 16, 20, 120
JOBS = [(e, b) for b in (-16, 0, 16) for e in range(-2, 3)]
# Signed velocities and positive-ray crossing counts from the frozen XB-8
# stdout. Preserve the sub-resolution negative zero in the electric control.
PUBLISHED = {
    (1, 16): ("(0.00042763,-0.06115253)", 5),
    (2, 16): ("(0.00230244,-0.12136230)", 5),
    (-1, 16): ("(-0.00031674,0.06142970)", 5),
    (1, -16): ("(0.00042565,0.06115308)", -5),
    (0, 16): ("(0.00002130,-0.00001563)", 5),
    (1, 0): ("(-0.00000000,0.00000000)", None),
    (0, 0): ("(0.00000000,0.00000000)", None),
}


def freeze() -> None:
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "FD registration mismatch")
    xb.freeze()
    require(xb.F == 1 << 100 and D == 128 and TICKS == 6 * W, "precision or window")
    require(set(PUBLISHED) == {(e, b) for n, e, b in xb.CASES if n == N}, "XB-8 matrix")


def digest(a: np.ndarray) -> str:
    """Signed base-10, comma separated in port, row, column, power order. No LF."""
    return sha256(",".join(map(str, a.flat)).encode("ascii")).hexdigest()


def sparse(a: np.ndarray) -> list:
    return [[i, str(v)] for i, v in enumerate(a.flat) if v]


def probe() -> dict:
    """An explicit integer seed at seams, beyond the first 256 ticks."""
    n, e, b, t = 4, -3, 64, 257
    wa, wb = (Crossed(n, e, b, g) for g in (0, 1))
    a = np.zeros(shape(n), dtype=object)
    a[0, 3, 3, 127] = (1 << 91) + 7
    a[3, 3, 3, 127] = -13
    a[1, 0, 1, 64] = -(1 << 73) + 5
    a[2, 1, 0, 1] = 17
    a[3, 0, 0, 0] = -19
    frame = wa.frame()
    other = frame(a)
    left, right = wa.step(a, t), wb.step(other, t)
    require(np.array_equal(frame(left), right), "probe frame")
    return dict(n=n, e=e, b=b, t=t, input=sparse(a), frame=sparse(other), stepA=sparse(left), stepB=sparse(right))


def history(job: tuple[int, int]) -> dict:
    """Integrate the arrival current. All signed fixed-point pairs are strings in JSON."""
    freeze()
    e, b = job
    walk = Crossed(N, e, b, 0)
    a = xb.launch(walk)
    basis = np.array([xb.root(k) for k in range(D)], dtype=object).T
    states = {}
    frame_states = {}
    if job == (1, 16):
        second = Crossed(N, e, b, 1)
        frame = walk.frame()
        other = frame(a)
    path = [(0, 0)]
    den = 0
    for t in range(TICKS + 1):
        if t:
            a = walk.step(a, t - 1)
        if t in (0, 1, 2, TICKS):
            states[str(t)] = digest(a)
        if job == (1, 16) and t <= 2:
            if t:
                other = second.step(other, t - 1)
            require(np.array_equal(frame(a), other), f"frame {t}")
            frame_states[str(t)] = digest(other)
        p, r = (a @ col for col in basis)
        weights = (p * p + r * r).sum(axis=(1, 2))
        total = sum(weights)
        if not t:
            den = total
            require(den > 0, "zero launch norm")
            continue
        actual = den << (2 * t)
        require(abs(total - actual) * xb.F <= (xb.LIMIT - xb.GUARD) * actual, f"norm {job} {t}")
        dx, dy = xb.current(weights, actual)
        x, y = path[-1]
        path.append((x + dx, y + dy))

    m = xb.centres(path, W)
    v = xb.velocity(m, W)
    turns = xb.orbit(path, W)[1] if b else None
    published = job in PUBLISHED
    if published:
        require((xb.vector(v), turns) == PUBLISHED[job], f"XB-8 readout {job}")
    case = dict(
        e=e,
        b=b,
        published=published,
        path=[[str(x), str(y)] for x, y in path],
        m=[[str(x), str(y)] for x, y in m],
        v=list(map(str, v)),
        turns=turns,
        states=states,
    )
    if frame_states:
        case["frameStates"] = frame_states
    return case


def build() -> bytes:
    freeze()
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        cases = list(pool.map(history, JOBS))
    for row in cases:
        kind = "XB-8" if row["published"] else "exploration"
        v = xb.vector(tuple(map(int, row["v"])))
        print(f"{kind} e={row['e']} b={row['b']} V={v} crossings={row['turns']}")
    data = dict(width=N, ticks=TICKS, scaleBits=100, probe=probe(), cases=cases)
    return json.dumps(data, separators=(",", ":")).encode("ascii") + b"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify without rewriting the fixture")
    args = parser.parse_args()
    raw = build()
    if args.check:
        if not OUT.is_file() or OUT.read_bytes() != raw:
            parser.error(f"Missing or stale {OUT.name}")
    else:
        OUT.write_bytes(raw)
    print(f"PASS {OUT.name}  {len(raw)} bytes  SHA-256 {sha256(raw).hexdigest()}")
