"""Accountable serving between three operating-system processes (simtheory.pos_wire)

Asked for by ChatGPT's reviews of PR 39 and PR 40 as conditions for a 9 on useful proof of work:
"source, worker and adjudicator as separate processes with delay, disconnection and recovery of
a claim", "serialized proofs between separate processes or machines", "measured costs", and
economics that include a serving fee, signing, bandwidth and collateral. PR 40's own limits said
the same: everything in one process, no network, no claim deadline, bytes free, "nothing here
says serving is worth a source's while".

Setup. The adjudicator (ledger: books, court, audit) is this process. The source and the worker
are separate operating-system processes started from this file; they share no memory with it or
with each other and talk over TCP sockets on the loopback interface in the canonical byte
encodings of ``simtheory.pos_wire``. The adjudicator learns the source's key root from the
source's registration line and never its seed. The audit and the books are ``pos_econ.play_tick``
unchanged, driven through a socket. The honest duplicate runs inside the adjudicator process.
Same bench as PR 33, 39 and 40: box 32x32 FHP-I, one region of 256 cells, k = 16, duplicate rate
25%, REWARD 6000, worker bond 20,000, bounty share one half, PR 39's falsified parent cell (one
wrong output cell, p = 1 - (15/16)(3/4) = 0.296875). New here: a serving FEE of 3200 credits,
moved from the worker to the source when the region is finalised and only then.

KNOWN BEFORE REGISTRATION (deterministic counts from dry runs of 1, 5 and 40 honest ticks; no
row below was run): with h the height of the source's key tree in a row, the reference worker's
work is 1804 + h credits (signature-only 1050 + h; 1014 + h before refusing a signed lie); a
response is 25,453 + 32 h bytes and its request 9,366 bytes (each plus a 9-byte frame header);
the source makes 1203 hash calls to sign and serve one response and 1026 per one-time key at
key generation; an honest tick took 12 to 25 ms of wall time.

PREDICTIONS, REGISTERED BEFORE THE RUN (this file is committed and pushed before its first run)

P1  EXACT OVER THE WIRE. Honest source, reference worker, 400 ticks: 400 honest roots; worker
    profit exactly 6000 - 3200 - (1804 + h) on every tick; source exactly +3200 on every tick;
    no claim; every response exactly 25,453 + 32 h bytes; exactly 1203 source hashes per
    response.
P2  THE LIAR PAYS, JUDGED FROM BYTES. Signature-only worker, signed lie, source bond 26,000,
    1600 ticks: slashed at rate p (Wilson interval); accepted claims = slashes, each filed as
    bytes over the socket and repaid 20,000; wrong region final on exactly the other ticks, and
    the fee is paid on exactly those. Worker's mean profit (1 - p)(6000 - 3200) - (1050 + h)
    inside its 95% interval and positive; source's mean -p 26000 + (1 - p) 3200 = -5469 inside
    its interval and negative.
P3  THE FEE RAISES THE DETERRING BOND. A lying source is also paid the fee on every wrong region
    that becomes final, so with a final wrong region worth G = 10,000 the attacker's profit is
    (1 - p)(G + f) - p B_s, zero at B* = (1 - p)(G + f)/p = 31,263 (PR 40 without a fee: 23,684).
    At B_s = 7816: +6961 per tick, whole interval positive; at B_s = 125,053: -27,844, whole
    interval negative. 1600 ticks each; slashes + wrong regions final = 1600; claims = slashes.
    (At P2's bond of 26,000 the same formula gives +1563: by this arithmetic 26,000 does not
    deter an attacker who values a wrong region at 10,000. P2's attacker profit is reported.)
P4  VERIFYING IS PAID BY THE LIAR, FROM BYTES. Reference worker, signed lie, 400 ticks: refuses
    400, 400 claims accepted, bounty 13,000 each; worker profit exactly 13,000 - (1014 + h) on
    every tick; source exactly -26,000; no fee paid; no wrong region final.
P5  A CLAIM SURVIVES THE DEATH OF THE WORKER, IF THE WINDOW IS STILL OPEN. The reference worker
    process is killed (os._exit) right after it has journalled the response and before it has
    looked at it, on every tick; a new process that is given only the journal directory hands
    the receipt to the adjudicator. 100 ticks per case. In every case the dead worker misses
    its commitment and is slashed 20,000 on 100 of 100 ticks, and 100 of 100 receipts are
    recovered.
    (a) signed lie, claim filed before the window closes: 100 accepted, 20,000 repaid each;
        worker's books exactly 0 per tick; source exactly -26,000.
    (b) signed lie, window closed first: 0 accepted, verdict "no-open-assignment" 100 times;
        worker exactly -20,000; source exactly 0.
    (c) honest source: 0 accepted, verdict "honest" 100 times; worker exactly -20,000, source 0.
    The time from the worker's death to the verdict is reported, not judged.
P6  A BROKEN CONNECTION IS NOBODY'S FRAUD. The honest source signs and then sends only half of
    the frame, on a public schedule (probability 1/2 per attempt); the reference worker tries
    3 times. 800 ticks. On every tick the outcome equals what the schedule says: if an attempt
    gets through, honest root, reward and fee paid, worker profit exactly
    6000 - 3200 - (1804 + h); if all three are cut, the worker reports "unavailable", nothing
    is paid, nobody is slashed, no claim, both profits exactly 0. Ticks that differ: 0. No
    half frame is ever decoded (no "malformed" and no "bad-signature" flag in the row).
P7  A SLOW SOURCE COSTS ONLY THE TICK. The honest source answers after 0.75 s on scheduled ticks
    (probability 1/8); the worker waits 0.25 s for its source and the adjudicator 20 s for the
    worker. 200 ticks: scheduled ticks end "unavailable" with nothing paid and nobody slashed;
    all others are honest and paid. Ticks that differ from the schedule: 0. (Real time is
    involved: a stall of the test machine longer than 0.25 s would fail this row.)
P8  DAMAGED EVIDENCE IS NOT EVIDENCE.
    (a) Honest source; a worker that answers every settlement with a damaged copy of the true
        response (cut at a random byte, one byte appended, or one bit flipped; 1200 ticks):
        0 claims accepted and 0 judged "honest" (no second byte string verifies); the source's
        profit is exactly +3200 on every tick.
    (b) Signed lie, reference worker, damaged copies of the real fraud proof, 400 ticks:
        0 accepted; source exactly 0; worker exactly -(1014 + h). (Undamaged: P4.)
P9  COMPLETE ECONOMICS, per served job, from the counts measured in P1 (arithmetic; the counts
    are the registered ones above, so the numbers are predictions too). Prices: one credit per
    hash; one credit per 128 bytes sent or received (7812 ppm per byte); 10 ppm per tick for a
    reserved credit; reserve 26,000 held for a claim window of 8 ticks plus the tick itself.
    Source, h = 9: fee 3200 - signing 1203 - key 1026 - bytes (25,750 + 9,375)/128 = 274
    - collateral 26,000 x 9 x 10 ppm = 2  ->  +694 per job. Break-even fee 2506.
    Worker: 6000 - 3200 - 1813 - bytes 274  ->  +713 per job.
    So the fee that leaves both ahead lies between 2506 and 3913; source and worker together
    spend 4593 of the 6000 reward, and serving (2506) costs more than the region's own work
    (1813).

PASS RULE: a 95% interval (z = 1.96) must contain the prediction and have the stated sign; P2's
and P3's catch rates are judged by Wilson intervals; counts and values stated as exact must be
so on every tick; books must balance on every tick. A failed row is reported as failed.

Usage: python experiments/pos_procs.py [--quick] [--write]    (--smoke: a few ticks per row)
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import tempfile
import time

from simtheory import pos_bench as X

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_adaptive as A
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_serve as S
from simtheory import pos_wire as Wr

R, K, BOND = X.REWARD, X.K, X.BOND
SRC = "source"
G_ATTACK = 10_000
FEE = 3200
BYTE_PPM = 7812          # price of one byte sent or received: 1/128 credit (one hash block)
CARRY_PPM = 10           # price of keeping one credit reserved for one tick
WINDOW = 8               # claim window in ticks
PPM = 1_000_000
HERE = os.path.abspath(__file__)


def scheduled(label: str, serial: int, attempt: int, ppm: int) -> bool:
    """The source's misbehaviour schedule, a function both it and the adjudicator can compute."""
    h = L.H(b"x-wire-sched", label.encode() + L.u64(serial) + L.u32(attempt))
    return int.from_bytes(h[:8], "little") % PPM < ppm


