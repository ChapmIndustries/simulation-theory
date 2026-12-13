"""Serving fees held in escrow for the claim window, and a fixed charge for a missed commitment

Two design questions were left open by PR 41 (three processes) and named in Grok's review of it
and in the run note:
  (a) PR 41, P3: a lying source is paid the fee on every wrong region that is not caught at
      once, so the bond that deters it rises from (1 - p) G / p to (1 - p)(G + f) / p = 31,263,
      and the reserve of 26,000 used since PR 40 does not deter (measured +1,710 per tick).
      Proposed there: withhold the fee until the claim window closes.
  (b) PR 41, P5: a worker whose process dies before it commits loses its whole bond of 20,000,
      although it committed nothing wrong ("inherited rule").

What is built (committed with this file, before any row is run).
  * ``pos_wire.EscrowCourt``: the fee of tick t is taken from the worker at once, held in an
    escrow account, and released to the source when tick t + W has passed. When a claim against
    the source is accepted (or it is caught signing twice with one key), every fee of that
    source still in escrow is burned.
  * ``pos_econ.Params.miss_charge``: if set, a primary that commits nothing by the deadline
    pays that many credits from its bond to the repairers and keeps the rest. Everything a
    worker can do after the beacon (withhold openings, lose a dispute) costs the whole bond as
    before.

THINKING IT THROUGH BEFORE THE RUN. Holding the fee does nothing by itself: a lie that is not
caught on its own tick is never caught later in this model (the worker that skipped the check
holds no evidence it knows of), so its fee would simply be released W ticks later. What changes
the arithmetic is the forfeit: the fee of an uncaught lie on tick t survives only if no claim is
accepted on ticks t + 1 .. t + W. For a source that lies on every tick that has probability
(1 - p)^W, so the fee term falls from (1 - p) f to (1 - p)^(W + 1) f. With p = 0.296875, W = 8,
f = 3200, G = 10,000: 2250 becomes 134.4, and the deterring reserve becomes
B* = ((1 - p) G + (1 - p)^9 f) / p = 24,137, below 26,000. The fee term does not vanish, and it
is not removed at all for a source that lies only once per window (E5 covers that case: there
the forfeit of the honest fees still in escrow is what the lie costs extra).

Setup. As in ``experiments/pos_window.py``: adjudicator in this process, source and worker in
their own processes, bytes over TCP on loopback, consecutive real ticks of one 32x32 FHP-I chain,
one court for the whole row. Reward 6000, worker bond 20,000, fee 3200, window W = 8 ticks,
k = 16, duplicate rate 25%, honest duplicate, bounty share one half. The source's bond is topped
up to (W + 1) x reserve before every tick. A lie is one falsified halo cell chosen per layer so
that exactly one output cell is wrong (p = 1 - (15/16)(3/4) = 0.296875, as in PR 39 to 41). Each
row runs W ticks beyond its n measured ticks so that the fate of every measured fee is known; a
fee is counted on the tick it was paid for. "Attacker" = what the source's books gain plus
G = 10,000 for each wrong region that became final.

KNOWN BEFORE REGISTRATION. PR 41's P2 and P3 (same lie, same worker, fee paid at once, one layer
repeated). A setup probe over 400 layers (``--probe 400``): every layer has a halo cell whose
falsification gives exactly one wrong output cell; the search takes 6 ms per layer. Two smoke
runs of 12 ticks per row (``--smoke``; 32 ticks for E5) were made only to see that the script
runs to the end; the first showed a slip in the script's own bookkeeping (the first tick counted
the initial minting as profit), fixed before the second. The existing test suite was run. No
row below was run at its registered size, and no number below was taken from the smoke runs
(they are the formulas above).

PREDICTIONS, REGISTERED BEFORE THE RUN (this file is committed and pushed before its first run)

E1  AN HONEST SOURCE LOSES NOTHING BUT THE WAIT. Honest source, reference worker, 200 ticks.
    200 honest roots; the worker's profit is exactly 6000 - 3200 - c_t on every tick (c_t: the
    work of the in-process reference worker on that layer); the escrow account holds exactly
    3200 x min(i + 1, 9) after tick i; the source's books move by exactly 0 on ticks 0 to 8 and
    by exactly +3200 on every later tick; every fee is released, none is burned; no claim.
E2  WITH ESCROW, A RESERVE OF 26,000 DETERS AGAIN. Source lies on every tick, signature-only
    worker, reserve 26,000, 16,000 ticks.
    (i)   Slashed at rate p (Wilson interval contains 0.296875); accepted claims = slashes, on
          the same ticks, 20,000 repaid each; a wrong region is final on exactly the other
          ticks and a fee goes into escrow on exactly those.
    (ii)  The fate of every fee (released or burned) equals what a ten-line model independent of
          the court computes from the list of ticks with an accepted claim: differences 0. The
          source's books move on every tick by exactly -26,000 x (claim accepted) + 3200 x (the
          fee of tick i - 9 was released): differences 0.
    (iii) Fees released per tick: mean (1 - p)^9 x 3200 = 134.4, inside its 95% interval.
    (iv)  Attacker's mean (1 - p) G + (1 - p)^9 f - p 26,000 = -553.1 per tick: inside its 95%
          interval, and the whole interval below zero.
E3  THE SAME RUN WITH THE FEE PAID AT ONCE (control: PR 41's rule, same key, same beacons).
    (i)   The ticks on which the worker is slashed are the same ticks as in E2, all 16,000.
    (ii)  Attacker's mean (1 - p)(G + f) - p 26,000 = +1562.5: inside its interval, whole
          interval above zero.
    (iii) E3 minus E2, tick by tick: mean (1 - p) f - (1 - p)^9 f = 2115.6, inside its interval.
E4  BELOW THE NEW THRESHOLD THE LIE STILL PAYS. As E2 with reserve 21,000 (B* = 24,137):
    attacker's mean (1 - p) G + (1 - p)^9 f - p 21,000 = +931.3, inside its interval, whole
    interval above zero; (i) and (ii) of E2 hold with 21,000 in place of 26,000.
E5  ONE LIE IN SIXTEEN TICKS. Source honest except on ticks 15, 31, 47, ... (100 lies in 1600
    ticks), signature-only worker, reserve 26,000. The lies are caught at rate p (Wilson
    interval contains it). On every caught lie the accepted claim burns exactly 8 x 3200 =
    25,600 of fees in escrow (the eight honest ticks before it) on top of the 26,000 reserve;
    every other fee is released, including the fee of each uncaught lie; fates equal the model
    and the source's books follow the identity of E2 (ii): differences 0; honest ticks give the
    honest root, 1500 of 1500. (Arithmetic that follows, reported with the row: against serving
    honestly, one lie is worth (1 - p) G - p (26,000 + 9 f) = -9,238 with escrow and
    (1 - p) G - p (26,000 + f) = -1,638 with the fee paid at once.)
G1  AN HONEST WORKER THAT DIES BEFORE COMMITTING PAYS FOR THE REDO, NOT ITS BOND. Honest source;
    the worker process is killed right after journalling the response, on every tick; miss
    charge 6000 (one reward). 100 ticks: reason "missed" 100 of 100; the worker's books move by
    exactly -6000 (PR 41, P5c: -20,000); its bond is exactly 14,000 afterwards; the repairers
    receive exactly 6000; nothing is burned; no fee; no claim accepted.
G2  THE SAME DEATH UNDER A SIGNED LIE. Source lies on every tick, worker killed as in G1, a new
    process files the journalled receipt one tick later. 40 ticks: 40 of 40 receipts recovered
    and accepted; the liar loses exactly 26,000 each time; the worker, which committed nothing
    wrong, receives the bounty of 13,000 and has paid the miss charge: exactly +7000 per lie
    (PR 41, P5a: 0), which is less than the +11,977 of a worker that stayed up and refused the
    lie (P4), so dying on purpose does not pay.
G3  WHAT A WORKER DOES AFTER THE BEACON STILL COSTS THE WHOLE BOND (one process, PR 33's bench,
    miss charge on, 50 ticks each). A worker that never commits: charged exactly 6000 on 50 of
    50, never more. A worker that commits one wrong cell and refuses to open when it is asked
    for a wrong cell: on every tick either paid 6000 or slashed exactly 20,000, never charged
    6000. A worker that commits the honest root and opens nothing: slashed exactly 20,000 on 50
    of 50.
Books balance on every tick of every row.

PASS RULE. Counts and amounts stated as exact must be so on every tick. A 95% interval must
contain its prediction and have the stated sign; intervals for E2 to E4 are taken from the means
of 80 consecutive blocks of 200 ticks (a fee's fate depends on the following ticks, so single
ticks are not independent) with Student's t = 1.99; catch rates are judged by Wilson intervals.
With six interval statements at 95% each, one miss in a correct theory has a chance of about one
in four; a failed row is reported as failed all the same.

REPLICATION OF E5, REGISTERED AFTER THE FIRST RUN AND BEFORE IT IS RUN (2026-12-13). The first
run passed E1 to E4 and G1 to G3 and failed E5 on one statement: 43 of 100 lies were caught,
Wilson interval [0.337, 0.528], which does not contain p = 0.2969; every exact statement of E5
held. Looked at afterwards (not registered): the row is deterministic and was re-run with the
verdicts recorded: 10 caught by the spot audit and 33 by the duplicate, where 6.3 and 23.4 are
expected; the worker's committed region has exactly one wrong cell on all 100 lie layers. E2,
with the same lie on every tick, was caught 4694 times in 16,000 (0.2934). So either the count
of 43 is a 1-in-300 accident of this row's beacons or one lie in sixteen is caught more often
than a lie on every tick, for a reason not understood. The replication decides between them:
E5R  E5 repeated four times with fresh beacons and keys (labels e5r1 to e5r4; 6400 ticks, 400
     lies). Pooled, the lies are caught at rate p: the Wilson interval of the 400 contains
     0.296875. Every exact statement of E5 holds in all four runs. If the interval lies above p,
     the catch rate of an occasional lie is higher than modelled and E5's arithmetic (which uses
     p) is withdrawn until that is understood.

ROTATION, REGISTERED AFTER GROK'S REVIEW OF PR 51 AND BEFORE IT IS RUN (2026-12-13). The run
note says that a liar who spaces its lies more than a window apart, or rotates identities, keeps
its fees; that was arithmetic from E5. Grok (7.8 for the pull request) asked for it to be
measured with several source processes. Known before: E1 to E5R above; a smoke run of 36 ticks
of this row to see that the script runs. Nothing else.
E6   NINE IDENTITIES TAKING TURNS KEEP THE WHOLE FEE. Nine source identities, each its own
     process and key, each with a bond of one reserve of 26,000 (together the 234,000 that E2's
     single source has bonded). Identity i mod 9 serves tick i and lies every time it serves, so
     each identity's lies are nine ticks apart and the window is eight. Signature-only worker,
     escrow on, 16,000 ticks.
     (i)   Slashed at rate p (Wilson interval contains 0.296875); accepted claims = slashes, on
           the same ticks, 20,000 repaid each; a wrong region is final on exactly the other
           ticks and a fee goes into escrow on exactly those.
     (ii)  Every fee that entered escrow is released; burned: 0. Fates equal the model (a fee is
           burned only by a claim against the same identity inside its window): differences 0.
           The sources' books together move on every tick by exactly -26,000 x (claim accepted)
           + 3200 x (the fee of tick i - 9 was released): differences 0.
     (iii) Fee reaching the sources per tick: mean (1 - p) f = 2250.0, inside its 95% interval
           (E2: 134.4 predicted, 142.0 measured).
     (iv)  Attacker's mean (1 - p)(G + f) - p 26,000 = +1562.5 per tick: inside its interval,
           whole interval above zero. Escrow does not deter this attacker at 26,000.
     Intervals as for E2 (80 blocks of 200 ticks, t = 1.99).

Usage: python experiments/pos_escrow.py [--write]     (--smoke: 12 ticks per row; --probe K;
       --replicate: E5R only; --rotation: E6 only)
"""

