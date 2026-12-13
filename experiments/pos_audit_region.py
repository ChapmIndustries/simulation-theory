"""Audit cost at the production region size (roadmap Phase 3, exit test 4; white paper 6.2 and 8).

Exit test 4 reads: "Measured spot-audit cost follows 6k/n of a region's tie hashes and is under 1%
for the chosen region size (at least ~38,400 cells for k = 64) ...; total overhead including
duplicates is measured and reported", and was marked "formula met in simulation; the under-1%
region size is not yet run". The pilot (``experiments/pos_audit.py``) ran regions of 1,024 cells,
where spot audits cost 37.5%. This experiment runs the size the roadmap names.

What is new against the pilot, so that the number is measured and not only the pilot's counter:

* every hash is COUNTED WHERE IT HAPPENS (the two hash functions are wrapped), not tallied by hand;
* the worker is an independent region worker written here: it reads only its region and the
  one-cell halo it needs, and is not handed the answer;
* both the plain worker (one tie hash per source cell) and the lazy worker (a tie hash only for
  the head-on pair states, ``runs/2026-12-12_lazy_tiebits.md``) are measured, each against an
  auditor that works the same way;
* Merkle and selection hashes are counted as well as tie hashes, and wall-clock time is reported;
* the price of the larger region (weaker spot audits against a sparse cheat) is measured too.

Bench: FHP-I, density 1/4, k = 64 spot audits per region, parent state = tick 5 of a fresh chain.
Box A is 400 x 400 with square regions of side 50, 100, 200 and 400 (n = 2,500, 10,000, 40,000,
160,000 cells; 64, 16, 4, 1 regions). Box B is 480 x 480 with regions of side 240 (n = 57,600).

KNOWN BEFORE REGISTRATION. Arithmetic only, plus one quick-mode run of this file on a 48 x 48 box
(regions of side 8 to 48, 2 timing repeats, 40 and 50 beacons) to see that it runs. Seen there:
the time ratio was about 0.76 of the tie-hash ratio at 2,304 cells per region (12.7% against
16.7%); the selection shuffle allocates a list of n indices per region, so its time grows with
n while the rest of the audit does not, and where that puts side 200 is not known; 29 of 450
region draws were duplicated where 45 were expected (two-sided p = 0.009), which E8 now tests
on 8,000 draws. No region larger than 2,304 cells was run before this file was committed.
The sources of a t x t region are the region grown by one cell less two corners, (t + 2)^2 - 2
cells, or the whole box when the region is the box: 2,702; 10,402; 40,802; 160,000; 58,562.
A Merkle tree over n leaves costs the worker 2n hashes. An audited cell costs the auditor 6 tie
hashes, one selection hash, one leaf hash, one root hash and at most ceil(log2 n) path hashes.

PREDICTIONS, REGISTERED BEFORE THE RUN (this file is committed and pushed before its first full run)

E1  EXACT WORKERS. For every region of every size, the plain and the lazy region worker both
    return exactly the reference next state of their cells, and their Merkle root equals the
    committed root in ``simtheory.pos``. Tie hashes actually executed by the plain worker:
    exactly 2,702; 10,402; 40,802; 160,000; 58,562 per region.
E2  EXACT AUDITOR. Tie hashes actually executed by the spot auditor: exactly 6 x 64 = 384 per
    region at every size, equal to the pilot's hand counter; every other hash the auditor
    executes equals ``pos.Cost.hashes`` exactly.
E3  THE EXIT TEST. Auditor tie hashes over worker tie hashes: 14.21%, 3.69%, 0.941%, 0.240% at
    sides 50, 100, 200, 400 and 0.656% at side 240 (each exact to the digits shown). Under 1%
    from 40,000 cells per region up; not under 1% below.
E4  THE SAME WITH LAZY TIE BITS. At side 200 the lazy worker hashes between 5.6% and 6.3% of its
    source cells (theory 3 d^2 (1 - d)^4 = 5.93%). Over 400 beacons the mean number of tie
    hashes of a lazy auditor (all four regions) has a 95% interval that contains its exact
    expectation computed from the state, and the ratio of that mean to the lazy workers' count
    has its whole 95% interval under 1%.
E5  ALL HASHES, NOT ONLY TIE HASHES. Counting every hash (tie, Merkle, selection), the auditor
    costs between 1.11% and 1.33% of the plain worker at side 200: NOT under 1%. It is under
    1% at side 240 (at most 0.93%) and at side 400 (at most 0.37%). So the roadmap's region
    size holds for tie hashes only; with commitments counted the 1% size is about 57,600 cells.
E6  WALL CLOCK (machine dependent; median of 5; pure-Python reference code on both sides).
    Auditor time over worker time is above 1% at sides 50 and 100, below 2% at sides 200 and
    240, and below 1% at side 400. Which side of 1% it falls at 200 and 240 is not predicted.
E7  WHAT THE LARGER REGION COSTS IN DETECTION. Side 200, d = 10% duplicates, 2,000 beacons per
    row, cheater in region 0. Catch counts agree with Binomial(2000, closed form), the closed
    form being ``pos.p_tick`` with the measured number of wrong cells: single wrong cell
    0.1014 (it was 0.1562 at 1,024 cells: sparse cheats are now caught by duplicates almost
    alone); 1% of cells flipped about 0.527; tie hash skipped above 0.999.
E8  TOTAL OVERHEAD WITH DUPLICATES. Over the same 8,000 region draws the number of duplicated
    regions agrees with Binomial(8000, 0.1); total audit tie hashes (duplicates charged
    n = 40,000 each, as in the pilot) over plain worker tie hashes is then
    (0.1 x 40,000 + 384) / 40,802 = 10.74% in expectation, and the measured value is reported.

PASS RULE. Rows stated as exact must be exact. E7 (three rows) and E8 are judged by an exact
two-sided binomial test at 0.05 / 4 = 0.0125 each (family-wise 5%). E4 uses z = 1.96. E6 is
judged as stated and labelled machine dependent. A failed row is reported as failed.

NOT TESTED HERE: cone-mode claims, real machines, an auditor that shares tie bits between
audited cells (none do here: 384 separate hashes), ruleset 2.

Usage: python experiments/pos_audit_region.py [--quick] [--write]
       python experiments/pos_audit_region.py --shuffle     (follow-up below, a few seconds)

FOLLOW-UP, NOT REGISTERED (added after the run and after Grok's review of pull request 44, which
asked for "an explicit bound on selection-shuffle cost"). ``sparse_pick`` returns exactly what
``pos.pick_cells`` returns but stores only the entries it swaps (at most 2k), so its cost does
not grow with the region. ``--shuffle`` checks equality and times both; the result is in the run
note and is labelled exploratory.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
import time
from typing import Any

from simtheory import ledger as L
from simtheory import pos as P
from simtheory.contracts import lattice_gas as lg

SEED = L.H(b"pos-region-seed", b"v1")
K = 64
D_PPM = 100_000
PARENT_TICK = 5
BOXES = [(400, (50, 100, 200, 400)), (480, (240,))]
QUICK_BOXES = [(48, (8, 16, 24, 48))]
PREDICTED_SOURCES = {50: 2_702, 100: 10_402, 200: 40_802, 400: 160_000, 240: 58_562}
PREDICTED_TIE_RATIO = {50: "14.21%", 100: "3.69%", 200: "0.941%", 400: "0.240%", 240: "0.656%"}
NOTE = "runs/2026-12-13_pos_audit_region"

# The tie bit matters only where the two collision outcomes differ (the three head-on pairs).
NEEDS_BIT = frozenset(s for s in range(64) if lg.COLLISION_TABLE[s][0] != lg.COLLISION_TABLE[s][1])

Cell = tuple[int, int]


def needs_bit(state: int) -> bool:
    return not state & lg.OBSTACLE and (state & lg.CHANNEL_MASK) in NEEDS_BIT


class Counter:
    """Counts real calls of the tie-bit hash and of the ledger hash while active.

    It swaps two module attributes for the duration of the block, so it is for single-threaded
    experiments only (Grok, review of pull request 44, P2).
    """

    def __init__(self) -> None:
        self.tie = self.h = 0
        self._tie, self._h = lg.tie_bit, L.H

    def __enter__(self) -> Counter:
        def tie_bit(seed: bytes, tick: int, q: int, r: int) -> int:
            self.tie += 1
            return self._tie(seed, tick, q, r)

        def h(person: bytes, data: bytes) -> bytes:
            self.h += 1
            return self._h(person, data)

        lg.tie_bit, L.H = tie_bit, h  # type: ignore[assignment]
        return self

    def __exit__(self, *exc: object) -> None:
        lg.tie_bit, L.H = self._tie, self._h  # type: ignore[assignment]


def sources_of(parent: L.World, cells: list[Cell]) -> list[Cell]:
    """Every cell whose post-collision state streams into the region (the region and its halo)."""
    w, h = parent.width, parent.height
    return sorted({((q - dq) % w, (r - dr) % h) for q, r in cells for dq, dr in lg.OFFSETS})


def region_worker(parent: L.World, seed: bytes, tick: int, cells: list[Cell],
                  lazy: bool) -> dict[Cell, int]:
    """An honest worker for one region: reads the region and its one-cell halo, nothing else."""
    w, h = parent.width, parent.height
    post: dict[Cell, int] = {}
    for q, r in sources_of(parent, cells):
        s = parent.get(q, r)
        bit = lg.tie_bit(seed, tick, q, r) if (not lazy or needs_bit(s)) else 0
        post[(q, r)] = lg.collide(s, bit)
    return {(q, r): lg.stream_into([post[((q - dq) % w, (r - dr) % h)] for dq, dr in lg.OFFSETS],
                                   parent.get(q, r)) for q, r in cells}


def lazy_recompute(parent: L.World, seed: bytes, tick: int, c: Cell) -> int:
    """The auditor's recomputation of one cell, hashing only the sources that need a tie bit."""
    q, r = c
    nbs = []
    for dq, dr in lg.OFFSETS:
        sq, sr = (q - dq) % parent.width, (r - dr) % parent.height
        s = parent.get(sq, sr)
        nbs.append(lg.collide(s, lg.tie_bit(seed, tick, sq, sr) if needs_bit(s) else 0))
    return lg.stream_into(nbs, parent.get(q, r))


