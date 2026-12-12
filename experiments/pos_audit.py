"""Proof of Simulation against deliberate cheaters (roadmap Phase 3 pilot; white paper 6.2).

Runs the protocol in simtheory.pos on a real FHP-I chain and reports, for each cheater:
the fraction of wrong cells, the measured per-tick catch rate against the closed form, the
number of ticks until a persistent cheater is caught, and what verification costs relative to
the honest compute. Deterministic: every beacon is derived from a fixed counter.

Usage: python experiments/pos_audit.py [--quick]
"""

from __future__ import annotations

import math
import sys
import time

from simtheory import ledger as L
from simtheory import pos as P

SEED = L.H(b"pos-audit-seed", b"v1")
W = H = 64
TILE = 32           # 4 regions of 1,024 cells
K = 64              # white paper starting value
D_PPM = 100_000     # duplicates on 10% of regions


def beacon(*xs: int) -> bytes:
    return L.H(b"pos-beacon", b"".join(L.u64(x) for x in xs))


def chain_worlds(ticks: int):
    c = L.Chain.start(SEED, W, H, 1, 4)
    out = [(c.world, c.blocks[-1].hash(), 0)]
    for _ in range(ticks):
        c.advance()
        out.append((c.world, c.blocks[-1].hash(), c.blocks[-1].height))
    return out


def wilson95(x: int, n: int) -> tuple[float, float]:
    """Wilson score 95% interval for x successes in n trials (ChatGPT review: not Wald)."""
    z = 1.959964
    p = x / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def per_tick(rnd: P.Round, trials: int, k: int, d_ppm: int, region: int, tag: int):
    caught = 0
    for b in range(trials):
        res = rnd.audit(beacon(tag, b), k=k, d_ppm=d_ppm)
        caught += res.verdicts[region].caught
    n = TILE * TILE
    theory = P.p_tick(n, rnd.bad[region], k, d_ppm / P.PPM)
    return caught, theory


def ticks_to_catch(worlds, make_workers, region: int, trials: int, k: int, d_ppm: int, tag: int,
                   cap: int):
    rounds = {}
    out = []
    for tr in range(trials):
        t = 0
        while True:
            if t >= cap:
                out.append(cap + 1)
                break
            if t not in rounds:
                parent, ph, tick = worlds[t]
                rounds[t] = P.Round(parent, ph, SEED, tick, TILE, make_workers(tick))
            res = rounds[t].audit(beacon(tag, tr, t), k=k, d_ppm=d_ppm)
            if res.verdicts[region].caught:
                out.append(t + 1)
                break
            t += 1
    return out


