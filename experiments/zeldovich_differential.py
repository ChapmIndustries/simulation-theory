"""Compare the corrected Law 15 reference with production.

Run from the repository root with --erratum after building _air.so.
See docs/ARCHIVE.md for the pre-erratum BE driver and mixed streams.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import multiprocessing as mp
import random
import struct
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

from impl import zeldovich_ref as ref
from impl.zeldovich_ref import Q, Species, Vec, Vectors, nearest
from simtheory import zeldovich_core as rm
from simtheory.contracts.reactive_md import nitrogen as prod

ZERO = (0, 0, 0)
SOURCE = Path("runs/2026-12-30_be_paths.tsv")
CB_PATHS = "09a091a3146bb4fba46eab2e61a0c8e61ac982cce686ecc87028ee490b6ef477"
# SHA-256 over repr(g) plus LF from the snapshot generators, including repeats.
RANDOM_INPUTS = "d94c4a62e4bf6f905b2bb19965445aa27de59e7fc8d9db717937d2758e563f5a"
FIXED_INPUTS = "6d78cb3f49d4c37c597c240833a37c29c9927353ddc7a298f2400f8f1a7e2efc"
PINS = {
    Path("impl/zeldovich_ref.py"): "132798901f6e95c85b0dfb00fbaa18a207520258422b538f2e37fbe02aef8be0",
    Path("runs/2026-12-30_be_REGISTRATION.md"): "d2a578f6dec4a4a8fbfc5761daa4a7410e22fc2f582a8df21ef4670875cc8f76",
    Path("runs/2026-12-30_cb_REGISTRATION.md"): "d70403bb8d594bbd7a2b8e1b96461c522ae8f6966e36d6afdbadd4cf5f3e758f",
    Path("runs/2026-12-31_ec_REGISTRATION_ADDENDUM.md"): "8737b749233a2cfb6a9cfd2edf10dc15d3b2e07c8e83289070699bf09c0c02b7",
    SOURCE: "f451f2cd17267046cc4e69d61bc09a8c80dbcc5540e42c28cfa55d0f5b7dc516",
}


def verify_inputs() -> None:
    rm.check_pin()
    for path, expected in PINS.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"wrong input {path}")
    if (rm.COUNTS, rm.PROPOSAL, rm.LIMIT, rm.WAIT) != ({6: 90000, 7: 30000}, {6: 10500, 7: 2500}, 30175, 20117):
        raise ValueError("wrong RM-23 schedule")
    for k in range(6):
        if ref.knots(k) != prod.table(k):
            raise ValueError(f"knots {k}")
    print("pins and knots OK", sum(len(ref.knots(k)) for k in range(6)), flush=True)


def balanced(p: Vectors) -> bool:
    return all(sum(axis) == 0 for axis in zip(*p, strict=True))


def packet(f: ref.Frame | prod.Frame) -> bytes:
    sp = f.s if isinstance(f, ref.Frame) else f.species
    return struct.pack("<QQ3B18q", f.box, f.tick, *sp, *f.x[0], *f.x[1], *f.x[2], *f.p[0], *f.p[1], *f.p[2])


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


def production(g: Geometry) -> tuple[int, Vectors]:
    f = prod.Frame(g.box, g.s, g.x, (ZERO,) * len(g.s)).forces()
    return f.potential, f.kick


def geometries(name: str, cases: Iterator[Geometry], size: int, expected: str) -> bool:
    """Check input order separately from direct energy and kick comparisons."""
    digest = hashlib.sha256()
    count = five = bad_v = bad_j = unbalanced = 0
    for g in cases:
        count += 1
        five += len(g.s) == 5
        digest.update(f"{g!r}\n".encode("ascii"))
        v, j = ref.evaluate(g.box, g.s, g.x)
        w, b = production(g)
        if (v, j) != (w, b) and not (bad_v or bad_j):
            print("first difference", g, w, b, v, j)
        bad_v += v != w
        bad_j += j != b
        unbalanced += not (balanced(j) and balanced(b))
    print(name, count, "five", five, "J", bad_j, "V", bad_v, "momentum", unbalanced)
    print("inputs SHA-256", digest.hexdigest(), flush=True)
    return count == size and digest.hexdigest() == expected and not (bad_j or bad_v or unbalanced)


class Comparison(NamedTuple):
    case: int
    launch_index: int
    stop: int
    first: int
    bad_j: int
    bad_v: int
    bad_frame: int
    bad_p: int
    bad_cross: int
    bad_native: int
    bad_history: int
    prod_sha: str
    amended_sha: str

    @property
    def differs(self) -> bool:
        return any(self[4:11])


def amended_path(row: dict[str, str]) -> Comparison:
    """Use the archived horizon even if the new observer would stop elsewhere."""
    case, index = int(row["case"]), int(row["index"])
    record = tuple(int(row[k]) for k in ("ticks", "fate", "contact", "seen", "opened", "pair"))
    stop = record[0]
    live = rm.launch(case, index)[0]
    obs, end = rm.native(case, live)
    other = ref.Frame(live.box, live.species, live.x, live.p, live.tick)
    h1, h2 = hashlib.sha256(), hashlib.sha256()
    first = -1
    bad_j = bad_v = bad_frame = bad_p = bad_cross = 0
    for t in range(stop + 1):
        if t:
            other, live = other.step(), live.step()
        h1.update(packet(live))
        h2.update(packet(other))
        f = live.forces()
        v, j = ref.evaluate(other.box, other.s, other.x)
        bad_j += j != f.kick
        bad_v += v != f.potential
        bad_frame += (other.box, other.s, other.tick, other.x, other.p) != (
            live.box,
            live.species,
            live.tick,
            live.x,
            live.p,
        )
        bad_p += not (balanced(other.p) and balanced(live.p) and balanced(j) and balanced(f.kick))
        if t in (0, stop):
            bad_cross += other.cross() != live.energy()
        if first < 0 and (bad_j or bad_v or bad_frame or bad_p or bad_cross):
            first = t
    return Comparison(
        case,
        index,
        stop,
        first,
        bad_j,
        bad_v,
        bad_frame,
        bad_p,
        bad_cross,
        int(obs != record or end != live),
        int(h1.hexdigest() != row["prod_sha"]),
        h1.hexdigest(),
        h2.hexdigest(),
    )


def erratum(path: Path, workers: int) -> None:
    """Replay the CB gate with the original path schedule and the relocated oracle."""
    verify_inputs()
    with SOURCE.open(encoding="ascii", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    keys = [(case, stride * i) for case, stride in ((6, 1500), (7, 500)) for i in range(60)]
    if [(int(r["case"]), int(r["index"])) for r in rows] != keys:
        raise ValueError("BE path schedule")
    ok_random = geometries("random", random_cases(), 8192, RANDOM_INPUTS)
    ok_fixed = geometries("fixtures", fixed_cases(), 173, FIXED_INPUTS)
    with mp.get_context("spawn").Pool(workers) as pool:
        results = list(pool.imap(amended_path, rows))
    if [(r.case, r.launch_index) for r in results] != keys:
        raise ValueError("incomplete replay")
    with path.open("x", encoding="ascii", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(Comparison._fields)
        writer.writerows(results)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print("CB paths SHA-256", digest)
    for case in (6, 7):
        selected = [r for r in results if r.case == case]
        print(
            "case",
            case,
            "paths",
            len(selected),
            "frames",
            sum(r.stop + 1 for r in selected),
            "different paths",
            sum(r.differs for r in selected),
        )
        print({field: sum(getattr(r, field) for r in selected) for field in Comparison._fields[4:11]})
    if not (ok_random and ok_fixed) or any(r.differs for r in results) or digest != CB_PATHS:
        raise ArithmeticError("CB FAIL")
    print("CB PASS")


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("--erratum", type=Path, required=True, help="run the full CB comparison into a new TSV")
    arg.add_argument("--workers", type=int, default=8)
    args = arg.parse_args()
    erratum(args.erratum, args.workers)
