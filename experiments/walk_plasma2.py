"""XB-2, proof arm. Run from the root with PYTHONPATH=src python experiments/walk_plasma2.py."""

from __future__ import annotations

import hashlib
import sys
from dataclasses import dataclass
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path

from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO, GInt
from simtheory.contracts.quantum_walk_gauge import EMPTY, Coin, GaugeWalk, Layer, Site, rotate

REGISTRATION = Path(__file__).resolve().parents[1] / "runs/2026-12-26_walk_plasma2_REGISTRATION.md"
DIGEST = "820d1c15e01f8fc65d6b12fb296fb1a4dd6214ebf5037341f038fd1e3c99637c"
SUPPLEMENT = REGISTRATION.with_name("2026-12-26_walk_plasma2_SUPPLEMENT_REGISTRATION.md")
SUP_SHA = "d5c59edaa2f4907f548382edee4e4714bfd18415df25106cb46f7cc7f5051b50"
ROUTES = tuple((a, b, c, d) for a, b, c, d in permutations(range(4)))
UNITS = ((1, 0), (0, 1), (-1, 0), (0, -1))
CHARGES = (0, 1, 2, -1)
MODES = ("full", "source-off", "phase-off")
STRIPES = (*MODES, "closed", "negative-probe")
STREAM, MIX = Layer(), Layer(mix=True)
TARGET = (2, 0)
Block = BackreactingBlock | ClosedBlock
Trace = tuple[Block, ...]


class InvalidRun(ValueError):
    """Never disable a scientific gate under -O."""


def check(ok: bool, reason: str) -> None:
    if not ok:
        raise InvalidRun(reason)


def freeze(path: Path, supplement: Path = SUPPLEMENT) -> None:
    check(hashlib.sha256(path.read_bytes()).hexdigest() == DIGEST, "registration mismatch")
    check(hashlib.sha256(supplement.read_bytes()).hexdigest() == SUP_SHA, "supplement mismatch")


def sq(z: GInt) -> int:
    return z[0] ** 2 + z[1] ** 2


def mul(a: GInt, b: GInt) -> GInt:
    return a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]


def local_check() -> tuple[int, int, int, int]:
    """One butterfly. Exhaust the full nonempty input space through charge four."""
    points = tuple((x, y) for x, y in product(range(-1, 2), repeat=2))
    routes = [(r, Layer(True, {(0, 0): r})) for r in ROUTES]
    total = low = low_change = changed = 0
    for k, a, b in product((2, 4), points, points):
        w = sq(a) + sq(b)
        if not 0 < k * w <= 4:
            continue
        for q, d in product(CHARGES, range(4)):
            z = rotate((1, 0), q * d)
            chord = (z[0] - 1) ** 2 + z[1] ** 2
            check(chord == (0, 2, 4, 2)[q * d % 4] and 1 - z[0] >= abs(z[1]), "phase gap")
            for r, layer in routes:
                pair = []
                for j in (q * d, 0):
                    out = layer.coin((0, 0), (rotate(a, j), b, ZERO, ZERO))
                    raw = tuple(map(sq, out))
                    u, v = mul(UNITS[j % 4], a)
                    h = u * b[0] + v * b[1]
                    expected = (w + 2 * h, w - 2 * h, 0, 0)
                    check(raw == tuple(expected[i] for i in r), "routed weights")
                    pair.append(raw)
                different = pair[0] != pair[1]
                total += 1
                changed += different
                if k * w <= 2:
                    low += 1
                    low_change += different
    counts = total, low, low_change, changed
    return counts


