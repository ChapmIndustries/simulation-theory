"""Accountable serving: does a served lie now cost the liar? (simtheory.pos_serve)

Asked for by Grok's review of PR 39: a 9 for useful proof of work needs "one protocol change that
removes the external 'one honest replica' assumption". PR 39 measured the gap: under an eclipse a
non-verifying worker was slashed on 480 of 1600 ticks, a wrong region became final on the other
1120, and the attacker paid nothing. The change tested here: sources are bonded and sign every
response with a one-time hash signature; a signed response that fails against the parent root is
a fraud proof; signature canaries make workers check the signature.

Same bench as ``experiments/pos_econ.py`` and ``pos_adaptive.py``: box 32x32 FHP-I, one region of
256 cells, k = 16 spot audits, duplicate rate 25%, REWARD 6000, worker bond 20,000, bounty share
one half, the same falsified parent cell as PR 39's A3 (one wrong output cell, so the catch rate
is p = 1 - (15/16)(3/4) = 0.296875). Every trial is one real ``pos_net`` tick settled in integer
books.

KNOWN BEFORE REGISTRATION (deterministic operation counts from one dry run on this bench, no
random trials): checking a signature costs 266 hashes. Work per region: signature and Merkle
check 1810; signature only 1056; Merkle only 1544; neither 790. A worker that checks both spends
1020 before refusing a signed lie and 266 before refusing a bad signature. The ledger spends 1020
hashes to judge a claim.

PREDICTIONS, REGISTERED BEFORE THE RUN (this file is committed and pushed before its first run)

V1  THE LIAR PAYS. A signature-only worker (it does not check the Merkle proof) is served by a
    bonded source that signs a falsified parent cell; source bond 26,000 (reward + worker bond);
    honest duplicate; 1600 ticks. The worker is slashed at rate p = 0.2969 (Wilson interval);
    every slash is followed by an accepted claim (counts equal) that repays the worker 20,000;
    a wrong region is final on exactly the ticks it is not caught. Worker's mean profit
    (1 - p) 6000 - 1056 = +3163 per tick; source's mean loss p * 26000 = 7719 per tick.
V2  WITHOUT A VALID SIGNATURE THERE IS NO LIE TO FALL FOR. The same worker, same falsified
    cell, (a) response unsigned, (b) signed with a key that is not the registered one: it
    refuses on 1600 of 1600 ticks, 0 slashes, 0 wrong regions final; its profit is exactly 0
    per tick in (a) and exactly -266 in (b).
V3  VERIFYING IS PAID BY THE LIAR. The reference worker (signature and Merkle check) under the
    signed lie of V1: refuses 1600 of 1600, files 1600 accepted claims, receives the bounty
    13,000 each time: profit exactly +11,980 per tick; 0 wrong regions final; source loses
    exactly 26,000 per tick.
V4  AN HONEST SOURCE CANNOT BE FRAMED. Six kinds of forged claim against an honest source, 200
    each (its true response; a value changed after signing; a proof hash changed; the response
    to another region relabelled; the name of another registered source put on it; another key
    index put on it): 0 of 1200 accepted; both honest sources' bonds are untouched.
V5  SIGNED SERVING IS EXACT. With an honest signed source, the reference worker and the
    signature-only worker commit the honest root for all 4 regions on 40 consecutive ticks
    (160 of 160 each); mean cost of the reference worker below 2100 credits per region.
V6  SIGNATURE CANARIES CANNOT BE DODGED WITH A SECOND COPY. A worker that verifies every Merkle
    proof (so its inputs are certainly right, the strongest form of PR 39's dodger) but skips
    the signature saves g = 266. With signature canaries at f = 1/16 (honest source, honest
    duplicate, 3200 paired ticks) it is slashed on every canary and the reference worker
    reports every canary (counts exact). Its advantage over the reference worker is
    g - f (6000 + bond) - f (canary reward - 266):
      (a) bond 0, canary reward 5000:       -405 per tick
      (b) bond 20,000, canary reward 5000:  -1655 per tick
      (c) bond 0, canary reward 0:          -92 per tick
    each with its whole 95% interval negative. So the check is enforced with no bond at all.
V7  THE DETERRING SOURCE BOND. If a final wrong region is worth G = 10,000 to the attacker
    (PR 33's price of a wrong cell), serving a lie to a signature-only worker pays
    (1 - p) G - p B_s per tick, zero at B* = (1 - p) G / p = 23,684. At B_s = 5921 (B*/4):
    attacker +5273 per tick, whole interval positive, and the worker, repaid only 5921 of its
    20,000, makes (1 - p) 6000 - 1056 - p (20000 - 5921) = -1017. At B_s = 94,737 (4 B*):
    attacker -21,094, whole interval negative; worker +3163. 1600 ticks each.

PASS RULE: a 95% interval (z = 1.96) must contain the prediction and have the stated sign;
counts stated as exact or equal must be so; values stated as exact must be so in every tick;
V1's catch rate is judged by its Wilson interval. Books must balance in every tick. A failed
row is reported as failed.

Usage: python experiments/pos_serve.py [--quick] [--write]   (or --replicate [--write])

REPLICATION, REGISTERED AFTER THE FIRST RUN AND BEFORE ITS OWN (2026-12-12, 7:18 PM ET).
The first run (runs/2026-12-12_pos_serve.md) passed V1, V2(a), V4, V5 and V6(b) and failed six
rows by the letter of the rule. They stand as failed. Two causes, both mine:

* The registration treated the cost of a signature check as a constant, 266. It is
  260 + log2(number of one-time keys) hashes, and the dry run used 64 keys while the rows used
  4096 to 16384 (272 to 274). So V2(b) measured exactly -272 on every tick against "exactly
  -263/-266", and V3 exactly +11,974 against "exactly +11,980". The same wrong constant sat in
  the script's test for "paid in full" in V7, which therefore counted no gain for the attacker
  at all; from the recorded counts the attacker made +4935 and -22,207 per tick against +5273
  and -21,094 predicted. ``main`` is left as it ran, so that it reproduces the published table.
* V6 judged a mean whose only randomness is the number of canaries (176 fell where 200 were
  expected), the mistake PR 39's A1 already taught. Given 176 canaries the measured advantages
  (-316, -1416, -41) equal the formula to the credit; (c)'s interval reached +4.

Replication with fresh randomness (labels ``r...``, canary secrets ``pos-serve-replication-a``,
``-b``, ``-c``, so the three cases of R2 no longer share one canary schedule); h is the
height of the source's key tree in each row and s = 260 + h the cost of one signature check:

R1  V2(b) again, 1600 ticks: refuses every tick, profit exactly -s on every tick. V3 again,
    1600 ticks: refuses every tick, 1600 accepted claims, profit exactly 13,000 - s - 754 on
    every tick, source exactly -26,000, 0 wrong regions final.
R2  V6 again, 12,800 paired ticks per case, judged per tick and by count: on every tick without
    a canary the skipper's advantage is exactly +s; on every canary tick it is exactly
    2 s - (6000 + bond + canary reward); every canary slashes the skipper and is reported by the
    reference worker; the number of canaries has two-sided binomial probability of at least 5%
    under f = 1/16. The mean advantage is then negative in all three cases; expected values
    s - (6000 + bond + canary reward - s) / 16.
R3  V7 again, 1600 ticks per bond, the attacker's profit computed from the settlement itself
    (G for each tick on which the wrong region is final, minus what the source lost): +5273 at
    B_s = 5921, whole 95% interval positive; -21,094 at B_s = 94,737, whole interval negative;
    wrong regions final + slashes = 1600; claims = slashes. Worker's profit
    (1 - p) 6000 - (790 + s) - p max(0, 20000 - B_s) inside its interval.
"""