class Meter:
    """Counts calls of the ledger hash in this process (every module calls it as ``L.H``)."""

    def __init__(self) -> None:
        self.n = 0
        self.orig = L.H

        def counting(person: bytes, data: bytes) -> bytes:
            self.n += 1
            return self.orig(person, data)

        L.H = counting


def chain_layers(ticks: int):
    """(parent world, parent block hash, tick) for ``ticks`` consecutive ticks of the bench chain."""
    chain = L.Chain.start(X.SEED, X.W, X.H, 1, 4)
    for _ in range(ticks):
        chain.advance()
        yield chain.world, chain.blocks[-1].hash(), chain.blocks[-1].height


class ChainStore:
    """A source for consecutive ticks: answers each job from that tick's parent layer, with one
    falsified halo cell on the ticks in ``lie_ticks``."""

    def __init__(self, key: S.SourceKey, ticks: int, lie_ticks: set[int]):
        self.by_tick = {}
        cells = P.regions(X.W, X.H, X.TILE)[0]
        bad = N.halo(cells, X.W, X.H)[0]
        for parent, _, t in chain_layers(ticks):
            base = N.LyingStore(parent, bad) if t in lie_ticks else N.Store(parent)
            self.by_tick[t] = S.SignedStore(SRC, base, key)

    def serve(self, job, need, worker=""):
        return self.by_tick[job.tick].serve(job, need, worker)


