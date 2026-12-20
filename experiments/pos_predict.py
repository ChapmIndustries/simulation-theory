"""Caching and prediction against Proof of Simulation (simtheory.pos_predict).

Asked for by the outside review of PRs 39 and 40 (ChatGPT, 2026-12-12: the economics should
cover caches and probabilistic predictors). PR 39 argued that no compute-skipping strategy with
a wrong cell beats the batched lazy worker, because a guessed cell saves at most its own update.
That argument held the verification and the commitment fixed. A worker that replays a whole
cached region skips those too.

BENCH. Box 64x64 FHP-I, 16 regions of 256 cells, 192 ticks, vacuum with 1 particle ("world 1")
or 4 particles ("world 4") placed by ``pos_predict.sparse_world``. REWARD 6000, honest duplicate
with probability d = 1/4. Audit U: 16 uniform spot cells (as in PRs 33 and 39). Audit S, same
budget: 8 uniform cells plus 8 among the *active* cells (cells whose own or source parent value
is non-zero). The cheat is ``Replayer`` with the vacuum tree: it commits "still empty" for every
job and reads nothing (cost 0). The honest baseline is ``CachingWorker``. Every trial is one real
``pos_net`` tick settled in integer books by ``pos_econ.play_tick``.

KNOWN BEFORE REGISTRATION (``--dry``: deterministic counts, no audit of the cheat is drawn).
(The harness was also smoke-tested once in ``--quick`` mode before registration: 16 ticks, 2
audits per wrong guess, 160 audited wrong guesses in all; quick mode now draws from separate
beacon labels, so the registered run shares no audit with it.)
The honest caching worker commits the true root on 3072 of 3072 region-ticks in both worlds and
pays 808 credits on a cache hit (the batch verification), 1576 on a miss; mean g = 830 (world 1),
874 (world 4). The vacuum guess is wrong on 192 region-ticks of world 1 (e = 1/16; always one
wrong cell; 2, 5 or 7 active cells) and on 672 of world 4 (e = 0.21875; one wrong cell on 579,
two on 93; up to 14 active cells). Every wrong cell is an active cell. On the dense bench of
PR 33 the one-cell flip is at leaf 81 and all 256 cells are active.

REGISTERED 2026-12-13, BEFORE THE FIRST RUN WITH AUDITS

C1  THE HOLE. World 1, audit U, no bond (the case PR 39 said needs no bond): the replayer's
    advantage over the honest caching worker is g - e p R = +718.67 credits per region-tick
    (p = 19/64), whole 95% interval positive.
C2  THE BENCH BOND DOES NOT CLOSE IT. Same at bond 20,000: +347.58, whole interval positive.
    Of 9600 audited wrong guesses (192 x 50), 2850 are caught and 6750 become final; the caught
    count is within 1.96 standard deviations (44.8) of 2850.
C3  A BOND ABOVE B* = g / (e p) - R = 38,733 DOES. At bond 151,000: -2083.09, whole interval
    negative.
C4  THE BOND THAT DETERS DEPENDS ON HOW EMPTY THE REGION IS. World 4, audit U: +476.34 with no
    bond (interval positive) and -849.20 at bond 20,000 (interval negative): the bond that fails
    in world 1 (C2) deters in world 4, where B* = 7,187. Caught count at bond 20,000 within
    1.96 sd of 5090.07 of 16,800 (672 x 25).
C5  AUDITING WHERE THE MATTER IS CATCHES EVERY MISS. World 1, audit S, bond 20,000: 9600 of 9600
    wrong guesses caught, 0 wrong regions final, advantage exactly g - e (R + bond) = -795.00
    (no interval: the outcome does not depend on the beacon).
C6  World 4, audit S, bond 20,000: advantage -4710.80, whole interval negative; caught count
    within 1.96 sd of 16,496.64 of 16,800 (U: 5090.07).
C7  THE SPLIT COSTS DENSE REGIONS NOTHING MEASURABLE. Dense bench, one flipped cell, 2000 ticks
    per audit: catch rate 0.2969 under U and 0.2961 under S; each Wilson 95% interval contains
    its value.

PASS RULE. An advantage is the stratified mean over all 3072 region-ticks (50 or 25 audits where
the guess is wrong, one where it is right, where the result cannot depend on the beacon and is
asserted); its 95% interval (z = 1.96, variance from the wrong region-ticks) must contain the
prediction and have the stated sign. Counts stated as exact must be exact; other counts are
judged against the sum of the per-trial probabilities with its binomial-sum standard deviation.
Books must balance in every tick. A failed row is reported as failed.
Not registered, reported: audit cost per region-tick under U and S; how g moves with a serving fee.

Usage: python experiments/pos_predict.py --dry | [--quick] [--write]
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
from fractions import Fraction

from simtheory import pos_bench as X

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_adaptive as A
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_predict as PR

SEED = bytes(range(32))
W = H = 64
TILE = 16
T = 192
K = 16                 # uniform audit: 16 cells
K_U, K_A = 8, 8        # split audit: 8 uniform + 8 among active cells (same budget)
D_PPM = 250_000
D = Fraction(1, 4)
R = 6000
BOND = 20_000
FUNDS = 10 ** 12
RESUME = "/tmp/pos_predict_resume.json"


class Sparse:
    """A vacuum box with ``particles`` particles, T ticks; everything deterministic is cached."""

    def __init__(self, particles: int, ticks: int = T):
        self.particles, self.ticks = particles, ticks
        self.regions = P.regions(W, H, TILE)
        self.keys = [sorted(c, key=lambda x: (x[1], x[0])) for c in self.regions]
        self.vac = [PR.vacuum_tree(c) for c in self.regions]
        self.worlds = [PR.sparse_world(SEED, W, H, particles)]
        for t in range(ticks):
            self.worlds.append(L.step(self.worlds[t], SEED, t)[1])
        self.stores: dict[int, N.Store] = {}
        self.strata: dict[tuple[int, int], tuple[int, int, int]] = {}   # (t, region) -> (m, a, m_a)
        for t in range(ticks):
            w, nxt = self.worlds[t], self.worlds[t + 1]
            par = {(q, r): w.get(q, r) for r in range(H) for q in range(W)}
            for ri, keys in enumerate(self.keys):
                act = PR.active_cells(par, keys, W, H)
                m = sum(1 for c in keys if nxt.get(*c))
                ma = sum(1 for i in act if nxt.get(*keys[i]))
                self.strata[(t, ri)] = (m, len(act), ma)

    def store(self, t: int) -> N.Store:
        if t not in self.stores:
            if len(self.stores) > 4:
                self.stores.pop(min(self.stores))
            self.stores[t] = N.Store(self.worlds[t])
        return self.stores[t]

    def tick(self, t: int, mode: str) -> N.Tick:
        st = self.store(t)
        ph = L.H(b"x-predict-parent", st.root + L.u64(t))
        args = (ph, st.root, W, H, st, SEED, t, TILE)
        if mode == "U":
            return N.Tick(*args, beacon_round=10, commit_deadline=9, open_deadline=12, k=K, d_ppm=D_PPM)
        return PR.ActiveTick(*args, beacon_round=10, commit_deadline=9, open_deadline=12, k=K_U,
                             d_ppm=D_PPM, k_active=K_A)

    def truth_root(self, t: int, ri: int) -> bytes:
        nxt = self.worlds[t + 1]
        return P.Tree({c: nxt.get(*c) for c in self.regions[ri]}).root

    def p(self, t: int, ri: int, mode: str) -> Fraction:
        m, a, ma = self.strata[(t, ri)]
        if mode == "U":
            return PR.p_catch(TILE * TILE, m, K, D)
        return PR.p_catch(TILE * TILE, m, K_U, D, a, ma, K_A)


def play(sp: Sparse, t: int, ri: int, mode: str, bond: int, w: N.Worker, beacon: bytes):
    """One real tick for one region, settled in fresh books. Returns (profit, settlement, tick)."""
    params = E.Params(reward=R, dup_reward=R, bond=bond)
    books = E.Books()
    dup = A.EfficientWorker("dup")
    for x in (w, dup):
        books.mint(x.wid, FUNDS)
        books.post_bond(x.wid, bond)
    before = books.worth(w.wid)
    tick = sp.tick(t, mode)
    s = E.play_tick(books, params, tick, {ri: w}, beacon, {ri: [dup]})[ri]
    books.check()
    return books.worth(w.wid) - before, s, tick


def honest_pass(sp: Sparse) -> dict:
    """The caching honest worker on every region-tick, in time order, through the protocol."""
    cache: dict = {}
    cost: dict[tuple[int, int], int] = {}
    exact = hits = 0
    hit_costs, miss_costs = set(), set()
    for t in range(sp.ticks):
        for ri in range(len(sp.regions)):
            w = PR.CachingWorker("honest", cache)
            prof, s, _ = play(sp, t, ri, "U", BOND, w, L.H(b"x-predict-honest", L.u64(t) + L.u32(ri)))
            c = R - prof
            assert s.paid == R and not s.slashed, "the honest caching worker was not paid"
            exact += w.tree is not None and w.tree.root == sp.truth_root(t, ri)
            hits += w.hit
            (hit_costs if w.hit else miss_costs).add(c)
            cost[(t, ri)] = c
    return {"cost": cost, "exact": exact, "hits": hits, "hit_costs": sorted(hit_costs),
            "miss_costs": sorted(miss_costs), "total": sum(cost.values())}


def predicted(sp: Sparse, mode: str, bond: int, honest_total: int) -> dict:
    n = len(sp.strata)
    loss = sum((sp.p(*s, mode) for s, v in sp.strata.items() if v[0]), Fraction(0))
    wrong = sum(1 for v in sp.strata.values() if v[0])
    g = Fraction(honest_total, n)
    return {"g": g, "e": Fraction(wrong, n), "ep": loss / n,
            "adv": g - loss / n * (R + bond), "wrong_strata": wrong,
            "bstar": PR.deterring_bond(g, loss / n, R)}


def replay_run(sp: Sparse, mode: str, bond: int, reps: int, honest: dict, label: str) -> dict:
    """The vacuum replayer on every region-tick: ``reps`` audits where its guess is wrong, one
    where it is right (the outcome is then the same for every beacon, and is asserted)."""
    n = len(sp.strata)
    adv_sum = 0.0
    var_sum = 0.0
    caught = trials = final_wrong = 0
    exp_c = Fraction(0)
    var_c = Fraction(0)
    audit_cost = 0.0   # stratified like the advantage: mean per region-tick, then over region-ticks
    for (t, ri), (m, _a, _ma) in sorted(sp.strata.items()):
        h_prof = R - honest["cost"][(t, ri)]
        profs = []
        acost = 0
        for j in range(reps if m else 1):
            beacon = L.H(b"x-predict-beacon", label.encode() + L.u64(t) + L.u32(ri) + L.u64(j))
            prof, s, tick = play(sp, t, ri, mode, bond, PR.Replayer("cheat", sp.vac[ri]), beacon)
            profs.append(prof)
            acost += E.work_cost(tick.audit_cost)
            if m:
                trials += 1
                caught += s.reason == "caught"
                final_wrong += bool(s.paid and not s.slashed)
            else:
                assert prof == R and not s.slashed, "a right guess was not paid in full"
        mean = sum(profs) / len(profs)
        audit_cost += acost / len(profs)
        adv_sum += mean - h_prof
        if m and len(profs) > 1:
            var_sum += sum((x - mean) ** 2 for x in profs) / (len(profs) - 1) / len(profs)
            p = sp.p(t, ri, mode)
            exp_c += reps * p
            var_c += reps * p * (1 - p)
    half = 1.96 * math.sqrt(var_sum) / n
    return {"label": label, "mode": mode, "bond": bond, "adv": adv_sum / n, "lo": adv_sum / n - half,
            "hi": adv_sum / n + half, "trials": trials, "caught": caught, "final_wrong": final_wrong,
            "exp_caught": float(exp_c), "sd_caught": math.sqrt(var_c),
            "audit_cost": audit_cost / n}


def dense_flip(mode: str, trials: int) -> dict:
    """Regression on PR 33's dense bench: one flipped cell, uniform audit against split audit."""
    b = X.Bench()
    probe = N.FlipCheater("c", 1)
    probe.compute(b.new_tick().job(0), b.store)
    assert probe.tree is not None
    keys = probe.tree.keys
    wrong = [i for i, c in enumerate(keys) if probe.tree.values[i] != b.truth[c]]
    par = {(q, r): b.parent.get(q, r) for r in range(X.H) for q in range(X.W)}
    act = PR.active_cells(par, keys, X.W, X.H)
    ma = sum(1 for i in wrong if i in set(act))
    if mode == "U":
        p = PR.p_catch(b.n, len(wrong), K, D)
    else:
        p = PR.p_catch(b.n, len(wrong), K_U, D, len(act), ma, K_A)
    caught = 0
    args = (b.ph, b.store.root, X.W, X.H, b.store, X.SEED, b.tick, X.TILE)
    kw = {"beacon_round": 10, "commit_deadline": 9, "open_deadline": 12, "d_ppm": D_PPM}
    for i in range(trials):
        tick = (N.Tick(*args, k=K, **kw) if mode == "U"
                else PR.ActiveTick(*args, k=K_U, k_active=K_A, **kw))
        books = E.Books()
        w, dup = N.FlipCheater("c", 1), A.EfficientWorker("dup")
        for x in (w, dup):
            books.mint(x.wid, FUNDS)
            books.post_bond(x.wid, BOND)
        s = E.play_tick(books, E.Params(reward=R, dup_reward=R, bond=BOND), tick, {0: w},
                        L.H(b"x-predict-dense", mode.encode() + L.u64(i)), {0: [dup]})[0]
        caught += s.reason == "caught"
    return {"mode": mode, "trials": trials, "caught": caught, "p": float(p), "wrong": len(wrong),
            "active": len(act), "wrong_active": ma, "wilson": X.wilson(caught, trials)}