def needy_sources(parent: L.World, c: Cell) -> int:
    q, r = c
    return sum(needs_bit(parent.get((q - dq) % parent.width, (r - dr) % parent.height))
               for dq, dr in lg.OFFSETS)


def beacon(*xs: int) -> bytes:
    return L.H(b"pos-region-bcn", b"".join(L.u64(x) for x in xs))


def sparse_pick(ch: bytes, region: int, n: int, k: int) -> list[int]:
    """Same output as ``pos.pick_cells`` without building the list of all n indices."""
    moved: dict[int, int] = {}
    k = min(k, n)
    out = []
    for j in range(k):
        u = int.from_bytes(L.H(b"st-audit-pick", ch + L.u32(region) + L.u32(j))[:8], "little")
        s = j + u % (n - j)
        vj, vs = moved.get(j, j), moved.get(s, s)
        moved[j], moved[s] = vs, vj
        out.append(vs)
    return out


def shuffle_followup() -> None:
    """Exploratory: the selection step alone, dense list against sparse map, by region size."""
    print("| cells n | picks equal (200 challenges) | dense, microseconds | sparse, microseconds |")
    print("|---|---|---|---|")
    for n in (2_500, 10_000, 40_000, 57_600, 160_000, 1_000_000):
        chs = [beacon(4, n, b) for b in range(200)]
        same = all(sparse_pick(ch, 3, n, K) == P.pick_cells(ch, 3, n, K) for ch in chs)
        t0 = time.perf_counter()
        for ch in chs:
            P.pick_cells(ch, 3, n, K)
        dense = (time.perf_counter() - t0) / len(chs)
        t0 = time.perf_counter()
        for ch in chs:
            sparse_pick(ch, 3, n, K)
        sparse = (time.perf_counter() - t0) / len(chs)
        print(f"| {n:,} | {'yes' if same else 'NO'} | {dense * 1e6:.0f} | {sparse * 1e6:.0f} |")