# -- roles run in their own process -------------------------------------------------------------------

def role_source(a: dict) -> None:
    meter = Meter()
    b = X.Bench()
    setup = meter.n
    key = S.SourceKey(L.H(b"x-wire-key", a["label"].encode()), a["height"])
    keygen = meter.n - setup
    base = N.LyingStore(b.parent, tuple(a["lie"])) if a.get("lie") else b.store
    cls = S.UnsignedStore if a.get("unsigned") else S.SignedStore
    store = cls(SRC, base, key)
    if a.get("chain"):
        # consecutive real ticks: one store per parent layer, a lying one on the listed ticks
        store = ChainStore(key, a["chain"], set(a.get("lie_ticks", [])))
    after_stores = meter.n
    kind, ppm, label = a.get("fault"), a.get("ppm", 0), a["label"]

    def behaviour(serial: int, attempt: int) -> str:
        if kind == "cut" and scheduled(label, serial, attempt, ppm):
            return "cut"
        if kind == "late" and scheduled(label, serial, 0, ppm):
            return "late"
        return "ok"

    lsock = Wr.listen()
    t0 = time.process_time()

    def extra() -> bytes:
        cpu = int((time.process_time() - t0) * 1e6)
        return b"".join(L.u64(x) for x in (keygen, meter.n - after_stores, cpu))

    print(lsock.getsockname()[1], key.root.hex(), key.n, flush=True)
    Wr.serve_source(lsock, store, behaviour, a.get("delay", 0.0), extra=extra)


