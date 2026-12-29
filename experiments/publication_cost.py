"""NC-A. Run from the root with PYTHONPATH=src python -m experiments.publication_cost."""

from __future__ import annotations

import platform
import struct
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import median
from time import process_time_ns as cpu

from simtheory import data_availability as da
from simtheory import em_spot as spot
from simtheory import replica_core as rr
from simtheory.challenge_wire import emit
from simtheory.replica_core import require

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-28_publication_REGISTRATION.md"
PIN = "1efd15572616ece5c0dda12c9ad3c71cb7d7b007fa2d67121b4debf2f101b786"
SIDES = (256, 512, 1024)
REPEATS = 9


def profile(world, child, direct):
    """Make join boundaries explicit. Match original lifetime of large temporaries."""
    t0 = cpu()
    child.encode()
    prefix = b"" if direct else struct.pack("<4Q", world.ruleset, world.width, world.height, world.tick)
    rows = da._packed_rows(child, world)
    t1 = cpu()
    if direct:
        coded = b"".join(rows * 2)
        del rows
        writes = len(coded)
    else:
        flat = b"".join(rows)
        del rows
        image = prefix + flat
        del flat
        slab = image[32:]
        del image
        coded = slab * 2
        writes = 3 * len(slab) + len(prefix) + len(coded)
        del slab
    t2 = cpu()
    pub = da.Publication.__new__(da.Publication)
    pub._commit(child, coded)
    wire = pub.offer.encode()
    t3 = cpu()
    return pub, wire, [t1-t0, t2-t1, t3-t2, t3-t0, writes]


def whole(world, child, direct):
    t0 = cpu()
    if direct:
        pub = da.Publication.from_state(child, world)
    else:
        pub = da.Publication(child, rr.snapshot(world)[32:])
    wire = pub.offer.encode()
    return pub, wire, cpu()-t0


def paired(old, new):
    return [Fraction(y, x) for x, y in zip(old, new, strict=True)]


def score(s, stages, totals):
    size = 40*s*s
    require(all(len(v) == REPEATS for v in (*stages, *totals)), "incomplete pairs")
    for arm, dest in zip(stages, (5*size + 32, 2*size), strict=True):
        for pack, copy, hashing, total, writes in arm:
            require(min(pack, copy, hashing) > 0 and pack+copy+hashing == total
                    and writes == dest, "profile accounting")
    require(all(t > 0 for arm in totals for t in arm), "nonpositive time")
    med = [[median(v) for v in zip(*a, strict=True)] for a in stages]
    copy_ratio = median(paired(*[[v[1] for v in a] for a in stages]))
    ratios = paired(*totals)
    limit = Fraction(19, 20) if s == 1024 else Fraction(11, 10)
    gates = [med[0][2] > med[0][0], copy_ratio <= Fraction(3, 4), median(ratios) <= limit]
    emit(kind="score", s=s, stages=stages, totals=totals, medians=med,
         whole_medians=list(map(median, totals)), copy_ratio=str(copy_ratio),
         ratio=str(median(ratios)), gates=gates)
    return all(gates), ratios


def measure(s):
    chain = rr.start("em", s)
    parent = spot.genesis(spot.Tree(chain.world))
    chain.advance()
    world = chain.world
    child = spot.successor(parent, spot.Tree(world))
    truth = rr.snapshot(world)
    ref = da.Publication(child, truth[32:])
    header = ref.offer.encode()
    stages, totals = [[], []], [[], []]
    for method, dest in ((profile, stages), (whole, totals)):
        for r in range(REPEATS):
            for arm in (r % 2, 1-r % 2):
                pub, wire, row = method(world, child, arm)
                require(wire == header and pub.coded == ref.coded and pub.layers == ref.layers,
                        "publication mismatch")
                dest[arm].append(row)
                if method is whole and arm == 1 and r == REPEATS-1:
                    offer = da.decode(parent, wire)
                    lost = frozenset(range(offer.count))
                    query = da.query(offer, 8, sha256(f"NC/light/{s}".encode()).digest())
                    require(da.check(offer, query, pub.light(query, lost)), "backup proof")
                    slab = pub.bulk(da.bulk_query(offer), lost)
                    require(da.pin(offer, slab) == truth, "recovery")
                del pub
    emit(kind="checked", s=s, offer=header.hex(), image_sha=sha256(truth).hexdigest(),
         coded=len(ref.coded), comparisons=4*REPEATS, backup_pin=True)
    return score(s, stages, totals)


def main():
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "NC-A plan mismatch")
    emit(kind="plan", sha=PIN, python=platform.python_version(), host=platform.platform())
    rows = [measure(s) for s in SIDES]
    pooled = median(v for _, values in rows for v in values)
    passed = all(ok for ok, _ in rows) and pooled < 1
    emit(kind="timing", pooled=str(pooled), passed=passed)
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
