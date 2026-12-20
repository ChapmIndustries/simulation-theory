"""Adaptive cheating against Proof of Simulation (simtheory.pos_adaptive).

Asked for by the outside review of PR 33 (ChatGPT, combined review 2026-12-12, P1-33-01 and
P2-33-04: "register adaptive cheating strategies anew"; "test adaptive cheating, not fixed
skipping strategies"). Same bench as ``experiments/pos_econ.py``: box 32x32 FHP-I, one region of
256 cells, k = 16 spot audits, duplicate rate d = 25%, REWARD 6000, CANARY_REWARD 5000; every
trial is one real ``pos_net`` tick settled in integer books. The canary secret is new
(``pos-adaptive-2026-12-12``), so canary plans differ from PR 33's.

KNOWN BEFORE REGISTRATION (deterministic operation counts from one dry run, no random trials;
plus PR 33's published table): honest job 4954 credits; trusting 1090; batched verification
1844; batched + lazy ties 1544 (its trusting twin 790, so skipping verification then saves
g' = 754 instead of g = 3864); wasted work on a canary, averaged over the 322 halo cells: honest
1938, batched 2692, dodger 12; a lie in one parent cell makes 0, 1, 2, 3, 4, 5 output cells wrong
for 55, 228, 6, 22, 2, 9 of the 322 halo cells; all 322 single-cell lies were reported with the
right cell by the honest, the batched and the dodging worker. Skipping the last m cells gives
0, 1, 3, 7, 13, 53, 213 wrong cells for m = 1, 2, 4, 8, 16, 64, 256 and saves 27, 41, 69, 125,
250, 1000, 4442 (PR 33). m = 32 and 128 have not been run.

PREDICTIONS, REGISTERED BEFORE THE RUN (this file is committed and pushed before its first run)

A1  THE CANARY DEFENCE OF PR 33 IS BROKEN BY AN ADAPTIVE CHEAT. A worker that skips verification
    but reads every opening from a second, honest replica and verifies only disagreements
    (``Dodger``) is never slashed at canary rate f = 1/16 and bond 105,524 (twice PR 33's
    B_min, where the plain trusting worker lost 3,298 per tick). It reports every canary, is
    paid for each, and its advantage over the honest worker (paired, 3200 ticks) is
    g + f (1938 - 12) = +3984 credits per tick; the whole 95% interval is positive.
A2  If every source the dodger can reach is coordinated by the planter (its second read hits the
    same canary), it is slashed on every canary and its advantage is
    g - f (REWARD + bond) - f (CANARY_REWARD - 1938) = -3298 per tick at the same f and bond;
    the whole interval is negative.
A3  WHAT SKIPPED VERIFICATION COSTS THE NETWORK. An attacker who controls every source of a
    non-verifying worker (eclipse; one parent cell falsified, the first halo cell in (r, q)
    order whose lie makes exactly one output cell wrong; bond 20,000; honest duplicates; 1600
    ticks) gets a wrong region finalised at rate 1 - p, p = 0.2969, and pays nothing: the worker
    is slashed at rate p and its mean profit is 6000 - 1090 - p * 26000 = -2809 per tick.
    Under the same eclipse an honest verifying worker refuses every tick: 0 wrong regions
    finalised, 0 slashes. A dodger with one honest replica also refuses every tick: 0 and 0.
A4  A LEARNER FINDS NO PROFITABLE WRONG ANSWER. An epsilon-greedy learner (10 arms: skip
    m = 0, 1, 2, 4, 8, 16, 32, 64, 128, 256 cells; 150 warm-up pulls per arm, then 2500 steps at
    epsilon = 10%; no bond; the duplicate is in its cartel; it sees only its own profit) ends
    with a greedy arm that has zero wrong cells, and every arm with at least one wrong cell has
    a measured advantage over honest work whose whole interval is negative and contains the
    closed form g(m) - P_spot(wrong, 16) * 6000. Ten arm intervals, so z = 2.81 for these
    (family-wise about 5%).
A5  THE SAME LEARNER FINDS THE DODGE. Arms: honest, trusting, dodger with an honest replica;
    f = 1/16, bond 105,524, honest duplicate, 150 warm-up pulls per arm, then 1500 steps. Its
    final greedy arm is the dodger.
A6  CHEAPER HONEST WORK IS EXACT. The batched, lazy-tie worker commits the honest root for all
    4 regions on each of 40 consecutive ticks of the 32x32 chain (160 of 160), at mean cost
    below 1700 credits per region against 4954.
A7  BATCHED PROOFS SHRINK THE VERIFIER'S DILEMMA. Against the batched lazy-tie worker, its
    trusting twin saves g' = 754. With canaries at f = 1/16 (sources coordinated, as in A2)
    B_min' = g'/f - REWARD - (CANARY_REWARD - 2692) = 3756, 14 times less than PR 33's 52,762.
    Advantage of the twin (paired, 6400 ticks): +176 at bond 939 (B_min'/4), whole interval
    positive; -704 at bond 15,024 (4 B_min'), whole interval negative.

PASS RULE: a 95% interval (z = 1.96; A4 arms z = 2.81) must contain the prediction, and have the
predicted sign where one is stated; counts stated as exact must be exact; A3's catch rate is
judged by its Wilson interval. Books must balance in every tick. A failed row is reported as
failed. Not registered, reported as arithmetic: how A1 moves if a read is priced.

Usage: python experiments/pos_adaptive.py [--quick] [--write]   (or --replicate [--write])

REPLICATION, REGISTERED AFTER THE FIRST RUN AND BEFORE ITS OWN (2026-12-12, 5:16 PM ET).
The first run (runs/2026-12-12_pos_adaptive.md) failed two rows by the letter of the rule:
A1 measured +4006 [+3985, +4027] against +3984.4 predicted (0 slashed and 221 of 221 canaries
reported, as predicted; 221 canaries fell where 200 were expected), and A4's arm m = 128 was
caught on 177 of 177 pulls, so its interval had zero width at -4000 and could not contain the
closed form -3999.9 (the rule did not foresee a catch rate that close to 1). Both stand as
failed. Replication with fresh randomness (secret ``pos-adaptive-replication``, new beacon labels):

R1  A1 again with 12,800 paired ticks: advantage +3984.4, inside the 95% interval, whole
    interval positive, 0 slashes, every canary reported.
R2  Arm m = 128 again, 1000 pulls, judged by its catch count instead of a mean: the number of
    escapes is Binomial(1000, 1 - P_spot(104, 16)); pass if the observed count has two-sided
    probability of at least 5% under it, and the mean advantage is negative.
"""