def full_check() -> tuple[int, ...]:
    """L4. Generate whole sites by Gaussian components, independent of L's pair loop."""
    points = (*UNITS, (1, 1), (1, -1), (-1, 1), (-1, -1), ZERO)
    routes = [(r, Layer(True, {(0, 0): r})) for r in ROUTES]
    total = low = under = en = ws = 0
    for east, north, west, south in product(points, repeat=4):
        coin = east, north, west, south
        w = sum(map(sq, coin))
        if not 1 <= w <= 2:
            continue
        for k, q, a, b in product(range(2, 4 // w + 1, 2), (1, -1), range(4), range(4)):
            kicked = (rotate(east, q * a), north, rotate(west, q * b), south)
            expected: list[int] = []
            reference: list[int] = []
            for z, t, angle in ((east, north, q * a), (west, south, q * b)):
                dot = z[0] * t[0] + z[1] * t[1]
                cross = z[0] * t[1] - z[1] * t[0]
                h = (dot, cross, -dot, -cross)[angle % 4]
                weight = sq(z) + sq(t)
                reference.extend((weight + 2 * dot, weight - 2 * dot))
                expected.extend((weight + 2 * h, weight - 2 * h))
            for r, layer in routes:
                on = tuple(map(sq, layer.coin((0, 0), kicked)))
                off = tuple(map(sq, layer.coin((0, 0), coin)))
                check(off == tuple(reference[j] for j in r), "whole-site control")
                check(on == tuple(expected[j] for j in r), "whole-site weights")
                check(sum(on) == sum(off) and (k // 2) * sum(on) == k * w, "whole-site charge")
                left = on[r.index(0)] != off[r.index(0)]
                right = on[r.index(2)] != off[r.index(2)]
                check(not (left and right) and (left or right) == (on != off), "pair attribution")
                total += 1
                en += left
                ws += right
                if k * w <= 2:
                    low += 1
                    under += on != off
    counts = total, low, under, en, ws
    check(counts == (110592, 12288, 0, 7680, 7680), f"L4 counts {counts}")
    return counts


@dataclass(frozen=True)
class Trial:
    width: int
    height: int
    cells: dict[Site, Coin]
    k: int
    q: int
    layers: tuple[Layer, ...]
    minus: dict[Site, Coin] | None = None

    def start(self) -> Block:
        vacuum = EMState.vacuum(self.width, self.height, RULESET_PLASMA)
        if self.minus is not None:
            check(self.q == 1, "closed sign")
            return ClosedBlock.start(vacuum, self.cells, self.minus, units=self.k)
        return BackreactingBlock.start(vacuum, self.cells, self.q, units=self.k)


def boundary(b: int, d: int, q: int, mode: str) -> Trial:
    check(b in range(4) and d in range(4) and q in CHARGES and mode in MODES, "boundary inputs")
    cells = {}
    for x, y in product(range(4), repeat=2):
        e = ZERO if x % 2 else (1, 0)
        n = ZERO if y % 2 else UNITS[b]
        w = (1, 0) if x % 2 else ZERO
        south = (1, 0) if y % 2 else ZERO
        if x == 1 and d in (1, 2):
            e = (1, 1) if d == 1 else (2, 0)
        if x == 2 and d == 3:
            w = (1, 1)
        cells[x, y] = (e, n, w, south)
    return Trial(4, 4, cells, 0 if mode == "source-off" else 2, 0 if mode == "phase-off" else q, (STREAM, STREAM, MIX))


def stripes(s: int, mode: str, width: int = 1024) -> Trial:
    check(s in (1, 2, 3) and mode in STRIPES and width >= 8, "stripe inputs")
    pos: Coin = ((s, 0), ZERO, ZERO, ZERO)
    neg: Coin = (ZERO, ZERO, (s, 0), ZERO)
    plus = {(x, y): pos for x, y in product(range(2), range(3))}
    minus = {p: neg for p in plus}
    if mode == "negative-probe":
        return Trial(width, 3, minus, 0, -1, (STREAM,) * 3)
    return Trial(
        width,
        3,
        plus,
        0 if mode == "source-off" else 8,
        int(mode != "phase-off"),
        (STREAM, MIX, MIX),
        minus if mode == "closed" else None,
    )


def walks(block: Block) -> tuple[GaugeWalk, ...]:
    return (block.plus, block.minus) if isinstance(block, ClosedBlock) else (block.walk,)


def audit(trial: Trial, t: int, state: Block, parent: Block | None) -> None:
    """Check every edge, including empty ones. Use an independent sender calculation."""
    em = state.em
    check((em.width, em.height, em.tick, em.ruleset) == (trial.width, trial.height, t, RULESET_PLASMA), "box or clock")
    check(state.units == trial.k and not any(map(any, state.gauss_residuals())), "units or Gauss")
    check(not any(any(map(any, g)) for g in (em.pos, em.neg, em.px, em.py)), "non-vacuum")
    check(isinstance(state, ClosedBlock) == (trial.minus is not None), "wrong contract")
    if isinstance(state, ClosedBlock):
        check(state.totals() == state.origin, "closed totals")
    else:
        check(state.scale << state.walk.mixes == trial.k, "scale")
    current: dict[tuple[int, int, int], int] = {}
    ws = walks(state)
    for i, w in enumerate(ws):
        init = trial.minus if i else trial.cells
        if init is None:
            raise InvalidRun("missing species")
        m = 0 if i else sum(layer.mix for layer in trial.layers[:t])
        n0 = sum(sq(z) for c in init.values() for z in c)
        check(
            (w.t, w.mixes, w.charge, w.n0, w.weight()) == (t, m, -1 if i else trial.q, n0, n0 << m),
            "walk header or norm",
        )
        check(w.links == ws[0].links and trial.k % (1 << m) == 0, "connection or scale")
        if parent is None:
            check(w.cells == init and t == 0, "injection")
            continue
        # All registered routes are identity, T=0. Compute sums and differences
        # before the hop, use the oriented edge at its positive tail, then scatter.
        old = walks(parent)[i]
        scale = (-1 if i else 1) * (trial.k >> m)
        for (x, y), coin in old.cells.items():
            for j, z in enumerate(coin):
                if w.mixes != old.mixes:
                    a, b = coin[j & ~1], coin[j | 1]
                    sign = -1 if j % 2 else 1
                    z = a[0] + sign * b[0], a[1] + sign * b[1]
                dx, dy = UNITS[j]
                u, v = (x + dx) % em.width, (y + dy) % em.height
                fx, fy = (x, y) if j < 2 else (u, v)
                orient = 1 if j < 2 else -1
                axis = j % 2
                turn = (w.links.ax, w.links.ay)[axis][fy][fx] * orient * w.charge
                check(w.cells.get((u, v), EMPTY)[j] == mul(z, UNITS[turn % 4]), "arrival")
                key = fx, fy, axis
                current[key] = current.get(key, 0) + orient * scale * sq(z)

    prev = parent.em if parent is not None else None
    a0 = walks(parent)[0].links if parent is not None else None
    a1 = ws[0].links
    for y in range(em.height):
        for x in range(em.width):
            if isinstance(state, BackreactingBlock):
                check(state.background[y][x] == -trial.k * sum(map(sq, trial.cells.get((x, y), EMPTY))), "background")
            ex, ey, bz = em.ex[y][x], em.ey[y][x], em.bz[y][x]
            ax, ay = a1.ax[y][x], a1.ay[y][x]
            if prev is None or a0 is None:
                check((ex, ey, bz, ax, ay) == (0,) * 5, "vacuum injection")
                continue
            ox, oy = prev.ex[y][x], prev.ey[y][x]
            check(ox % 4 == oy % 4 == 0, "domain")
            check((ax, ay) == ((a0.ax[y][x] - ox // 4) % 4, (a0.ay[y][x] - oy // 4) % 4), "link kick")
            curl = prev.ey[y][(x + 1) % em.width] - oy - prev.ex[(y + 1) % em.height][x] + ox
            check(4 * (prev.bz[y][x] - bz) == curl, "Faraday")
            check(ox + bz - em.bz[y - 1][x] - ex == current.get((x, y, 0), 0), "x Ampere")
            check(oy + em.bz[y][x - 1] - bz - ey == current.get((x, y, 1), 0), "y Ampere")


def measure(trial: Trial, roots: bytearray) -> Trace:
    a, b = trial.start(), trial.start()
    history: list[Block] = []
    for t in range(len(trial.layers) + 1):
        if t:
            layer = trial.layers[t - 1]
            a = a.step(layer, STREAM) if isinstance(a, ClosedBlock) else a.step(layer)
            b = b.step(layer, STREAM) if isinstance(b, ClosedBlock) else b.step(layer)
        root = a.state_root()
        check(a == b and len(root) == 32 and root == b.state_root(), f"replay t={t}")
        audit(trial, t, a, history[-1] if history else None)
        roots.extend(root)
        history.append(a)
    return tuple(history)


def detector(trace: Trace) -> tuple[int, int]:
    check(len(trace) == 4, "three hops required")
    w = walks(trace[3])[0]
    return sq(w.cells.get((3, 0), EMPTY)[0]), sq(w.cells.get((2, 1), EMPTY)[1])


def boundary_scan(roots: bytearray) -> tuple[int, ...]:
    changed = [0] * 4
    for b, d, q in product(range(4), range(4), CHARGES):
        seen = []
        for mode in MODES:
            trace = measure(boundary(b, d, q, mode), roots)
            ex1 = 0 if mode == "source-off" else (0, -4, -8, 4)[d]
            check(all(row[1] == ex1 for row in trace[1].em.ex), "boundary source")
            kick = q * d if mode == "full" else 0
            w = walks(trace[2])[0]
            expected = (UNITS[kick % 4], UNITS[b], ZERO, ZERO)
            check(w.cells[TARGET] == expected, f"boundary input {b, d, q, mode}")
            if mode != "source-off":
                check(trace[2].units * w.site_weight(TARGET) == 4, "local boundary")
            c = UNITS[(kick - b) % 4][0]
            obs = detector(trace)
            check(obs == (2 + 2 * c, 2 - 2 * c), f"boundary output {b, d, q, mode}")
            seen.append(obs)
        check(seen[1] == seen[2], "boundary controls")
        changed[q * d % 4] += int(seen[0] != seen[1])
    check(tuple(changed) == (0, 8, 8, 8), f"boundary changes {changed}")
    return tuple(changed)


def verify_alias(low: Trace, high: Trace) -> None:
    check(len(low) == len(high) == 4, "alias length")
    for a, b in zip(low, high, strict=True):
        for u, v in zip(walks(a), walks(b), strict=True):
            check(u.links == v.links and u.cells.keys() == v.cells.keys(), "alias links or support")
            for p, coin in u.cells.items():
                check(v.cells[p] == tuple((3 * x, 3 * y) for x, y in coin), "alias channels")
        for g, h in zip(a.em.grids(), b.em.grids(), strict=True):
            for row, other in zip(g, h, strict=True):
                check([9 * x for x in row] == other, "alias fields")


def stress(roots: bytearray) -> list[str]:
    lines = []
    first: dict[str, Trace] = {}
    for s in (1, 2, 3):
        runs = {mode: measure(stripes(s, mode), roots) for mode in STRIPES}
        r = s * s
        a = runs["full"][0]
        mean = Fraction(a.units * walks(a)[0].n0, a.em.width * a.em.height)
        check(mean == Fraction(r, 64), "mean per sign")
        for paired, probe in zip(runs["closed"], runs["negative-probe"], strict=True):
            minus, free = walks(paired)[1], walks(probe)[0]
            check(
                minus.cells.keys() == free.cells.keys()
                and all(tuple(map(sq, c)) == tuple(map(sq, free.cells[p])) for p, c in minus.cells.items()),
                "negative probe pattern",
            )
        readings = []
        for mode in STRIPES[:-1]:
            trace = runs[mode]
            ex1 = 0 if mode == "source-off" else -8 * r
            check(all(row[1] == ex1 for row in trace[1].em.ex), "stripe source")
            full = mode in ("full", "closed")
            w = walks(trace[2])[0]
            sign = -1 if full and r % 2 else 1
            check(w.cells[TARGET] == ((sign * s, 0), (s, 0), ZERO, ZERO), "stripe input")
            if full:
                check(trace[2].units * w.site_weight(TARGET) == (8 * r) << w.mixes, "stripe charge")
                if s == 1:
                    first[mode] = trace
                if s == 3:
                    verify_alias(first[mode], trace)
            e, n = detector(trace)
            check((e, n) == ((2 + 2 * sign) * r, (2 - 2 * sign) * r), "stripe detector")
            readings.append(f"{e // r},{n // r}")
        lines.append(f"S s={s} mean={mean} local={8 * r} " + " ".join(readings))
    return lines


def report() -> str:
    freeze(REGISTRATION)
    result = local_check()
    original = "PASS" if result == (15360, 6144, 0, 2304) else "FAIL"
    check(result == (15360, 3072, 0, 2304), f"L reproduction {result}")
    total, low, low_change, changed = result
    n4, lo4, below4, en, ws = full_check()
    roots = bytearray()
    counts = boundary_scan(roots)
    check(len(roots) == 192 * 4 * 32, "boundary coverage")
    rows = stress(roots)
    check(len(roots) == 207 * 4 * 32, "history coverage")
    lines = [
        f"XB-2 registration_sha256={DIGEST}",
        f"supplement_sha256={SUP_SHA}",
        f"L total={total} cost_le_2={low} changes_le_2={low_change} changes_at_4={changed} "
        f"registered_cost_le_2=6144 {original}",
        f"L4 total={n4} cost_le_2={lo4} changes_le_2={below4} changes_EN={en} changes_WS={ws} PASS",
        f"B rows=64 changed={sum(counts)} by_turn={','.join(map(str, counts))} controls=PASS",
        "S per-sign mean and local charge, E,N weights/s^2: v02 source-off phase-off v03",
        *rows,
        "S negative-probe=PASS alias_s1_s3=PASS controls=PASS",
        f"histories={len(roots) // 128} advances={3 * (len(roots) // 128)} replay_pairs={len(roots) // 32} audit=PASS",
        f"roots_sha256={hashlib.sha256(roots).hexdigest()}",
        f"original_numerical_gate={original} supplement=PASS reproduction=PASS",
        "dilute_XB_branch=INACCESSIBLE plasma_signature=NOT_TESTED sqrt_n=UNTESTED",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.buffer.write(report().encode("ascii"))
