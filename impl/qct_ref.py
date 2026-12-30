"""Independent RM-15 observer and classical launch sampler, using public forces.

Only the proposal and diagnostics use floating point. Positions and staggered
momenta are integer triples. Running this module produces a replay TSV, without
reading an expected result until the keys are chosen or comparisons are made.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import combinations, product
from multiprocessing import get_context
from pathlib import Path

from simtheory.contracts import reactive_bend as bend
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import ATCT, TRANSFER

Key = tuple[int, int, int, int]
Edge = tuple[int, int]
IV = tuple[int, int, int]
FV = tuple[float, float, float]
Positions = tuple[IV, ...]
Species = tuple[int, ...]
H, O = bend.H, bend.O
Q, U = bend.Q, bend.U
BOX = 4096 * Q
MASS = bend.MASS
CM = 1.66053906660e-17 / 1.602176634e-19
KB = 1.380649e-23 / 1.602176634e-19
DT = math.sqrt(CM / (1 << 14))
CASES = (((H, H), (O, H)), ((O,), (H, H)), ((H,), (O, O)), ((H,), (H, O, O)), ((O, H), (H, O, O)))
CHANNELS = ((1,), (2,), (3, 7), (4, 5), (6,))
RADII = (40, 27, 29, 45, 56)  # tenths of an angstrom
INNER = (11, 13, 16)
OUTER = (17, 18, 20)
HOLD, WINDOW = 20117, 30175
ORIGIN = (0.0, 0.0, 0.0)


def limit(tenths: int) -> int:
    return (tenths * Q) ** 2 // 100


def dsq(a: IV, b: IV) -> int:
    u, v, w = a[0] - b[0], a[1] - b[1], a[2] - b[2]
    return u * u + v * v + w * w


def impulse(law: int, frame: bend.State) -> bend.Evaluation:
    if law == 6:
        return frame.forces()
    if law == 8:
        return ATCT.forces(frame)
    if law == 9:
        return TRANSFER.forces(frame)
    raise ValueError("law")


def arm(kind: int, rng: random.Random) -> FV:
    r = INNER[kind] / 10 * rng.random() ** (1 / 3)
    z = 2 * rng.random() - 1
    a = math.tau * rng.random()
    rho = r * math.sqrt(1 - z * z)
    return (rho * math.cos(a), rho * math.sin(a), r * z)


def integer(x: FV, unit: float) -> IV:
    return (round(unit * x[0]), round(unit * x[1]), round(unit * x[2]))


def fragment(law: int, sp: Species, kt: float, rng: random.Random) -> tuple[FV, ...]:
    """Uniform arm volumes followed by rejection with actual graph energy."""
    if len(sp) == 1:
        return (ORIGIN,)
    kind = sp[0] + sp[1]
    floor = ((-4.745, -4.622, -5.214) if law == 6 else (-4.479, -4.412, -5.118))[kind]
    if len(sp) == 3:
        floor = -7.40 if law == 6 else -7.23
    for _ in range(1_000_000):
        p = (arm(kind, rng), ORIGIN)
        points: tuple[FV, ...] = p if len(sp) == 2 else (*p, arm(2, rng))
        # Anchor the middle site. In HOO the distal H..O may not bridge.
        x = tuple(integer(v, Q) for v in points)
        if len(sp) == 3 and dsq(x[0], x[2]) <= limit(18):
            continue
        edges = {
            (i, j): (x[i][0] - x[j][0], x[i][1] - x[j][1], x[i][2] - x[j][2])
            for i, j in combinations(range(len(sp)), 2)
            if dsq(x[i], x[j]) <= (2 * Q + 1) ** 2
        }
        if law == 6:
            energy = bend.potential(sp, edges)
        elif law == 8:
            energy = ATCT.potential(sp, edges)
        else:
            energy = TRANSFER.potential(sp, edges)
        delta = energy / U - floor
        if delta < 0:
            raise ArithmeticError(("proposal floor", law, sp, energy / U))
        if rng.random() < math.exp(-delta / kt):
            return points
    raise ArithmeticError("proposal budget exhausted")


def shift(points: tuple[FV, ...], sp: Species, target: FV, scale: float) -> tuple[FV, ...]:
    weights = [MASS[s] for s in sp]
    delta = [scale * target[j] - sum(w * v[j] for w, v in zip(weights, points)) / sum(weights) for j in range(3)]
    return tuple((x + delta[0], y + delta[1], z + delta[2]) for x, y, z in points)


def thermal(sp: Species, kt: float, rng: random.Random) -> tuple[FV, ...]:
    v: list[FV] = []
    for s in sp:
        sigma = math.sqrt(kt * 1024 / (MASS[s] * CM))
        v.append((rng.gauss(0, sigma), rng.gauss(0, sigma), rng.gauss(0, sigma)))
    return tuple(v)


def balance(p: Positions) -> Positions:
    residual = [-sum(v[k] for v in p[:-1]) for k in range(3)]
    return (*p[:-1], (residual[0], residual[1], residual[2]))


@dataclass(frozen=True)
class Launch:
    key: Key
    b: float
    energy: float
    frame: bend.State

    def state_text(self) -> str:
        f = self.frame
        return json.dumps([8, f.box, f.tick, f.species, f.x, f.p], separators=(",", ":"))

    def digest(self) -> str:
        return hashlib.sha256((self.state_text() + "\n").encode("ascii")).hexdigest()


def launch(law: int, case: int, temperature: int, index: int) -> Launch:
    key = (law, case, temperature, index)
    if any(type(k) is not int for k in key) or law not in (6, 8, 9) or not 0 <= case < 5:
        raise ValueError("key")
    if temperature not in (1000, 1500, 2000) or index < 0:
        raise ValueError("temperature or index")
    seed = hashlib.sha256(f"XD1/{case}/{temperature}/{index}".encode()).digest()
    rng = random.Random(int.from_bytes(seed, "big"))
    left, right = CASES[case]
    sp = left + right
    kt = KB * temperature
    radius = RADII[case] / 10
    b = radius * math.sqrt(rng.random())
    phi = math.tau * rng.random()
    e = kt * rng.gammavariate(2.0, 1.0)
    sep = (-math.sqrt(radius**2 - b * b), b * math.cos(phi), b * math.sin(phi))
    ml, mr = sum(MASS[i] for i in left), sum(MASS[i] for i in right)
    mu = ml * mr / ((ml + mr) * 1024)
    rel = (math.sqrt(2 * e / (CM * mu)), 0.0, 0.0)
    a, c = mr / (ml + mr), -ml / (ml + mr)
    p1 = fragment(law, left, kt, rng)
    p2 = fragment(law, right, kt, rng)
    xyz = shift(p1, left, sep, a) + shift(p2, right, sep, c)
    x = tuple((u + BOX // 2, v + BOX // 2, w + BOX // 2) for u, v, w in (integer(row, Q) for row in xyz))
    if any(dsq(x[i], x[j]) <= (2 * Q + 1) ** 2 for i in range(len(left)) for j in range(len(left), len(sp))):
        raise ArithmeticError("interacting launch")
    if len(right) == 3 and dsq(x[-3], x[-1]) <= limit(18):
        raise ArithmeticError("bridged launch")
    v1, v2 = thermal(left, kt, rng), thermal(right, kt, rng)
    vel = shift(v1, left, rel, a) + shift(v2, right, rel, c)
    centered = balance(tuple(integer(v, 16 * MASS[s] * Q * DT) for s, v in zip(sp, vel)))
    j0 = impulse(law, bend.State(BOX, sp, x, centered)).kick
    frame = bend.State(BOX, sp, x, bend.plus(centered, j0, -1))
    if any(frame.momentum()):
        raise ArithmeticError("unbalanced launch")
    return Launch(key, b, e, frame)


@dataclass
class Clock:
    channel: int
    requires: int
    cross: int
    start: int = -1
    best: int = 0
    runs: int = 0


def patterns(case: int) -> Iterable[tuple[int, tuple[Edge, ...], tuple[int, ...]]]:
    """Channel, required edges, first product (the rest are its complement)."""
    if case == 0:  # water may contain any two H
        return [(1, ((2, i), (2, j)), (2, i, j)) for i, j in combinations((0, 1, 3), 2)]
    if case == 1:
        return [(2, ((0, h),), (0, h)) for h in (1, 2)]
    if case == 2:
        return [(3, ((0, o),), (0, o)) for o in (1, 2)] + [(7, ((0, o), (1, 2)), ()) for o in (1, 2)]
    if case == 3:
        return [(4, ((0, o), (1, 5 - o)), (0, o)) for o in (2, 3)] + [(5, ((0, 1), (2, 3)), (0, 1))]
    if case == 4:
        return [(6, ((o, 1), (o, 2), (a, b)), (o, 1, 2)) for o, a, b in ((0, 3, 4), (3, 4, 0), (4, 0, 3))]
    raise ValueError("case")


class Observer:
    """One bit per labelled pair. A clock never changes its partners."""

    def __init__(self, case: int):
        self.case = case
        left, right = CASES[case]
        n = len(left)
        self.sp = left + right
        self.edges = list(combinations(range(len(self.sp)), 2))
        bits = {ij: 1 << k for k, ij in enumerate(self.edges)}
        self.pairs: list[tuple[int, int, int, int, int]] = []
        for (i, j), bit in bits.items():
            kind = self.sp[i] + self.sp[j]
            self.pairs.append((i, j, bit, limit(INNER[kind]), limit(OUTER[kind])))

        def cut(group: Iterable[int]) -> int:
            return sum(bit for (i, j), bit in bits.items() if (i in group) != (j in group))

        self.encounter = cut(range(n))
        self.lmask = sum(bit for (_, j), bit in bits.items() if j < n)
        self.rmask = sum(bit for (i, _), bit in bits.items() if i >= n)
        self.clocks = [
            Clock(ch, sum(bits[min(i, j), max(i, j)] for i, j in req), cut(g)) for ch, req, g in patterns(case)
        ]
        self.bonds = self.seen = self.separated = self.valid = 0
        self.contact = self.close = -1
        self.cutoff = 10 * WINDOW
        ml, mr = sum(MASS[i] for i in left), sum(MASS[i] for i in right)
        self.weights = [MASS[s] * (mr if i < n else -ml) for i, s in enumerate(self.sp)]
        self.shell = (RADII[case] * Q * ml * mr) ** 2 // 100
        self.nleft = n

    def outbound(self, x: Positions, p: Positions) -> bool:
        # Difference of mass centroids times ml*mr. Zero total momentum means
        # its radial velocity has the sign of the dot with left momentum.
        u = v = w = 0
        for m, (a, b, c) in zip(self.weights, x):
            u += m * a
            v += m * b
            w += m * c
        return u * u + v * v + w * w > self.shell and sum(a * u + b * v + c * w for a, b, c in p[: self.nleft]) > 0

    def observe(self, t: int, x: Positions, p: Positions) -> int | None:
        live = self.bonds
        inside = near = inner = 0
        for i, j, bit, lo, hi in self.pairs:
            d = dsq(x[i], x[j])
            if d <= lo:
                inner |= bit
                live |= bit
            elif d > hi:
                live &= ~bit
            if d <= 4 * Q * Q:
                inside |= bit
            if d <= SEPARATION:
                near |= bit
        self.bonds = live
        if self.contact < 0 and inside & self.encounter:
            self.contact = t
            self.cutoff = t + WINDOW
        if self.close < 0 and inner & self.encounter:
            self.close = t
        pending = False
        if self.contact >= 0:
            for c in self.clocks:
                flag = 1 << c.channel
                if live & c.requires != c.requires:
                    c.start = -1
                    continue
                self.seen |= flag
                if inside & c.cross:
                    c.start = -1
                    continue
                if c.start < 0:
                    if t > self.cutoff or near & c.cross:
                        continue
                    c.start = t
                    c.runs += 1
                    self.separated |= flag
                span = t - c.start
                if span > c.best:
                    c.best = span
                if span >= HOLD:
                    self.valid |= flag
                elif not self.valid & flag:
                    pending = True
            if self.valid & ~(1 << 7):
                return 1
        if (
            t
            and not (live & self.encounter)
            and live & self.lmask == self.lmask
            and (live & self.rmask).bit_count() >= len(self.sp) - self.nleft - 1
            and self.outbound(x, p)
        ):
            return 0
        if t >= self.cutoff and not pending:
            return 3 if self.contact < 0 else 2
        return None

    def stats(self) -> tuple[int, ...]:
        best, runs = [0, 0], [0, 0]
        for c in self.clocks:
            n = CHANNELS[self.case].index(c.channel)
            best[n] = max(best[n], c.best)
            runs[n] += c.runs
        return (self.contact, self.close, self.seen, self.separated, self.valid, *best, *runs)


SEPARATION = limit(22)
FIELDS = (
    "law case T index b E ticks status contact close seen separated valid best1 best2 runs1 runs2 common dE"
).split()
EXTRA = ["xd_initial_sha256", "max_abs_dE", "xd_final_sha256"]


def advance(f: bend.State, ev: bend.Evaluation) -> bend.State:
    p = bend.plus(f.p, sub.scale(ev.kick, 2))
    x = sub.wrap(f.x, sub.drift(p, f.species, 8), f.box, 1)
    return bend.State(f.box, f.species, x, p, f.tick + 1)


def trajectory(key: Key) -> list[str]:
    law, case, _, _ = key
    start = launch(*key)
    f = start.frame
    observer = Observer(case)
    initial = maximum = 0
    while True:
        if any(a <= BOX // 4 or a >= 3 * BOX // 4 for v in f.x for a in v) or any(f.momentum()):
            raise ArithmeticError("isolation or momentum")
        ev = impulse(law, f)
        cycle = sub.Subcycle(8, f)
        value = cycle.numerator(ev)
        if not f.tick:
            initial = value
        maximum = max(maximum, abs(value - initial))
        if maximum * 10 > cycle.factor * U:
            raise ArithmeticError(("cross energy", key, f.tick))
        status = observer.observe(f.tick, f.x, f.p)
        if status is not None:
            break
        f = advance(f, ev)
    denom = cycle.factor * U
    end = Launch(key, start.b, start.energy, f)
    return [
        str(x)
        for x in (
            *key,
            start.b,
            start.energy,
            f.tick,
            status,
            *observer.stats(),
            0,
            (value - initial) / denom,
            start.digest(),
            maximum / denom,
            end.digest(),
        )
    ]


PRIMARY = set(product((6, 8, 9), range(5), (1000, 1500, 2000), range(10)))
RAW_SHA = "e6193df49e87b7eb8470d4e89fd6869777464849a24b75e71db7d8e9b5951f4f"
SELECTED_SHA = "d247bf761acd642588895e1564260d53522c4a9662b723750310572c0ee8181a"


def load_rows(path: Path, header: list[str]) -> dict[Key, list[str]]:
    result: dict[Key, list[str]] = {}
    with path.open(encoding="ascii", newline="") as stream:
        rows = csv.reader(stream, delimiter="\t")
        if next(rows) != header:
            raise ValueError("header")
        for row in rows:
            key = (int(row[0]), int(row[1]), int(row[2]), int(row[3]))
            if key in result or len(row) != len(header):
                raise ValueError(("duplicate or malformed row", key))
            result[key] = row
    return result


def select(source: Path) -> dict[Key, list[str]]:
    if hashlib.sha256(source.read_bytes()).hexdigest() != RAW_SHA:
        raise ValueError("wrong primary source")
    rows = load_rows(source, FIELDS)
    extra = {min(k for k, row in rows.items() if int(row[12]) & (1 << ch)) for ch in range(1, 8)}
    keys = sorted(PRIMARY | extra)
    packed = "".join("\t".join(map(str, k)) + "\n" for k in keys)
    if hashlib.sha256(packed.encode()).hexdigest() != SELECTED_SHA:
        raise ValueError("key set")
    return {k: rows[k] for k in keys}


def run(keys: list[Key], target: Path, jobs: int) -> None:
    """Keep complete, disjoint rows on interruption. Never accept other keys."""
    header = FIELDS + EXTRA
    previous = load_rows(target, header) if target.exists() else {}
    if previous.keys() - set(keys):
        raise ValueError("foreign keys")
    todo = sorted(set(keys) - previous.keys(), key=lambda k: (-k[1], k[2], k[3], k[0]))
    if not todo:
        return
    with target.open("a", encoding="ascii", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        if not out.tell():
            writer.writerow(header)
            out.flush()
        with get_context("spawn").Pool(jobs) as pool:
            for n, row in enumerate(pool.imap_unordered(trajectory, todo), len(previous) + 1):
                writer.writerow(row)
                out.flush()
                if n % 10 == 0 or n == len(keys):
                    print("complete", n, "of", len(keys), flush=True)


def decode(case: int, row: list[str]) -> tuple[int, int]:
    """Internal consistency check using reported summary clocks, NOT a replay."""
    mask = sum(1 << ch for ch, best in zip(CHANNELS[case], row[13:15]) if int(best) >= HOLD)
    ticks, contact = int(row[6]), int(row[8])
    if mask & ~(1 << 7):
        return 1, mask
    if contact < 0:
        return (3 if ticks >= 10 * WINDOW else 0), mask
    return (2 if ticks >= contact + WINDOW else 0), mask


def differences(a: list[str], b: list[str]) -> list[str]:
    out: list[str] = []
    for i, name in enumerate(FIELDS):
        cast = float if name in {"b", "E", "dE"} else int
        if cast(a[i]) != cast(b[i]):
            out.append(name)
    return out


def compare(expected: dict[Key, list[str]], actual: dict[Key, list[str]], detail: Path, summary: Path) -> None:
    """Write stable rows, exact comparisons, and scope-specific mismatch counts."""
    if actual.keys() != expected.keys():
        raise ValueError("incomplete or unexpected keys")
    changed: dict[Key, list[str]] = {}
    with detail.open("x", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                *FIELDS,
                *EXTRA,
                "scope",
                *("rm15_" + n for n in FIELDS[4:]),
                "different",
                "decoded_status",
                "decoded_valid",
                "xd_initial_state",
            ]
        )
        for key in sorted(expected):
            a, b = expected[key], actual[key]
            changed[key] = differences(a, b)
            initial = launch(*key)
            if initial.digest() != b[19] or (initial.b, initial.energy) != (float(b[4]), float(b[5])):
                raise ValueError(("inconsistent replay launch", key))
            writer.writerow(
                [
                    *b,
                    "primary" if key in PRIMARY else "extra",
                    *a[4:],
                    ",".join(changed[key]) or "-",
                    *decode(key[1], a),
                    initial.state_text(),
                ]
            )
    groups = [("primary", sorted(PRIMARY)), ("extra", sorted(expected.keys() - PRIMARY)), ("union", sorted(expected))]
    groups += [(f"primary_law{law}", sorted(k for k in PRIMARY if k[0] == law)) for law in (6, 8, 9)]
    groups += [(f"primary_case{case}", sorted(k for k in PRIMARY if k[1] == case)) for case in range(5)]
    with summary.open("x", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["scope", "field", "n", "equal", "different", "rm15_positive", "xd_positive"])
        for scope, keys in groups:
            n = len(keys)
            for name in FIELDS:
                different = sum(name in changed[k] for k in keys)
                writer.writerow([scope, name, n, n - different, different, "-", "-"])
            for label, fields in (("fate", {"status", "valid"}), ("all", set(FIELDS))):
                d = sum(bool(fields.intersection(changed[k])) for k in keys)
                writer.writerow([scope, label, n, n - d, d, "-", "-"])
            dec = sum(decode(k[1], expected[k]) != (int(expected[k][7]), int(expected[k][12])) for k in keys)
            writer.writerow([scope, "rm15_decoding", n, n - dec, dec, "-", "-"])
            writer.writerow([scope, "initial_digest", n, "NA", "NA", "-", "-"])
            for ch in range(1, 8):
                use = [k for k in keys if ch in CHANNELS[k[1]]]
                if not use:
                    continue
                rm = {k for k in use if int(expected[k][12]) & (1 << ch)}
                xd = {k for k in use if int(actual[k][12]) & (1 << ch)}
                d = len(rm ^ xd)
                writer.writerow([scope, f"bit{ch}", len(use), len(use) - d, d, len(rm), len(xd)])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("target", type=Path, help="intermediate replay TSV, resumable for the same implementation")
    cli.add_argument("-j", type=int, default=1)
    cli.add_argument("--report", nargs=2, type=Path, metavar=("DETAIL", "SUMMARY"))
    args = cli.parse_args()
    reference = select(args.source)
    run(list(reference), args.target, args.j)
    if args.report:
        compare(reference, load_rows(args.target, FIELDS + EXTRA), *args.report)