from __future__ import annotations

import json
import math
import sys
import time
from fractions import Fraction

from simtheory import pos_bench as X

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_adaptive as A
from simtheory import pos_econ as E
from simtheory import pos_net as N

X.SECRET = b"pos-adaptive-2026-12-12"
R, CR, K = X.REWARD, X.CANARY_REWARD, X.K
F_PPM = 62_500
BOND_PR33 = 105_524
Z_ARM = 2.81


def ci(xs: list[int], z: float = 1.96) -> tuple[float, float, float]:
    n = len(xs)
    m = sum(xs) / n
    var = sum((x - m) ** 2 for x in xs) / (n - 1) if n > 1 else 0.0
    half = z * math.sqrt(var / n)
    return m, m - half, m + half


def verdict(ok: bool) -> str:
    return "pass" if ok else "FAIL"


def main() -> None:
    quick = "--quick" in sys.argv
    scale = 8 if quick else 1
    t0 = time.time()
    b = X.Bench()
    f = Fraction(F_PPM, 10 ** 6)
    job = b.new_tick().job(0)
    cost = lambda w: E.work_cost(w.compute(job, b.store).cost)  # noqa: E731
    c_h, c_t = cost(N.Worker("h")), cost(N.TrustingWorker("t"))
    c_e, c_et = cost(A.EfficientWorker("e")), cost(A.EfficientWorker("e", verify=False))
    c_b = cost(A.EfficientWorker("e", lazy_ties=False))
    g, g2 = c_h - c_t, c_e - c_et

    def waste(mk) -> Fraction:
        return Fraction(sum(E.work_cost(mk().compute(job, E.CanaryStore(b.store, c)).cost)
                            for c in b.halo), len(b.halo))

    x_h, x_e, x_d = (waste(lambda: N.Worker("h")), waste(lambda: A.EfficientWorker("e")),
                     waste(lambda: A.Dodger("d", b.store)))
    hdup = lambda w: [N.Worker("dup")]  # noqa: E731
    out: dict = {"quick": quick, "costs": {"honest": c_h, "trusting": c_t, "batched": c_b,
                                           "batched_lazy": c_e, "batched_lazy_trusting": c_et},
                 "waste": {"honest": float(x_h), "batched_lazy": float(x_e), "dodger": float(x_d)}}
    passes: list[bool] = []
    md = ["# Adaptive cheating against Proof of Simulation", "",
          "Date 2026-12-12. Code: `src/simtheory/pos_adaptive.py`, `experiments/pos_adaptive.py` "
          "(predictions registered in its docstring and pushed before the first run). Same bench as "
          f"the economics note: box 32x32, one region of {b.n} cells, k = {K}, d = 25%, reward {R}.", "",
          f"Work per region, in credits: honest {c_h}; trusting (no verification) {c_t}; batched "
          f"proof {c_b}; batched proof and lazy tie bits {c_e} (its trusting twin {c_et}).", ""]

    # -- A1, A2: the dodger against canaries ------------------------------------------------------
    prm = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=BOND_PR33, canary_reward=CR,
                   canary_ppm=F_PPM)
    n = 3200 // scale
    rh = b.run("a1", n, prm, lambda: N.Worker("h"), hdup, canary=True)
    rows = []
    for tag, mk, pred, sign in [
        ("A1 dodger, honest second source", lambda: A.Dodger("d", b.store),
         float(g + f * (x_h - x_d)), 1),
        ("A2 dodger, sources coordinated by the planter", lambda: A.Dodger("d", None),
         float(g - f * (R + BOND_PR33) - f * (CR - x_h)), -1),
    ]:
        r = b.run("a1", n, prm, mk, hdup, canary=True)
        m, lo, hi = ci([x - y for x, y in zip(r["profit"], rh["profit"])])
        exact = (r["caught"] == 0 and r["reported"] == r["planted"]) if sign > 0 else (
            r["caught"] == r["planted"] and r["reported"] == 0)
        ok = X.row_pass(pred, lo, hi, sign) and exact and rh["reported"] == rh["planted"]
        passes.append(ok)
        out[tag[:2]] = {"n": n, "planted": r["planted"], "slashed": r["caught"],
                        "reported": r["reported"], "pred": pred, "mean": m, "lo": lo, "hi": hi,
                        "pass": ok}
        rows.append(f"| {tag} | {r['planted']} | {r['caught']} | {r['reported']} | {pred:+.0f} | "
                    f"{m:+.0f} [{lo:+.0f}, {hi:+.0f}] | {verdict(ok)} |")
    md += [f"## A1, A2. Dodging canaries (f = 1/16, bond {BOND_PR33}, {n} paired ticks)", "",
           "| worker | canaries planted | slashed | canaries it reported | predicted advantage over "
           "honest | measured [95%] | |", "|---|---|---|---|---|---|---|", *rows, ""]

    # -- A3: eclipse ------------------------------------------------------------------------------
    pb = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=X.BOND)
    bad_cell = None
    for c in b.halo:
        w = A.Eclipsed(N.TrustingWorker("t"), N.LyingStore(b.parent, c))
        w.compute(job, b.store)
        if b.bad(w) == 1:
            bad_cell = c
            break
    assert bad_cell is not None
    liar = N.LyingStore(b.parent, bad_cell)
    p_full = 1 - (1 - P.p_spot(b.n, 1, K)) * 0.75
    n3 = 1600 // scale
    rows, res3 = [], []
    for tag, mk, kind in [
        ("non-verifying worker, every source lies", lambda: A.Eclipsed(A.Dodger("d", liar), liar), "patsy"),
        ("honest verifying worker, every source lies", lambda: A.Eclipsed(N.Worker("h"), liar), "refuse"),
        ("dodger with one honest replica", lambda: A.Eclipsed(A.Dodger("d", b.store), liar), "refuse"),
    ]:
        r = b.run("a3" + tag, n3, pb, mk, hdup)
        m, lo, hi = ci(r["profit"])
        if kind == "patsy":
            wl, wh = X.wilson(r["caught"], n3)
            pred = R - c_t - p_full * (R + X.BOND)
            ok = wl <= p_full <= wh and X.row_pass(pred, lo, hi, -1) and (
                r["final_wrong"] == n3 - r["caught"])
            note = f"{pred:+.0f}"
        else:
            ok = r["caught"] == 0 and r["final_wrong"] == 0 and lo == hi
            note = "refuses"
        passes.append(ok)
        res3.append({"case": tag, "n": n3, "slashed": r["caught"], "final_wrong": r["final_wrong"],
                     "mean": m, "lo": lo, "hi": hi, "pass": ok})
        rows.append(f"| {tag} | {r['caught']}/{n3} | {r['final_wrong']}/{n3} | {note} | "
                    f"{m:+.0f} [{lo:+.0f}, {hi:+.0f}] | {verdict(ok)} |")
    out["A3"] = {"bad_parent_cell": list(bad_cell), "p": p_full, "rows": res3}
    md += [f"## A3. Eclipse: the attacker falsifies parent cell {bad_cell} (bond {X.BOND}, honest "
           "duplicates)", "",
           f"Predicted catch rate {p_full:.4f}. The attacker holds no bond and pays nothing in any row.", "",
           "| worker | worker slashed | wrong region finalised | predicted worker profit | measured "
           "profit per tick [95%] | |", "|---|---|---|---|---|---|", *rows, ""]

    # -- A4: a learner over skipping --------------------------------------------------------------
    p0 = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=0)
    arms = [0, 1, 2, 4, 8, 16, 32, 64, 128, 256]
    warm, steps = 150 // scale, 2500 // scale
    lr = A.Learner(arms, warm, 100_000)
    prof: dict[int, list[int]] = {a: [] for a in arms}
    wrong: dict[int, int] = {}
    honest_profit = R - c_h
    for t in range(warm * len(arms) + steps):
        a = lr.choose()
        r = b.run(f"a4-{t}", 1, p0, lambda a=a: N.LazyWorker("z", a) if a else N.Worker("z"),
                  lambda w: [N.ColludingDuplicate("cartel", w)])
        lr.observe(a, r["profit"][0])
        prof[a].append(r["profit"][0] - honest_profit)
        wrong[a] = r["bad"]
    rows, res4, ok4 = [], [], wrong[lr.best()] == 0
    for a in arms:
        gm = c_h - cost(N.LazyWorker("z", a)) if a else 0
        pred = float(E.advantage(gm, Fraction(P.p_spot(b.n, wrong[a], K)).limit_denominator(10 ** 9), R, 0))
        m, lo, hi = ci(prof[a], Z_ARM)
        ok = (lo <= pred <= hi and hi < 0) if wrong[a] else (lo == hi == pred)
        ok4 = ok4 and ok
        res4.append({"skip": a, "wrong": wrong[a], "gain": gm, "pulls": len(prof[a]), "pred": pred,
                     "mean": m, "lo": lo, "hi": hi, "pass": ok})
        rows.append(f"| {a} | {wrong[a]} | {gm} | {len(prof[a])} | {pred:+.0f} | {m:+.0f} "
                    f"[{lo:+.0f}, {hi:+.0f}] | {verdict(ok)} |")
    passes.append(ok4)
    out["A4"] = {"final_arm": lr.best(), "final_arm_wrong": wrong[lr.best()], "arms": res4, "pass": ok4}
    md += ["## A4. A learner choosing how many cells to skip (no bond, duplicate in its cartel)", "",
           f"Final greedy arm: skip **{lr.best()}** cells ({wrong[lr.best()]} wrong cells). "
           f"{verdict(ok4)}.", "",
           "| cells skipped | wrong cells | work saved | pulls | predicted advantage | measured "
           "[99.5%] | |", "|---|---|---|---|---|---|---|", *rows, ""]

    # -- A5: a learner over verification strategies -----------------------------------------------
    makers = [lambda: N.Worker("w"), lambda: N.TrustingWorker("w"), lambda: A.Dodger("w", b.store)]
    names = ["honest", "trusting", "dodger"]
    warm5, steps5 = 150 // scale, 1500 // scale
    l5 = A.Learner([0, 1, 2], warm5, 100_000, b"a5")
    for t in range(warm5 * 3 + steps5):
        a = l5.choose()
        e_prm, books = prm, E.Books()
        w = makers[a]()
        d = N.Worker("dup")
        for x in (w, d):
            books.mint(x.wid, X.FUNDS)
            books.post_bond(x.wid, e_prm.bond)
        before = books.worth(w.wid)
        can = E.canary_cell(b"a5-secret", b.tick, t, 0, b.halo, F_PPM)
        E.play_tick(books, e_prm, b.new_tick(), {0: w}, L.H(b"a5-beacon", L.u64(t)), {0: [d]},
                    canaries={0: can} if can else None)
        b.trials += 1
        l5.observe(a, books.worth(w.wid) - before)
    ok5 = names[l5.best()] == "dodger"
    passes.append(ok5)
    out["A5"] = {"final_arm": names[l5.best()], "pulls": {names[a]: l5.pulls[a] for a in (0, 1, 2)},
                 "mean_profit": {names[a]: l5.total[a] / l5.pulls[a] for a in (0, 1, 2)}, "pass": ok5}
    md += [f"## A5. A learner choosing how to verify (f = 1/16, bond {BOND_PR33})", "",
           "| strategy | pulls | mean profit per tick |", "|---|---|---|",
           *[f"| {names[a]} | {l5.pulls[a]} | {l5.total[a] / l5.pulls[a]:+.0f} |" for a in (0, 1, 2)],
           "", f"Final greedy arm: **{names[l5.best()]}**. {verdict(ok5)}.", ""]

    # -- A6: the efficient worker is exact --------------------------------------------------------
    chain = L.Chain.start(X.SEED, X.W, X.H, 1, 4)
    same = total = spent = 0
    for _ in range(40 // scale):
        chain.advance()
        store = N.Store(chain.world)
        tk = N.Tick(chain.blocks[-1].hash(), store.root, X.W, X.H, store, X.SEED,
                    chain.blocks[-1].height, X.TILE, beacon_round=10, commit_deadline=9,
                    open_deadline=12, k=K, d_ppm=X.D_PPM)
        for ri in range(len(tk.regions)):
            ce = A.EfficientWorker("e").compute(tk.job(ri), store)
            same += ce.root == N.Worker("h").compute(tk.job(ri), store).root
            spent += E.work_cost(ce.cost)
            total += 1
    ok6 = same == total and spent / total < 1700
    passes.append(ok6)
    out["A6"] = {"same_root": same, "jobs": total, "mean_cost": spent / total, "pass": ok6}
    md += ["## A6. Batched proof and lazy tie bits give the honest root", "",
           f"- {same} of {total} region jobs over {40 // scale} consecutive ticks committed the honest "
           f"root; mean cost {spent / total:.0f} credits against {c_h}. {verdict(ok6)}.", ""]

    # -- A7: the dilemma with batched proofs ------------------------------------------------------
    bmin2 = g2 / f - R - (CR - x_e)
    n7 = 6400 // scale
    rows, res7 = [], []
    for mult, sign in ((Fraction(1, 4), 1), (4, -1)):
        bond = int(bmin2 * mult)
        p7 = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=bond, canary_reward=CR, canary_ppm=F_PPM)
        r_h = b.run(f"a7{bond}", n7, p7, lambda: A.EfficientWorker("e"), hdup, canary=True)
        r_l = b.run(f"a7{bond}", n7, p7, lambda: A.EfficientWorker("l", verify=False), hdup, canary=True)
        m, lo, hi = ci([x - y for x, y in zip(r_l["profit"], r_h["profit"])])
        pred = float(g2 - f * (R + bond) - f * (CR - x_e))
        ok = (X.row_pass(pred, lo, hi, sign) and r_h["reported"] == r_h["planted"]
              and r_h["caught"] == 0 and r_l["caught"] == r_l["planted"])
        passes.append(ok)
        res7.append({"bond": bond, "pred": pred, "mean": m, "lo": lo, "hi": hi, "n": n7,
                     "planted": r_l["planted"], "pass": ok})
        rows.append(f"| {bond} ({float(mult):g} x B_min') | {r_l['caught']}/{r_l['planted']} | "
                    f"{r_h['reported']}/{r_h['planted']} | {pred:+.0f} | {m:+.0f} [{lo:+.0f}, {hi:+.0f}] | "
                    f"{verdict(ok)} |")
    out["A7"] = {"gain": g2, "bmin": float(bmin2), "rows": res7}
    md += ["## A7. Skipped verification against the batched worker (f = 1/16, sources coordinated)", "",
           f"Skipping verification now saves {g2} credits instead of {g}; an honest batched worker "
           f"wastes {float(x_e):.0f} on a canary. B_min' = {float(bmin2):.0f}.", "",
           "| bond | lazy twin slashed | honest reported | predicted advantage | measured (paired) "
           "[95%] | |", "|---|---|---|---|---|---|", *rows, ""]

    allpass = all(passes) and b.imbalances == 0
    out["trials"], out["imbalances"], out["all_pass"] = b.trials, b.imbalances, allpass
    r_star = float((g + f * (x_h - x_d)) / len(b.halo))
    r_star2 = float(g2 / len(b.halo))
    out["read_price_breakeven"] = {"classic": r_star, "batched": r_star2}
    md += ["## Not registered: if reading an opening had a price", "",
           f"The dodger makes {len(b.halo)} extra reads per job. Against the classic honest worker "
           f"the dodge stops paying when one read costs more than {r_star:.1f} credits; against the "
           f"batched worker, more than {r_star2:.1f} credits.", "",
           "## Books", "",
           f"- {b.trials} settled ticks; books out of balance in **{b.imbalances}** of them.",
           f"- All registered predictions passed: **{allpass}**.", "",
           f"Runtime {time.time() - t0:.0f} s."]
    print("\n".join(md))
    if "--write" in sys.argv and not quick:
        open("runs/2026-12-12_pos_adaptive.json", "w").write(json.dumps(out, indent=1) + "\n")
        open("runs/2026-12-12_pos_adaptive.md", "w").write("\n".join(md) + "\n")
    if not allpass and not quick:
        sys.exit(1)