from __future__ import annotations

import concurrent.futures as cf
import json
import math
import os
import subprocess
import sys
import tempfile
import time

import pos_econ as X
import pos_procs as M

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_serve as S
from simtheory import pos_wire as Wr

R, BOND, FEE, SRC, G = X.REWARD, X.BOND, M.FEE, M.SRC, M.G_ATTACK
RESERVE = R + BOND            # 26,000: the reserve of PR 40 and PR 41
WINDOW = 8                    # claim window in ticks, as priced in PR 41 (P9)
MISS = R                      # the charge for a missed commitment: one reward, the price of a redo
BLOCK = 200                   # ticks per block for the intervals of E2 to E4
T79 = 1.99                    # Student t, 97.5%, 79 degrees of freedom
HERE = os.path.abspath(__file__)
P_CATCH = 1 - (1 - P.p_spot(256, 1, X.K)) * 0.75


def one_cell_lie(parent: L.World, tick: int):
    """A halo cell of region 0 whose falsified value makes exactly one output cell wrong, or
    None if this layer has none. First such cell in halo order."""
    cells = P.regions(X.W, X.H, X.TILE)[0]
    halo = N.halo(cells, X.W, X.H)
    par = {c: parent.get(*c) for c in halo}
    truth = L.step(parent, X.SEED, tick)[1]
    for c in halo:
        par[c] ^= 1
        tie: dict = {}
        cost = P.Cost()
        bad = 0
        for x in cells:
            bad += N.next_value(par, x, X.SEED, tick, X.W, X.H, tie, cost) != truth.get(*x)
            if bad > 1:
                break
        par[c] ^= 1
        if bad == 1:
            return c
    return None