from __future__ import annotations

import json
import math
import sys
import time

import pos_econ as X

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_adaptive as A
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_serve as S

R, CR, K, BOND = X.REWARD, X.CANARY_REWARD, X.K, X.BOND
SECRET = b"pos-serve-2026-12-12"
F_PPM = 62_500
G_ATTACK = 10_000
SRC = "source"


def ci(xs: list[int], z: float = 1.96) -> tuple[float, float, float]:
    n = len(xs)
    m = sum(xs) / n
    var = sum((x - m) ** 2 for x in xs) / (n - 1) if n > 1 else 0.0
    half = z * math.sqrt(var / n)
    return m, m - half, m + half


def verdict(ok: bool) -> str:
    return "pass" if ok else "FAIL"


def height_for(n: int) -> int:
    return max(1, math.ceil(math.log2(n + 1)))


class Run:
    """One row: ``trials`` ticks of one worker against one source, in one set of books."""

    def __init__(self, b: X.Bench, label: str, trials: int, params: E.Params, source_bond: int,
                 make_source, make_worker, canaries: bool = False, canary_ppm: int = 0,
                 serves_per_tick: int = 1):
        self.reg = S.Registry()
        key = S.SourceKey(L.H(b"x-serve-key", label.encode()), height_for(trials * serves_per_tick * 2))
        self.reg.register(SRC, key)
        src = make_source(key)
        canary_src = S.CanarySigner(SRC, b.store, key, SECRET + label.encode())
        books = E.Books()
        self.books = books
        self.profit, self.src_profit = [], []
        self.slashed = self.claims = self.final_wrong = self.refused = 0
        self.repaid = self.bounty = self.planted = self.reported = self.skipped = 0
        self.imbalances = 0
        for i in range(trials):
            w = S.Served(make_worker(self.reg), src)
            dup = N.Worker("dup")
            for who, bond in [(w.wid, params.bond), ("dup", params.bond), (SRC, source_bond)]:
                if who not in books.balance:
                    books.mint(who, X.FUNDS)
                books.post_bond(who, bond)
            before, sbefore = books.worth(w.wid), books.worth(SRC)
            plant = canaries and E.canary_cell(SECRET, b.tick, i, 0, b.halo, canary_ppm) is not None
            beacon = L.H(b"serve-beacon", label.encode() + L.u64(i))
            o = S.play_signed_tick(books, params, self.reg, b.new_tick(), w, beacon, [dup],
                                   canary=canary_src if plant else None)
            try:
                books.check()
            except E.BooksError:
                self.imbalances += 1
            s = o.settlement
            self.profit.append(books.worth(w.wid) - before)
            self.src_profit.append(books.worth(SRC) - sbefore)
            self.slashed += bool(s.slashed)
            self.claims += o.claim.accepted
            self.repaid += o.claim.repaid
            self.bounty += o.claim.bounty
            self.planted += o.canary
            self.reported += o.canary_reported
            self.skipped += o.skipped_check
            committed = w.tree is not None and not o.skipped_check
            self.refused += not committed
            self.final_wrong += bool(committed and b.bad(w) and s.paid and not s.slashed)
        b.trials += trials
        b.imbalances += self.imbalances