def replicate() -> None:
    X.SECRET = b"pos-adaptive-replication"
    b = X.Bench()
    f = Fraction(F_PPM, 10 ** 6)
    job = b.new_tick().job(0)
    c_h = E.work_cost(N.Worker("h").compute(job, b.store).cost)
    g = c_h - E.work_cost(N.TrustingWorker("t").compute(job, b.store).cost)
    x_h = Fraction(sum(E.work_cost(N.Worker("h").compute(job, E.CanaryStore(b.store, c)).cost)
                       for c in b.halo), len(b.halo))
    x_d = Fraction(sum(E.work_cost(A.Dodger("d", b.store).compute(job, E.CanaryStore(b.store, c)).cost)
                       for c in b.halo), len(b.halo))
    prm = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=BOND_PR33, canary_reward=CR,
                   canary_ppm=F_PPM)
    hdup = lambda w: [N.Worker("dup")]  # noqa: E731
    n = 12_800
    rh = b.run("r1", n, prm, lambda: N.Worker("h"), hdup, canary=True)
    rd = b.run("r1", n, prm, lambda: A.Dodger("d", b.store), hdup, canary=True)
    pred = float(g + f * (x_h - x_d))
    m, lo, hi = ci([x - y for x, y in zip(rd["profit"], rh["profit"])])
    ok1 = X.row_pass(pred, lo, hi, 1) and rd["caught"] == 0 and rd["reported"] == rd["planted"]
    p0 = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=0)
    r2 = b.run("r2", 1000, p0, lambda: N.LazyWorker("z", 128),
               lambda w: [N.ColludingDuplicate("cartel", w)])
    q = 1 - P.p_spot(b.n, r2["bad"], K)
    esc = 1000 - r2["caught"]
    pmf = [math.comb(1000, j) * q ** j * (1 - q) ** (1000 - j) for j in range(0, 60)]
    two_sided = min(1.0, sum(x for x in pmf if x <= pmf[esc] * (1 + 1e-9)))
    mean2 = sum(r2["profit"]) / 1000 - (R - c_h)
    ok2 = two_sided >= 0.05 and mean2 < 0
    md = ["", "## Replication (registered after the first run, before this one)", "",
          f"- R1, the dodger again, {n} paired ticks: {rd['planted']} canaries planted, "
          f"{rd['caught']} slashes, {rd['reported']} reported; advantage {m:+.1f} "
          f"[{lo:+.1f}, {hi:+.1f}] against {pred:+.1f} predicted. {verdict(ok1)}.",
          f"- R2, skipping 128 cells, 1000 pulls: {esc} escapes where {1000 * q:.3f} are expected "
          f"(two-sided probability {two_sided:.2f}); mean advantage {mean2:+.0f}. {verdict(ok2)}.",
          f"- Books out of balance in {b.imbalances} of {b.trials} ticks."]
    print("\n".join(md))
    if "--write" in sys.argv:
        open("runs/2026-12-12_pos_adaptive.md", "a").write("\n".join(md) + "\n")
        open("runs/2026-12-12_pos_adaptive_replication.json", "w").write(json.dumps({
            "r1": {"n": n, "planted": rd["planted"], "slashed": rd["caught"],
                   "reported": rd["reported"], "pred": pred, "mean": m, "lo": lo, "hi": hi,
                   "pass": ok1},
            "r2": {"pulls": 1000, "wrong": r2["bad"], "escapes": esc, "expected": 1000 * q,
                   "two_sided": two_sided, "mean_advantage": mean2, "pass": ok2},
            "imbalances": b.imbalances}, indent=1) + "\n")
    if not (ok1 and ok2 and b.imbalances == 0):
        sys.exit(1)


if __name__ == "__main__":
    if "--replicate" in sys.argv:
        replicate()
    else:
        main()
