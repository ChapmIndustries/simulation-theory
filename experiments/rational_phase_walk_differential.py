"""AB differential replay. From repo root: python experiments/rational_phase_walk_differential.py"""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
PRODUCTION = "src/simtheory/contracts/rational_phase_walk.py"
REFERENCE = "impl/rational_phase_walk_ref.py"
PINS = {
    "docs/contracts/CONTRACT_RationalPhaseWalk_v0.1.md": "24818334398a800a71745b640e7442fe34abb6a6a585050b235ac0cae160ed2c",
    "runs/2026-12-26_walk_plasma3_REGISTRATION.md": "6dbd5f2d2b22584ad4a85b1e673eb07e3aecdfbf39bd3e11b3ee4daddc24b314",
    PRODUCTION: "d8386d4686f44763a20f98e5a9f84e680381c89acec5cef843283c9d9f830723",
    "runs/2026-12-26_rational_phase_walk_cleanroom_REGISTRATION.md": "557ef0970086aa33d24a1f220afce7f532fb9e756c94a0e0302bba9a689485c3",
    REFERENCE: "d4ad1364ededf8af10a42ab104862c352b6ed218eaf6a0208e4894a6eadc5eb2",
}
SEED = 0x41425F5250573031
SCHEDULE = "bc185ae8330615b16ed977390aad6d30b3a971861b1ec5b0c7c382a1c44b428e"
FIRST = {(2**30, 17): -3217, (2**31, 17): -6434, (2**30, 18): -1608}
STRATA = ((1, 8), (9, 16), (17, 24), (25, 32), (33, 48), (49, 64), (65, 96), (97, 128), (129, 256))
GENESIS = "df42fc81645b9648019a8cda9939577a61b6896c5f69cb8612d8b6c8fa009a85"
Case = tuple[int, int, int, int, int]


class Difference(ValueError):
    """Report the first unequal quantity without rendering huge decimal integers."""


def same(name: str, x, y) -> None:
    if type(x) is not type(y) or x != y:
        if type(x) is int and type(y) is int:
            name += f" (signed difference bits={(x - y).bit_length()}, low32={(x - y) & 0xFFFFFFFF:08x})"
        raise Difference(name)


def verify_sources(root: Path = ROOT) -> None:
    for path, digest in PINS.items():
        actual = sha256((root / path).read_bytes()).hexdigest()
        same("source pin " + path + " got " + actual, actual, digest)


# Check raw bytes before importing either law, also under multiprocessing spawn.
verify_sources()
if __name__ in ("__main__", "__mp_main__"):
    sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from impl import rational_phase_walk_ref as ref  # noqa: E402
from simtheory.contracts import rational_phase_walk as prod  # noqa: E402

for module, source in ((ref, REFERENCE), (prod, PRODUCTION)):
    if module.__file__ is None:
        raise Difference("missing module path " + source)
    same("loaded module " + source, Path(module.__file__).resolve(), (ROOT / source).resolve())


def schedules() -> tuple[list[Case], list[Case]]:
    rng = Random(SEED)
    fixed, sampled = [], []
    for (q, p), s, mode in product(FIRST, (1, 2, 3), range(3)):
        fixed.append((s, q, p, mode, 1024))
        tail = (257, 512) if q == 2**31 else (1025, 1057)
        for lo, hi in (*STRATA, tail):
            sampled.append((s, q, p, mode, rng.randint(lo, hi)))
    payload = "".join(" ".join(map(str, case)) + "\n" for case in sampled).encode("ascii")
    same("seed schedule", sha256(payload).hexdigest(), SCHEDULE)
    same("distinct jobs", len(set(fixed + sampled)), 297)
    return fixed, sampled