def binom_two_sided(x: int, n: int, p: float) -> float:
    """Exact two-sided binomial p-value: total probability of outcomes no likelier than x."""
    if p <= 0.0 or p >= 1.0:
        return 1.0 if x == (n if p >= 1.0 else 0) else 0.0
    lp, lq = math.log(p), math.log1p(-p)

    def logpmf(i: int) -> float:
        return math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq

    ref = logpmf(x) + 1e-9
    return min(1.0, sum(math.exp(v) for v in map(logpmf, range(n + 1)) if v <= ref))


def parent_state(box: int) -> tuple[L.World, bytes, int]:
    c = L.Chain.start(SEED, box, box, 1, 4)
    for _ in range(PARENT_TICK):
        c.advance()
    return c.world, c.blocks[-1].hash(), c.blocks[-1].height


def measure_size(parent: L.World, ph: bytes, tick: int, tile: int, repeats: int) -> dict[str, Any]:
    """Counts and timings for one region size (no duplicates: spot audits alone)."""
    regs = P.regions(parent.width, parent.height, tile)
    n = tile * tile
    rnd = P.Round(parent, ph, SEED, tick, tile, [P.Honest()] * len(regs))
    exact = True
    w_tie = w_lazy = w_h = 0
    per_region_tie = set()
    for ri, cells in enumerate(regs):
        with Counter() as c:
            vals = region_worker(parent, SEED, tick, cells, lazy=False)
        per_region_tie.add(c.tie)
        w_tie += c.tie
        with Counter() as c:
            lazy_vals = region_worker(parent, SEED, tick, cells, lazy=True)
        w_lazy += c.tie
        with Counter() as c:
            root = P.Tree(vals).root
        w_h += c.h
        exact &= vals == lazy_vals and root == rnd.roots[ri]
        exact &= all(vals[x] == rnd.honest_next.get(*x) for x in cells)
    rnd._recomputed.clear()
    bcn = beacon(1, tile)
    with Counter() as c:
        res = rnd.audit(bcn, k=K, d_ppm=0)
    # The auditor's lazy twin on the same picks: same values, fewer hashes.
    a_lazy = 0
    lazy_ok = True
    with Counter() as cl:
        for v in res.verdicts:
            for i in v.audited:
                cell = rnd.trees[v.region].keys[i]
                lazy_ok &= lazy_recompute(parent, SEED, tick, cell) == rnd.honest_next.get(*cell)
    a_lazy = cl.tie
    lazy_ok &= a_lazy == sum(needy_sources(parent, rnd.trees[v.region].keys[i])
                             for v in res.verdicts for i in v.audited)
    tw, ta = [], []
    for _ in range(repeats):
        t0 = time.perf_counter()
        for cells in regs:
            P.Tree(region_worker(parent, SEED, tick, cells, lazy=False))
        tw.append(time.perf_counter() - t0)
        rnd._recomputed.clear()
        t0 = time.perf_counter()
        rnd.audit(bcn, k=K, d_ppm=0)
        ta.append(time.perf_counter() - t0)
    return {
        "box": parent.width, "tile": tile, "regions": len(regs), "n": n,
        "workers_exact": bool(exact), "lazy_auditor_exact": bool(lazy_ok),
        "nobody_caught": not res.caught,
        "worker_tie_per_region": sorted(per_region_tie),
        "worker_tie": w_tie, "worker_lazy_tie": w_lazy, "worker_hashes": w_h,
        "auditor_tie": c.tie, "auditor_tie_counter": res.audit_cost.tie_hashes,
        "auditor_hashes": c.h, "auditor_hashes_counter": res.audit_cost.hashes,
        "auditor_lazy_tie": a_lazy,
        "tie_ratio": c.tie / w_tie,
        "all_ratio": (c.tie + c.h) / (w_tie + w_h),
        "worker_seconds": statistics.median(tw), "auditor_seconds": statistics.median(ta),
        "time_ratio": statistics.median(ta) / statistics.median(tw),
    }