RUNS = [  # (world particles, audit, bond, reps on wrong region-ticks)
    (1, "U", 0, 50), (1, "U", BOND, 50), (1, "U", 151_000, 50), (1, "S", BOND, 50),
    (4, "U", 0, 25), (4, "U", BOND, 25), (4, "S", BOND, 25),
]


def dry() -> None:
    for npart in (1, 4):
        sp = Sparse(npart)
        hon = honest_pass(sp)
        hist: dict = {}
        for v in sp.strata.values():
            hist[v] = hist.get(v, 0) + 1
        print(f"world {npart}: region-ticks {len(sp.strata)}, (m, active, m_active) counts {sorted(hist.items())}")
        print(f"  honest caching worker: exact {hon['exact']}, hits {hon['hits']}, hit cost {hon['hit_costs']}, "
              f"miss cost {hon['miss_costs']}, total {hon['total']}")
        for mode in ("U", "S"):
            for bond in (0, BOND, 151_000):
                pr = predicted(sp, mode, bond, hon["total"])
                exp_c = {reps: float(sum(reps * sp.p(*s, mode) for s, v in sp.strata.items() if v[0]))
                         for reps in (25, 50)}
                print(f"  {mode} bond {bond}: g {float(pr['g']):.3f} e {float(pr['e']):.5f} ep {float(pr['ep']):.6f} "
                      f"adv {float(pr['adv']):+.2f} B* {float(pr['bstar']):.0f} wrong strata {pr['wrong_strata']} "
                      f"expected caught at 25/50 reps {exp_c}")
    b = X.Bench()
    probe = N.FlipCheater("c", 1)
    probe.compute(b.new_tick().job(0), b.store)
    keys = probe.tree.keys
    wrong = [i for i, c in enumerate(keys) if probe.tree.values[i] != b.truth[c]]
    par = {(q, r): b.parent.get(q, r) for r in range(X.H) for q in range(X.W)}
    act = PR.active_cells(par, keys, X.W, X.H)
    print("dense bench: wrong", wrong, "active", len(act), "wrong active", sum(i in set(act) for i in wrong),
          "p U", float(PR.p_catch(b.n, 1, K, D)),
          "p S", float(PR.p_catch(b.n, 1, K_U, D, len(act), sum(i in set(act) for i in wrong), K_A)))