def main(quick: bool) -> None:
    t0 = time.time()
    trials = 100 if quick else 400
    cap = 60 if quick else 120
    worlds = chain_worlds(cap + 1)
    parent, ph, tick = worlds[5]
    n = TILE * TILE
    lines = []
    say = lambda s="": (print(s), lines.append(s))  # noqa: E731

    say(f"# Proof of Simulation pilot: FHP-I, {W}x{H} box, {W * H // n} regions of {n} cells, "
        f"k = {K}, d = {D_PPM / P.PPM:.0%}, {trials} beacons per row ({2 * trials if not quick else trials} in section 1)")
    say()
    say("## 1. Per-tick catch rate, cheater in region 0 (others honest)")
    say()
    say("| cheater | wrong cells in region | totals exact if all workers cheat so? | caught / beacons [Wilson 95%] | closed form |")
    say("|---|---|---|---|---|")
    cases = [
        ("single cell", lambda i: P.SingleCell(salt=bytes([i]))),
        ("skip tie hash (bit 0)", lambda i: P.SkipHash()),
        ("flip 1% of cells", lambda i: P.FlipFraction(10_000, salt=bytes([i]))),
        ("flip 5% of cells", lambda i: P.FlipFraction(50_000, salt=bytes([i]))),
    ]
    skip_bad = []
    for tag, (name, mk) in enumerate(cases):
        rnd = P.Round(parent, ph, SEED, tick, TILE, [mk(0)] + [P.Honest()] * 3)
        # Totals check if EVERY worker cheats this way (a lone cheating region usually breaks
        # totals at its border, where its streamed particles disagree with honest neighbours).
        everyone = P.Round(parent, ph, SEED, tick, TILE, [mk(i) for i in range(4)], rnd.honest_next)
        cheat = L.World(W, H, bytearray(W * H))
        for tree in everyone.trees:
            for c, v in zip(tree.keys, tree.values):
                cheat.cells[cheat.idx(*c)] = v
        exact = L.totals(cheat) == L.totals(rnd.honest_next)
        nt = 2 * trials if not quick else trials
        x, th = per_tick(rnd, nt, K, D_PPM, 0, tag)
        lo, hi = wilson95(x, nt)
        say(f"| {name} | {rnd.bad[0]} / {n} ({rnd.bad[0] / n:.2%}) | {'yes' if exact else 'no'} | "
            f"{x}/{nt} = {x / nt:.3f} [{lo:.3f}, {hi:.3f}] | {th:.4f} |")
    for parent_t, ph_t, tick_t in worlds[1:21]:
        r = P.Round(parent_t, ph_t, SEED, tick_t, TILE, [P.SkipHash()] * 4)
        skip_bad.append(sum(r.bad) / (W * H))
    say()
    say(f"Skip-hash cheater over ticks 1-20: wrong-cell fraction mean {sum(skip_bad) / len(skip_bad):.2%}, "
        f"min {min(skip_bad):.2%}, max {max(skip_bad):.2%}.")

    say()
    say("## 2. Adaptive cheater (cheats on every cell it predicts will not be audited), k = 64, no duplicates")
    say()
    insecure = L.H(b"x-insecure", ph)
    regs = P.regions(W, H, TILE)

    def predict(cells):
        ri = regs.index(cells)
        keys = sorted(cells, key=lambda c: (c[1], c[0]))
        return {keys[i] for i in P.pick_cells(insecure, ri, len(cells), K)}

    rnd = P.Round(parent, ph, SEED, tick, TILE, [P.Adaptive(predict)] + [P.Honest()] * 3)
    pre = rnd.audit(b"", k=K, d_ppm=0, ch=insecure).verdicts[0].caught
    post = sum(rnd.audit(beacon(99, b), k=K, d_ppm=0).verdicts[0].caught for b in range(trials))
    say(f"- Wrong cells: {rnd.bad[0]} / {n}.")
    say(f"- Challenge known before commitment (insecure): caught = {pre}.")
    say(f"- Post-commit challenge (roots hashed in): caught in {post} / {trials} beacons.")

    say()
    say("## 3. Persistent single-cell cheater: ticks until caught (geometric law check)")
    say()
    say("| k | d | mean ticks (measured) | mean ticks (theory 1/p) | caught within 44 ticks (measured / theory) |")
    say("|---|---|---|---|---|")
    for tag, (k, d_ppm) in enumerate([(0, 100_000), (64, 0), (64, 100_000)]):
        tt = ticks_to_catch(worlds, lambda t: [P.SingleCell(salt=L.u64(t))] + [P.Honest()] * 3,
                            0, trials, k, d_ppm, 200 + tag, cap)
        p = P.p_tick(n, 1, k, d_ppm / P.PPM)
        within = sum(x <= 44 for x in tt) / trials
        say(f"| {k} | {d_ppm / P.PPM:.0%} | {sum(tt) / trials:.1f} (cap {cap}) | {1 / p:.1f} | "
            f"{within:.3f} / {1 - (1 - p) ** 44:.3f} |")

    say()
    say("## 4. Verification cost relative to honest compute (one tick, honest workers)")
    say()
    rnd = P.Round(parent, ph, SEED, tick, TILE, [P.Honest()] * 4)
    totw, tota = P.Cost(), P.Cost()
    for b in range(trials):
        res = rnd.audit(beacon(300, b), k=K, d_ppm=D_PPM)
        tota.add(res.audit_cost)
        totw.add(res.worker_cost)
    say("| quantity per tick | workers | auditors | ratio |")
    say("|---|---|---|---|")
    for f in ("cell_updates", "tie_hashes", "hashes"):
        a, w = getattr(tota, f) / trials, getattr(totw, f) / trials
        say(f"| {f} | {w:.0f} | {a:.0f} | {a / w:.1%} |")
    spot_tie = 6 * K / n
    say()
    say(f"Spot audits alone cost 6k/n = {spot_tie:.1%} of a region's tie hashes here (each audited cell "
        f"needs its six sources' tie bits). Getting that under 1% needs n > 600·k = {600 * K:,} cells per region.")
    say()
    say(f"Runtime {time.time() - t0:.0f} s.")
    if not quick:
        with open("runs/2026-12-12_pos_audit.md", "w") as fh:
            fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main("--quick" in sys.argv)