def lazy_beacons(parent: L.World, ph: bytes, tick: int, tile: int, beacons: int) -> dict[str, Any]:
    """Tie hashes of a lazy auditor over many beacons against its exact expectation."""
    regs = P.regions(parent.width, parent.height, tile)
    rnd = P.Round(parent, ph, SEED, tick, tile, [P.Honest()] * len(regs))
    need = [[needy_sources(parent, c) for c in t.keys] for t in rnd.trees]
    n = tile * tile
    expect = sum(K * sum(x) / n for x in need)
    worker = sum(sum(needs_bit(parent.get(*s)) for s in sources_of(parent, cells)) for cells in regs)
    srcs = sum(len(sources_of(parent, cells)) for cells in regs)
    tot = []
    for b in range(beacons):
        ch = P.challenge(ph, rnd.roots, beacon(2, tile, b))
        tot.append(sum(need[ri][i] for ri in range(len(regs)) for i in P.pick_cells(ch, ri, n, K)))
    m = statistics.fmean(tot)
    half = 1.96 * statistics.stdev(tot) / math.sqrt(beacons)
    return {"tile": tile, "beacons": beacons, "lazy_worker_tie": worker, "worker_sources": srcs,
            "hashed_fraction": worker / srcs, "expected": expect, "mean": m,
            "lo": m - half, "hi": m + half, "ratio": m / worker,
            "ratio_lo": (m - half) / worker, "ratio_hi": (m + half) / worker}