def check_step(before: prod.RationalPhaseWalk, now: prod.RationalPhaseWalk, step: ref.Step) -> None:
    """Independently reconstruct the production transition, including the switch."""
    h = before.V - (0 if before.mode == 2 else 355 * before.U)
    a = prod.nearest_even(before.Q * h, 904 * before.B)
    b, c, D = prod.link(before.Q, a)
    f = 2 * D**2
    for key, value in (("a", a), ("b", b), ("c", c), ("D", D), ("f", f)):
        same(key, getattr(step, key), value)
    same("bin range", abs(a) * 256 <= before.Q, True)
    same("kick V", now.V, f * h)
    same("denominator L", now.L, before.L * D)
    same("scale B", now.B, before.B * f)
    jx, jy = now.current
    ax, ay = (0, 0) if before.mode == 1 else (jx, jy)
    F = f * before.U
    same("U east", now.U, F - ax)
    same("U north", -now.U, -F - ay)
    same("work", now.W - f * f * before.W, (F + now.U) * ax)
    same("support", now.I, f * (before.I + before.current[0]) - jx)
    if before.mode == 2:
        same("phase-off bin", a, 0)
    if now.t <= 2:
        a1 = 0 if now.mode == 2 else FIRST[now.Q, now.p]
        if now.t == 1:
            same("first bin", a, a1)
            same("first probe", (jx, jy), (0, 0))
        else:
            b1, c1, D1 = prod.link(now.Q, a1)
            same("second velocity", jx * D1**2, -b1 * c1 * now.rho)


def check_slice(
    w: prod.RationalPhaseWalk,
    r: ref.Slice,
    before: prod.RationalPhaseWalk | None = None,
    step: ref.Step | None = None,
) -> tuple[bytes, bytes]:
    for key in ("s", "Q", "p", "mode", "t", "L", "B", "U", "V", "W", "I", "rho"):
        same(key, getattr(w, key), getattr(r, key))
    same("norm", sum(w.orbit.weights), w.B >> (w.p - 2))
    same("width", w.L.bit_length(), 1 + w.t * (64 if w.Q == 2**31 else 62))
    same("charge scale", w.scale, r.C)
    same("background", w.background, r.beta)
    same("current", w.current, r.j)
    jx, jy = w.current
    same("opposite current", jx, -jy)
    same("support balance", w.I, -jx)
    for k, direction in enumerate("ENWS"):
        same(direction + " weight", w.orbit.weights[k], r.weights[k])
        for i, part in enumerate(("real", "imag")):
            same(direction + "." + part, w.orbit.psi[k][i], r.origin[k][i])
    if w.mode:
        same("control field", w.U << w.p, w.B)
        same("control work", w.W, 0)
    if w.mode == 2:
        same("phase-off link and probe", (w.V, jx, jy), (0, 0, 0))

    # Production has one translation class. Its balance() raises on any
    # nonzero residual. Compare that class to each of 16 explicit sites.
    field = (w.U, -w.U)
    gauss = -w.rho - w.background
    prod.balance(gauss, *field, *field)
    same("production Gauss", gauss, 0)
    fields: ref.Edges
    if step is None:
        same("genesis tick", w.t, 0)
        same("genesis predecessor", before, None)
        grid = ref.expand(r.origin)
        weights = ref.magnitudes(grid)
        currents = ref.crossings(weights, r.C)
        fields = ((r.U, -r.U),) * 16
        residuals = tuple(ref.divergence(fields, u) - r.C * sum(weights[u]) - r.beta for u in range(16))
    else:
        if before is None or step.state is not r:
            raise Difference("transition context")
        same("next tick", w.t, before.t + 1)
        check_step(before, w, step)
        grid, currents, fields, residuals = step.grid, step.currents, step.fields, step.gauss
        delta = w.rho - step.f * before.rho
        prod.balance(delta, jx, jy, jx, jy)
        same("production continuity", delta, 0)
        same("continuity", step.continuity, (delta,) * 16)

    same("Gauss", residuals, (gauss,) * 16)
    same("oriented fluxes", currents, ((jx, jy),) * 16)
    same("electric fields", fields, (field,) * 16)
    same("grid size", len(grid), 16)
    for u, cell in enumerate(grid):
        x, y = u % 4, u // 4
        value = w.site(x, y)
        if value != cell:
            for k, direction in enumerate("ENWS"):
                same(f"site({x},{y}) {direction}", value[k], cell[k])
            raise Difference(f"site({x},{y}) shape")
    left, right = w.state_root(), r.root()
    same("root length", len(left), 32)
    same("st-rphase-v01", left, right)
    if (w.s, w.Q, w.p, w.mode, w.t) == (3, 2**30, 17, 0, 0):
        same("published genesis", left.hex(), GENESIS)
    return left, right


