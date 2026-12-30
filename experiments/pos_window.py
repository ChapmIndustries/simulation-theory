"""A claim window on the tick clock, over consecutive real ticks (simtheory.pos_wire.WindowedCourt)

Asked for by Grok's review of PR 41 (point 3 of "still missing for 9.5") and listed as not
modelled in the run notes of PR 40 and PR 41: "a real tick-clock claim window and bond withdrawal
during the window (still modelled as release before or after)".

Setup. As in ``experiments/pos_procs.py``: the adjudicator is this process, the source and the
worker are separate operating-system processes, everything between them is bytes on TCP sockets.
New: the ticks are consecutive real ticks of one 32x32 chain (each tick has its own parent layer,
its own job and its own assignment), and one ``WindowedCourt`` lives through the whole run. An
assignment made at tick t reserves r = 26,000 of the source's bond and stays open through tick
t + W with W = 4; a claim on it is accepted through tick t + W and refused afterwards; while it
is open its reserve cannot be withdrawn. Fee 3200, reward 6000, worker bond 20,000, k = 16,
duplicate rate 25%, honest duplicate.

KNOWN BEFORE REGISTRATION: P5 of PR 41 (a killed worker misses its commitment and is slashed
20,000; its journalled receipt is recovered by a new process). The reference worker's work is no
longer one number: with lazy tie bits it depends on the layer, so below c_t stands for the work
of the in-process reference worker of PR 40 on tick t's layer with a key tree of the same
height, computed by this script beside the run. No row below was run, and no dry run of this
file was made.

PREDICTIONS, REGISTERED BEFORE THE RUN (this file is committed and pushed before its first run)

Q1  SERVING EVERY TICK NEEDS W + 1 RESERVES. Honest source, reference worker, 40 ticks.
    (a) source bond 5 r = 130,000: an assignment is made on 40 of 40 ticks; 40 honest roots;
        worker profit exactly 6000 - 3200 - c_t on every tick.
    (b) source bond 4 r = 104,000: the assignment is refused exactly on ticks 4, 9, 14, ...
        (every fifth, 8 of 40), because four reserves are still inside their windows; nothing is
        paid on those ticks; the other 32 are honest and paid as in (a).
Q2  A CLAIM IS PAID IF AND ONLY IF IT ARRIVES WITHIN W TICKS. 168 ticks; source bond target
    200,000, topped up at the start of every tick. On ticks 0, 8, 16, ... (21 ticks) the source
    signs a lie and the worker process is killed right after journalling it (so it misses its
    commitment and is slashed 20,000); a new process that has only the journal directory files
    the claim d ticks later, d = 0, 1, ..., 6, three times each. All 21 receipts are recovered.
    For d <= 4: accepted, 15 of 15, 20,000 repaid each, and the source loses exactly its reserve
    of 26,000 each time. For d = 5 and 6: 0 of 6 accepted, verdict "no-open-assignment", the
    source loses nothing. The other 147 ticks are honest: 147 honest roots, worker profit exactly
    6000 - 3200 - c_t on each.
Q3  A RESERVE CANNOT LEAVE DURING ITS WINDOW. In the run of Q2, straight after serving each lie
    the source asks to withdraw its whole bond. It receives exactly the unreserved part: 174,000
    at tick 0 (one assignment open) and 70,000 at each of the other 20 lie ticks (five open),
    and after each withdrawal its bond equals what is reserved, to the credit. Every claim with
    d <= 4 is still paid in full (that is Q2's 15 of 15).
Books balance on every tick.

PASS RULE: every count and amount above is exact; a row passes only if all of its statements
hold. A failed row is reported as failed.

Usage: python experiments/pos_window.py [--write]
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import time

from simtheory import pos_bench as X
from simtheory import pos_procs as M

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_serve as S
from simtheory import pos_wire as Wr

R, BOND, FEE, SRC = X.REWARD, X.BOND, M.FEE, M.SRC
RESERVE = R + BOND
WINDOW = 4


class Run:
    def __init__(self, label: str, ticks: int, target: int, lie_every: int = 0,
                 delays: list[int] | None = None, timeout: float = 20.0):
        self.ticks = ticks
        lie_idx = list(range(0, ticks, lie_every)) if lie_every else []
        layers = list(M.chain_layers(ticks))
        first = layers[0][2]
        self.h = h = M.height_for(ticks)
        sp, line = M.spawn("source", label=label, height=h, chain=ticks,
                           lie_ticks=[first + i for i in lie_idx])
        port, root, n_keys = int(line[0]), bytes.fromhex(line[1]), int(line[2])
        reg = S.Registry()
        reg.keys[SRC] = (root, n_keys)
        params = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=BOND)
        books = E.Books()
        court = Wr.WindowedCourt(books, params, reg, WINDOW)
        tmp = tempfile.TemporaryDirectory(prefix="st-window-")
        wp, wl = M.spawn("worker", wid="w", journal=os.path.join(tmp.name, "journal"))
        rw = Wr.RemoteWorker("w", int(wl[0]), timeout)
        lkey = S.SourceKey(b"x-window-local", h)       # in-process twin, for the expected work c_t
        lreg = S.Registry()
        lreg.register(SRC, lkey)
        self.profit_wrong = 0
        self.unserved: list[int] = []
        self.honest_roots = self.imbalances = self.recovered = 0
        self.honest_profit: list[int] = []
        self.withdrawn: list[tuple[int, int, int, int]] = []     # tick, got, bond after, reserved
        self.claims: list[dict] = []
        self.slashed_on_lie = 0
        due: dict[int, list[tuple[int, str, N.Job]]] = {}
        for i, (parent, ph, t) in enumerate(layers):
            court.close_expired(t)
            for d, jdir, job in due.pop(i, []):
                wp2, wl2 = M.spawn("worker", wid="w", journal=jdir)
                rw2 = Wr.RemoteWorker("w", int(wl2[0]), timeout)
                held = [raw for order, raw in rw2.pending() if order.job.tick == job.tick]
                rw2.bye()
                wp2.wait()
                self.recovered += len(held)
                before = books.worth(SRC)
                c = court.claim_at(t, job, "w", held[0] if held else None)
                self.claims.append({"d": d, "accepted": c.accepted, "verdict": c.verdict,
                                    "repaid": c.repaid, "source": books.worth(SRC) - before})
            for who, bond in [("w", BOND), ("dup", BOND), (SRC, target)]:
                if who not in books.balance:
                    books.mint(who, X.FUNDS)
                books.post_bond(who, bond)
            store = N.Store(parent)
            tick = N.Tick(ph, store.root, X.W, X.H, store, X.SEED, t, X.TILE, beacon_round=10,
                          commit_deadline=9, open_deadline=12, k=X.K, d_ppm=X.D_PPM)
            truth = L.step(parent, X.SEED, t)[1]
            honest_root = P.Tree({c: truth.get(*c) for c in tick.job(0).cells}).root
            beacon = L.H(b"window-beacon", label.encode() + L.u64(i))
            lie = i in lie_idx
            before = books.worth("w")
            if lie:
                jdir = os.path.join(tmp.name, f"lie-{i:05d}")
                cp, cl = M.spawn("worker", wid="w", journal=jdir, crash=True)
                worker = Wr.RemoteWorker("w", int(cl[0]), timeout)
            else:
                worker = rw
            try:
                o = Wr.play_wire_tick(books, params, reg, court, tick, worker, beacon,
                                      [N.Worker("dup")], SRC, RESERVE, port, i, FEE)
            except S.CourtError:
                self.unserved.append(i)
                continue
            if lie:
                cp.wait()
                worker.close()
                self.slashed_on_lie += o.settlement.slashed == BOND and o.root is None
                got = court.withdraw(SRC, books.bond[SRC])
                self.withdrawn.append((i, got, books.bond[SRC], court.reserved.get(SRC, 0)))
                assert delays is not None
                d = delays[lie_idx.index(i)]
                due.setdefault(i + d, []).append((d, jdir, tick.job(0)))
                if d == 0:                       # the same tick: file it now
                    for d0, jd, job in due.pop(i):
                        wp2, wl2 = M.spawn("worker", wid="w", journal=jd)
                        rw2 = Wr.RemoteWorker("w", int(wl2[0]), timeout)
                        held = [raw for order, raw in rw2.pending() if order.job.tick == job.tick]
                        rw2.bye()
                        wp2.wait()
                        self.recovered += len(held)
                        sb = books.worth(SRC)
                        c = court.claim_at(t, job, "w", held[0] if held else None)
                        self.claims.append({"d": d0, "accepted": c.accepted, "verdict": c.verdict,
                                            "repaid": c.repaid, "source": books.worth(SRC) - sb})
            else:
                self.honest_roots += o.root == honest_root and o.settlement.paid == R
                self.honest_profit.append(books.worth("w") - before)
                c_t = E.work_cost(S.SignedWorker("x", lreg).compute(
                    tick.job(0), S.SignedStore(SRC, store, lkey)).cost)
                self.profit_wrong += self.honest_profit[-1] != R - FEE - c_t
            try:
                books.check()
            except E.BooksError:
                self.imbalances += 1
        rw.bye()
        wp.wait()
        with Wr.connect(port, 20.0) as sock:
            Wr.send_frame(sock, Wr.BYE)
        sp.wait()
        tmp.cleanup()


def main() -> None:
    t0 = time.time()
    out: dict = {}
    ok_all = []
    md = ["# A claim window on the tick clock: reserves, late claims, withdrawal", ""]

    def close(name: str, ok: bool, rec: dict) -> str:
        ok_all.append(ok)
        out[name] = {**rec, "pass": ok}
        return "pass" if ok else "FAIL"

    n = 40
    rows = []
    for tag, target, want in [("a", 5 * RESERVE, []), ("b", 4 * RESERVE, list(range(4, n, 5)))]:
        r = Run("q1" + tag, n, target)
        ok = (r.unserved == want and r.honest_roots == n - len(want)
              and r.profit_wrong == 0 and len(r.honest_profit) == n - len(want)
              and r.imbalances == 0)
        v = close("Q1" + tag, ok, {"bond": target, "unserved": r.unserved, "honest_roots": r.honest_roots,
                                   "profit_range": [min(r.honest_profit), max(r.honest_profit)],
                                   "profit_wrong": r.profit_wrong, "h": r.h})
        rows.append(f"| ({tag}) | {target} | {n - len(r.unserved)}/{n} | {r.unserved or 'none'} | "
                    f"{r.honest_roots} | {min(r.honest_profit):+d} to {max(r.honest_profit):+d}; ticks that "
                    f"differ from 6000 - 3200 - c_t: {r.profit_wrong} | {v} |")
    md += [f"## Q1. Serving every tick with a window of {WINDOW} ticks (reserve {RESERVE} per job, {n} ticks)", "",
           "| case | source bond | ticks assigned | ticks refused | honest roots, paid | worker profit on served ticks "
           "| |", "|---|---|---|---|---|---|---|", *rows, ""]

    n, every = 168, 8
    delays = [k % 7 for k in range(n // every)]
    r = Run("q2", n, 200_000, lie_every=every, delays=delays)
    by_d = {d: [c for c in r.claims if c["d"] == d] for d in range(7)}
    ok2 = (r.recovered == 21 and r.slashed_on_lie == 21 and len(r.claims) == 21
           and all(len(by_d[d]) == 3 for d in range(7))
           and all(c["accepted"] and c["repaid"] == BOND and c["source"] == -RESERVE
                   for d in range(5) for c in by_d[d])
           and all(not c["accepted"] and c["verdict"] == "no-open-assignment" and c["source"] == 0
                   for d in (5, 6) for c in by_d[d])
           and r.honest_roots == n - 21 and r.profit_wrong == 0
           and not r.unserved and r.imbalances == 0)
    v2 = close("Q2", ok2, {"recovered": r.recovered, "slashed_on_lie": r.slashed_on_lie, "claims": r.claims,
                           "honest_roots": r.honest_roots, "profit_wrong": r.profit_wrong,
                           "profit_range": [min(r.honest_profit), max(r.honest_profit)], "h": r.h})
    want_w = [(i, 174_000 if i == 0 else 70_000) for i in range(0, n, every)]
    ok3 = ([(i, g) for i, g, _, _ in r.withdrawn] == want_w
           and all(b == res for _, _, b, res in r.withdrawn)
           and sum(c["accepted"] for c in r.claims) == 15)
    v3 = close("Q3", ok3, {"withdrawn": r.withdrawn})
    md += [f"## Q2. Claims filed d ticks after the lie (window {WINDOW}; {n} ticks, 21 lies, worker killed each time)", "",
           "| d | claims | accepted | verdicts | repaid each | source's books each |", "|---|---|---|---|---|---|"]
    for d in range(7):
        cs = by_d[d]
        md.append(f"| {d} | {len(cs)} | {sum(c['accepted'] for c in cs)} | {sorted({c['verdict'] for c in cs})} | "
                  f"{sorted({c['repaid'] for c in cs})} | {sorted({c['source'] for c in cs})} |")
    md += ["", f"- Receipts recovered by a new process {r.recovered} of 21; dead worker slashed for the missed "
           f"commitment {r.slashed_on_lie} of 21; honest ticks with the honest root and paid {r.honest_roots} of "
           f"{n - 21}; worker profit on them {min(r.honest_profit):+d} to {max(r.honest_profit):+d}, ticks that differ "
           f"from 6000 - 3200 - c_t: {r.profit_wrong}. {v2}.", "",
           "## Q3. The lying source asks for its whole bond back straight after each lie", "",
           f"- Received at tick 0: {r.withdrawn[0][1]} (predicted 174000); at the other 20 lie ticks: "
           f"{sorted({g for i, g, _, _ in r.withdrawn if i})} (predicted 70000 each).",
           f"- Bond left equals the amount reserved after every withdrawal: "
           f"{all(b == res for _, _, b, res in r.withdrawn)}. Claims with d <= {WINDOW} still paid: "
           f"{sum(c['accepted'] for c in r.claims)} of 15. {v3}.", ""]
    out["all_pass"] = all(ok_all)
    out["runtime_s"] = round(time.time() - t0)
    md += [f"All rows passed: **{all(ok_all)}**. Runtime {time.time() - t0:.0f} s.", ""]
    print("\n".join(md))
    if "--write" in sys.argv:
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(here, "runs", "2026-12-12_pos_window.json"), "w") as f:
            json.dump(out, f, indent=1)
    if not all(ok_all):
        sys.exit(1)


if __name__ == "__main__":
    main()