def detection(parent: L.World, ph: bytes, tick: int, tile: int, beacons: int) -> dict[str, Any]:
    regs = P.regions(parent.width, parent.height, tile)
    n = tile * tile
    cases = [("single wrong cell", P.SingleCell(salt=b"region")),
             ("1% of cells flipped", P.FlipFraction(10_000, salt=b"region")),
             ("tie hash skipped", P.SkipHash())]
    rows = []
    dups = draws = audit_tie = 0
    for tag, (name, cheat) in enumerate(cases):
        rnd = P.Round(parent, ph, SEED, tick, tile, [cheat] + [P.Honest()] * (len(regs) - 1))
        caught = 0
        for b in range(beacons):
            res = rnd.audit(beacon(3, tag, b), k=K, d_ppm=D_PPM)
            caught += res.verdicts[0].caught
            if tag == 0:
                dups += sum(v.duplicated for v in res.verdicts)
                draws += len(res.verdicts)
                audit_tie += res.audit_cost.tie_hashes
        p = P.p_tick(n, rnd.bad[0], K, D_PPM / P.PPM)
        rows.append({"cheater": name, "wrong_cells": rnd.bad[0], "n": n, "caught": caught,
                     "beacons": beacons, "closed_form": p,
                     "p_value": binom_two_sided(caught, beacons, p)})
    worker_tie = sum(len(sources_of(parent, cells)) for cells in regs)
    return {"rows": rows, "duplicated": dups, "draws": draws,
            "dup_p_value": binom_two_sided(dups, draws, D_PPM / P.PPM),
            "total_tie_ratio": audit_tie / beacons / worker_tie,
            "expected_total_tie_ratio": (D_PPM / P.PPM * n + 6 * K) * len(regs) / worker_tie}


