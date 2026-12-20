"""Economics of Proof of Simulation: when does cheating or laziness pay? (simtheory.pos_econ)

Box 32x32 FHP-I, regions of 16x16 = 256 cells, k = 16 spot audits, duplicate rate d = 25%, as in
the independent-worker pilot. Work costs one credit per hash, tie hash and cell update; a
finalised region pays REWARD credits. Every trial is one real ``pos_net`` tick (commit, beacon,
openings, duplicates, disputes) settled in integer books that must balance exactly.

PREDICTIONS, REGISTERED BEFORE THE RUN (this file was committed before any of its runs; the
closed forms are ``pos_econ.advantage``, ``min_bond`` and ``corruption_cost``):

P1  Lazy computing never pays, even with no bond and a duplicate in the worker's cartel:
    a worker that skips m cells gains g(m) = saved work and is caught with P_spot(bad, k), and
    advantage = g - P_spot * REWARD < 0 for m = 1, 16, 64, 256. Withholding the reward is enough.
P2  A free-riding duplicate (repeats the public root, does no work) is paid on every job when
    duplicates are not asked for openings, and the single-cell cheater it "checks" is then caught
    at P_spot = 0.0625 instead of 0.2969. With duplicate openings and an honest replacement it
    is slashed on every job and the catch rate returns to 0.2969.
P3  Skipping halo verification pays g credits per tick and is never caught without canaries.
    With canary rate f its advantage is g - f (REWARD + bond) - f (CANARY_REWARD - x), x = the
    honest worker's mean wasted work on a canary; so it is positive at half of
    B_min = g/f - REWARD - (CANARY_REWARD - x) and negative at twice B_min, for f = 1/32, 1/16.
P4  A single-cell attacker with honest duplicates gives up p (REWARD + bond) / (1 - p) credits
    per wrong region that becomes final, p = 0.2969.

PASS RULE for each row: the 95% interval of the measured value contains the prediction, and
where a sign is predicted the whole interval has that sign. Books must balance in every trial.
A failed row is reported as failed.

Usage: python experiments/pos_econ.py [--quick] [--write]   (or --repair for the repair-charge table)
"""

from __future__ import annotations

import json
import sys
import time
from fractions import Fraction

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory.pos_bench import (
    BOND, CANARY_REWARD, D_PPM, DUP_REWARD, SEED, TILE, Bench, H, K, REWARD, W, mean_ci, row_pass, wilson,
)