class LazyChainStore:
    """A source for consecutive ticks that builds each tick's store when it is first asked for
    it. On the ticks for which ``lies(i)`` is true (i = 0 for the first tick) it falsifies the
    halo cell given by ``one_cell_lie``."""

    def __init__(self, key: S.SourceKey, ticks: int, lies, sid: str = SRC):
        self.key, self.lies, self.sid = key, lies, sid
        self.layers = M.chain_layers(ticks)
        self.i = -1
        self.cache: dict[int, S.SignedStore] = {}

    def serve(self, job, need, worker=""):
        while job.tick not in self.cache:
            parent, _, t = next(self.layers)
            self.i += 1
            if t != job.tick:
                continue                 # a tick served by another identity (requests come in order)
            bad = one_cell_lie(parent, t) if self.lies(self.i) else None
            base = N.LyingStore(parent, bad) if bad is not None else N.Store(parent)
            self.cache = {t: S.SignedStore(self.sid, base, self.key)}
        return self.cache[job.tick].serve(job, need, worker)


def role_source(a: dict) -> None:
    key = S.SourceKey(L.H(b"x-wire-key", a["key"].encode()), a["height"])
    every, offset = a.get("lie_every", 0), a.get("lie_offset", 0)
    store = LazyChainStore(key, a["ticks"], lambda i: bool(every) and i % every == offset,
                           a.get("sid", SRC))
    lsock = Wr.listen()
    print(lsock.getsockname()[1], key.root.hex(), key.n, flush=True)
    Wr.serve_source(lsock, store)


def spawn(role: str, **a) -> tuple[subprocess.Popen, list[str]]:
    if role == "worker":
        return M.spawn(role, **a)
    env = dict(os.environ)
    src = os.path.join(os.path.dirname(os.path.dirname(HERE)), "src")
    env["PYTHONPATH"] = src + os.pathsep + env.get("PYTHONPATH", "")
    p = subprocess.Popen([sys.executable, HERE, "--role", role, json.dumps(a)],
                         stdout=subprocess.PIPE, text=True, env=env)
    assert p.stdout is not None
    line = p.stdout.readline().split()
    if not line:
        raise RuntimeError(f"{role} process did not start")
    return p, line


def model_fates(held: list[int], accepts: list[int], window: int, identities: int = 1) -> list[str]:
    """Independent of the court: the fee held on tick t is burned if a claim against the source
    of that tick is accepted on one of the ticks t + 1 .. t + window, and released otherwise.
    With several identities, tick t belongs to identity t mod ``identities``."""
    acc = set(accepts)
    return ["" if not h else
            "forfeited" if any(u in acc and u % identities == t % identities
                               for u in range(t + 1, t + window + 1)) else "released"
            for t, h in enumerate(held)]