def verdicts(sizes: list[dict[str, Any]], lazy: dict[str, Any] | None,
             det: dict[str, Any] | None) -> list[tuple[str, bool, str]]:
    """Judge the registered rows. Threshold rows apply to the registered (full) sizes only."""
    by = {s["tile"]: s for s in sizes}
    full = set(by) == set(PREDICTED_SOURCES)
    out: list[tuple[str, bool, str]] = []
    ok = all(s["workers_exact"] and s["lazy_auditor_exact"] and s["nobody_caught"] for s in sizes)
    if full:
        ok &= all(s["worker_tie_per_region"] == [PREDICTED_SOURCES[t]] for t, s in by.items())
    out.append(("E1 exact workers and tie-hash counts", ok,
                "; ".join(f"side {t}: {s['worker_tie_per_region']}" for t, s in by.items())))
    ok = all(s["auditor_tie"] == 6 * K * s["regions"] == s["auditor_tie_counter"]
             and s["auditor_hashes"] == s["auditor_hashes_counter"] for s in sizes)
    out.append(("E2 exact auditor counts", ok,
                "; ".join(f"side {t}: {s['auditor_tie'] // s['regions']} tie, {s['auditor_hashes']} other "
                          f"(counter {s['auditor_hashes_counter']})" for t, s in by.items())))
    if not full:
        return out
    shown = {t: f"{s['tie_ratio']:.{3 if s['tie_ratio'] < 0.01 else 2}%}" for t, s in by.items()}
    ok = shown == PREDICTED_TIE_RATIO and all((s["tie_ratio"] < 0.01) == (s["n"] >= 40_000) for s in sizes)
    out.append(("E3 tie-hash ratio under 1% from 40,000 cells", ok,
                "; ".join(f"side {t}: {v}" for t, v in shown.items())))
    if lazy:
        ok = (0.056 <= lazy["hashed_fraction"] <= 0.063 and lazy["lo"] <= lazy["expected"] <= lazy["hi"]
              and lazy["ratio_hi"] < 0.01)
        out.append(("E4 lazy tie bits", ok,
                    f"hashed {lazy['hashed_fraction']:.2%}; mean {lazy['mean']:.2f} "
                    f"[{lazy['lo']:.2f}, {lazy['hi']:.2f}] vs {lazy['expected']:.2f}; ratio "
                    f"{lazy['ratio']:.3%} [{lazy['ratio_lo']:.3%}, {lazy['ratio_hi']:.3%}]"))
    ok = (0.0111 <= by[200]["all_ratio"] <= 0.0133 and by[240]["all_ratio"] <= 0.0093
          and by[400]["all_ratio"] <= 0.0037)
    out.append(("E5 all hashes: over 1% at side 200, under at 240 and 400", ok,
                "; ".join(f"side {t}: {by[t]['all_ratio']:.3%}" for t in (200, 240, 400))))
    ok = (all(by[t]["time_ratio"] > 0.01 for t in (50, 100)) and by[400]["time_ratio"] < 0.01
          and all(by[t]["time_ratio"] < 0.02 for t in (200, 240)))
    out.append(("E6 wall clock (machine dependent)", ok,
                "; ".join(f"side {t}: {s['time_ratio']:.3%}" for t, s in by.items())))
    if det:
        for i, r in enumerate(det["rows"]):
            out.append((f"E7.{i + 1} catch rate, {r['cheater']}", r["p_value"] >= 0.0125,
                        f"{r['caught']}/{r['beacons']} vs {r['closed_form']:.4f} (p = {r['p_value']:.3f})"))
        out.append(("E8 duplicate rate", det["dup_p_value"] >= 0.0125,
                    f"{det['duplicated']}/{det['draws']} (p = {det['dup_p_value']:.3f}); total tie-hash "
                    f"overhead {det['total_tie_ratio']:.2%} vs {det['expected_total_tie_ratio']:.2%} expected"))
    return out