REG = {  # label -> registered advantage
    (1, "U", 0): 718.67, (1, "U", BOND): 347.58, (1, "U", 151_000): -2083.09, (1, "S", BOND): -795.00,
    (4, "U", 0): 476.34, (4, "U", BOND): -849.20, (4, "S", BOND): -4710.80,
}
REG_CAUGHT = {(1, "U", BOND): 2850.0, (4, "U", BOND): 5090.07, (4, "S", BOND): 16496.64}


def main() -> None:
    quick = "--quick" in sys.argv
    t0 = time.time()
    done: dict = {}
    if not quick and os.path.exists(RESUME):
        with open(RESUME) as fh:
            done = json.load(fh)
    out: dict = {"quick": quick, "runs": [], "honest": {}}
    worlds: dict[int, tuple[Sparse, dict]] = {}
    passes: list[bool] = []
    for npart, mode, bond, reps in RUNS:
        if npart not in worlds:
            sp = Sparse(npart, 16 if quick else T)
            hon = honest_pass(sp)
            worlds[npart] = (sp, hon)
            n = len(sp.strata)
            out["honest"][npart] = {"region_ticks": n, "exact": hon["exact"], "hits": hon["hits"],
                                    "hit_costs": hon["hit_costs"], "miss_costs": hon["miss_costs"],
                                    "total": hon["total"]}
            ok = hon["exact"] == n
            passes.append(ok)
            print(f"world {npart}: honest cache exact {hon['exact']}/{n} hits {hon['hits']} "
                  f"g {hon['total'] / n:.2f} {'pass' if ok else 'FAIL'}", flush=True)
        sp, hon = worlds[npart]
        key = f"{npart}-{mode}-{bond}"
        if key in done:
            r = done[key]
        else:
            r = replay_run(sp, mode, bond, 2 if quick else reps, hon, ("quick-" if quick else "") + key)
            if not quick:
                done[key] = r
                with open(RESUME, "w") as fh:
                    json.dump(done, fh)
        pr = predicted(sp, mode, bond, hon["total"])
        pred = float(pr["adv"])
        r = dict(r, world=npart, predicted=pred, registered=REG[(npart, mode, bond)],
                 bstar=float(pr["bstar"]), e=float(pr["e"]), g=float(pr["g"]))
        ok = True
        if not quick:
            assert abs(pred - r["registered"]) < 0.006, "closed form differs from the registration"
            exact = r["sd_caught"] == 0
            ok = (r["adv"] == pred if exact and r["lo"] == r["hi"] else
                  X.row_pass(pred, r["lo"], r["hi"], 1 if pred > 0 else -1))
            dev = abs(r["caught"] - r["exp_caught"])
            count_ok = dev == 0 if exact else dev <= 1.96 * r["sd_caught"]
            r["count_ok"] = count_ok
            if (npart, mode, bond) in REG_CAUGHT or exact:
                ok = ok and count_ok
            if exact:
                ok = ok and r["final_wrong"] == 0
        r["pass"] = ok
        passes.append(ok)
        out["runs"].append(r)
        print(f"world {npart} audit {mode} bond {bond}: adv {r['adv']:+.2f} [{r['lo']:+.2f}, {r['hi']:+.2f}] "
              f"pred {pred:+.2f}; caught {r['caught']}/{r['trials']} (exp {r['exp_caught']:.2f}, sd "
              f"{r['sd_caught']:.1f}); final wrong {r['final_wrong']}; audit cost {r['audit_cost']:.0f} "
              f"{'pass' if ok else 'FAIL'}  [{time.time() - t0:.0f}s]", flush=True)
    out["dense"] = []
    for mode in ("U", "S"):
        r = dense_flip(mode, 50 if quick else 2000)
        ok = quick or r["wilson"][0] <= r["p"] <= r["wilson"][1]
        r["pass"] = ok
        passes.append(ok)
        out["dense"].append(r)
        print(f"dense {mode}: caught {r['caught']}/{r['trials']} p {r['p']:.4f} wilson "
              f"[{r['wilson'][0]:.4f}, {r['wilson'][1]:.4f}] {'pass' if ok else 'FAIL'}", flush=True)
    out["all_pass"] = all(passes)
    out["seconds"] = round(time.time() - t0)
    print("ALL PASS" if all(passes) else "SOME ROWS FAILED", f"{time.time() - t0:.0f}s")
    if "--write" in sys.argv and not quick:
        with open("runs/2026-12-13_pos_predict.json", "w") as fh:
            json.dump(out, fh, indent=1)


if __name__ == "__main__":
    if "--dry" in sys.argv:
        dry()
    else:
        main()