def run(label: str, n: int, reserve: int = RESERVE, escrow: bool = True, lie_every: int = 0,
        lie_offset: int = 0, worker: dict | None = None, crash: bool = False,
        miss: int | None = None, claim_delay: int | None = None, key: str = "",
        want_cost: bool = False, timeout: float = 20.0, identities: int = 1) -> dict:
    """``n`` measured ticks followed by WINDOW more, so that the fate of every measured fee is
    known. Adjudicator here; one source process; one worker process (a new one per tick when
    ``crash``). Returns plain per-tick lists.

    ``identities`` > 1: that many source identities, each its own process and key; identity
    i mod identities serves tick i and holds a bond of one reserve."""
    total = n + WINDOW
    h = M.height_for(total if identities == 1 else total // identities + 1)
    sids = [SRC] if identities == 1 else [f"source{k}" for k in range(identities)]
    reg = S.Registry()
    sps, ports = [], {}
    for k, sid in enumerate(sids):
        sp, line = spawn("source", key=(key or label) + (f"-{k}" if identities > 1 else ""), height=h,
                         ticks=total, lie_every=lie_every, lie_offset=lie_offset, sid=sid)
        sps.append(sp)
        ports[sid] = int(line[0])
        reg.keys[sid] = (bytes.fromhex(line[1]), int(line[2]))
    params = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=BOND, miss_charge=miss)
    books = E.Books()
    court = (Wr.EscrowCourt if escrow else Wr.WindowedCourt)(books, params, reg, WINDOW)
    tmp = tempfile.TemporaryDirectory(prefix="st-escrow-")
    wp = rw = None
    if not crash:
        wp, wl = spawn("worker", wid="w", journal=os.path.join(tmp.name, "journal"), **(worker or {}))
        rw = Wr.RemoteWorker("w", int(wl[0]), timeout)
    lkey = S.SourceKey(b"x-escrow-local", h) if want_cost else None
    lreg = S.Registry()
    if lkey is not None:
        lreg.register(SRC, lkey)
    o: dict = {"label": label, "n": n, "h": h, "slashed": [], "reason": [], "accepted": [],
               "repaid": [], "bounty": [], "claim_forfeit": [], "held": [], "fee": [],
               "final_wrong": [], "honest_root": [], "w": [], "src": [], "escrow_after": [],
               "c_t": [], "repairers": [], "w_bond_after": [], "late_claims": [],
               "imbalances": 0, "recovered": 0, "how": []}
    due: dict[int, list] = {}
    first = None
    for i, (parent, ph, t) in enumerate(M.chain_layers(total)):
        first = t if first is None else first
        for who in ("w", "dup", *sids):
            if who not in books.balance:
                books.mint(who, X.FUNDS)
        sid = sids[i % identities]
        before_w, before_s = books.worth("w"), sum(books.worth(x) for x in sids)
        before_r = books.balance.get(E.REPAIRERS, 0)
        court.close_expired(t)
        acc_now = False
        for jdir, job in due.pop(i, []):
            wp2, wl2 = spawn("worker", wid="w", journal=jdir)
            rw2 = Wr.RemoteWorker("w", int(wl2[0]), timeout)
            heldr = [raw for order, raw in rw2.pending() if order.job.tick == job.tick]
            rw2.bye()
            wp2.wait()
            o["recovered"] += len(heldr)
            c = court.claim_at(t, job, "w", heldr[0] if heldr else None)
            o["late_claims"].append({"lie": job.tick - first, "at": i, "accepted": c.accepted,
                                     "verdict": c.verdict, "repaid": c.repaid, "bounty": c.bounty,
                                     "burned": c.burned, "forfeited": c.forfeited})
            acc_now = acc_now or c.accepted
        for who, bond in [("w", BOND), ("dup", BOND),
                          (sid, (WINDOW + 1) * reserve if identities == 1 else reserve)]:
            books.post_bond(who, bond)
        store = N.Store(parent)
        tick = N.Tick(ph, store.root, X.W, X.H, store, X.SEED, t, X.TILE, beacon_round=10,
                      commit_deadline=9, open_deadline=12, k=X.K, d_ppm=X.D_PPM)
        truth = L.step(parent, X.SEED, t)[1]
        honest_root = P.Tree({c: truth.get(*c) for c in tick.job(0).cells}).root
        beacon = L.H(b"escrow-beacon", (key or label).encode() + L.u64(i))
        if crash:
            jdir = os.path.join(tmp.name, f"crash-{i:05d}")
            cp, cl = spawn("worker", wid="w", journal=jdir, crash=True)
            wk = Wr.RemoteWorker("w", int(cl[0]), timeout)
        else:
            assert rw is not None
            wk = rw
        out = Wr.play_wire_tick(books, params, reg, court, tick, wk, beacon, [N.Worker("dup")],
                                sid, reserve, ports[sid], i, FEE)
        if crash:
            cp.wait()
            wk.close()
            if claim_delay is not None and i + claim_delay < total:
                due.setdefault(i + claim_delay, []).append((jdir, tick.job(0)))
        s = out.settlement
        try:
            books.check()
        except E.BooksError:
            o["imbalances"] += 1
        o["slashed"].append(s.slashed)
        v = s.verdict
        o["how"].append("" if v is None or not v.caught else
                        "spot" if v.caught_by_spot else "duplicate" if v.caught_by_duplicate else "other")
        o["reason"].append(s.reason)
        o["accepted"].append(bool(out.claim.accepted) or acc_now)
        o["repaid"].append(out.claim.repaid)
        o["bounty"].append(out.claim.bounty)
        o["claim_forfeit"].append(out.claim.forfeited)
        o["fee"].append(out.fee)
        o["held"].append(out.fee if escrow else 0)
        o["honest_root"].append(out.root == honest_root)
        o["final_wrong"].append(bool(out.root is not None and out.root != honest_root
                                     and s.paid and not s.slashed))
        o["w"].append(books.worth("w") - before_w)
        o["src"].append(sum(books.worth(x) for x in sids) - before_s)
        o["repairers"].append(books.balance.get(E.REPAIRERS, 0) - before_r)
        o["w_bond_after"].append(books.bond.get("w", 0))
        o["escrow_after"].append(books.balance.get(Wr.ESCROW, 0))
        if lkey is not None:
            o["c_t"].append(E.work_cost(S.SignedWorker("x", lreg).compute(
                tick.job(0), S.SignedStore(SRC, store, lkey)).cost))
    court.close_expired(first + total)
    o["burned"] = books.burned
    if escrow:
        fate = {t - first: what for what, t, _, _ in court.log}
        o["fate"] = [fate.get(i, "") for i in range(n)]
        o["forfeited_total"] = sum(a for what, t, _, a in court.log
                                   if what == "forfeited" and t - first < n)
    if rw is not None:
        rw.bye()
    if wp is not None:
        wp.wait()
    for sid, sp in zip(sids, sps, strict=True):
        with Wr.connect(ports[sid], 20.0) as sock:
            Wr.send_frame(sock, Wr.BYE)
        sp.wait()
    tmp.cleanup()
    return o


def block_ci(xs: list[float], block: int = BLOCK, t: float = T79) -> tuple[float, float, float]:
    """Mean and 95% interval from the means of consecutive blocks (fees released depend on the
    ticks that follow, so single ticks are not independent)."""
    means = [sum(xs[k:k + block]) / block for k in range(0, len(xs) - block + 1, block)]
    m = sum(means) / len(means)
    var = sum((x - m) ** 2 for x in means) / (len(means) - 1)
    half = t * math.sqrt(var / len(means))
    return m, m - half, m + half