def main(quick: bool, write: bool) -> None:
    t0 = time.time()
    sizes: list[dict[str, Any]] = []
    lazy = det = None
    for box, tiles in (QUICK_BOXES if quick else BOXES):
        parent, ph, tick = parent_state(box)
        for tile in tiles:
            sizes.append(measure_size(parent, ph, tick, tile, repeats=2 if quick else 5))
            print(f"side {tile} done at {time.time() - t0:.0f} s", flush=True)
        main_tile = 16 if quick else 200
        if main_tile in tiles:
            lazy = lazy_beacons(parent, ph, tick, main_tile, 40 if quick else 400)
            det = detection(parent, ph, tick, main_tile, 50 if quick else 2000)
    rows = verdicts(sizes, lazy, det)
    lines = [f"# Audit cost at the production region size: FHP-I, k = {K}, d = {D_PPM / P.PPM:.0%}"
             + (" (quick mode: machinery only)" if quick else ""), "",
             "Registered in the docstring of `experiments/pos_audit_region.py` before the run. "
             "Command: `PYTHONPATH=src python experiments/pos_audit_region.py --write`.", "",
             "## 1. Hashes counted where they happen (spot audits alone, one beacon)", "",
             "| box | region side | cells n | regions | worker tie hashes per region | auditor tie hashes per region "
             "| tie ratio | worker other hashes | auditor other hashes | all-hash ratio | lazy worker tie | lazy auditor tie |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in sizes:
        lines.append(f"| {s['box']} | {s['tile']} | {s['n']:,} | {s['regions']} | "
                     f"{s['worker_tie'] // s['regions']:,} | {s['auditor_tie'] // s['regions']} | "
                     f"{s['tie_ratio']:.3%} | {s['worker_hashes']:,} | {s['auditor_hashes']:,} | "
                     f"{s['all_ratio']:.3%} | {s['worker_lazy_tie']:,} | {s['auditor_lazy_tie']} |")
    lines += ["", "(Worker and auditor \"other\" and lazy columns are totals over all regions.)", "",
              "## 2. Wall clock (median of repeats, this machine, pure-Python reference code)", "",
              "| region side | workers, seconds | auditor, seconds | ratio |", "|---|---|---|---|"]
    for s in sizes:
        lines.append(f"| {s['tile']} | {s['worker_seconds']:.3f} | {s['auditor_seconds']:.4f} | {s['time_ratio']:.3%} |")
    if lazy:
        lines += ["", f"## 3. Lazy tie bits, side {lazy['tile']}, {lazy['beacons']} beacons", "",
                  f"- Lazy workers hash {lazy['lazy_worker_tie']:,} of {lazy['worker_sources']:,} source cells "
                  f"({lazy['hashed_fraction']:.2%}).",
                  f"- Lazy auditor, all regions: mean {lazy['mean']:.2f} tie hashes per beacon, 95% interval "
                  f"[{lazy['lo']:.2f}, {lazy['hi']:.2f}], exact expectation {lazy['expected']:.2f}.",
                  f"- Ratio to the lazy workers: {lazy['ratio']:.3%} [{lazy['ratio_lo']:.3%}, {lazy['ratio_hi']:.3%}]."]
    if det:
        lines += ["", f"## 4. Detection and total overhead with duplicates, d = {D_PPM / P.PPM:.0%}", "",
                  "| cheater in region 0 | wrong cells | caught / beacons | closed form | two-sided binomial p |",
                  "|---|---|---|---|---|"]
        for r in det["rows"]:
            lines.append(f"| {r['cheater']} | {r['wrong_cells']:,} / {r['n']:,} | {r['caught']}/{r['beacons']} = "
                         f"{r['caught'] / r['beacons']:.4f} | {r['closed_form']:.4f} | {r['p_value']:.3f} |")
        lines += ["", f"Duplicated regions: {det['duplicated']} of {det['draws']} draws (p = {det['dup_p_value']:.3f} "
                  f"against 10%). Total audit tie hashes over worker tie hashes: {det['total_tie_ratio']:.2%} "
                  f"measured, {det['expected_total_tie_ratio']:.2%} expected."]
    lines += ["", "## Registered rows", "", "| row | result | measured |", "|---|---|---|"]
    for name, ok, detail in rows:
        lines.append(f"| {name} | {'PASS' if ok else 'FAIL'} | {detail} |")
    lines += ["", f"Runtime {time.time() - t0:.0f} s."]
    print("\n".join(lines))
    if write and not quick:
        with open(NOTE + ".json", "w") as fh:
            json.dump({"sizes": sizes, "lazy": lazy, "detection": det,
                       "rows": [{"row": a, "pass": b, "measured": c} for a, b, c in rows]}, fh, indent=1)
            fh.write("\n")
    if quick and not all(ok for name, ok, _ in rows if not name.startswith("E6")):
        raise SystemExit(1)


if __name__ == "__main__":
    if "--shuffle" in sys.argv:
        shuffle_followup()
        raise SystemExit(0)
    main("--quick" in sys.argv, "--write" in sys.argv)