def role_worker(a: dict) -> None:
    def die(order: Wr.Order) -> None:
        os._exit(17)

    def forge(serial: int, raw: bytes) -> bytes:
        u = int.from_bytes(L.H(b"x-wire-forge", L.u64(serial)), "little")
        kind = serial % 4
        if kind == 0:                                   # cut anywhere
            return raw[:u % len(raw)]
        if kind == 1:                                   # one byte more
            return raw + bytes([u & 0xFF])
        pos = u % (len(raw) * 8)                        # one bit flipped
        out = bytearray(raw)
        out[pos // 8] ^= 1 << (pos % 8)
        return bytes(out)

    cfg = Wr.WorkerConfig(a["wid"], a.get("check_sig", True), a.get("verify", True),
                          a.get("journal"), a.get("source_timeout", 5.0), a.get("retries", 0),
                          after_journal=die if a.get("crash") else None,
                          forge=forge if a.get("forge") else None)
    lsock = Wr.listen()
    print(lsock.getsockname()[1], flush=True)
    Wr.serve_worker(lsock, cfg)


def spawn(role: str, **a) -> tuple[subprocess.Popen, list[str]]:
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


def height_for(n: int) -> int:
    return max(1, math.ceil(math.log2(n + 1)))


# -- the adjudicator ------------------------------------------------------------------------------------

class Row:
    """``trials`` ticks: the adjudicator in this process, one source process, one worker process
    (a new one per tick when the worker is set to die)."""

    def __init__(self, b: X.Bench, label: str, trials: int, source_bond: int, fee: int = FEE,
                 source: dict | None = None, worker: dict | None = None, recover: str = "",
                 timeout: float = 20.0, attempts: int = 1):
        self.label, self.n = label, trials
        source, worker = dict(source or {}), dict(worker or {})
        h = height_for(trials * attempts)
        self.height = h
        t_start = time.time()
        self.sp, line = spawn("source", label=label, height=h, **source)
        self.port, root, n_keys = int(line[0]), bytes.fromhex(line[1]), int(line[2])
        self.keygen_seconds = time.time() - t_start
        reg = S.Registry()
        reg.keys[SRC] = (root, n_keys)       # registration: the ledger learns the root, never the seed
        params = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=BOND)
        self.books = books = E.Books()
        honest_root = P.Tree(b.truth).root
        crash = bool(worker.get("crash"))
        self.profit: list[int] = []
        self.src_profit: list[int] = []
        self.flags: dict[str, int] = {}
        self.verdicts: dict[str, int] = {}
        self.slashed = self.claims = self.final_wrong = self.committed = self.honest_roots = 0
        self.repaid = self.bounty = self.fees = self.paid = self.claim_bytes = 0
        self.recovered = self.recovery_claims = self.audit_work = 0
        self.recovery_ms: list[float] = []
        self.finals: list[bool] = []
        self.mismatch = 0                    # ticks whose outcome differs from the schedule's
        self.imbalances = 0
        self.worker_stats = (0, 0, 0)
        tmp = tempfile.TemporaryDirectory(prefix="st-wire-")
        wp = rw = None
        wall = time.time()
        for i in range(trials):
            if wp is None:
                jdir = os.path.join(tmp.name, f"{i:06d}" if crash else "journal")
                wp, wl = spawn("worker", wid="w", journal=jdir, **worker)
                rw = Wr.RemoteWorker("w", int(wl[0]), timeout)
            assert rw is not None
            for who, bond in [("w", params.bond), ("dup", params.bond), (SRC, source_bond)]:
                if who not in books.balance:
                    books.mint(who, X.FUNDS)
                books.post_bond(who, bond)
            before, sbefore = books.worth("w"), books.worth(SRC)
            tick = b.new_tick()
            job = tick.job(0)
            court = S.Court(books, params, reg)
            beacon = L.H(b"wire-beacon", label.encode() + L.u64(i))
            o = Wr.play_wire_tick(books, params, reg, court, tick, rw, beacon, [N.Worker("dup")],
                                  SRC, source_bond, self.port, i, fee)
            if crash:
                t0 = time.time()
                wp.wait()
                rw.close()
                if recover:
                    wp2, wl2 = spawn("worker", wid="w", journal=jdir)
                    rw2 = Wr.RemoteWorker("w", int(wl2[0]), timeout)
                    held = [raw for order, raw in rw2.pending() if order.serial == i]
                    self.recovered += len(held)
                    if recover == "late":
                        court.release(job)           # the claim window closed first
                    for raw in held:
                        c = Wr.file_claim(court, job, "w", raw)
                        self.verdicts[c.verdict] = self.verdicts.get(c.verdict, 0) + 1
                        self.recovery_claims += c.accepted
                        self.repaid += c.repaid
                        self.bounty += c.bounty
                    rw2.bye()
                    wp2.wait()
                    self.recovery_ms.append((time.time() - t0) * 1e3)
                wp = rw = None
            court.release(job)
            try:
                books.check()
            except E.BooksError:
                self.imbalances += 1
            s = o.settlement
            self.audit_work += E.work_cost(tick.audit_cost)
            self.profit.append(books.worth("w") - before)
            self.src_profit.append(books.worth(SRC) - sbefore)
            self.flags[o.flag] = self.flags.get(o.flag, 0) + 1
            if o.claim.verdict:
                self.verdicts[o.claim.verdict] = self.verdicts.get(o.claim.verdict, 0) + 1
            self.slashed += bool(s.slashed)
            self.claims += o.claim.accepted
            self.repaid += o.claim.repaid
            self.bounty += o.claim.bounty
            self.claim_bytes += o.claim_bytes
            self.fees += o.fee
            self.paid += bool(s.paid)
            self.committed += o.root is not None
            self.honest_roots += o.root == honest_root
            fw = bool(o.root is not None and o.root != honest_root and s.paid and not s.slashed)
            self.final_wrong += fw
            self.finals.append(fw)
            fault, ppm = source.get("fault"), source.get("ppm", 0)
            if fault:
                tries = worker.get("retries", 0) + 1
                if fault == "cut":
                    fails = all(scheduled(label, i, a, ppm) for a in range(tries))
                else:
                    fails = scheduled(label, i, 0, ppm)
                want = (0, 0, 0) if fails else (1, 1, fee)
                got = (int(o.root == honest_root), int(bool(s.paid)), o.fee)
                self.mismatch += want != got or bool(s.slashed) or o.claim.accepted
        self.seconds = time.time() - wall
        if rw is not None:
            self.worker_stats = rw.stats()
            rw.bye()
        if wp is not None:
            wp.wait()
        with Wr.connect(self.port, 20.0) as sock:
            Wr.send_frame(sock, Wr.STATS)
            _, payload = Wr.recv_frame(sock)
        v = [int.from_bytes(payload[k:k + 8], "little") for k in range(0, len(payload), 8)]
        self.src = dict(zip(["responses", "response_bytes", "cut", "late", "sent", "received",
                             "keygen_hashes", "serving_hashes", "cpu_us"], v, strict=True))
        with Wr.connect(self.port, 20.0) as sock:
            Wr.send_frame(sock, Wr.BYE)
        self.sp.wait()
        tmp.cleanup()
        b.trials += trials
        b.imbalances += self.imbalances


