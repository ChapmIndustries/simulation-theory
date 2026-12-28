"""XB-9e registered single-CPU trial. Run as a module with --sequential."""

from __future__ import annotations

import argparse
import os
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from pathlib import Path

from simtheory import local_radiation as lr

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "runs/2026-12-27_walk_radiate9e_REGISTRATION.md"
PIN = "442b92679931a8fc83e56c80ff528c554d8a0ecc460dd9e7a331bbf0095c802f"
LAW = ROOT / "src/simtheory/contracts/walk_radiate.py"
LAW_PIN = "32b9c7c2db69114eabc5b305f7307f8d954127cb435875df908c4ab9155ce6e9"
CUTS = (22, 30, 38)


def freeze(plan=PLAN):
    lr.require(sha256(plan.read_bytes()).hexdigest() == PIN, "registration drift")
    lr.require(sha256(LAW.read_bytes()).hexdigest() == LAW_PIN, "stencil drift")


def decimal(x):
    return f"{float(x):.12g}"


def flux_checks(q, raw, side, a, b):
    total = sum(side)
    return {
        "sides": len(side) == 4 and min(side) > 0,
        "floor": total > Q(q * q, 1000),
        "raw": raw > 0,
        "halves": a > 0 and b > 0 and lr.close(a, b, Q(1, 25)),
    }


def probe_checks(shapes, delays):
    return {
        **{f"wave {key}": p >= Q(9, 10) for key, p in shapes.items()},
        **{f"delay {key}": d >= Q(17, 20) for key, (d, _) in delays.items()},
        **{f"simultaneous {key}": s <= Q(13, 20) for key, (_, s) in delays.items()},
    }


def measure(w):
    (raw, raw_d), (ac, ac_d) = w.finish()
    q = w.q
    failed, totals = [], {}
    scale = 4 * (lr.UNIT * 4**w.end) ** 2
    for name, book in (("raw", w.raw), ("sub", w.ac)):
        print(
            f"  {name} H0={decimal(Q(book.initial, 4 * lr.UNIT**2))} H240={decimal(Q(book.energy, scale))}"
            f" support={decimal(Q(book.support, scale))}"
        )
    for r in w.cuts:
        side = tuple(map(sum, zip(*ac[r], strict=True)))
        i = totals[r] = sum(side)
        physical = sum(map(sum, raw[r]))
        a, b = (sum(map(sum, rows)) for rows in (ac[r][:40], ac[r][40:]))
        print(
            f"  R={r} raw={decimal(physical)} sub={decimal(i)} I/q^2={decimal(i / q**2)}"
            f" ENWS={' '.join(map(decimal, side))} A={decimal(a)} B={decimal(b)}"
            f" |B-A|={decimal(abs(b - a))} relative={decimal(abs(b - a) / a) if a > 0 else 'NA'}"
        )
        if not w.fixed:
            failed.extend(f"R={r} {key}" for key, ok in flux_checks(q, physical, side, a, b).items() if not ok)
    for a, z in combinations(w.cuts, 2):
        gap = totals[a] - totals[z]
        print(
            f"  R={a}:{z} raw_deltaH={decimal(raw_d[a, z])} sub_deltaH={decimal(ac_d[a, z])}"
            f" sub_gap={decimal(gap)} relative={decimal(abs(gap) / totals[a]) if totals[a] > 0 else 'NA'}"
            " work=0 residual=0"
        )
        if not w.fixed and not lr.close(totals[a], totals[z], Q(1, 40)):
            failed.append(f"gap {a}:{z}")
    if w.fixed:
        lr.require(all(x == 0 for x in totals.values()), "null total")
        print("  STATIONARY every raw and sub side zero throughout PASS")
    else:
        shapes, delays = lr.shape_scores(w.history, w.cuts)
        for key, p in shapes.items():
            print(f"  R={key[0]} {key[1]} purity={decimal(p)}")
        for (a, z, name), (d, s) in delays.items():
            print(f"  R={a}:{z} {name} delayed={decimal(d)} simultaneous={decimal(s)}")
        failed.extend(key for key, ok in probe_checks(shapes, delays).items() if not ok)
    return totals, failed


def sanity(data):
    return [f"scaling q={q} R={r}" for q in (2, 3, 4) for r in CUTS if data[q][r] * 16 != data[4][r] * q**2]


def trial():
    freeze()
    lr.require(len(os.sched_getaffinity(0)) == 1, "pin one CPU with taskset")
    print(f"XB-9e plan={PIN} L=576 max_extent_plus_guard=284 T=240 window=161..240")
    print("one CPU, sequential, integer fields / exact rational gates")
    failed, data = [], {}
    for q, fixed in ((2, False), (3, False), (4, False), (4, True)):
        print(f"q={q} fixed={fixed}", flush=True)
        w = lr.Receiver(q, fixed)
        ledger = sha256()
        for tick in range(1, 241):
            w.step()
            accounts = (tick, w.raw.energy, w.raw.support, w.ac.energy, w.ac.support)
            ledger.update((" ".join(map(str, accounts)) + "\n").encode("ascii"))
            if tick % 60 == 0:
                print(f"  t={tick} integer, guard, sources, field laws, two face and global balances exact", flush=True)
        print(f"  account_sha256={ledger.hexdigest()}")
        totals, misses = measure(w)
        if not fixed:
            data[q] = totals
        failed.extend(f"q={q} {m}" for m in misses)
        del w
    scaling = sanity(data)
    print("q^2 sanity only", "FAIL" if scaling else "PASS")
    failed.extend(scaling)
    for miss in failed:
        print("MISS", miss)
    print("XB-9e", "FAIL" if failed else "PASS", f"misses={len(failed)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sequential", action="store_true", required=True)
    parser.parse_args()
    try:
        trial()
    except Exception:
        print("XB-9e FAIL to qualify: incomplete evidence", flush=True)
        raise


if __name__ == "__main__":
    main()