def main() -> None:
    quick = "--quick" in sys.argv
    scale = 8 if quick else 1
    t0 = time.time()
    b = X.Bench()
    job = b.new_tick().job(0)
    passes: list[bool] = []
    out: dict = {"quick": quick, "reward": R, "bond": BOND, "k": K}
    md = ["# Accountable serving: a served lie is paid for by whoever served it", "",
          "Date 2026-12-12. Code: `src/simtheory/pos_serve.py`, `experiments/pos_serve.py` (predictions "
          "registered in its docstring and pushed before the first run). Same bench as the adaptive-"
          f"cheating note: box 32x32, one region of 256 cells, k = {K}, d = 25%, reward {R}, worker "
          f"bond {BOND}.", ""]

    # the falsified parent cell of PR 39's A3: first halo cell whose lie makes one output cell wrong
    bad_cell = None
    for c in b.halo:
        w0 = A.Eclipsed(N.TrustingWorker("t"), N.LyingStore(b.parent, c))
        w0.compute(job, b.store)
        if b.bad(w0) == 1:
            bad_cell = c
            break
    assert bad_cell is not None
    lying = N.LyingStore(b.parent, bad_cell)
    p = 1 - (1 - P.p_spot(b.n, 1, K)) * 0.75
    pb = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=BOND)
    n = 1600 // scale

    # deterministic costs, re-measured
    k0 = S.SourceKey(b"dry", 3)
    reg0 = S.Registry()
    reg0.register(SRC, k0)
    hs = S.SignedStore(SRC, b.store, k0)
    cost = lambda cs, v: E.work_cost(S.SignedWorker("w", reg0, cs, v).compute(job, hs).cost)  # noqa: E731
    c_ref, c_sig, c_mer, c_none = cost(True, True), cost(True, False), cost(False, True), cost(False, False)
    g_sig = c_ref - c_mer
    out["costs"] = {"reference": c_ref, "signature_only": c_sig, "merkle_only": c_mer, "neither": c_none}
    md += [f"Work per region, in credits: signature and Merkle check {c_ref}; signature only {c_sig}; "
           f"Merkle only {c_mer}; neither {c_none}. Checking a signature costs {g_sig}.", ""]

    sig_only = lambda reg: S.SignedWorker("w", reg, True, False)   # noqa: E731
    reference = lambda reg: S.SignedWorker("w", reg, True, True)   # noqa: E731
    signed_liar = lambda key: S.SignedStore(SRC, lying, key)       # noqa: E731

    # -- V1 ---------------------------------------------------------------------------------------
    bs = R + BOND
    r = Run(b, "v1", n, pb, bs, signed_liar, sig_only)
    m, lo, hi = ci(r.profit)
    sm, slo, shi = ci(r.src_profit)
    wl, wh = X.wilson(r.slashed, n)
    pred_w, pred_s = (1 - p) * R - c_sig, -p * bs
    ok = (wl <= p <= wh and r.claims == r.slashed and r.repaid == BOND * r.slashed
          and r.final_wrong == n - r.slashed and X.row_pass(pred_w, lo, hi, +1)
          and X.row_pass(pred_s, slo, shi, -1))
    passes.append(ok)
    out["V1"] = {"n": n, "p": p, "slashed": r.slashed, "claims": r.claims, "repaid": r.repaid,
                 "final_wrong": r.final_wrong, "worker": [m, lo, hi], "source": [sm, slo, shi],
                 "pred_worker": pred_w, "pred_source": pred_s, "pass": ok}
    md += [f"## V1. The liar pays (signed lie in parent cell {bad_cell}, source bond {bs})", "",
           f"- Worker slashed on {r.slashed} of {n} ticks (predicted rate {p:.4f}, Wilson "
           f"[{wl:.4f}, {wh:.4f}]); claims accepted {r.claims}; repaid {r.repaid} in all.",
           f"- Wrong region final on {r.final_wrong} ticks ({n} - {r.slashed} = {n - r.slashed}).",
           f"- Worker profit per tick {m:+.0f} [{lo:+.0f}, {hi:+.0f}], predicted {pred_w:+.0f}.",
           f"- Source profit per tick {sm:+.0f} [{slo:+.0f}, {shi:+.0f}], predicted {pred_s:+.0f}.",
           f"- {verdict(ok)}.", ""]

    # -- V2 ---------------------------------------------------------------------------------------
    rows, res = [], []
    for tag, mk, exact in [
        ("unsigned", lambda key: S.UnsignedStore(SRC, lying, key), 0),
        ("signed with an unregistered key",
         lambda key: S.SignedStore(SRC, lying, S.SourceKey(b"x-not-registered", height_for(2 * n))), -g_sig),
    ]:
        r = Run(b, "v2" + tag, n, pb, bs, mk, sig_only)
        ok = (r.refused == n and r.slashed == 0 and r.final_wrong == 0
              and all(x == exact for x in r.profit) and all(x == 0 for x in r.src_profit))
        passes.append(ok)
        res.append({"case": tag, "refused": r.refused, "slashed": r.slashed,
                    "final_wrong": r.final_wrong, "profit": r.profit[0], "pass": ok})
        rows.append(f"| {tag} | {r.refused}/{n} | {r.slashed} | {r.final_wrong} | {exact:+d} | "
                    f"{min(r.profit):+d} to {max(r.profit):+d} | {verdict(ok)} |")
    out["V2"] = res
    md += ["## V2. A lie without a valid signature (signature-only worker)", "",
           "| response | refused | slashed | wrong region final | predicted profit per tick | measured | |",
           "|---|---|---|---|---|---|---|", *rows, ""]

    # -- V3 ---------------------------------------------------------------------------------------
    r = Run(b, "v3", n, pb, bs, signed_liar, reference)
    bounty = bs * pb.bounty_ppm // E.PPM
    c_refuse = -min(r.profit) + bounty
    ok = (r.refused == n and r.claims == n and r.bounty == bounty * n and r.final_wrong == 0
          and r.slashed == 0 and all(x == bounty - 1020 for x in r.profit)
          and all(x == -bs for x in r.src_profit))
    passes.append(ok)
    out["V3"] = {"n": n, "refused": r.refused, "claims": r.claims, "bounty_each": bounty,
                 "profit": r.profit[0], "work_before_refusing": c_refuse,
                 "source": r.src_profit[0], "final_wrong": r.final_wrong, "pass": ok}
    md += ["## V3. The reference worker under the same signed lie", "",
           f"- Refused on {r.refused} of {n} ticks; {r.claims} claims accepted; bounty {bounty} each.",
           f"- Worker profit per tick {min(r.profit):+d} to {max(r.profit):+d} (predicted exactly "
           f"{bounty - 1020:+d}); source {min(r.src_profit):+d} to {max(r.src_profit):+d} (predicted "
           f"exactly {-bs:+d}); wrong regions final {r.final_wrong}.",
           f"- {verdict(ok)}.", ""]

    # -- V4 ---------------------------------------------------------------------------------------
    n4 = 200 // scale
    key_a, key_b = S.SourceKey(b"v4-a", height_for(4 * n4)), S.SourceKey(b"v4-b", 2)
    reg = S.Registry()
    reg.register(SRC, key_a)
    reg.register("other", key_b)
    books = E.Books()
    for who in (SRC, "other", "claimant"):
        books.mint(who, X.FUNDS)
    books.post_bond(SRC, bs)
    books.post_bond("other", bs)
    honest_src = S.SignedStore(SRC, b.store, key_a)
    job1 = b.new_tick().job(1)
    need0 = N.halo(job.cells, job.width, job.height)
    need1 = N.halo(job1.cells, job1.width, job1.height)

    def re(x: S.Response, **kw) -> S.Response:
        d = {f: getattr(x, f) for f in ("source", "tick", "region", "parent_root", "cells", "values",
                                        "proof", "sig")}
        d.update(kw)
        return S.Response(**d)

    kinds = ["its true response", "a value changed after signing", "a proof hash changed",
             "the response to another region relabelled", "another registered source named",
             "another key index"]
    accepted = {k: 0 for k in kinds}
    verdicts: dict[str, set[str]] = {k: set() for k in kinds}
    for i in range(n4):
        u = int.from_bytes(L.H(b"x-serve-forge", L.u64(i)), "little")
        x = honest_src.serve(job, need0)
        y = honest_src.serve(job1, need1)
        assert x.sig is not None
        j = u % len(x.values)
        vals = list(x.values)
        vals[j] ^= 1 << ((u >> 20) % 7)
        proof = list(x.proof)
        proof[(u >> 30) % len(proof)] = L.H(b"x-serve-forge", proof[(u >> 30) % len(proof)])
        forged = [x, re(x, values=tuple(vals)), re(x, proof=tuple(proof)), re(y, region=0),
                  re(x, source="other"),
                  re(x, sig=S.Signature((x.sig.index + 1) % key_a.n, x.sig.reveal, x.sig.other, x.sig.path))]
        for kname, ev in zip(kinds, forged, strict=True):
            cl = S.settle_claim(books, pb, reg, job, "claimant", ev, BOND)
            accepted[kname] += cl.accepted
            verdicts[kname].add(cl.verdict)
    ok = sum(accepted.values()) == 0 and books.bond[SRC] == bs and books.bond["other"] == bs
    passes.append(ok)
    out["V4"] = {"each": n4, "accepted": accepted, "verdicts": {k: sorted(v) for k, v in verdicts.items()},
                 "pass": ok}
    md += ["## V4. Forged claims against an honest source", "",
           "| forged evidence | attempts | accepted | the ledger's reading |", "|---|---|---|---|",
           *[f"| {k} | {n4} | {accepted[k]} | {', '.join(sorted(verdicts[k]))} |" for k in kinds], "",
           f"- Both honest sources' bonds untouched: {books.bond[SRC]} and {books.bond['other']}. "
           f"{verdict(ok)}.", ""]

    # -- V5 ---------------------------------------------------------------------------------------
    chain = L.Chain.start(X.SEED, X.W, X.H, 1, 4)
    n_ticks = 40 // scale
    key5 = S.SourceKey(b"v5", height_for(n_ticks * 8))
    reg5 = S.Registry()
    reg5.register(SRC, key5)
    good = {"reference": 0, "signature only": 0}
    costs5: list[int] = []
    jobs = 0
    for _ in range(n_ticks):
        chain.advance()
        store = N.Store(chain.world)
        nxt = L.step(chain.world, X.SEED, chain.blocks[-1].height)[1]
        t = N.Tick(chain.blocks[-1].hash(), store.root, X.W, X.H, store, X.SEED,
                   chain.blocks[-1].height, X.TILE, beacon_round=10, commit_deadline=9,
                   open_deadline=12, k=K, d_ppm=X.D_PPM)
        ss = S.SignedStore(SRC, store, key5)
        for ri in range(len(t.regions)):
            truth = P.Tree({c: nxt.get(*c) for c in t.regions[ri]}).root
            jobs += 1
            for name, (cs, v) in {"reference": (True, True), "signature only": (True, False)}.items():
                cm = S.SignedWorker("w", reg5, cs, v).compute(t.job(ri), ss)
                good[name] += cm.root == truth
                if name == "reference":
                    costs5.append(E.work_cost(cm.cost))
    mean5 = sum(costs5) / len(costs5)
    ok = all(v == jobs for v in good.values()) and mean5 < 2100
    passes.append(ok)
    out["V5"] = {"jobs": jobs, "good": good, "mean_cost_reference": mean5, "pass": ok}
    md += ["## V5. Signed serving gives the honest root", "",
           f"- Reference worker {good['reference']} of {jobs} jobs, signature-only worker "
           f"{good['signature only']} of {jobs}, over {n_ticks} consecutive ticks; mean cost of the "
           f"reference worker {mean5:.0f} credits per region. {verdict(ok)}.", ""]

    # -- V6 ---------------------------------------------------------------------------------------
    n6 = 3200 // scale
    f = F_PPM / 1e6
    rows, res = [], []
    honest_signed = lambda key: S.SignedStore(SRC, b.store, key)   # noqa: E731
    merkle_only = lambda reg: S.SignedWorker("w", reg, False, True)   # noqa: E731
    for tag, bond, cr in [("a", 0, CR), ("b", BOND, CR), ("c", 0, 0)]:
        pc = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=bond, canary_reward=cr, canary_ppm=F_PPM)
        # the two runs share the label, hence the canary schedule and the beacons: paired ticks
        rh = Run(b, "v6" + tag, n6, pc, bs, honest_signed, reference, True, F_PPM, 2)
        rs = Run(b, "v6" + tag, n6, pc, bs, honest_signed, merkle_only, True, F_PPM, 2)
        adv = [x - y for x, y in zip(rs.profit, rh.profit, strict=True)]
        m, lo, hi = ci(adv)
        pred = g_sig - f * (R + bond) - f * (cr - g_sig)
        ok = (rs.planted == rh.planted and rs.skipped == rs.planted and rh.reported == rh.planted
              and rh.skipped == 0 and rh.slashed == 0 and X.row_pass(pred, lo, hi, -1))
        passes.append(ok)
        res.append({"case": tag, "bond": bond, "canary_reward": cr, "n": n6, "planted": rs.planted,
                    "skipper_slashed": rs.skipped, "reference_reported": rh.reported, "pred": pred,
                    "mean": m, "lo": lo, "hi": hi, "pass": ok})
        rows.append(f"| {bond} | {cr} | {rs.planted} | {rs.skipped}/{rs.planted} | "
                    f"{rh.reported}/{rh.planted} | {pred:+.0f} | {m:+.0f} [{lo:+.0f}, {hi:+.0f}] | "
                    f"{verdict(ok)} |")
    out["V6"] = res
    md += [f"## V6. Signature canaries against a worker that verifies data but skips the signature "
           f"(f = 1/16, {n6} paired ticks)", "",
           "| bond | canary reward | canaries | skipper slashed | reference reported | predicted "
           "advantage of skipping | measured [95%] | |", "|---|---|---|---|---|---|---|---|", *rows, ""]

    # -- V7 ---------------------------------------------------------------------------------------
    b_star = (1 - p) * G_ATTACK / p
    rows, res = [], []
    for mult, sign in [(0.25, +1), (4, -1)]:
        b_s = round(b_star * mult)
        r = Run(b, f"v7-{mult}", n, pb, b_s, signed_liar, sig_only)
        final_gain = [G_ATTACK * (x == R - c_sig) for x in r.profit]   # paid in full = final and wrong
        att = [gn + sp for gn, sp in zip(final_gain, r.src_profit, strict=True)]
        m, lo, hi = ci(att)
        wm, wlo, whi = ci(r.profit)
        pred = (1 - p) * G_ATTACK - p * b_s
        pred_w = (1 - p) * R - c_sig - p * max(0, BOND - b_s)
        ok = (X.row_pass(pred, lo, hi, sign) and X.row_pass(pred_w, wlo, whi, 0)
              and sum(x > 0 for x in final_gain) == r.final_wrong and r.claims == r.slashed)
        passes.append(ok)
        res.append({"source_bond": b_s, "n": n, "slashed": r.slashed, "final_wrong": r.final_wrong,
                    "attacker": [m, lo, hi], "pred_attacker": pred, "worker": [wm, wlo, whi],
                    "pred_worker": pred_w, "pass": ok})
        rows.append(f"| {b_s} | {r.slashed}/{n} | {r.final_wrong}/{n} | {pred:+.0f} | "
                    f"{m:+.0f} [{lo:+.0f}, {hi:+.0f}] | {pred_w:+.0f} | {wm:+.0f} [{wlo:+.0f}, {whi:+.0f}] | "
                    f"{verdict(ok)} |")
    out["V7"] = {"G": G_ATTACK, "b_star": b_star, "rows": res}
    md += [f"## V7. The source bond that deters (a final wrong region worth {G_ATTACK} to the attacker; "
           f"B* = {b_star:.0f})", "",
           "| source bond | worker slashed | wrong region final | predicted attacker profit | measured "
           "[95%] | predicted worker profit | measured [95%] | |", "|---|---|---|---|---|---|---|---|",
           *rows, ""]

    out["books"] = {"ticks": b.trials, "imbalances": b.imbalances}
    out["all_pass"] = all(passes) and b.imbalances == 0
    md += ["## Books", "",
           f"- {b.trials} settled ticks; books out of balance in **{b.imbalances}** of them.",
           f"- All registered predictions passed: **{out['all_pass']}**.", "",
           f"Runtime {time.time() - t0:.0f} s.", ""]
    print("\n".join(md))
    if "--write" in sys.argv:
        with open("runs/2026-12-12_pos_serve.json", "w") as fh:
            json.dump(out, fh, indent=1, default=float)
        with open("runs/2026-12-12_pos_serve_results.md", "w") as fh:
            fh.write("\n".join(md))