def silent_and_withholder(n: int = 50) -> dict:
    """G3, in one process: with the miss charge on, a worker that never commits pays the charge;
    one that commits a wrong root and refuses to open when a wrong cell is audited, and one that
    commits and then opens nothing at all, still lose the whole bond."""

    class Silent(N.Worker):
        def compute(self, job, store, known=None, known_root=None):
            return N.Commitment(job.region, self.wid, None, None, P.Cost())

    class Mute(N.Worker):
        def openings(self, indices):
            return None

    b = X.Bench()
    params = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=BOND, miss_charge=MISS)
    res = {}
    for name, make in [("silent", lambda: Silent("w")),
                       ("withholder", lambda: N.Withholder("w", 1, b.truth)),
                       ("mute", lambda: Mute("w"))]:
        books = E.Books()
        rows = []
        for i in range(n):
            for who in ("w", "dup"):
                if who not in books.balance:
                    books.mint(who, X.FUNDS)
                books.post_bond(who, BOND)
            bond_before = books.bond["w"]
            s = E.play_tick(books, params, b.new_tick(), {0: make()},
                            L.H(b"escrow-g3", name.encode() + L.u64(i)), {0: [N.Worker("dup")]})[0]
            rows.append((s.reason, s.slashed, s.paid, bond_before - books.bond["w"]))
        res[name] = rows
    return res


def _job(args):
    name, kw = args
    return name, run(name, **kw)


def rotation() -> None:
    """E6: nine identities take turns; each lies whenever it serves."""
    smoke = "--smoke" in sys.argv
    n, block = (36, 12) if smoke else (16_000, BLOCK)
    t0 = time.time()
    p, q, k = P_CATCH, 1 - P_CATCH, WINDOW + 1
    r = run("e6", n, lie_every=1, worker={"verify": False}, identities=k)
    sl = [bool(x) for x in r["slashed"][:n]]
    lo, hi = X.wilson(sum(sl), n)
    counts = (all(r["accepted"][i] == sl[i] for i in range(n))
              and all(r["repaid"][i] == (BOND if sl[i] else 0) for i in range(n))
              and all(r["final_wrong"][i] == (not sl[i]) for i in range(n))
              and all((r["fee"][i] == FEE) == (not sl[i]) for i in range(n)) and r["imbalances"] == 0)
    accepts = [i for i, a in enumerate(r["accepted"]) if a]
    fw = sum(a != b for a, b in zip(r["fate"], model_fates(r["held"], accepts, WINDOW, k)[:n], strict=True))
    idw = sum(r["src"][i] != -RESERVE * r["accepted"][i]
              + (FEE if i > WINDOW and r["fate"][i - WINDOW - 1] == "released" else 0) for i in range(n))
    released = sum(f == "released" for f in r["fate"])
    held = sum(f != "" for f in r["fate"])
    rel = [float(FEE * (f == "released")) for f in r["fate"]]
    x = [G * r["final_wrong"][i] - RESERVE * r["accepted"][i] + rel[i] for i in range(n)]
    cr, cx = block_ci(rel, block), block_ci(x, block)
    pred_r, pred_x = q * FEE, q * (G + FEE) - p * RESERVE
    ok = (counts and lo <= p <= hi and fw == 0 and idw == 0 and released == held
          and r["forfeited_total"] == 0 and cr[1] <= pred_r <= cr[2]
          and cx[1] <= pred_x <= cx[2] and cx[1] > 0)
    out = {"n": n, "identities": k, "slashed": sum(sl), "wilson": [lo, hi], "counts_ok": counts,
           "fates_wrong": fw, "identity_wrong": idw, "held": held, "released": released,
           "burned_fees": r["forfeited_total"], "fee_per_tick": [pred_r, *cr], "attacker": [pred_x, *cx],
           "pass": ok, "runtime_s": round(time.time() - t0)}
    print(f"## E6. Nine identities take turns, each lies whenever it serves ({n} ticks, escrow, window {WINDOW})\n")
    print(f"- Slashed {sum(sl)} of {n}, Wilson [{lo:.3f}, {hi:.3f}] (p = {p:.4f}); claims, repayments, wrong "
          f"regions and fees on the predicted ticks: {counts}.")
    print(f"- Fees that entered escrow {held}; released {released}; burned {r['forfeited_total']}. Fates that "
          f"differ from the model {fw}; ticks on which the sources' books differ {idw}.")
    print(f"- Fee reaching the sources per tick: predicted {pred_r:.1f}, measured {cr[0]:+.1f} "
          f"[{cr[1]:+.1f}, {cr[2]:+.1f}]. Attacker per tick: predicted {pred_x:+.1f}, measured {cx[0]:+.1f} "
          f"[{cx[1]:+.1f}, {cx[2]:+.1f}]. {'pass' if ok else 'FAIL'}. Runtime {time.time() - t0:.0f} s.")
    if "--write" in sys.argv and not smoke:
        here = os.path.dirname(os.path.dirname(HERE))
        with open(os.path.join(here, "runs", "2026-12-13_pos_escrow_rotation.json"), "w") as f:
            json.dump(out, f, indent=1)
    if not ok and not smoke:
        sys.exit(1)