def main() -> None:
    quick = "--quick" in sys.argv
    scale = 8 if quick else 1
    t0 = time.time()
    b = Bench()
    d = Fraction(D_PPM, 10 ** 6)
    c_honest = E.work_cost(N.Worker("h").compute(b.new_tick().job(0), b.store).cost)
    honest_profit = REWARD - c_honest
    out: dict = {"box": [W, H], "tile": TILE, "k": K, "d_ppm": D_PPM, "reward": REWARD,
                 "dup_reward": DUP_REWARD, "canary_reward": CANARY_REWARD, "honest_cost": c_honest,
                 "quick": quick}
    md = ["# Economics of Proof of Simulation: bonds, slashing, free riders and canaries", "",
          f"Date 2026-12-12. Code: `src/simtheory/pos_econ.py`, `experiments/pos_econ.py` (predictions "
          f"registered in its docstring before the run). Box {W}x{H} FHP-I, regions of {b.n} cells, "
          f"k = {K}, d = {D_PPM / 1e4:.0f}%. Honest work on one region costs **{c_honest}** credits "
          f"(one per hash, tie hash and cell update); a finalised region pays {REWARD}, so honest "
          f"profit is {honest_profit} per tick.", ""]

    # -- P1 lazy computing ------------------------------------------------------------------------
    p0 = E.Params(reward=REWARD, dup_reward=DUP_REWARD, bond=0)
    rows, res1 = [], []
    for m in (1, 16, 64, 256, 2, 4, 8):
        r = b.run(f"lazy{m}", 400 // scale, p0, lambda m=m: N.LazyWorker("z", m),
                  lambda w: [N.ColludingDuplicate("cartel", w)])
        c_lazy = E.work_cost(N.LazyWorker("z", m).compute(b.new_tick().job(0), b.store).cost)
        g = c_honest - c_lazy
        p = Fraction(P.p_spot(b.n, r["bad"], K)).limit_denominator(10 ** 9)
        pred = float(E.advantage(g, p, REWARD, 0))
        mean, lo, hi = mean_ci([x - honest_profit for x in r["profit"]])
        ok = row_pass(pred, lo, hi, -1) or (lo == hi == pred and pred < 0)
        res1.append({"skip": m, "registered": m in (1, 16, 64, 256), "wrong": r["bad"], "gain": g, "p": float(p), "pred": pred,
                     "mean": mean, "lo": lo, "hi": hi, "caught": r["caught"], "n": r["trials"],
                     "pass": ok})
        rows.append(f"| {m}{'' if m in (1, 16, 64, 256) else ' (added after the quick run)'} | {r['bad']} | {g} | {float(p):.4f} | {r['caught']}/{r['trials']} | "
                    f"{pred:+.0f} | {mean:+.0f} [{lo:+.0f}, {hi:+.0f}] | {'pass' if ok else 'FAIL'} |")
    out["p1_lazy"] = res1
    md += ["## P1. Lazy computing, no bond, duplicate in the worker's cartel", "",
           "| cells skipped | wrong cells | work saved g | P_spot | caught | predicted advantage | "
           "measured advantage [95%] | |", "|---|---|---|---|---|---|---|---|", *rows, ""]

    # -- P2 free-riding duplicate -----------------------------------------------------------------
    pb = E.Params(reward=REWARD, dup_reward=DUP_REWARD, bond=BOND)
    n2 = 1600 // scale
    p_spot1 = P.p_spot(b.n, 1, K)
    p_full = 1 - (1 - p_spot1) * (1 - float(d))
    rows, res2 = [], []
    for label, dups, rule, pred_catch, pred_dup in [
        ("honest duplicate", lambda w: [N.Worker("dup")], True, p_full, None),
        ("free rider, no duplicate openings", lambda w: [N.FreeRider("free", primary=w)], False,
         p_spot1, float(d) * DUP_REWARD),
        ("free rider, duplicate openings + honest replacement",
         lambda w: [N.FreeRider("free", primary=w), N.Worker("dup2")], True, p_full,
         -float(d) * BOND),
    ]:
        r = b.run("p2" + label, n2, pb, lambda: N.FlipCheater("c", 1), dups, audit_duplicates=rule)
        lo, hi = wilson(r["caught"], r["trials"])
        dm, dlo, dhi = mean_ci(r["dup_profit"])
        ok = lo <= pred_catch <= hi and (pred_dup is None or row_pass(pred_dup, dlo, dhi,
                                                                    1 if pred_dup > 0 else -1))
        res2.append({"case": label, "caught": r["caught"], "n": r["trials"], "catch_lo": lo,
                     "catch_hi": hi, "pred_catch": pred_catch, "dup_mean": dm, "dup_lo": dlo,
                     "dup_hi": dhi, "pred_dup": pred_dup, "dup_jobs": r["dup_jobs"], "pass": ok})
        rows.append(f"| {label} | {r['caught']}/{r['trials']} = {r['caught'] / r['trials']:.3f} "
                    f"[{lo:.3f}, {hi:.3f}] | {pred_catch:.4f} | {dm:+.0f} [{dlo:+.0f}, {dhi:+.0f}] | "
                    f"{'' if pred_dup is None else format(pred_dup, '+.0f')} | "
                    f"{'pass' if ok else 'FAIL'} |")
    out["p2_free_rider"] = res2
    md += [f"## P2. Free-riding duplicate (primary flips one cell; bond {BOND})", "",
           "| first duplicate | cheater caught [95%] | predicted | first duplicate's profit per tick "
           "[95%] | predicted | |", "|---|---|---|---|---|---|", *rows, ""]

    # -- P3 skipped verification and canaries -----------------------------------------------------
    c_trust = E.work_cost(N.TrustingWorker("l").compute(b.new_tick().job(0), b.store).cost)
    g = c_honest - c_trust
    waste = Fraction(sum(E.work_cost(N.Worker("h").compute(b.new_tick().job(0),
                                                           E.CanaryStore(b.store, c)).cost)
                         for c in b.halo), len(b.halo))
    hdup = lambda w: [N.Worker("dup")]  # noqa: E731  (an honest duplicate, so regions resolve)
    r0 = b.run("p3f0", 200 // scale, pb, lambda: N.TrustingWorker("l"), hdup)
    rh0 = b.run("p3f0", 200 // scale, pb, lambda: N.Worker("h"), hdup)
    m0, lo0, hi0 = mean_ci([x - y for x, y in zip(r0["profit"], rh0["profit"])])
    rows = [f"| 0 | {BOND} | 0/{r0['trials']} | | {g:+d} | {m0:+.0f} [{lo0:+.0f}, {hi0:+.0f}] | "
            f"{'pass' if m0 == g and r0['caught'] == 0 else 'FAIL'} |"]
    res3 = [{"f_ppm": 0, "bond": BOND, "pred": g, "mean": m0, "caught": r0["caught"],
             "n": r0["trials"], "pass": m0 == g and r0["caught"] == 0}]
    n3 = 3200 // scale
    for f_ppm in (31_250, 62_500):
        f = Fraction(f_ppm, 10 ** 6)
        bmin = g / f - REWARD - (CANARY_REWARD - waste)
        for mult, sign in ((Fraction(1, 2), 1), (2, -1)):
            bond = int(bmin * mult)
            prm = E.Params(reward=REWARD, dup_reward=DUP_REWARD, bond=bond,
                           canary_reward=CANARY_REWARD, canary_ppm=f_ppm)
            rh = b.run(f"p3{f_ppm}", n3, prm, lambda: N.Worker("h"), hdup, canary=True)
            rl = b.run(f"p3{f_ppm}", n3, prm, lambda: N.TrustingWorker("l"), hdup, canary=True)
            # Same canary plan and beacons for both (they depend on the trial number only), so
            # the comparison is paired.
            mean, lo, hi = mean_ci([x - y for x, y in zip(rl["profit"], rh["profit"])])
            pred = float(g - f * (REWARD + bond) - f * (CANARY_REWARD - waste))
            ok = row_pass(pred, lo, hi, sign) and rh["reported"] == rh["planted"] and rh["caught"] == 0
            res3.append({"f_ppm": f_ppm, "bmin": float(bmin), "bond": bond, "pred": pred,
                         "mean": mean, "lo": lo, "hi": hi, "planted": rl["planted"],
                         "caught": rl["caught"], "honest_reported": rh["reported"], "n": n3,
                         "pass": ok})
            rows.append(f"| 1/{round(1 / f)} | {bond} ({float(mult):g} x B_min) | "
                        f"{rl['caught']}/{rl['planted']} canaries | {rh['reported']}/{rh['planted']} | "
                        f"{pred:+.0f} | {mean:+.0f} [{lo:+.0f}, {hi:+.0f}] | {'pass' if ok else 'FAIL'} |")
    out["p3_canaries"] = res3
    out["trusting_cost"], out["canary_waste"] = c_trust, float(waste)
    md += ["## P3. Skipping halo verification, and canaries", "",
           f"A worker that trusts the store spends {c_trust} credits instead of {c_honest}: it saves "
           f"g = {g} ({100 * g / c_honest:.0f}% of the work) and its output is identical. An honest "
           f"worker wastes {float(waste):.0f} credits on average before it hits a canary, and is "
           f"paid {CANARY_REWARD} for reporting it.", "",
           "| canary rate f | bond | lazy worker slashed | honest worker reported | predicted advantage "
           "of skipping | measured (paired with honest) [95%] | |", "|---|---|---|---|---|---|---|",
           *rows, ""]

    # -- P4 cost of corruption --------------------------------------------------------------------
    r = b.run("p4", n2, pb, lambda: N.FlipCheater("c", 1), lambda w: [N.Worker("dup")])
    pf = Fraction(p_full).limit_denominator(10 ** 9)
    pred = float(E.corruption_cost(pf, REWARD, BOND))
    lost = sum(honest_profit - x for x in r["profit"])
    meas = lost / max(1, r["final_wrong"])
    lo, hi = wilson(r["caught"], r["trials"])
    mlo, mhi = (lo * (REWARD + BOND) / (1 - lo), hi * (REWARD + BOND) / (1 - hi))
    ok = mlo <= pred <= mhi
    out["p4_corruption"] = {"caught": r["caught"], "final_wrong": r["final_wrong"], "n": r["trials"],
                            "credits_given_up": lost, "per_wrong_region": meas, "lo": mlo, "hi": mhi,
                            "pred": pred, "pass": ok}
    md += [f"## P4. What a wrong cell costs an attacker (bond {BOND}, honest duplicates)", "",
           f"- {r['trials']} attempts: caught {r['caught']}, wrong region finalised {r['final_wrong']}.",
           f"- Credits given up against honest work: {lost}, i.e. **{meas:.0f} per wrong region that "
           f"became final** (interval from the catch rate [{mlo:.0f}, {mhi:.0f}]); predicted "
           f"{pred:.0f}. {'pass' if ok else 'FAIL'}.", ""]

    allpass = (all(x["pass"] for x in res1 + res2 + res3) and ok and b.imbalances == 0)
    out["trials"], out["imbalances"], out["all_pass"] = b.trials, b.imbalances, allpass
    md += ["## Books", "",
           f"- {b.trials} settled ticks; books out of balance in **{b.imbalances}** of them.",
           f"- All registered predictions passed: **{allpass}**.", "",
           f"Runtime {time.time() - t0:.0f} s."]
    print("\n".join(md))
    if "--write" in sys.argv and not quick:
        open("runs/2026-12-12_pos_econ.json", "w").write(json.dumps(out, indent=1) + "\n")
        open("runs/2026-12-12_pos_econ.md", "w").write("\n".join(md) + "\n")
    if not allpass and not quick:
        sys.exit(1)


def repair_table() -> None:
    """Not registered: what a late-found single-cell cheat costs to repair, in work credits,
    i.e. the bond needed so that the cheater and not the honest parties pays for the repair."""
    from simtheory import rollback as RB
    size, first = 128, 1
    chain = L.Chain.start(SEED, size, size, 1, 4)
    chain.advance()
    honest0 = chain.world
    bad = honest0.copy()
    bad.cells[bad.idx(64, 64)] ^= 1
    accepted = [bad]
    for i in range(44):
        accepted.append(L.step(accepted[-1], SEED, first + i)[1])
    print("| ticks until found K | repair charge (credits) | in ticks of honest work on one region |")
    print("|---|---|---|")
    for k in (1, 4, 16, 44):
        _, rep = RB.repair(accepted[:k + 1], first, SEED, 0, honest0)
        c = E.repair_charge(rep)
        print(f"| {k} | {c} | {c / 4954:.2f} |")


if __name__ == "__main__":
    if "--repair" in sys.argv:
        repair_table()
    else:
        main()
