"""BE. Run from repo root after building RM-23's _air.so.

Only impl.zeldovich_ref was frozen blind. This driver knows production.
It never changes the oracle. Staged rounding is an explicit diagnostic.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import multiprocessing as mp
import random
import struct
from collections import Counter
from collections.abc import Iterator
from fractions import Fraction
from itertools import combinations, product
from math import isqrt
from pathlib import Path
from typing import NamedTuple

from impl import zeldovich_ref as ref
from impl.zeldovich_ref import F, Q, Species, Vec, Vectors, nearest
from simtheory import zeldovich_core as rm
from simtheory.contracts.reactive_md import nitrogen as prod

ZERO = (0, 0, 0)
PIN = "8f56c7796bea7c03bd81374696a448217a00e0764aca665b8de4a50de065d34d"
REG = "d2a578f6dec4a4a8fbfc5761daa4a7410e22fc2f582a8df21ef4670875cc8f76"
SLOPE, DOUBLE, HALO = 1, 2, 4
ALL = SLOPE | DOUBLE | HALO


def verify_inputs() -> None:
    rm.check_pin()
    for filename, expected in (("impl/zeldovich_ref.py", PIN), ("runs/2026-12-30_be_REGISTRATION.md", REG)):
        if hashlib.sha256(Path(filename).read_bytes()).hexdigest() != expected:
            raise ValueError(filename)
    if (rm.COUNTS, rm.PROPOSAL, rm.LIMIT, rm.WAIT) != ({6: 90000, 7: 30000}, {6: 10500, 7: 2500}, 30175, 20117):
        raise ValueError("wrong RM-23 schedule")
    for k in range(6):
        if ref.knots(k) != prod.table(k):
            raise ValueError(f"knots {k}")
    print("pins and knots OK", sum(len(ref.knots(k)) for k in range(6)), flush=True)


def staged_step(f: ref.Frame) -> ref.Frame:
    """Post-read triad interpretation: round the radial product before projection."""
    if len(f.s) != 3:
        raise ValueError("only triads")
    pairs = ref._edges(f.box, f.s, f.x, [0, 1, 2])
    norm = isqrt(sum(e.sample.att**2 for e in pairs))
    p = [list(row) for row in f.p]
    for i, j, d, r, y in pairs:
        if r:
            b = nearest(F * y.att, norm) if norm else 0
            slope = 200 * y.dr - nearest(200 * y.da * b, F)
            for k in range(3):
                dp = 2 * nearest(-d[k] * slope, 4096 * r)
                p[i][k] += dp
                p[j][k] -= dp
    after = tuple((a, b, c) for a, b, c in p)
    return ref.Frame(f.box, f.s, ref._drift(f.box, f.s, f.x, after, 1), after, f.tick + 1)


def staged_energy(f: ref.Frame) -> Fraction:
    after = staged_step(f)
    v = ref.evaluate(f.box, f.s, f.x)[0]
    k = sum(
        Fraction(sum(u * v for u, v in zip(p, q, strict=True)), 1024 * ref.MASS[a])
        for p, q, a in zip(f.p, after.p, f.s, strict=True)
    )
    return Fraction(v + k, 1 << 59)


def same(x: ref.Frame, y: prod.Frame) -> bool:
    return x.x == y.x and x.p == y.p and x.tick == y.tick and x.s == y.species and x.box == y.box


def balanced(p: Vectors) -> bool:
    return all(sum(axis) == 0 for axis in zip(*p, strict=True))


def packet(f: ref.Frame | prod.Frame) -> bytes:
    sp = f.s if isinstance(f, ref.Frame) else f.species
    return struct.pack("<QQ3B18q", f.box, f.tick, *sp, *f.x[0], *f.x[1], *f.x[2], *f.p[0], *f.p[1], *f.p[2])


class Result(NamedTuple):
    case: int
    launch_index: int
    ticks: int
    fate: int
    contact: int
    seen: int
    opened: int
    pair: int
    first: int
    bad_frames: int
    bad_cross: int
    momentum_errors: int
    staged_bad: int
    staged_cross: int
    native_bad: int
    first_dp: str
    prod_sha: str
    blind_sha: str


def replay(key: tuple[int, int]) -> Result:
    c, index = key
    py = rm.launch(c, index)[0]
    if py.tick or py.box != 4096 * Q or py.species != ((1, 2, 2) if c == 6 else (2, 1, 1)):
        raise ValueError("launch")
    obs, end = rm.native(c, py)
    stop, fate, contact, seen, opened, pair = obs
    # Three other paths evolve freely. Never copy a later production state.
    native = py
    blind = staged = ref.Frame(py.box, py.species, py.x, py.p, py.tick)
    h1, h2 = hashlib.sha256(), hashlib.sha256()
    first = -1
    dp = "-"
    bad = cross = momentum = rounded = rounded_cross = cpp = 0
    for t in range(stop + 1):
        if t:
            py = py.step()
            native = rm.native(c, native, 1)[1]
            blind = blind.step()
            staged = staged_step(staged)
        h1.update(packet(py))
        h2.update(packet(blind))
        if not same(blind, py):
            bad += 1
            if first < 0:
                first = t
                dp = ",".join(
                    str(u - v)
                    for row, other in zip(blind.p, py.p, strict=True)
                    for u, v in zip(row, other, strict=True)
                )
        rounded += not same(staged, py)
        cpp += native != py
        momentum += not (balanced(blind.p) and balanced(staged.p) and balanced(py.p) and balanced(native.p))
        if t in (0, stop):
            e = py.energy()
            cross += blind.cross() != e
            rounded_cross += staged_energy(staged) != e
    if py != end or native != end:
        raise ArithmeticError(("observer endpoint", key, obs))
    return Result(
        c,
        index,
        stop,
        fate,
        contact,
        seen,
        opened,
        pair,
        first,
        bad,
        cross,
        momentum,
        rounded,
        rounded_cross,
        cpp,
        dp,
        h1.hexdigest(),
        h2.hexdigest(),
    )


def paths(path: Path, workers: int) -> None:
    keys = [(c, j * n // 60) for c, n in ((6, 90000), (7, 30000)) for j in range(60)]
    results: list[Result] = []
    with mp.get_context("fork").Pool(workers) as pool:
        for row in pool.imap_unordered(replay, keys):
            results.append(row)
            if len(results) % 10 == 0:
                print("complete", len(results), "frames", sum(r.ticks + 1 for r in results), flush=True)
    results.sort()
    assert [(r.case, r.launch_index) for r in results] == keys
    with path.open("x", encoding="ascii", newline="") as out:
        w = csv.writer(out, delimiter="\t", lineterminator="\n")
        w.writerow(("case", "index", *Result._fields[2:]))
        w.writerows(results)
    print("tsv", hashlib.sha256(path.read_bytes()).hexdigest())
    for c in (6, 7):
        rows = [r for r in results if r.case == c]
        print(
            "case",
            c,
            "frames",
            sum(r.ticks + 1 for r in rows),
            "fates",
            sorted(Counter(r.fate for r in rows).items()),
            "bad_paths",
            sum(r.first >= 0 for r in rows),
            "ticks",
            min(r.ticks for r in rows),
            max(r.ticks for r in rows),
        )
        for name in Result._fields[9:15]:
            print(name, sum(getattr(r, name) for r in rows))
        print("first example", next((r for r in rows if r.first >= 0), None))
    if any(r.momentum_errors or r.staged_bad or r.staged_cross or r.native_bad for r in results):
        raise ArithmeticError("unexplained mismatch")
    print("FROZEN PATH GATE", "FAIL" if any(r.bad_frames or r.bad_cross for r in results) else "PASS")


class Geometry(NamedTuple):
    label: str
    box: int
    s: Species
    x: Vectors


def random_cases() -> Iterator[Geometry]:
    rng = random.Random(23020261230)
    for i in range(8192):
        n = 5 if i % 3 == 0 else rng.randint(3, 8)
        atoms = [0, 1, 2] + [rng.randrange(3) for _ in range(n - 3)]
        rng.shuffle(atoms)
        box = (7, 14, 21, 28, 35, 70, 4096)[i % 7] * Q
        center = 0 if (i // 7) % 2 else box // 2
        span = (Q // 2, Q, 3 * Q // 2, 2 * Q)[i % 4]
        points: list[Vec] = []
        for k in range(n):
            cx = center + (box // 2 if i % 13 == 0 and k >= 3 else 0)
            points.append(
                (
                    (cx + rng.randint(-span, span)) % box,
                    (center + rng.randint(-span, span)) % box,
                    (center + rng.randint(-span, span)) % box,
                )
            )
        yield Geometry(f"random-{i}", box, tuple(atoms), tuple(points))


def chain() -> Geometry:
    xx = tuple((nearest(v * Q, 100) % (70 * Q), 0, 0) for v in (-123, 0, 119, 283, 388))
    return Geometry("seam", 70 * Q, (2, 1, 2, 2, 0), xx)


def fixed_cases() -> Iterator[Geometry]:
    f = chain()
    yield f
    yield Geometry("reverse", f.box, f.s[::-1], f.x[::-1])
    yield Geometry("extra", f.box, (*f.s, 2), (*f.x, (26 * Q, 0, 0)))
    for j in (3, 4):
        points = list(f.x)
        points[j] = (points[j][0] + Q // 16, 0, 0)
        yield Geometry(f"move-{j}", f.box, f.s, tuple(points))
    for box in (7 * Q, 14 * Q, 21 * Q, 28 * Q, 70 * Q, 4096 * Q):
        for name, coords in (
            ("star", ((0, 0, 0), (15, 0, 0), (-15, 0, 0), (0, 15, 0), (0, 0, -15))),
            ("bent", ((0, 0, 0), (12, 0, 0), (23, 7, 0), (38, 4, 4), (42, 12, 12))),
            ("collapse", ((0, 0, 0),) * 5),
            ("twin", ((0, 0, 0), (0, 0, 0), (11, 0, 0), (0, 11, 0), (0, 0, 12))),
            ("two", ((0, 0, 0), (11, 0, 0), (31, 31, 31), (43, 31, 31), (31, 43, 31))),
        ):
            x = tuple(
                (nearest(a * Q, 10) % box, nearest(b * Q, 10) % box, nearest(c * Q, 10) % box) for a, b, c in coords
            )
            yield Geometry(f"{name}-{box // Q}", box, (2, 0, 1, 2, 1), x)
    for k, (i, j) in enumerate(ref._PAIRS):
        for knot in (0, 1, 200, *ref._DATA[k][3:], 400):
            for dx in (-1, 0, 1, 2):
                r = knot * Q // 200 + dx
                if r < 0:
                    continue
                yield Geometry(f"k{k}-{knot}-{dx}", 7 * Q, (i, j), (ZERO, (r, 0, 0)))


def halos(g: Geometry) -> Iterator[tuple[set[int], list[int]]]:
    side = g.box // (7 * Q)
    cells: dict[Vec, list[int]] = {}
    for i, (x, y, z) in enumerate(g.x):
        cells.setdefault((x * side // g.box, y * side // g.box, z * side // g.box), []).append(i)
    for (x, y, z), ids in cells.items():
        cover = {((x + a) % side, (y + b) % side, (z + c) % side) for a, b, c in product((-1, 0, 1), repeat=3)}
        yield set(ids), sorted(j for cell in cover for j in cells.get(cell, ()))


def diagnostic(g: Geometry, mode: int) -> Vectors:
    """Counterfactuals. Bit 0 rounds dA*B, 1 doubles after rounding, 2 keeps null halo edges."""
    impulse = [[0, 0, 0] for _ in g.s]
    for owners, ids in halos(g):
        edges: list[ref._Edge] = []
        for i, j in combinations(ids, 2):
            delta = ref.image(g.x[i], g.x[j], g.box)
            d2 = sum(v * v for v in delta)
            r = isqrt(d2)
            k = ref.kind(g.s[i], g.s[j])
            include = d2 <= (2 * Q + 1) ** 2 if mode & HALO else 200 * r < ref._DATA[k][4] * Q
            if include:
                edges.append(ref._Edge(i, j, delta, r, ref.radial(k, r)))
        # Build the line graph directly, with no calls to production.
        ends = [{e.i, e.j} for e in edges]
        groups = [[h for h, pair in enumerate(ends) if pair & e] for e in ends]
        z = [sum(edges[h].sample.att ** 2 for h in group) for group in groups]
        for p, (i, j, d, r, y) in enumerate(edges):
            if not r or not owners.intersection((i, j)):
                continue
            b = 0
            if y.att:
                a = F * y.att
                b = nearest(a, isqrt(z[p]))
                if any(z[h] != z[p] for h in groups[p]):
                    head = 2 * b if mode & DOUBLE else nearest(2 * a, isqrt(z[p]))
                    b = head - sum(nearest(a * edges[h].sample.att ** 2, isqrt(z[h]) * z[h]) for h in groups[p])
            grad = 200 * y.da * b
            if mode & SLOPE:
                grad = nearest(grad, F) * F
            for k in range(3):
                push = nearest((grad - 200 * y.dr * F) * d[k], 4096 * F * r)
                if i in owners:
                    impulse[i][k] += push
                if j in owners:
                    impulse[j][k] -= push
    return tuple((x, y, zv) for x, y, zv in impulse)


def production(g: Geometry) -> tuple[int, Vectors]:
    f = prod.Frame(g.box, g.s, g.x, (ZERO,) * len(g.s)).forces()
    return f.potential, f.kick


def geometries() -> None:
    for label, cases in (("random", random_cases()), ("fixtures", fixed_cases())):
        stats: Counter[str] = Counter()
        masks: Counter[str] = Counter()
        seen: set[str] = set()
        digest = hashlib.sha256()
        for g in cases:
            stats["count"] += 1
            stats["five"] += len(g.s) == 5
            v, a = ref.evaluate(g.box, g.s, g.x)
            w, b = production(g)
            staged = diagnostic(g, ALL)
            digest.update(f"{g!r}|{v}|{a}|{w}|{b}|{staged}\n".encode("ascii"))
            stats["energy"] += v != w
            stats["kick"] += a != b
            stats["momentum"] += not (balanced(a) and balanced(b) and balanced(staged))
            stats["staged"] += staged != b
            if a != b or v != w or staged != b:
                assert diagnostic(g, 0) == a
                modes = [diagnostic(g, m) for m in range(8)]
                pattern = "".join("P" if x == b else "F" if x == a else "X" for x in modes)
                masks[pattern] += 1
                delta = [abs(p - q) for u, t in zip(a, b, strict=True) for p, q in zip(u, t, strict=True)]
                stats["components"] += sum(d != 0 for d in delta)
                stats["max_abs"] = max(stats["max_abs"], max(delta))
                if pattern not in seen:
                    print("mode 0..7", pattern, g, "V", v, w, "J", a, b)
                    seen.add(pattern)
        print(label, dict(stats), dict(masks), digest.hexdigest(), flush=True)
        print("FROZEN GEOMETRY GATE", "FAIL" if stats["energy"] or stats["kick"] else "PASS")
        if stats["staged"] or stats["momentum"] or stats["energy"]:
            raise ArithmeticError("unexplained geometry mismatch")
    first = list(fixed_cases())[:5]
    for reference in (False, True):
        vals = [ref.evaluate(g.box, g.s, g.x) if reference else production(g) for g in first]
        (v, j), rev, far, m3, m4 = vals
        assert rev == (v, j[::-1]) and far == (v, (*j, ZERO))
        assert j[0] != m3[1][0] and j[0] == m4[1][0]
        print("chain", "frozen" if reference else "production", v, j, "J0 moved sites 3 / 4", m3[1][0], m4[1][0])


class Clock:
    """Secondary observer, one instance per freely evolving frozen triad."""

    def __init__(self, case: int) -> None:
        self.limits = (150 * Q, 150 * Q, (145 if case == 6 else 160) * Q)
        self.links: set[int] = set()
        self.contact = -1
        self.window: tuple[int, int] | None = None
        self.opened = self.seen = 0
        self.pair = 0

    def outcome(self, u: ref.Frame) -> int | None:
        # The 4096 Å triads must stay within the central half box.
        if not all(1024 * Q <= v < 3072 * Q for p in u.x for v in p):
            raise ArithmeticError("observer outside central box")
        t = u.tick
        d = [(x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2 for (x, y, z), (a, b, c) in combinations(u.x, 2)]
        cut = 4 * Q**2
        if self.contact < 0 and min(d[:2]) <= cut:
            self.contact = t
        for e in range(3):
            if 10000 * d[e] < self.limits[e] ** 2:
                self.links.add(e)
            elif d[e] >= cut:
                self.links.discard(e)
        if self.contact >= 0:
            self.pair = 1 if self.links == {0} else 2 if self.links == {1} else 0
            if self.pair:
                self.seen = 1
            close = min(d[2 - self.pair], d[2])
            time_left = self.contact + 30175 - t
            if not self.pair or close <= cut or (self.window and self.window[0] != self.pair):
                self.window = None
            if self.pair and self.window is None and time_left >= 0 and 25 * close > 121 * Q**2:
                self.window = (self.pair, t)
                self.opened = 1
            if self.window is not None and t - self.window[1] >= 20117:
                return 1
            if self.window is None and time_left <= 0:
                return 2
        if self.links == {2}:
            twice = [2 * a - b - c for a, b, c in zip(*u.x, strict=True)]
            if sum(z * z for z in twice) > 36 * Q**2 and sum(z * p for z, p in zip(twice, u.p[0], strict=True)) > 0:
                return 0
        if self.contact < 0 and t >= 301750:
            return 3
        return None


def classify(key: tuple[int, int]) -> tuple[int, int, tuple[int, ...], tuple[int, ...], str]:
    c, i = key
    launch = rm.launch(c, i)[0]
    target = rm.native(c, launch)[0]
    f = ref.Frame(launch.box, launch.species, launch.x, launch.p)
    clock = Clock(c)
    result: tuple[int, ...] = ()
    digest = hashlib.sha256()
    while True:
        if f.tick <= target[0]:
            digest.update(packet(f))
        if not result:
            fate = clock.outcome(f)
            if fate is not None:
                result = (f.tick, fate, clock.contact, clock.seen, clock.opened, clock.pair)
        if result and f.tick >= target[0]:
            return c, i, target, result, digest.hexdigest()
        f = f.step()


def observe(path: Path, workers: int) -> None:
    """Descriptive check only. Classify the frozen trajectories on their own clock."""
    keys = [(c, j * n // 60) for c, n in ((6, 90000), (7, 30000)) for j in range(60)]
    with mp.get_context("fork").Pool(workers) as pool:
        data = sorted(pool.imap_unordered(classify, keys))
    assert [(c, i) for c, i, _, _, _ in data] == keys
    with path.open("x", encoding="ascii", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        names = ("ticks", "fate", "contact", "seen", "opened", "pair")
        w.writerow(["case", "index", *names, *("blind_" + n for n in names), "blind_sha"])
        for c, i, expected, other, sha in data:
            w.writerow((c, i, *expected, *other, sha))
            if expected != other:
                print("observer difference", c, i, expected, other)
    print(
        "observer",
        len(data),
        "differing rows",
        sum(a != b for _, _, a, b, _ in data),
        "differing fates",
        sum(a[1] != b[1] for _, _, a, b, _ in data),
        hashlib.sha256(path.read_bytes()).hexdigest(),
    )


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    task = arg.add_mutually_exclusive_group()
    task.add_argument("--paths", type=Path)
    task.add_argument("--observe", type=Path)
    arg.add_argument("--workers", type=int, default=8)
    args = arg.parse_args()
    verify_inputs()
    if args.paths:
        paths(args.paths, args.workers)
    elif args.observe:
        observe(args.observe, args.workers)
    else:
        geometries()