def replicate() -> None:
    t0 = time.time()
    so = {"verify": False}
    labels = ["e5r1", "e5r2", "e5r3", "e5r4"]
    n = 1600
    with cf.ProcessPoolExecutor(2) as pool:
        res = dict(pool.map(_job, [(x, dict(n=n, lie_every=16, lie_offset=15, worker=so)) for x in labels]))
    lies = list(range(15, n, 16))
    rows, exact_ok, caught_all, how_all = [], True, 0, {"spot": 0, "duplicate": 0, "other": 0}
    for x in labels:
        r = res[x]
        caught = [i for i in lies if r["slashed"][i]]
        accepts = [i for i, a in enumerate(r["accepted"]) if a]
        fw = sum(a != b for a, b in zip(r["fate"], model_fates(r["held"], accepts, WINDOW)[:n], strict=True))
        idw = sum(r["src"][i] != -RESERVE * r["accepted"][i]
                  + (FEE if i > WINDOW and r["fate"][i - WINDOW - 1] == "released" else 0) for i in range(n))
        burn = sorted({r["claim_forfeit"][i] for i in caught})
        honest = sum(r["honest_root"][i] for i in range(n) if i % 16 != 15)
        ok = (burn == [WINDOW * FEE] and all(r["accepted"][i] == (i in caught) for i in range(n))
              and fw == 0 and idw == 0 and honest == n - len(lies)
              and all(r["fate"][i] == "released" and r["final_wrong"][i] for i in lies if i not in caught)
              and r["imbalances"] == 0)
        exact_ok = exact_ok and ok
        caught_all += len(caught)
        for i in caught:
            how_all[r["how"][i]] += 1
        rows.append({"label": x, "caught": len(caught), "burned_per_caught": burn, "fates_wrong": fw,
                     "identity_wrong": idw, "honest_roots": honest, "exact_ok": ok})
    lo, hi = X.wilson(caught_all, 4 * len(lies))
    ok = exact_ok and lo <= P_CATCH <= hi
    out = {"runs": rows, "caught": caught_all, "lies": 4 * len(lies), "wilson": [lo, hi], "how": how_all,
           "pass": ok, "runtime_s": round(time.time() - t0)}
    print(f"## E5R. Replication of E5 with fresh beacons (4 x {n} ticks, {4 * len(lies)} lies)\n")
    print("| run | lies caught | fees burned per accepted claim | fates / books that differ | honest roots |")
    print("|---|---|---|---|---|")
    for x in rows:
        print(f"| {x['label']} | {x['caught']} of {len(lies)} | {x['burned_per_caught']} | "
              f"{x['fates_wrong']} / {x['identity_wrong']} | {x['honest_roots']} of {n - len(lies)} |")
    print(f"\n- Pooled: {caught_all} of {4 * len(lies)} caught, Wilson [{lo:.3f}, {hi:.3f}] "
          f"(p = {P_CATCH:.4f}); by the spot audit {how_all['spot']}, by the duplicate {how_all['duplicate']}. "
          f"Exact statements hold in all four: {exact_ok}. {'pass' if ok else 'FAIL'}. "
          f"Runtime {time.time() - t0:.0f} s.")
    if "--write" in sys.argv:
        here = os.path.dirname(os.path.dirname(HERE))
        with open(os.path.join(here, "runs", "2026-12-13_pos_escrow_replication.json"), "w") as f:
            json.dump(out, f, indent=1)
    if not ok:
        sys.exit(1)