def ci(xs: list[int], z: float = 1.96) -> tuple[float, float, float]:
    n = len(xs)
    m = sum(xs) / n
    var = sum((x - m) ** 2 for x in xs) / (n - 1) if n > 1 else 0.0
    half = z * math.sqrt(var / n)
    return m, m - half, m + half


def find_bad_cell(b: X.Bench):
    job = b.new_tick().job(0)
    for c in b.halo:
        w0 = A.Eclipsed(N.TrustingWorker("t"), N.LyingStore(b.parent, c))
        w0.compute(job, b.store)
        if b.bad(w0) == 1:
            return c
    raise AssertionError


def dry(b: X.Bench) -> dict:
    """Deterministic counts only: one honest tick with the three processes, no random trial."""
    r = Row(b, "dry", 1, R + BOND)
    return {"response_bytes": r.src["response_bytes"], "request_bytes": r.src["received"] - 9,
            "source_sent": r.src["sent"], "sign_hashes": r.src["serving_hashes"],
            "keygen_hashes_per_key": r.src["keygen_hashes"] / 2 ** r.height,
            "height": r.height, "worker_profit": r.profit[0], "source_profit": r.src_profit[0],
            "worker_to_source": r.worker_stats[0], "worker_from_source": r.worker_stats[1]}