@dataclass(frozen=True)
class Result:
    case: Case
    production: bytes
    reference: bytes
    peak_bin: int
    last_bits: int


def replay(case: Case) -> Result:
    s, q, p, mode, stop = case
    t = 0
    try:
        if not (0 <= stop <= prod.tick_cap(q)):
            raise Difference("stop outside cap")
        w = prod.RationalPhaseWalk.start(s, q, p, mode)
        r = ref.Slice.start(s, q, p, mode)
        left, right = bytearray(), bytearray()
        peak = 0
        old = hop = None
        for t in range(stop + 1):
            if t:
                old, w = w, w.step()
                hop = r.step()
                r = hop.state
                peak = max(peak, abs(hop.a))
            same("history", (w.s, w.Q, w.p, w.mode, w.t), (s, q, p, mode, t))
            a, b = check_slice(w, r, old, hop)
            left.extend(a)
            right.extend(b)
        return Result(case, bytes(left), bytes(right), peak, r.L.bit_length())
    except Exception as exc:
        raise Difference(f"case={case} t={t} {type(exc).__name__} {exc}") from exc


def summarize(label: str, jobs: list[Case], records: Iterable[Result]) -> str:
    left, right = sha256(), sha256()
    ticks = states = extra = peak = width = 0
    for case, row in zip(jobs, records, strict=True):
        same("case order", row.case, case)
        n = case[-1] + 1
        same("production length", len(row.production), 32 * n)
        same("reference length", len(row.reference), 32 * n)
        same("row roots", row.production, row.reference)
        left.update(row.production)
        right.update(row.reference)
        peak = max(peak, row.peak_bin)
        width = max(width, row.last_bits)
        states += n
        ticks += n - 1
        extra += max(0, n - 1025)
    expected = {"XB-3": (27, 27648, 27675, 0), "seeded": (270, 37135, 37405, 279)}
    same(label + " counts", (len(jobs), ticks, states, extra), expected[label])
    same("ordered streams", left.digest(), right.digest())
    return (
        f"{label} histories={len(jobs)} transitions={ticks} state_pairs={states} beyond_1024={extra} "
        f"max_abs_a={peak} max_L_bits={width}\n"
        f"{label} gauss_sites={states * 16} continuity_sites={ticks * 16} edge_updates={ticks * 32} "
        f"channel_pairs={states * 64} differences=0\n"
        f"{label} production_roots_sha256={left.hexdigest()}\n"
        f"{label} reference_roots_sha256={right.hexdigest()}"
    )


def run(workers: int) -> str:
    verify_sources()
    fixed, sampled = schedules()
    lines = [f"sha256 {digest} {path}" for path, digest in PINS.items()]
    lines.append(f"seed={SEED:#x} schedule_sha256={SCHEDULE}")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for label, jobs in (("XB-3", fixed), ("seeded", sampled)):
            lines.append(summarize(label, jobs, pool.map(replay, jobs)))
    verify_sources()
    lines.append("AB differential=PASS")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    args = parser.parse_args()
    try:
        result = run(args.workers)
    except Exception as exc:
        print("AB differential=FAIL", exc, file=sys.stderr)
        return 1
    sys.stdout.buffer.write(result.encode("ascii"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