def binom_two_sided(x: int, n: int, p: float) -> float:
    """Two-sided probability of a count at least as unlikely as ``x`` under Binomial(n, p)."""
    logs = [math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
            + k * math.log(p) + (n - k) * math.log(1 - p) for k in range(n + 1)]
    return min(1.0, sum(math.exp(v) for v in logs if v <= logs[x] + 1e-12))


class Run2(Run):
    """As ``Run``; also keeps, per tick, whether a canary was planted and whether the wrong
    region became final, and knows the height of its key tree."""

    def __init__(self, b, label, trials, params, source_bond, make_source, make_worker,
                 canaries=False, canary_ppm=0, serves_per_tick=1):
        self.height = height_for(trials * serves_per_tick * 2)
        super().__init__(b, label, trials, params, source_bond, make_source, make_worker,
                         canaries, canary_ppm, serves_per_tick)


def replicate() -> None:
    global SECRET
    SECRET = b"pos-serve-replication"
    quick = "--quick" in sys.argv
    scale = 8 if quick else 1
    t0 = time.time()
    b = X.Bench()
    job = b.new_tick().job(0)
    bad_cell = None
    for c in b.halo:
        w0 = A.Eclipsed(N.TrustingWorker("t"), N.LyingStore(b.parent, c))
        w0.compute(job, b.store)
        if b.bad(w0) == 1:
            bad_cell = c
            break
    assert bad_cell is not None
    lying = N.LyingStore(b.parent, bad_cell)
    p = 1 - (1 - P.p_spot(b.n, 1, K)) * 0.75
    pb = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=BOND)
    bs = R + BOND
    n = 1600 // scale
    sig_only = lambda reg: S.SignedWorker("w", reg, True, False)   # noqa: E731
    reference = lambda reg: S.SignedWorker("w", reg, True, True)   # noqa: E731
    merkle_only = lambda reg: S.SignedWorker("w", reg, False, True)   # noqa: E731
    signed_liar = lambda key: S.SignedStore(SRC, lying, key)       # noqa: E731
    honest_signed = lambda key: S.SignedStore(SRC, b.store, key)   # noqa: E731
    passes: list[bool] = []
    out: dict = {"quick": quick}
    md = ["", "## Replication (registered after the first run, before this one)", ""]

    # R1
    r = Run2(b, "r1b", n, pb, bs,
             lambda key: S.SignedStore(SRC, lying, S.SourceKey(b"x-not-registered-2", height_for(2 * n))), sig_only)
    s = 260 + r.height
    ok = (r.refused == n and r.slashed == 0 and r.final_wrong == 0
          and all(x == -s for x in r.profit) and all(x == 0 for x in r.src_profit))
    passes.append(ok)
    out["R1_unregistered_key"] = {"n": n, "s": s, "refused": r.refused, "profit": sorted(set(r.profit)),
                                  "pass": ok}
    md.append(f"- R1, a lie signed with an unregistered key, {n} ticks (s = {s}): refused {r.refused}, "
              f"profit {min(r.profit):+d} to {max(r.profit):+d} against exactly {-s:+d}. {verdict(ok)}.")
    r = Run2(b, "r1c", n, pb, bs, signed_liar, reference)
    s = 260 + r.height
    want = 13_000 - s - 754
    ok = (r.refused == n and r.claims == n and r.final_wrong == 0 and r.slashed == 0
          and all(x == want for x in r.profit) and all(x == -bs for x in r.src_profit))
    passes.append(ok)
    out["R1_reference"] = {"n": n, "s": s, "refused": r.refused, "claims": r.claims,
                           "profit": sorted(set(r.profit)), "source": sorted(set(r.src_profit)), "pass": ok}
    md.append(f"- R1, the reference worker under a signed lie, {n} ticks (s = {s}): refused {r.refused}, "
              f"claims accepted {r.claims}, profit {min(r.profit):+d} to {max(r.profit):+d} against exactly "
              f"{want:+d}, source {min(r.src_profit):+d} to {max(r.src_profit):+d}, wrong regions final "
              f"{r.final_wrong}. {verdict(ok)}.")

    # R2
    n6 = 12_800 // scale
    rows, res = [], []
    for tag, bond, cr in [("a", 0, CR), ("b", BOND, CR), ("c", 0, 0)]:
        SECRET = b"pos-serve-replication-" + tag.encode()   # each case its own canary schedule
        pc = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=bond, canary_reward=cr, canary_ppm=F_PPM)
        rh = Run2(b, "r2" + tag, n6, pc, bs, honest_signed, reference, True, F_PPM, 2)
        rs = Run2(b, "r2" + tag, n6, pc, bs, honest_signed, merkle_only, True, F_PPM, 2)
        s = 260 + rs.height
        adv = [x - y for x, y in zip(rs.profit, rh.profit, strict=True)]
        on_canary = 2 * s - (R + bond + cr)
        other = sorted(set(adv) - {s, on_canary})
        n_can = sum(a == on_canary for a in adv)
        pr = binom_two_sided(rs.planted, n6, F_PPM / 1e6)
        mean = sum(adv) / n6
        expect = s - (R + bond + cr - s) / 16
        ok = (not other and n_can == rs.planted == rh.planted and rs.skipped == rs.planted
              and rh.reported == rh.planted and pr >= 0.05 and mean < 0)
        passes.append(ok)
        res.append({"case": tag, "bond": bond, "canary_reward": cr, "n": n6, "s": s,
                    "canaries": rs.planted, "count_probability": pr, "skipper_slashed": rs.skipped,
                    "reference_reported": rh.reported, "other_values": other, "mean": mean,
                    "expected": expect, "pass": ok})
        rows.append(f"| {bond} | {cr} | {rs.planted} ({pr:.2f}) | {rs.skipped}/{rs.planted} | "
                    f"{rh.reported}/{rh.planted} | {s:+d} / {on_canary:+d} | {len(other)} | {expect:+.0f} | "
                    f"{mean:+.1f} | {verdict(ok)} |")
    out["R2"] = res
    md += ["", f"R2, signature canaries, {n6} paired ticks per case:", "",
           "| bond | canary reward | canaries (probability of the count) | skipper slashed | reference "
           "reported | exact advantage without / with a canary | ticks with any other value | expected "
           "mean | measured mean | |", "|---|---|---|---|---|---|---|---|---|---|", *rows, ""]

    # R3
    b_star = (1 - p) * G_ATTACK / p
    rows, res = [], []
    for mult, sign in [(0.25, +1), (4, -1)]:
        b_s = round(b_star * mult)
        r = Run2(b, f"r3-{mult}", n, pb, b_s, signed_liar, sig_only)
        s = 260 + r.height
        # a tick on which the worker was paid and not slashed is one where the wrong region is final
        final = [x > 0 for x in r.profit]
        att = [G_ATTACK * fw + sp for fw, sp in zip(final, r.src_profit, strict=True)]
        m, lo, hi = ci(att)
        wm, wlo, whi = ci(r.profit)
        pred = (1 - p) * G_ATTACK - p * b_s
        pred_w = (1 - p) * R - (790 + s) - p * max(0, BOND - b_s)
        ok = (X.row_pass(pred, lo, hi, sign) and X.row_pass(pred_w, wlo, whi, 0)
              and sum(final) == r.final_wrong and r.final_wrong + r.slashed == n
              and r.claims == r.slashed)
        passes.append(ok)
        res.append({"source_bond": b_s, "n": n, "s": s, "slashed": r.slashed, "final_wrong": r.final_wrong,
                    "claims": r.claims, "attacker": [m, lo, hi], "pred_attacker": pred,
                    "worker": [wm, wlo, whi], "pred_worker": pred_w, "pass": ok})
        rows.append(f"| {b_s} | {r.slashed}/{n} | {r.final_wrong}/{n} | {pred:+.0f} | "
                    f"{m:+.0f} [{lo:+.0f}, {hi:+.0f}] | {pred_w:+.0f} | {wm:+.0f} [{wlo:+.0f}, {whi:+.0f}] | "
                    f"{verdict(ok)} |")
    out["R3"] = res
    md += [f"R3, the deterring source bond (G = {G_ATTACK}, B* = {b_star:.0f}):", "",
           "| source bond | worker slashed | wrong region final | predicted attacker profit | measured "
           "[95%] | predicted worker profit | measured [95%] | |", "|---|---|---|---|---|---|---|---|",
           *rows, "",
           f"- Books out of balance in {b.imbalances} of {b.trials} ticks. All replication rows passed: "
           f"**{all(passes) and b.imbalances == 0}**. Runtime {time.time() - t0:.0f} s.", ""]
    out["books"] = {"ticks": b.trials, "imbalances": b.imbalances}
    out["all_pass"] = all(passes) and b.imbalances == 0
    print("\n".join(md))
    if "--write" in sys.argv:
        with open("runs/2026-12-12_pos_serve_replication.json", "w") as fh:
            json.dump(out, fh, indent=1, default=float)
        with open("runs/2026-12-12_pos_serve_replication_results.md", "w") as fh:
            fh.write("\n".join(md))


if __name__ == "__main__":
    replicate() if "--replicate" in sys.argv else main()