def main() -> None:
    if "--role" in sys.argv:
        i = sys.argv.index("--role")
        a = json.loads(sys.argv[i + 2])
        (role_source if sys.argv[i + 1] == "source" else role_worker)(a)
        return
    b = X.Bench()
    if "--dry" in sys.argv:
        print(json.dumps(dry(b), indent=1))
        return
    quick, smoke = "--quick" in sys.argv, "--smoke" in sys.argv
    scale = 100 if smoke else 8 if quick else 1
    t0 = time.time()
    bad = list(find_bad_cell(b))
    p = 1 - (1 - P.p_spot(b.n, 1, K)) * 0.75
    bs = R + BOND
    ok_all: list[bool] = []
    out: dict = {"quick": quick, "smoke": smoke, "fee": FEE, "p": p}
    md = ["# Accountable serving between three processes: bytes, broken connections, a dead worker",
          ""]

    def exact(xs: list[int], v: int) -> bool:
        return all(x == v for x in xs)

    def rng(xs: list[int]) -> str:
        return f"{min(xs):+d} to {max(xs):+d}"

    def close(name: str, ok: bool, rec: dict) -> str:
        ok_all.append(ok)
        rec["pass"] = ok
        out[name] = rec
        return "pass" if ok else "FAIL"

    # -- P1 ---------------------------------------------------------------------------------------
    n = max(4, 400 // scale)
    r = Row(b, "p1", n, bs)
    h = r.height
    resp = r.src["response_bytes"]
    ok = (r.honest_roots == n and exact(r.profit, R - FEE - (1804 + h)) and exact(r.src_profit, FEE)
          and r.claims == 0 and not r.verdicts and resp == n * (25453 + 32 * h)
          and r.src["serving_hashes"] == 1203 * n and r.imbalances == 0)
    p1 = r
    v = close("P1", ok, {"n": n, "h": h, "honest_roots": r.honest_roots, "worker": r.profit[0],
                         "source": r.src_profit[0], "response_bytes": resp // n,
                         "request_bytes": (r.src["received"] - 9) // n,
                         "source_hashes_per_response": r.src["serving_hashes"] / n,
                         "keygen_hashes_per_key": r.src["keygen_hashes"] / 2 ** h,
                         "audit_work_per_tick": r.audit_work / n,
                         "ms_per_tick": 1e3 * r.seconds / n, "source_cpu_us": r.src["cpu_us"] / n,
                         "worker_cpu_us": r.worker_stats[2] / n})
    md += [f"## P1. Exact over the wire (honest source, reference worker, {n} ticks, h = {h})", "",
           f"- Honest roots {r.honest_roots} of {n}. Worker profit {rng(r.profit)} (predicted exactly "
           f"{R - FEE - (1804 + h):+d}); source {rng(r.src_profit)} (predicted exactly {FEE:+d}).",
           f"- Response {resp / n:.0f} bytes (predicted {25453 + 32 * h}); request "
           f"{(r.src['received'] - 9) / n:.0f} bytes with its header; source hashes per response "
           f"{r.src['serving_hashes'] / n:.0f} (predicted 1203); key generation "
           f"{r.src['keygen_hashes'] / 2 ** h:.1f} hashes per one-time key.",
           f"- Wall time {1e3 * r.seconds / n:.1f} ms per tick; processor time per tick: source "
           f"{r.src['cpu_us'] / n / 1e3:.2f} ms, worker {r.worker_stats[2] / n / 1e3:.2f} ms. The "
           f"adjudicator's audit work: {r.audit_work / n:.0f} credits per tick.",
           f"- {v}.", ""]

    # -- P2, P3 -----------------------------------------------------------------------------------
    n = max(8, 1600 // scale)
    rows = []
    for name, bond in [("P2", bs), ("P3a", 7816), ("P3b", 125_053)]:
        r = Row(b, name.lower(), n, bond, source={"lie": bad}, worker={"verify": False})
        h = r.height
        m, lo, hi = ci(r.profit)
        sm, slo, shi = ci(r.src_profit)
        att = [x + (G_ATTACK if f else 0) for x, f in zip(r.src_profit, r.finals, strict=True)]
        am, alo, ahi = ci(att)
        wl, wh = X.wilson(r.slashed, n)
        pw = (1 - p) * (R - FEE) - (1050 + h) - p * max(0, BOND - bond)
        ps = -p * bond + (1 - p) * FEE
        pa = (1 - p) * (G_ATTACK + FEE) - p * bond
        counts = (r.claims == r.slashed and r.repaid == min(BOND, bond) * r.slashed
                  and r.final_wrong == n - r.slashed and r.fees == FEE * r.final_wrong
                  and r.imbalances == 0 and wl <= p <= wh)
        if name == "P2":
            ok = counts and X.row_pass(pw, lo, hi, +1) and X.row_pass(ps, slo, shi, -1)
        else:
            ok = counts and X.row_pass(pa, alo, ahi, +1 if name == "P3a" else -1)
        v = close(name, ok, {"n": n, "h": h, "bond": bond, "slashed": r.slashed, "claims": r.claims,
                             "repaid": r.repaid, "final_wrong": r.final_wrong, "fees": r.fees,
                             "claim_bytes": r.claim_bytes // max(1, r.claims),
                             "worker": [m, lo, hi], "source": [sm, slo, shi],
                             "attacker": [am, alo, ahi], "pred_worker": pw, "pred_source": ps,
                             "pred_attacker": pa, "wilson": [wl, wh]})
        rows.append(f"| {name} | {bond} | {r.slashed}/{n} [{wl:.3f}, {wh:.3f}] | {r.claims} | "
                    f"{r.final_wrong} | {pw:+.0f} | {m:+.0f} [{lo:+.0f}, {hi:+.0f}] | {ps:+.0f} | "
                    f"{sm:+.0f} [{slo:+.0f}, {shi:+.0f}] | {pa:+.0f} | {am:+.0f} [{alo:+.0f}, {ahi:+.0f}] | {v} |")
    md += [f"## P2, P3. A signed lie to a signature-only worker (p = {p:.4f}, fee {FEE}, G = {G_ATTACK})", "",
           "| row | source bond | slashed [Wilson] | claims accepted | wrong region final | worker predicted | "
           "measured [95%] | source predicted | measured [95%] | attacker predicted | measured [95%] | |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|", *rows, "",
           "Every claim was a byte string sent by the worker process and decoded by the adjudicator. "
           "Attacker = source's books plus G for each wrong region that became final.", ""]

    # -- P4 ---------------------------------------------------------------------------------------
    n = max(4, 400 // scale)
    r = Row(b, "p4", n, bs, source={"lie": bad})
    h = r.height
    bounty = bs // 2
    ok = (r.committed == 0 and r.claims == n and r.bounty == bounty * n and r.fees == 0
          and r.final_wrong == 0 and exact(r.profit, bounty - (1014 + h))
          and exact(r.src_profit, -bs) and r.imbalances == 0)
    v = close("P4", ok, {"n": n, "h": h, "refused": n - r.committed, "claims": r.claims,
                         "worker": r.profit[0], "source": r.src_profit[0]})
    md += [f"## P4. The reference worker under the signed lie ({n} ticks, h = {h})", "",
           f"- Refused {n - r.committed} of {n}; claims accepted {r.claims}; worker {rng(r.profit)} "
           f"(predicted exactly {bounty - (1014 + h):+d}); source {rng(r.src_profit)} (predicted exactly "
           f"{-bs:+d}); fees paid {r.fees}; wrong regions final {r.final_wrong}. {v}.", ""]

    # -- P5 ---------------------------------------------------------------------------------------
    n = max(3, 100 // scale)
    rows = []
    for tag, src, rec, acc, verdict, pw, ps in [
        ("a", {"lie": bad}, "open", n, "lie", 0, -bs),
        ("b", {"lie": bad}, "late", 0, "no-open-assignment", -BOND, 0),
        ("c", {}, "open", 0, "honest", -BOND, 0),
    ]:
        r = Row(b, "p5" + tag, n, bs, source=src, worker={"crash": True}, recover=rec)
        ok = (r.slashed == n and r.recovered == n and r.recovery_claims == acc
              and r.verdicts == {verdict: n} and exact(r.profit, pw) and exact(r.src_profit, ps)
              and r.committed == 0 and r.imbalances == 0)
        ms = sorted(r.recovery_ms)
        v = close("P5" + tag, ok, {"n": n, "slashed": r.slashed, "recovered": r.recovered,
                                   "accepted": r.recovery_claims, "verdicts": r.verdicts,
                                   "worker": r.profit[0], "source": r.src_profit[0],
                                   "recovery_ms_median": ms[len(ms) // 2], "recovery_ms_max": ms[-1]})
        rows.append(f"| ({tag}) | {r.slashed}/{n} | {r.recovered}/{n} | {r.recovery_claims} | "
                    f"{r.verdicts} | {rng(r.profit)} ({pw:+d}) | {rng(r.src_profit)} ({ps:+d}) | "
                    f"{ms[len(ms) // 2]:.0f} / {ms[-1]:.0f} | {v} |")
    md += ["## P5. The worker process is killed after journalling the response", "",
           "(a) signed lie, claim before the window closes; (b) signed lie, window closed first; "
           "(c) honest source.", "",
           "| case | slashed for the missed commitment | receipts recovered by a new process | claims accepted | "
           "verdicts | worker's books (predicted) | source's books (predicted) | death to verdict, ms: median / max | |",
           "|---|---|---|---|---|---|---|---|---|", *rows, ""]

    # -- P6 ---------------------------------------------------------------------------------------
    n = max(8, 800 // scale)
    r = Row(b, "p6", n, bs, source={"fault": "cut", "ppm": 500_000}, worker={"retries": 2}, attempts=3)
    h = r.height
    full = R - FEE - (1804 + h)
    ok = (r.mismatch == 0 and all(x in (0, full) for x in r.profit)
          and all(x in (0, FEE) for x in r.src_profit) and r.slashed == 0 and not r.verdicts
          and set(r.flags) <= {"", "unavailable"} and r.honest_roots == r.committed
          and r.imbalances == 0)
    v = close("P6", ok, {"n": n, "h": h, "completed": r.honest_roots, "unavailable": r.flags.get("unavailable", 0),
                         "mismatch": r.mismatch, "cut": r.src["cut"], "responses": r.src["responses"],
                         "flags": r.flags})
    md += [f"## P6. The source cuts half of its attempts ({n} ticks, three attempts per tick, h = {h})", "",
           f"- Completed with the honest root {r.honest_roots}; unavailable {r.flags.get('unavailable', 0)}; "
           f"responses signed {r.src['responses']}, of which cut {r.src['cut']}.",
           f"- Ticks whose outcome differs from the schedule: {r.mismatch}. Slashes {r.slashed}; claims "
           f"{sum(r.verdicts.values())}; flags seen {r.flags}. {v}.", ""]

    # -- P7 ---------------------------------------------------------------------------------------
    n = max(8, 200 // scale)
    r = Row(b, "p7", n, bs, source={"fault": "late", "ppm": 125_000, "delay": 0.75},
            worker={"source_timeout": 0.25})
    ok = (r.mismatch == 0 and r.slashed == 0 and not r.verdicts
          and set(r.flags) <= {"", "unavailable"} and r.honest_roots == r.committed
          and r.imbalances == 0)
    v = close("P7", ok, {"n": n, "completed": r.honest_roots, "unavailable": r.flags.get("unavailable", 0),
                         "late": r.src["late"], "mismatch": r.mismatch})
    md += [f"## P7. The source answers after 0.75 s on scheduled ticks; the worker waits 0.25 s ({n} ticks)", "",
           f"- Late answers {r.src['late']}; ticks ended unavailable {r.flags.get('unavailable', 0)}; honest and "
           f"paid {r.honest_roots}; ticks that differ from the schedule {r.mismatch}; slashes {r.slashed}. {v}.", ""]

    # -- P8 ---------------------------------------------------------------------------------------
    n = max(8, 1200 // scale)
    r = Row(b, "p8a", n, bs, worker={"forge": True})
    ok = (r.claims == 0 and r.verdicts.get("honest", 0) == 0 and r.verdicts.get("lie", 0) == 0
          and sum(r.verdicts.values()) == n and exact(r.src_profit, FEE) and r.imbalances == 0)
    v = close("P8a", ok, {"n": n, "accepted": r.claims, "verdicts": r.verdicts})
    md += ["## P8. Damaged evidence", "",
           f"- (a) Honest source, {n} damaged copies of its true response filed as claims: accepted {r.claims}; "
           f"verdicts {r.verdicts}; source {rng(r.src_profit)} (predicted exactly {FEE:+d}). {v}."]
    n = max(4, 400 // scale)
    r = Row(b, "p8b", n, bs, source={"lie": bad}, worker={"forge": True})
    h = r.height
    ok = (r.claims == 0 and sum(r.verdicts.values()) == n and exact(r.src_profit, 0)
          and exact(r.profit, -(1014 + h)) and r.imbalances == 0)
    v = close("P8b", ok, {"n": n, "accepted": r.claims, "verdicts": r.verdicts, "worker": r.profit[0]})
    md += [f"- (b) Signed lie, {n} damaged copies of the real fraud proof: accepted {r.claims}; verdicts "
           f"{r.verdicts}; worker {rng(r.profit)} (predicted exactly {-(1014 + h):+d}); source "
           f"{rng(r.src_profit)}. {v}.", ""]

    # -- P9 ---------------------------------------------------------------------------------------
    r = p1
    n, h = r.n, r.height
    sent, recv = r.src["sent"] / n, (r.src["received"] - 9) / n
    sign, keyg = r.src["serving_hashes"] / n, r.src["keygen_hashes"] / 2 ** h
    bytes_cost = (sent + recv) * BYTE_PPM / PPM
    carry = bs * (WINDOW + 1) * CARRY_PPM / PPM
    src_cost = sign + keyg + bytes_cost + carry
    work = 1804 + h
    src_net, w_net = FEE - src_cost, R - FEE - work - bytes_cost
    ok = (round(src_net) == 694 and round(w_net) == 713 and round(src_cost) == 2506) or scale > 1
    v = close("P9", ok, {"h": h, "sent": sent, "received": recv, "sign": sign, "keygen": keyg,
                         "bytes_cost": bytes_cost, "carry": carry, "source_cost": src_cost,
                         "source_net": src_net, "worker_work": work, "worker_net": w_net,
                         "fee_range": [src_cost, R - work - bytes_cost]})
    md += ["## P9. Complete economics per served job (arithmetic on the counts measured in P1)", "",
           "Prices: one credit per hash; one credit per 128 bytes sent or received; 10 ppm per tick on a reserved "
           f"credit; reserve {bs} held for {WINDOW} ticks of claim window plus the tick itself.", "",
           "| party | income | work (hashes) | bytes | collateral | net per job |", "|---|---|---|---|---|---|",
           f"| source | fee {FEE} | signing {sign:.0f} + one-time key {keyg:.0f} | {sent:.0f} out, {recv:.0f} in: "
           f"{bytes_cost:.0f} | {carry:.1f} | {src_net:+.0f} |",
           f"| worker | reward {R} - fee {FEE} | {work} | the same bytes: {bytes_cost:.0f} | (its bond: not priced) | "
           f"{w_net:+.0f} |", "",
           f"Both are ahead for any fee between {src_cost:.0f} and {R - work - bytes_cost:.0f}. {v}.", ""]

    out["all_pass"] = all(ok_all)
    out["trials"], out["imbalances"] = b.trials, b.imbalances
    out["runtime_s"] = round(time.time() - t0)
    md += [f"- Books out of balance in {b.imbalances} of {b.trials} ticks. All rows passed: "
           f"**{all(ok_all)}**. Runtime {time.time() - t0:.0f} s.", ""]
    print("\n".join(md))
    if "--write" in sys.argv:
        here = os.path.dirname(os.path.dirname(HERE))
        with open(os.path.join(here, "runs", "2026-12-12_pos_procs.json"), "w") as f:
            json.dump(out, f, indent=1)
    if not all(ok_all):
        sys.exit(1)


if __name__ == "__main__":
    main()