def main() -> None:
    if "--role" in sys.argv:
        i = sys.argv.index("--role")
        role_source(json.loads(sys.argv[i + 2]))
        return
    if "--probe" in sys.argv:
        # Setup only: does every layer have a one-cell lie, and how long does the search take?
        k = int(sys.argv[sys.argv.index("--probe") + 1])
        t0 = time.time()
        none = sum(one_cell_lie(parent, t) is None for parent, _, t in M.chain_layers(k))
        print(f"layers {k}; without a one-cell lie {none}; {1e3 * (time.time() - t0) / k:.1f} ms per layer")
        return
    if "--replicate" in sys.argv:
        replicate()
        return
    if "--rotation" in sys.argv:
        rotation()
        return
    smoke = "--smoke" in sys.argv
    big, block = (12, 4) if smoke else (16_000, BLOCK)
    t0 = time.time()
    p, q = P_CATCH, 1 - P_CATCH
    so = {"verify": False}
    jobs = [("e2", dict(n=big, lie_every=1, worker=so, key="liar")),
            ("e3", dict(n=big, lie_every=1, worker=so, key="liar", escrow=False)),
            ("e4", dict(n=big, lie_every=1, worker=so, key="liar4", reserve=21_000)),
            ("e1", dict(n=12 if smoke else 200, want_cost=True)),
            ("e5", dict(n=32 if smoke else 1600, lie_every=16, lie_offset=15, worker=so)),
            ("g1", dict(n=12 if smoke else 100, crash=True, miss=MISS)),
            ("g2", dict(n=12 if smoke else 40, crash=True, miss=MISS, lie_every=1, claim_delay=1))]
    with cf.ProcessPoolExecutor(3) as pool:
        res = dict(pool.map(_job, jobs))
    g3 = silent_and_withholder(12 if smoke else 50)
    out: dict = {"smoke": smoke, "p": p, "window": WINDOW, "fee": FEE}
    ok_all: list[bool] = []
    md = ["# Serving fees in escrow for the claim window; a fixed charge for a missed commitment", ""]

    def close(name: str, ok: bool, rec: dict) -> str:
        ok_all.append(bool(ok))
        out[name] = {**rec, "pass": bool(ok)}
        return "pass" if ok else "FAIL"

    def inside(pred: float, c: tuple[float, float, float], sign: int = 0) -> bool:
        return c[1] <= pred <= c[2] and (sign == 0 or (sign > 0 and c[1] > 0) or (sign < 0 and c[2] < 0))

    def fmt(c: tuple[float, float, float]) -> str:
        return f"{c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]"

    def identity(r: dict, reserve: int) -> int:
        """Ticks on which the source's books differ from -reserve x accepted + fee released."""
        bad = 0
        for i in range(r["n"]):
            rel = FEE if i >= WINDOW + 1 and r["fate"][i - WINDOW - 1] == "released" else 0
            bad += r["src"][i] != -reserve * r["accepted"][i] + rel
        return bad

    def fates_wrong(r: dict) -> int:
        accepts = [i for i, a in enumerate(r["accepted"]) if a]
        want = model_fates(r["held"], accepts, WINDOW)[:r["n"]]
        return sum(a != b for a, b in zip(r["fate"], want, strict=True))

    # -- E1 -------------------------------------------------------------------------------------
    r = res["e1"]
    n, tot = r["n"], r["n"] + WINDOW
    ok = (sum(r["honest_root"]) == tot
          and all(r["w"][i] == R - FEE - r["c_t"][i] for i in range(tot))
          and all(r["escrow_after"][i] == FEE * min(i + 1, WINDOW + 1) for i in range(tot))
          and all(r["src"][i] == (FEE if i > WINDOW else 0) for i in range(tot))
          and all(f == "released" for f in r["fate"]) and r["forfeited_total"] == 0
          and not any(r["accepted"]) and r["imbalances"] == 0)
    v = close("E1", ok, {"n": n, "honest_roots": sum(r["honest_root"][:n]), "forfeited": r["forfeited_total"],
                         "released": sum(f == "released" for f in r["fate"]),
                         "worker_range": [min(r["w"]), max(r["w"])],
                         "source_first": r["src"][:WINDOW + 2]})
    md += [f"## E1. Honest source, fee in escrow for {WINDOW} ticks ({n} ticks)", "",
           f"- Honest roots {sum(r['honest_root'][:n])} of {n}; worker profit {min(r['w']):+d} to {max(r['w']):+d}, "
           f"ticks that differ from 6000 - 3200 - c_t: {sum(r['w'][i] != R - FEE - r['c_t'][i] for i in range(tot))}.",
           f"- Source's books on ticks 0 to {WINDOW + 1}: {r['src'][:WINDOW + 2]}; from then on "
           f"{sorted(set(r['src'][WINDOW + 1:]))}. Escrow after ticks 0, 1, 2, ..., 8, 9: "
           f"{r['escrow_after'][:WINDOW + 2]}.",
           f"- Fees released {sum(f == 'released' for f in r['fate'])} of {n}; burned {r['forfeited_total']}. {v}.", ""]

    # -- E2, E3, E4 -----------------------------------------------------------------------------
    def liar_row(r: dict, reserve: int) -> dict:
        n = r["n"]
        sl = [bool(x) for x in r["slashed"][:n]]
        k = sum(sl)
        lo, hi = X.wilson(k, n)
        counts = (all(r["accepted"][i] == sl[i] for i in range(n))
                  and all(r["repaid"][i] == (BOND if sl[i] else 0) for i in range(n))
                  and all(r["final_wrong"][i] == (not sl[i]) for i in range(n))
                  and all((r["fee"][i] == FEE) == (not sl[i]) for i in range(n))
                  and r["imbalances"] == 0)
        return {"n": n, "slashed": k, "wilson": [lo, hi], "counts_ok": counts and lo <= p <= hi}

    r2, r3, r4 = res["e2"], res["e3"], res["e4"]
    n = r2["n"]
    rows = []
    x2 = None
    for name, r, reserve in [("E2", r2, RESERVE), ("E4", r4, 21_000)]:
        a = liar_row(r, reserve)
        rel = [float(FEE * (f == "released")) for f in r["fate"]]
        x = [G * r["final_wrong"][i] - reserve * r["accepted"][i] + rel[i] for i in range(n)]
        if name == "E2":
            x2 = x
        cr, cx = block_ci(rel, block), block_ci(x, block)
        pred_r, pred_x = q ** (WINDOW + 1) * FEE, q * G + q ** (WINDOW + 1) * FEE - p * reserve
        fw, idw = fates_wrong(r), identity(r, reserve)
        ok = (a["counts_ok"] and fw == 0 and idw == 0 and inside(pred_x, cx, -1 if name == "E2" else 1)
              and (name != "E2" or inside(pred_r, cr)))
        v = close(name, ok, {**a, "reserve": reserve, "fates_wrong": fw, "identity_wrong": idw,
                             "released": [pred_r, *cr], "attacker": [pred_x, *cx],
                             "burned_fees": r["forfeited_total"]})
        rows.append(f"| {name} | escrow | {reserve} | {a['slashed']}/{n} [{a['wilson'][0]:.3f}, {a['wilson'][1]:.3f}] | "
                    f"{fw} / {idw} | {pred_r:.1f} | {fmt(cr)} | {pred_x:+.1f} | {fmt(cx)} | {v} |")
    a = liar_row(r3, RESERVE)
    x3 = [G * r3["final_wrong"][i] + r3["src"][i] for i in range(n)]
    c3 = block_ci([float(v_) for v_ in x3], block)
    same = sum(bool(r2["slashed"][i]) != bool(r3["slashed"][i]) for i in range(n))
    assert x2 is not None
    cd = block_ci([float(x3[i] - x2[i]) for i in range(n)], block)
    pred3, predd = q * (G + FEE) - p * RESERVE, q * FEE - q ** (WINDOW + 1) * FEE
    paid3 = block_ci([float(f) for f in r3["fee"][:n]], block)
    ok = (a["counts_ok"] and same == 0 and inside(pred3, c3, 1) and inside(predd, cd)
          and all(r3["src"][i] == r3["fee"][i] - RESERVE * r3["accepted"][i] for i in range(n)))
    v = close("E3", ok, {**a, "reserve": RESERVE, "slash_ticks_differ_from_E2": same,
                         "attacker": [pred3, *c3], "minus_E2": [predd, *cd]})
    rows.insert(1, f"| E3 | at once | {RESERVE} | {a['slashed']}/{n} [{a['wilson'][0]:.3f}, {a['wilson'][1]:.3f}] | "
                   f"- | {q * FEE:.1f} | {fmt(paid3)} | {pred3:+.1f} | {fmt(c3)} | {v} |")
    md += [f"## E2 to E4. A source that lies on every tick (signature-only worker, {n} ticks each, window {WINDOW})", "",
           "| row | fee | reserve | slashed [Wilson] | fates / books that differ from the model | fee reaching the "
           "source per tick, predicted | measured [95%] | attacker per tick, predicted | measured [95%] | |",
           "|---|---|---|---|---|---|---|---|---|---|", *rows, "",
           f"- E3 and E2 slash the worker on the same ticks: differences {same} of {n}. E3 minus E2 per tick: "
           f"predicted {predd:+.1f}, measured {fmt(cd)}.",
           f"- Fees burned in E2: {r2['forfeited_total']} credits "
           f"({r2['forfeited_total'] // FEE} fees of {sum(f != '' for f in r2['fate'])} held).", ""]

    # -- E5 -------------------------------------------------------------------------------------
    r = res["e5"]
    n = r["n"]
    lies = list(range(15, n, 16))
    caught = [i for i in lies if r["slashed"][i]]
    lo, hi = X.wilson(len(caught), len(lies))
    fw, idw = fates_wrong(r), identity(r, RESERVE)
    burn = sorted({r["claim_forfeit"][i] for i in caught})
    honest = sum(r["honest_root"][i] for i in range(n) if i % 16 != 15)
    ok = (lo <= p <= hi and burn in ([WINDOW * FEE], [])
          and all(r["accepted"][i] == (i in caught) for i in range(n))
          and fw == 0 and idw == 0 and honest == n - len(lies)
          and all(r["fate"][i] == "released" for i in lies if i not in caught)
          and all(r["final_wrong"][i] for i in lies if i not in caught) and r["imbalances"] == 0)
    v = close("E5", ok, {"lies": len(lies), "caught": len(caught), "wilson": [lo, hi], "burned_per_caught": burn,
                         "fates_wrong": fw, "identity_wrong": idw, "honest_roots": honest,
                         "source_total": sum(r["src"][:n])})
    md += [f"## E5. One lie in sixteen ticks ({n} ticks, {len(lies)} lies)", "",
           f"- Lies caught {len(caught)} of {len(lies)} [{lo:.3f}, {hi:.3f}]. Fees burned by each accepted claim: "
           f"{burn} (predicted {WINDOW * FEE}), on top of the reserve of {RESERVE}.",
           f"- Fates that differ from the model {fw}; ticks on which the source's books differ {idw}; honest ticks "
           f"with the honest root {honest} of {n - len(lies)}. {v}.",
           f"- Arithmetic: against serving honestly, one lie is worth {q * G - p * (RESERVE + (WINDOW + 1) * FEE):+.0f} "
           f"with escrow and {q * G - p * (RESERVE + FEE):+.0f} with the fee paid at once.", ""]

    # -- G1, G2, G3 -----------------------------------------------------------------------------
    r = res["g1"]
    n = r["n"]
    ok = (all(x == "missed" for x in r["reason"][:n]) and all(x == -MISS for x in r["w"][:n])
          and all(x == BOND - MISS for x in r["w_bond_after"][:n]) and all(x == MISS for x in r["repairers"][:n])
          and r["burned"] == 0 and not any(r["fee"]) and not any(r["accepted"]) and r["imbalances"] == 0)
    v1 = close("G1", ok, {"n": n, "missed": sum(x == "missed" for x in r["reason"][:n]),
                          "worker": sorted(set(r["w"][:n])), "bond_after": sorted(set(r["w_bond_after"][:n])),
                          "repairers": sorted(set(r["repairers"][:n])), "burned": r["burned"]})
    g1 = r
    r = res["g2"]
    n = r["n"]
    lc = [c for c in r["late_claims"] if c["lie"] < n]
    ok = (len(lc) == n and all(c["accepted"] and c["bounty"] == RESERVE // 2 and c["repaid"] == 0
                               and c["at"] == c["lie"] + 1 for c in lc)
          and all(x == "missed" for x in r["reason"][:n])
          and r["w"][0] == -MISS and all(x == RESERVE // 2 - MISS for x in r["w"][1:n + 1])
          and all(x == -RESERVE for x in r["src"][1:n + 1]) and r["imbalances"] == 0)
    v2 = close("G2", ok, {"n": n, "claims": len(lc), "accepted": sum(c["accepted"] for c in lc),
                          "worker_per_lie": sorted(set(r["w"][1:n + 1])), "source": sorted(set(r["src"][1:n + 1]))})
    silent, wh, mute = g3["silent"], g3["withholder"], g3["mute"]
    k3 = len(silent)
    ok = (all(x == ("missed", MISS, 0, MISS) for x in silent)
          and all(x in (("caught", BOND, 0, BOND), ("", 0, R, 0)) for x in wh)
          and all(x == ("caught", BOND, 0, BOND) for x in mute))
    v3 = close("G3", ok, {"silent": sorted(set(silent)), "withholder": sorted(set(wh)), "mute": sorted(set(mute)),
                          "withholder_slashed": sum(x[0] == "caught" for x in wh)})
    md += ["## G1 to G3. A fixed charge for a missed commitment (6000, one reward)", "",
           f"- G1, honest source, worker dies before committing ({g1['n']} ticks): reason \"missed\" "
           f"{sum(x == 'missed' for x in g1['reason'][:g1['n']])} of {g1['n']}; worker's books "
           f"{sorted(set(g1['w'][:g1['n']]))} (predicted -6000; PR 41: -20000); bond afterwards "
           f"{sorted(set(g1['w_bond_after'][:g1['n']]))}; repairers {sorted(set(g1['repairers'][:g1['n']]))}; "
           f"burned {g1['burned']}. {v1}.",
           f"- G2, signed lie, worker dies, claim one tick later ({n} lies): accepted "
           f"{sum(c['accepted'] for c in lc)} of {len(lc)}; worker per lie {sorted(set(r['w'][1:n + 1]))} "
           f"(predicted +7000); source {sorted(set(r['src'][1:n + 1]))} (predicted -26000). {v2}.",
           f"- G3, one process, {k3} ticks each: never commits {sorted(set(silent))}; commits one wrong cell and "
           f"withholds when it is asked for: slashed 20000 on {sum(x[0] == 'caught' for x in wh)}, paid on "
           f"{sum(x[0] == '' for x in wh)}, charged 6000 on {sum(x[0] == 'missed' for x in wh)}; commits and opens "
           f"nothing: {sorted(set(mute))}. (reason, taken from the bond, paid, bond lost.) {v3}.", ""]
    out["all_pass"] = all(ok_all)
    out["runtime_s"] = round(time.time() - t0)
    md += [f"All rows passed: **{all(ok_all)}**. Runtime {time.time() - t0:.0f} s.", ""]
    print("\n".join(md))
    if "--write" in sys.argv and not smoke:
        here = os.path.dirname(os.path.dirname(HERE))
        with open(os.path.join(here, "runs", "2026-12-13_pos_escrow.json"), "w") as f:
            json.dump(out, f, indent=1)
    if not all(ok_all) and not smoke:
        sys.exit(1)


if __name__ == "__main__":
    main()
