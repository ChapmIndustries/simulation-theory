"""Authenticated settlement between three processes (simtheory.pos_settle)

Asked for by ChatGPT's second review of PR 40 and PR 41 (2026-12-13, useful proof of work 8.9;
docs/reviews/REVIEW_PRs40-41_Round2_ChatGPT_2026-12-13.md) as its six conditions for a 9.0:
(1) authenticate the settlement protocol and test active message substitution; (2) make claim
deadlines and reservations unavoidable; (3) recover at least 100 pending claims with lost
acknowledgements and duplicate filing; (4) close the economic account; (5) put claim delivery
into the deterrence formula and accidental penalties into the honest worker's profit; (6) close
key exhaustion and key reuse after a restart. Condition 2 is settled by tests
(tests/test_pos_settle.py: every entry point, backdated assignments, 3,000 random operations
against the invariants); the others are the rows below.

Setup. As in PR 41: the adjudicator (books, court, audit) is this process; the source and the
worker are separate operating-system processes that talk over TCP on the loopback interface.
New: every connection is an authenticated channel of ``simtheory.pos_settle`` under a pairwise
key; the worker takes the source's key root from its own configuration, not from the order; the
source signs only for a ticketed job, keeps its key index and its answers on disk; the court is
one ``ClockCourt`` for a whole row with a claim window of 8 ticks; a worker from which no
commitment arrives pays NOSHOW = 3200 credits (the serving fee of the tick) instead of its bond
of 20,000. Bench as in PR 33 to 41: box 32x32 FHP-I, one region of 256 cells, k = 16, duplicate
rate 25%, REWARD 6000, FEE 3200, bounty share one half, G = 10,000 for a wrong region that
becomes final. Each row uses job ticks 1000, 1001, ... on the bench's parent layer, so every
job is a different assignment; the falsified parent cell is PR 39's.

KNOWN BEFORE REGISTRATION
* ``--dry`` (honest ticks only, 40 of them, and local arithmetic): the reference worker's work is
  1804 + h credits as in PR 41 (h = height of the source's key tree in the row); the falsified
  cell spoils exactly one output cell at each of the tick numbers 1000 to 2199, so a
  signature-only worker is caught with p = 1 - (15/16)(3/4) = 19/64 on every tick; a receipt is
  about 29.9 kB; per honest job the account came to source 2,988, worker 2,735, validators
  3,224 (13 duplicate draws in 40 ticks, expected 10), total 8,947 credits.
* The crash schedules are public functions of the row label; counted in advance they give 9,
  46, 33, 157 and 21 crashes in the five S6 rows.
* Harness smoke runs (``--quick``: 20 times fewer ticks, other labels, so other schedules, keys
  and beacons): S1 30 of 30 honest and paid under tampering; S2 no key used by 50 bad requests;
  S4 40 of 40 recovered; S5 signs as predicted in 4 of 6 rows of 60 ticks, the other two
  intervals straddling zero; S6 no mismatch. No row below was run at its registered size or
  label.

PREDICTIONS, REGISTERED BEFORE THE RUN (this file is committed and pushed before its first run)

S1  SOMEBODY ON THE PATH CAN DELAY, NOT DECEIVE. A relay without any key sits on both links.
    On each of 600 ticks it does one thing, chosen by a public hash, to one frame of that tick:
    flips a bit, sends it twice, relabels it, withholds it, or cuts the connection; on the
    adjudicator-worker link any of the tick's three frames in either direction (order,
    commitment, audit question and answer, result), on the worker-source link either handshake
    frame, the ticketed request or the signed response. Honest source, reference worker (three
    attempts at its source), adjudicator asks up to three times. Predicted: all 600 events take
    place; 600 honest roots, 600 rewards and fees paid, nobody slashed, no no-show fee, no claim;
    the worker's profit is exactly 6000 - 3200 - (1804 + 10) = 986 on every tick; the source
    uses exactly 600 one-time keys. The control row without the relay gives the same numbers.
    Reported, not judged: reconnections, frames refused for a bad tag, seconds.
S2  A SOURCE'S KEYS CANNOT BE USED UP OR USED TWICE. (a) 1000 requests that carry no ticket, a
    ticket under another key, for another job, reserve, worker or source, or the right ticket
    presented by somebody else: 0 answered, 0 keys used, 1000 refused. (b) 200 jobs, each
    requested 5 times, and once more at the end: 200 distinct answers, no request answered with
    different bytes (1200 comparisons), all 200 judged honest. (c) The source process kills
    itself at key indices 20, 41, 62, ... right after the index is on disk and before signing,
    and is started again from its seed: 9 restarts, 9 keys wasted, 200 distinct indices, highest
    index 208, next index 209, no index used twice.
S4  150 CLAIMS THAT DID NOT ARRIVE ARE ALL RECOVERED, EACH PAID ONCE. Lying source, reference
    worker, reserve 1000 per job, every window still open: the worker refuses 150 signed lies
    ("bad-content") and no claim is delivered. The worker process is killed (SIGKILL) and
    started on its journal: 150 receipts, more than 4 x 2^20 bytes in all (PR 41 sent them in one
    frame of at most 2^20), no frame above 2^20. First pass: 150 accepted; a third of the
    acknowledgements are lost by a public schedule. The worker is killed and started again:
    exactly the unacknowledged receipts are still held. Second pass: each of them is refused
    with "no-open-assignment". Then 0 pending; worker +75,000 (150 bounties of 500), source
    -150,000, books balanced.
S5  CLAIM DELIVERY IS PART OF THE DETERRING BOND. Lying source, signature-only worker; a caught
    worker's claim reaches the court inside the window with probability q (public schedule);
    the others are filed after the window. The attacker's profit per tick is
    (1 - p)(G + f) - p q B, zero at B* = (1 - p)(G + f)/(p q): 31,263 (q = 1), 41,684 (3/4),
    62,526 (1/2). Six rows of 1200 ticks, B = B*/2 and 2 B* for each q. Predicted: attacker's
    mean +4641 at B*/2 with its whole 95% interval above zero, -9281 at 2 B* with its whole
    interval below zero; in every row the prediction lies inside the 99.9% interval of the
    mean (z = 3.29), accepted claims = caught and delivered, every late claim is refused with
    "no-open-assignment", caught + wrong regions final = 1200.
S6  A MISSING COMMITMENT IS NOT A WRONG ONE. An honest worker's process dies on scheduled ticks.
    Good tick: exactly 6000 - 3200 - (1804 + h) = 987 (h = 9). Dying after the response is
    journalled and before the commitment costs exactly 20,000 under PR 41's rule and exactly
    3200 here, so the break-even crash rate moves from 987/20,987 = 4.7% to 987/4187 = 23.6%.
    400 ticks each, every tick exactly as scheduled (mismatches 0), means exact:
    (a) PR 41's rule, 2% (9 crashes): +514.8.   (b) PR 41's rule, 10% (46): -1426.5.
    (c) no-show fee, 10% (33): +641.6.           (d) no-show fee, 40% (157): -656.4.
    (e) dying after the commitment, on the audit question, 10%, 200 ticks (21 crashes): the
        openings are withheld and the whole bond is lost under either rule; with the work
        already done, exactly -21,812 on those ticks and 988 on the others; mean -1406.0.
S7  THE WHOLE ACCOUNT. 400 honest ticks, reserve 31,264 (the smallest that deters at q = 1).
    Prices as in PR 41 (hash = cell update = 1 credit, byte sent or received = 1/128, a credit
    reserved for a tick = 10 ppm) plus a byte written durably = 1/128 and a byte authenticated
    = 1/128 at each end. Predicted per finalised region: source 2,950 to 3,030; worker 2,700 to
    2,770; validators (audit, duplicate work on a quarter of the ticks, their bandwidth)
    2,500 to 3,200; total 8,200 to 8,950. So the account does NOT close at the 7,500 credits
    minted per region with PR 33's rewards (6000 + a quarter of 6000). Worker and source
    together cost less than the reward of 6000, so a fee funds both (any f from the source's
    cost to 6000 minus the worker's cost; 3200 is inside); the validators cost more than the
    1500 minted for duplicates and nothing pays the audit itself. Reported: the smallest
    issuance that funds all three, and the ratio to a bare recomputation (512 credits).

AMENDMENT, REGISTERED 2026-12-13 AFTER ROWS S1 TO S7 WERE RUN AND REVIEWED (their text above is
unchanged). Grok's review of PR 52 rated condition 4 "partly met": S7 counts every cost but shows
no parameters at which all three roles are paid. Known when this was written: S7's measured
costs per region (source 2,989.8, worker 2,740.1, validators 2,787.4 of which duplicate work
1,176.6), and a 20-tick smoke run of the new ``net`` arithmetic under another label.

S8  A FUNDED REGIME, WITH THE PRICE STATED. One change to the reward rule: AUDIT_PAY = 1500
    credits are minted to the auditors for every commitment they audit, whatever the verdict.
    That raises what is minted per region from 7,500 to 9,000; nothing else is changed (reward
    6000, fee 3200, duplicate reward 6000 on a quarter of the ticks, reserve 31,264, bond
    20,000). 400 honest ticks under the label S8 (so other beacons and duplicate draws than S7).
    Net per region = what the books paid a role less every cost of S7's table. Predicted:
    source +180 to +240, worker +45 to +75, validators +120 to +305, all three positive;
    minted per region 8,870 to 9,130; 400 honest roots paid.
    The funded range is then: fee from the source's cost (about 2,990) to 6000 minus the
    worker's cost (about 3,260), and audit pay at least the validators' cost less what
    duplicates are minted (about 1,290). Its edges are arithmetic on this row's measured costs,
    not separate runs: at fee 2,900 the source's net is negative, at fee 3,400 the worker's, at
    audit pay 1,000 the validators'.

SECOND AMENDMENT, REGISTERED 2026-12-13 AFTER ROWS S1 TO S8 WERE RUN AND AFTER CHATGPT'S THIRD
REVIEW (docs/reviews/REVIEW_AuthenticatedSettlement_PR52_ChatGPT_2026-12-13.md; the text above is
unchanged). That review found that S6's break-even crash rate (23.6%) uses a worker margin of 987
credits, while the full account of S7 leaves the worker about 60 (P1-SETTLE-03), and that no run
shows the funded rule, honest crashes, undelivered claims and a deterring reserve together
(P1-SETTLE-04). Known when this was written: every number of S1 to S8; the public crash
schedules of four labels, counted without running anything (S9-honest-5000: 4 crashes in 1,200
ticks, S9-honest-10000: 17, S9-honest-20000: 22, S9-honest-30000: 39; 20,000 was counted first
and dropped because 10,000 already sits at the predicted threshold, see below); nothing else.
No tick of S9 had been played under any label when this was committed. Code changed since S8,
none of it in the settlement arithmetic of an honest tick: a ticket now covers the whole job
and the source serves only the one request the job permits; the court records a no-show; the
key state is locked to one signer; the secret behind the channel keys is drawn at random for
each run instead of being a constant in this file.

S9  THE FUNDED RULE UNDER CRASHES AND AN ATTACK. Rule as in S8 (reward 6000, fee 3200, audit pay
    1500, no-show fee 3200, bond 20,000) with one change: the source's reserve per job is 50,000,
    which is 1.2 times the deterring reserve at claim delivery q = 3/4 (41,684).
    (a) Honest side, three rows of 1,200 ticks. The worker process dies after it has received
    and stored the source's answer and before it commits, on the ticks of the public schedule
    (k = 4, 17 and 39 ticks). Net per assigned tick = what the books paid a role less every
    cost of S7's table, over all 1,200 ticks; a crashed tick is charged the traffic of a
    completed one (an upper bound: the dead process cannot be asked). Arithmetic from S8's
    measured costs: a good tick leaves the worker 59.9 and the source 208.5; a crashed tick
    costs the worker 3200 + 927 and the source 2,991 (it served and is not paid). Predicted:
      k = 4:  worker +46 (+34 to +58),  source +198 (+186 to +210), validators +130 to +315
      k = 17: worker  +1 (-11 to +13),  source +163 (+151 to +175), validators +164 to +346
      k = 39: worker -76 (-88 to -64),  source +105 (+93 to +117),  validators +220 to +399
    So the worker's sign is registered as positive at 4 crashes, negative at 39, and NOT
    predicted at 17, which is the threshold: the full-account break-even crash rate is
    59.9 / (59.9 + 4127) = 1.43% for the worker (S6's 23.6% does not survive the full account)
    and 208.5 / 3200 = 6.5% for the source. Every crashed tick: no-show, 3200 to the auditors,
    recorded by the court, no fee paid, nothing minted.
    (b) Attack side, one row of 4,800 ticks under the label S9-attack: S5's lying source and
    signature-only worker, claims delivered on scheduled ticks (q = 3/4), reserve 50,000.
    Predicted attacker profit per tick (1 - p)(G + f) - p q B = 9,281 - 11,133 = -1,852; the
    registered statements: the mean is negative, its whole 95% interval is below zero, and it
    lies within 3 standard errors of the value the row computes from its own tick-by-tick p.

Limits: one machine, loopback; the pairwise keys are handed out by this file instead of being
agreed between registered identities; the adjudicator is trusted and in memory; prices are
assumed; S6 and S9 kill the worker at fixed points, not at random instants.

Run: PYTHONPATH=src python experiments/pos_settle.py [--only S1,S2,...,S9] [--quick] [--dry]
"""

import atexit
import json
import math
import os
import signal
import subprocess
import sys
import tempfile
import time
from fractions import Fraction

from simtheory import pos_bench as X
from simtheory import pos_procs as PP

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_serve as S
from simtheory import pos_settle as SS
from simtheory import pos_wire as Wr

R, BOND, SRC, FEE, G = X.REWARD, X.BOND, PP.SRC, PP.FEE, PP.G_ATTACK
BYTE_PPM, CARRY_PPM, WINDOW, PPM = PP.BYTE_PPM, PP.CARRY_PPM, PP.WINDOW, PP.PPM
def _directory() -> bytes:
    """The secret the pairwise channel keys are derived from; it stands in for key agreement (see
    pos_settle "Limits"). Up to row S8 it was a constant in this public file, so the keyless
    attacker was an assumption (ChatGPT, P2-SETTLE-02). Now the first process of a run draws 32
    random bytes into a file only this user can read, and the processes it starts read the same
    file; the file is removed when the run ends."""
    path = os.environ.get("ST_SETTLE_SECRET")
    if path is None:
        fd, path = tempfile.mkstemp(prefix="st-settle-secret-")      # created with mode 0600
        os.write(fd, os.urandom(32))
        os.close(fd)
        os.environ["ST_SETTLE_SECRET"] = path
        atexit.register(lambda: os.path.exists(path) and os.remove(path))
    with open(path, "rb") as f:
        secret = f.read()
    if len(secret) != 32:
        raise RuntimeError("bad channel secret")
    return secret


DIRECTORY = _directory()
NOSHOW = FEE                                  # a missing commitment costs what the tick's serving fee would have been
HERE = os.path.abspath(__file__)
AUDIT_PAY = 1500                              # row S8: minted to the auditors per audited commitment
T0 = 1000                                     # first job tick of every row
MALLORY = "mallory"


def key_of(me: str):
    return lambda who: SS.pair_key(DIRECTORY, me, who)


def sched(label: str, serial: int, ppm: int, what: str = "") -> bool:
    h = L.H(b"x-settle-sched", (label + "/" + what).encode() + L.u64(serial))
    return int.from_bytes(h[:8], "little") % PPM < ppm


def pick(label: str, serial: int, n: int, what: str) -> int:
    h = L.H(b"x-settle-pick", (label + "/" + what).encode() + L.u64(serial))
    return int.from_bytes(h[:8], "little") % n


# -- roles ---------------------------------------------------------------------------------------------

def role_source(a: dict) -> None:
    meter = PP.Meter()
    b = X.Bench()
    setup = meter.n
    key = S.SourceKey(L.H(b"x-settle-key", a["label"].encode()), a["height"])
    keygen = meter.n - setup
    base = N.LyingStore(b.parent, tuple(a["lie"])) if a.get("lie") else b.store
    die = set(a.get("die_at", []))

    def after_take(index: int) -> None:
        if index in die:
            os._exit(17)                      # the key index is on disk, nothing is signed yet

    src = SS.DurableSource(S.SignedStore(SRC, base, key), a["dir"], after_take)
    lsock = Wr.listen()
    start = meter.n
    t0 = time.process_time()

    def extra() -> bytes:
        cpu = int((time.process_time() - t0) * 1e6)
        return b"".join(L.u64(x) for x in (keygen, meter.n - start, cpu))

    print(lsock.getsockname()[1], key.root.hex(), key.n, flush=True)
    SS.serve_source_auth(lsock, SRC, src, key_of(SRC), extra=extra)


def role_worker(a: dict) -> None:
    label, ppm, when = a.get("label", ""), a.get("crash_ppm", 0), a.get("crash_when", "")
    state = {"serial": -1}

    def after_journal(order: Wr.Order) -> None:
        state["serial"] = order.serial
        if when == "before-commit" and sched(label, order.serial, ppm, "crash"):
            os._exit(17)

    def hook(kind: int) -> None:
        if when == "after-commit" and kind == Wr.OPEN and sched(label, state["serial"], ppm, "crash"):
            os._exit(17)

    reg = S.Registry()
    reg.keys[SRC] = (bytes.fromhex(a["root"]), a["n_keys"])     # the worker's own view of the ledger
    cfg = Wr.WorkerConfig(a["wid"], a.get("check_sig", True), a.get("verify", True), a.get("journal"),
                          a.get("source_timeout", 5.0), a.get("retries", 0), after_journal=after_journal)
    lsock = Wr.listen()
    print(lsock.getsockname()[1], flush=True)
    SS.serve_worker_auth(lsock, cfg, reg, key_of(a["wid"]), hook=hook)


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


# -- the adjudicator -------------------------------------------------------------------------------------

class World:
    """The bench region at any tick number: the job, the honest root, and how many output cells a
    worker that believes the falsified parent cell gets wrong."""

    def __init__(self) -> None:
        self.b = X.Bench()
        self.bad_cell = PP.find_bad_cell(self.b)
        self.lying = N.LyingStore(self.b.parent, self.bad_cell)

    def tick(self, t: int) -> N.Tick:
        b = self.b
        return N.Tick(b.ph, b.store.root, X.W, X.H, b.store, X.SEED, t, X.TILE, beacon_round=10,
                      commit_deadline=9, open_deadline=12, k=X.K, d_ppm=X.D_PPM)

    def truth(self, t: int) -> dict:
        nxt = L.step(self.b.parent, X.SEED, t)[1]
        return {c: nxt.get(*c) for c in self.b.cells}

    def wrong_cells(self, t: int, truth: dict) -> int:
        w = N.TrustingWorker("t")
        w.compute(self.tick(t).job(0), self.lying)
        assert w.tree is not None
        return sum(w.tree.values[i] != truth[c] for i, c in enumerate(w.tree.keys))


def p_catch(m: int, n: int = 256, k: int = X.K) -> Fraction:
    """Chance that a root with m wrong cells of n is caught: k cells sampled without replacement,
    and an honest duplicate on a quarter of the ticks."""
    if m == 0:
        return Fraction(0)
    miss = Fraction(math.comb(n - m, k), math.comb(n, k))
    return 1 - miss * Fraction(PPM - X.D_PPM, PPM)


class Run:
    """One source process, one worker process, the adjudicator here, a persistent ``ClockCourt``."""

    def __init__(self, world: World, label: str, height: int, reserve: int, lie: bool = False,
                 worker: dict | None = None, timeout: float = 20.0, retries: int = 2, die_at=()):
        self.w, self.label, self.reserve, self.height = world, label, reserve, height
        self.tmp = tempfile.TemporaryDirectory(prefix="st-settle-")
        self.src_args = dict(label=label, height=height, dir=os.path.join(self.tmp.name, "source"),
                             lie=list(world.bad_cell) if lie else None, die_at=list(die_at))
        self.timeout, self.retries = timeout, retries
        self.start_source()
        self.reg = S.Registry()
        self.reg.keys[SRC] = (self.root, self.n_keys)
        self.params = E.Params(reward=R, dup_reward=X.DUP_REWARD, bond=BOND)
        self.books = E.Books()
        self.court = SS.ClockCourt(self.books, self.params, self.reg, WINDOW)
        self.worker_args = dict(wid="w", journal=os.path.join(self.tmp.name, "journal"), label=label,
                                root=self.root.hex(), n_keys=self.n_keys, **(worker or {}))
        self.wp = None
        self.rw: SS.AuthWorker | None = None
        self.spawns = 0
        self.jobs: dict[int, N.Job] = {}
        self.worker_via = None        # a port to dial instead of the worker's own (a relay on the path)
        self.source_via = None

    def start_source(self) -> None:
        self.sp, line = spawn("source", **self.src_args)
        self.sport, self.root, self.n_keys = int(line[0]), bytes.fromhex(line[1]), int(line[2])

    def start_worker(self) -> None:
        self.wp, wl = spawn("worker", **self.worker_args)
        self.wport = int(wl[0])
        self.spawns += 1
        port = self.worker_via(self.wport) if self.worker_via else self.wport
        self.rw = SS.AuthWorker("w", port, self.timeout, SS.pair_key(DIRECTORY, SS.ADJ, "w"),
                                SS.pair_key(DIRECTORY, SS.ADJ, SRC), self.retries)

    def fund(self, source_bond: int) -> None:
        for who, bond in (("w", BOND), ("dup", BOND), (SRC, source_bond)):
            if who not in self.books.balance:
                self.books.mint(who, X.FUNDS)
            self.books.post_bond(who, bond)

    def play(self, i: int, fee: int = FEE, noshow: int | None = NOSHOW, deliver: bool = True,
             source_bond: int | None = None, audit_pay: int = 0):
        """Tick T0 + i. Returns (outcome, worker profit, source profit, tick)."""
        if self.wp is None or self.wp.poll() is not None:
            self.start_worker()
        assert self.rw is not None
        self.fund(source_bond if source_bond is not None else (WINDOW + 1) * self.reserve)
        t = T0 + i
        tick = self.w.tick(t)
        self.jobs[i] = tick.job(0)
        before, sbefore = self.books.worth("w"), self.books.worth(SRC)
        port = self.source_via if self.source_via else self.sport
        o = SS.play_settle_tick(self.books, self.params, self.reg, self.court, tick, self.rw,
                                L.H(b"settle-beacon", self.label.encode() + L.u64(i)), [N.Worker("dup")],
                                SRC, self.reserve, port, i, fee, noshow, deliver, audit_pay)
        return o, self.books.worth("w") - before, self.books.worth(SRC) - sbefore, tick

    def source_stats(self) -> dict:
        with Wr.connect(self.sport, 20.0) as s:
            ch = SS.Channel.dial(s, SS.ADJ, SRC, SS.pair_key(DIRECTORY, SS.ADJ, SRC))
            ch.send(Wr.STATS)
            _, payload = ch.recv()
        v = [int.from_bytes(payload[k:k + 8], "little") for k in range(0, len(payload), 8)]
        return dict(zip(["signed", "repeated", "refused", "unauthenticated", "next_key", "sent", "received",
                         "keygen_hashes", "hashes", "cpu_us"], v, strict=True))

    def close(self) -> None:
        if self.rw is not None:
            self.rw.bye()
        if self.wp is not None:
            self.wp.wait()
        try:
            with Wr.connect(self.sport, 20.0) as s:
                SS.Channel.dial(s, SS.ADJ, SRC, SS.pair_key(DIRECTORY, SS.ADJ, SRC)).send(Wr.BYE)
            self.sp.wait()
        except OSError:
            self.sp.kill()
        self.tmp.cleanup()


def honest_margin(height: int, work: int) -> int:
    return R - FEE - work


# -- rows ------------------------------------------------------------------------------------------------

HOWS = ["flip", "twice", "kind", "cut", "drop"]


def row_substitution(world: World, n: int, tamper: bool, label: str = "S1") -> dict:
    """Every tick, one frame on one of the two links is changed, repeated, relabelled, withheld or
    the connection cut, by a relay on the path that holds no key."""
    armed = {"link": -1, "dir": 0, "index": 0, "how": "", "count": [0, 0], "fired": 0}

    def mangler(link: int):
        def mangle(conn, d, kind, payload):
            if armed["link"] != link:
                return [(kind, payload)]
            if d == armed["dir"]:
                armed["count"][link] += 1
                if armed["count"][link] - 1 == armed["index"] and not armed["fired"]:
                    armed["fired"] = 1
                    how = armed["how"]
                    if how == "flip":
                        x = bytearray(payload)
                        x[len(x) // 2] ^= 0x10
                        return [(kind, bytes(x))]
                    if how == "twice":
                        return [(kind, payload), (kind, payload)]
                    if how == "kind":
                        return [(kind ^ 1, payload)]
                    if how == "drop":
                        return []
                    return None
            return [(kind, payload)]
        return mangle

    run = Run(world, label + ("" if tamper else "-control"), PP.height_for(n), 26_000,
              worker=dict(retries=2, source_timeout=0.5), timeout=3.0, retries=2)
    run.worker_via = lambda port: SS.tamper_proxy(port, mangler(0))[0]
    run.source_via = SS.tamper_proxy(run.sport, mangler(1))[0]
    out = dict(n=n, honest=0, paid=0, slashed=0, noshow=0, claims=0, fees=0, profits={}, fired=0,
               by_how={h: 0 for h in HOWS}, by_link=[0, 0])
    wall = time.time()
    for i in range(n):
        if tamper:
            link, how = pick(label, i, 2, "link"), HOWS[pick(label, i, len(HOWS), "how")]
            # link 0 (adjudicator-worker) is one long connection: one of the tick's three frames in
            # either direction. link 1 (worker-source) is a new connection per attempt: frames 0..2
            # (the two handshake frames and the request or the signed response).
            index = pick(label, i, 3, "index")
            armed.update(link=link, dir=pick(label, i, 2, "dir"), index=index, how=how, fired=0)
            armed["count"] = [0, 0]
        truth = world.truth(T0 + i)
        o, prof, sprof, _ = run.play(i)
        armed["link"] = -1
        out["fired"] += armed["fired"]
        if tamper and armed["fired"]:
            out["by_how"][how] += 1
            out["by_link"][link] += 1
        out["honest"] += o.root == P.Tree(truth).root
        out["paid"] += bool(o.settlement.paid)
        out["slashed"] += bool(o.settlement.slashed and o.settlement.reason != "no-show")
        out["noshow"] += o.settlement.reason == "no-show"
        out["claims"] += bool(o.claim.verdict)
        out["fees"] += o.fee
        out["profits"][prof] = out["profits"].get(prof, 0) + 1
    out["seconds"] = round(time.time() - wall, 1)
    assert run.rw is not None
    out["reconnects"], out["bad_tags_seen_by_adjudicator"] = run.rw.reconnects, run.rw.rejected
    out["source"] = run.source_stats()
    out["pending_receipts"] = len(run.rw.pending())
    run.close()
    return out


def row_keys(world: World, jobs: int = 200, junk: int = 1000, repeats: int = 5, every: int = 20,
             label: str = "S2") -> dict:
    """Requests without a valid ticket, repeated requests, and a source that is killed while it is
    signing and started again from its seed."""
    height = PP.height_for(jobs + jobs // every + 8)
    die_at = [k * every + (k - 1) for k in range(1, jobs // every + 1)]     # every 20th job, mid-signature
    run = Run(world, label, height, 1000, die_at=die_at)
    adj_src = SS.pair_key(DIRECTORY, SS.ADJ, SRC)

    def ask(job, need, tag, me="w", wid=None, reserve=1000):
        try:
            with Wr.connect(run.sport, 5.0) as s:
                ch = SS.Channel.dial(s, me, SRC, SS.pair_key(DIRECTORY, me, SRC))
                ch.send(Wr.SERVE, SS.encode_ticketed_serve(reserve, tag, 0, 0, wid or me, job, need))
                return ch.recv(time.monotonic() + 5.0)[1]
        except (OSError, Wr.WireError):
            return None

    job0 = world.tick(T0).job(0)
    need = N.halo(job0.cells, X.W, X.H)
    good0 = SS.ticket(adj_src, job0, "w", SRC, 1000)
    kinds = [dict(tag=bytes(32)), dict(tag=SS.ticket(b"q" * 32, job0, "w", SRC, 1000)),
             dict(tag=SS.ticket(adj_src, world.tick(T0 + 1).job(0), "w", SRC, 1000)),
             dict(tag=good0, reserve=999), dict(tag=good0, me=MALLORY), dict(tag=good0, me=MALLORY, wid="w"),
             dict(tag=SS.ticket(adj_src, job0, "w", "other", 1000))]
    answered = sum(ask(job0, need, **kinds[k % len(kinds)]) is not None for k in range(junk))
    after_junk = run.source_stats()
    first: dict[int, bytes] = {}
    differ = restarts = unanswered = 0
    for i in range(jobs):
        job = world.tick(T0 + i).job(0)
        tag = SS.ticket(adj_src, job, "w", SRC, 1000)
        for _ in range(repeats):
            raw = ask(job, need, tag)
            if raw is None and run.sp.poll() is not None:        # the source died mid-signature
                restarts += 1
                run.start_source()
                raw = ask(job, need, tag)
            if raw is None:
                unanswered += 1
                continue
            differ += first.setdefault(i, raw) != raw
    for i in range(jobs):                                          # after all restarts: the old answers again
        job = world.tick(T0 + i).job(0)
        differ += ask(job, need, SS.ticket(adj_src, job, "w", SRC, 1000)) != first.get(i)
    resp = {i: Wr.decode_response(raw) for i, raw in first.items()}
    idx = sorted(r.sig.index for r in resp.values())
    honest = sum(S.judge(run.reg, world.tick(T0 + i).job(0), r) == "honest" for i, r in resp.items())
    stats = run.source_stats()
    run.close()
    return dict(junk=junk, junk_answered=answered, keys_after_junk=after_junk["next_key"],
                refused_after_junk=after_junk["refused"], jobs=jobs, requests=jobs * repeats + jobs,
                answers_that_differ=differ, unanswered=unanswered, restarts=restarts,
                distinct_indices=len(set(idx)), max_index=idx[-1] if idx else -1,
                keys_wasted=(idx[-1] + 1 - len(set(idx))) if idx else 0, honest=honest,
                next_key=stats["next_key"], key_tree=1 << height)


def row_recovery(world: World, n: int = 150, reserve: int = 1000, label: str = "S4") -> dict:
    """150 claims that did not arrive, a worker that is killed twice, acknowledgements that get lost."""
    run = Run(world, label, PP.height_for(n), reserve, lie=True)
    run.court = SS.ClockCourt(run.books, run.params, run.reg, n + 10)   # every window still open at recovery
    flags: dict[str, int] = {}
    for i in range(n):
        o, _, _, _ = run.play(i, deliver=False, source_bond=n * reserve)
        flags[o.flag] = flags.get(o.flag, 0) + 1
    assert run.rw is not None and run.wp is not None
    biggest = [0]

    def watch(rw: SS.AuthWorker) -> None:
        inner = rw._call

        def call(kind: int, payload: bytes = b""):
            k, p = inner(kind, payload)
            biggest[0] = max(biggest[0], len(p) + SS.TAG)
            return k, p

        rw._call = call  # type: ignore[method-assign]

    def restart() -> None:
        assert run.wp is not None and run.rw is not None
        run.rw.close()
        os.kill(run.wp.pid, signal.SIGKILL)
        run.wp.wait()
        run.start_worker()
        assert run.rw is not None
        watch(run.rw)

    restart()
    held = run.rw.pending()
    total = sum(len(Wr._blob(o.encode()) + Wr._blob(raw)) for o, raw in held)
    w0, s0 = run.books.balance["w"], run.books.bond[SRC]
    v1 = SS.recover_claims(run.court, run.rw, run.jobs, lose_ack=lambda s: sched(label, s, PPM // 3, "ack"))
    lost = sum(sched(label, s, PPM // 3, "ack") for s in range(n))
    restart()
    left = len(run.rw.pending())
    v2 = SS.recover_claims(run.court, run.rw, run.jobs)
    out = dict(n=n, flags=flags, receipts=len(held), receipt_bytes=total, largest_frame=biggest[0],
               frame_limit=Wr.MAX_FRAME, first_pass=v1, acks_lost=lost, pending_after_first=left,
               second_pass=v2, pending_at_end=len(run.rw.pending()),
               worker_gain=run.books.balance["w"] - w0, source_loss=s0 - run.books.bond[SRC])
    try:
        run.books.check()
        out["books"] = "balanced"
    except E.BooksError:
        out["books"] = "BROKEN"
    run.close()
    return out


def row_reliability(world: World, q_ppm: int, reserve: int, n: int, label: str) -> dict:
    """A lying source, a worker that checks the signature only. A caught worker's claim reaches the
    court inside its window on scheduled ticks only (probability q); the others are filed after
    the window has closed."""
    run = Run(world, label, PP.height_for(n), reserve, lie=True, worker=dict(verify=False))
    q = Fraction(q_ppm, PPM)
    attacker, expect = [], Fraction(0)
    caught = accepted = final_wrong = late = 0
    ms: dict[int, int] = {}
    for i in range(n):
        truth = world.truth(T0 + i)
        m = world.wrong_cells(T0 + i, truth)
        ms[m] = ms.get(m, 0) + 1
        p = p_catch(m)
        expect += (1 - p) * ((G if m else 0) + FEE) - p * q * reserve
        deliver = sched(label, i, q_ppm, "deliver")
        o, _, sprof, _ = run.play(i, deliver=deliver)
        s = o.settlement
        fw = bool(o.root is not None and o.root != P.Tree(truth).root and s.paid and not s.slashed)
        final_wrong += fw
        caught += s.reason == "caught"
        accepted += o.claim.accepted
        late += s.reason == "caught" and not deliver
        attacker.append(sprof + (G if fw else 0))
    run.court.close_expired(T0 + n + WINDOW + 1)
    assert run.rw is not None
    late_verdicts = SS.recover_claims(run.court, run.rw, run.jobs)
    mean, lo, hi = PP.ci(attacker)
    run.close()
    return dict(q=float(q), reserve=reserve, n=n, wrong_cells=ms, caught=caught, accepted=accepted,
                not_delivered=late, late_verdicts=late_verdicts, final_wrong=final_wrong,
                attacker_mean=round(mean, 1), ci=[round(lo, 1), round(hi, 1)],
                predicted=round(float(expect / n), 1))


def row_crash(world: World, c_ppm: int, when: str, noshow: int | None, n: int, label: str) -> dict:
    """An honest worker whose process dies on scheduled ticks, before or after its commitment."""
    run = Run(world, label, PP.height_for(n), 26_000, timeout=5.0, retries=1,
              worker=dict(crash_ppm=c_ppm, crash_when=when))
    profits: list[int] = []
    mismatch = crashes = 0
    good = None
    for i in range(n):
        dies = sched(label, i, c_ppm, "crash")
        crashes += dies
        o, prof, _, _ = run.play(i, noshow=noshow)
        if not dies:
            good = prof if good is None else good
            mismatch += prof != good or not o.settlement.paid
        else:
            loss = BOND if (when == "after-commit" or noshow is None) else noshow
            # a worker that dies after committing has done (and is charged for) its work
            mismatch += (prof > -loss) or (when == "before-commit" and prof != -loss)
            assert run.wp is not None
            run.wp.wait()
        profits.append(prof)
    mean = sum(profits) / n
    run.close()
    return dict(c=c_ppm / PPM, when=when, noshow=noshow, n=n, crashes=crashes, good_tick=good,
                mean=round(mean, 1), mismatch=mismatch, spawns=run.spawns)


def row_account(world: World, n: int, label: str = "S7", audit_pay: int = 0, reserve: int = 31_264,
                crash_ppm: int = 0) -> dict:
    """Everything an honest job uses, in credits at the prices of PR 41 (one hash = one cell update =
    one credit; one byte sent or received = 1/128 credit; one credit reserved for one tick = 10 ppm),
    plus two prices new here: one byte written durably = 1/128 credit, one byte authenticated =
    1/128 credit at each end.

    With ``crash_ppm`` (row S9) the worker process dies before committing on the scheduled ticks.
    A dead process cannot report its traffic, so the counters are read before each such tick and
    a crashed tick is charged the average traffic of a completed one (an upper bound: it did
    talk to the source in full, and to the adjudicator less)."""
    height = PP.height_for(n)
    crash = dict(timeout=5.0, retries=1, worker=dict(crash_ppm=crash_ppm, crash_when="before-commit"))
    run = Run(world, label, height, reserve, **(crash if crash_ppm else {}))
    run.fund((WINDOW + 1) * reserve)
    start = {who: run.books.worth(who) for who in ("w", SRC, "dup")}
    work, audit, dup, fees, paid = [], [], 0, 0, 0
    seen = [0, 0, 0, 0, 0]                        # the counters of worker processes that have died since
    crashes = noshow_fees = recorded = 0
    for i in range(n):
        d0 = run.books.expense.get("dup", 0)
        w0 = run.books.expense.get("w", 0)
        dies = bool(crash_ppm) and sched(label, i, crash_ppm, "crash")
        if dies and run.rw is not None and run.wp is not None and run.wp.poll() is None:
            seen = [a + b for a, b in zip(seen, run.rw.stats(), strict=True)]
        o, _, _, tick = run.play(i, audit_pay=audit_pay)
        if dies:
            assert run.wp is not None
            run.wp.wait()
            crashes += 1
            noshow_fees += o.settlement.slashed if o.settlement.reason == "no-show" else 0
            recorded += (T0 + i, 0, "w") in run.court.noshows
        work.append(run.books.expense.get("w", 0) - w0)
        dup += run.books.expense.get("dup", 0) - d0
        audit.append(E.work_cost(tick.audit_cost))
        fees += o.fee
        paid += bool(o.settlement.paid)
    assert run.rw is not None
    if run.wp is not None and run.wp.poll() is None:
        seen = [a + b for a, b in zip(seen, run.rw.stats(), strict=True)]
    to_src, from_src, cpu, to_adj, from_adj = (x * n / (n - crashes) for x in seen)
    src = run.source_stats()
    journal = sum(os.path.getsize(os.path.join(run.worker_args["journal"], f))
                  for f in os.listdir(run.worker_args["journal"]))
    answers = sum(os.path.getsize(os.path.join(run.src_args["dir"], f)) for f in os.listdir(run.src_args["dir"]))
    books = {who: (run.books.worth(who) - start[who]) / n for who in start}   # rewards, fees, booked work
    books[E.AUDITORS] = run.books.balance.get(E.AUDITORS, 0) / n
    minted = (run.books.minted - 3 * X.FUNDS) / n
    run.close()

    def per(x: float) -> float:
        return x / n

    byte = BYTE_PPM / PPM
    carry = CARRY_PPM / PPM
    source = dict(signing_and_serving=per(src["hashes"]), key_generation=per(src["keygen_hashes"]) * n / (1 << height),
                  bandwidth=per(src["sent"] + src["received"]) * byte, tags=per(src["sent"] + src["received"]) * byte,
                  durable_bytes=per(answers) * byte, collateral=reserve * (WINDOW + 1) * carry)
    worker = dict(work=per(sum(work)), bandwidth=per(to_src + from_src + to_adj + from_adj) * byte,
                  tags=per(to_src + from_src + to_adj + from_adj) * byte, journal=per(journal) * byte,
                  collateral=BOND * carry)
    validators = dict(audit=per(sum(audit)) - per(dup), duplicate_work=per(dup),
                      bandwidth=per(to_adj + from_adj) * byte, tags=per(to_adj + from_adj) * byte,
                      duplicate_collateral=BOND * carry)
    tot = {k: sum(v.values()) for k, v in (("source", source), ("worker", worker), ("validators", validators))}
    total = sum(tot.values())
    bare = X.Bench().n * 2                       # a bare recomputation: one cell update and one tie hash per cell
    # What each role keeps per region: what the books paid it (its booked work already taken off),
    # less the costs the books do not hold (for the validators also the audit work itself).
    net = dict(source=books[SRC] - tot["source"],
               worker=books["w"] - (tot["worker"] - worker["work"]),
               validators=books[E.AUDITORS] + books["dup"] - (tot["validators"] - validators["duplicate_work"]))
    unbooked = tot["worker"] - worker["work"]                          # per tick, crashed or not
    good = (R - FEE - max(work)) - unbooked if work else 0.0          # what a completed tick leaves the worker
    extra = dict(reserve=reserve, crashes=crashes, noshow_fees=noshow_fees, noshows_recorded=recorded,
                 worker_good_tick=round(good, 1), worker_unbooked_per_tick=round(unbooked, 1),
                 worker_break_even_crash_rate=round(good / (good + NOSHOW + unbooked), 4),
                 key_generation_whole_tree_per_tick=round(per(src["keygen_hashes"]), 1)) if crash_ppm else {}
    return dict(n=n, paid=paid, audit_pay=audit_pay, minted_per_region=round(minted, 1), **extra,
                net={k: round(v, 1) for k, v in net.items()}, fees=fees, work_per_tick=sorted(set(work)), audit_values=len(set(audit)),
                source={k: round(v, 2) for k, v in source.items()}, worker={k: round(v, 2) for k, v in worker.items()},
                validators={k: round(v, 2) for k, v in validators.items()},
                totals={k: round(v, 1) for k, v in tot.items()}, total=round(total, 1),
                issued_per_region=R + X.DUP_REWARD * X.D_PPM // PPM, primary_reward=R,
                bare_recompute=bare, bytes=dict(to_source=per(to_src), from_source=per(from_src),
                                                to_adjudicator=per(to_adj), from_adjudicator=per(from_adj),
                                                journal=per(journal), source_disk=per(answers)),
                source_cpu_ms=round(src["cpu_us"] / 1e3 / n, 2), worker_cpu_ms=round(cpu / 1e3 / n, 2))


S9_RESERVE = 50_000                           # 1.2 times the deterring reserve at q = 3/4
S9_CRASH = (5_000, 10_000, 30_000)            # ppm; 4, 17 and 39 scheduled crashes in 1,200 ticks


def row_funded(world: World, n: int, n_attack: int, pre: str = "") -> dict:
    """Row S9: the funded rule of S8 with honest crashes, and the attack it must deter."""
    rows = []
    for c_ppm in S9_CRASH:
        rows.append(row_account(world, n, f"{pre}S9-honest-{c_ppm}", AUDIT_PAY, S9_RESERVE, c_ppm))
        print(json.dumps(rows[-1])[:1500], flush=True)
    attack = row_reliability(world, 750_000, S9_RESERVE, n_attack, pre + "S9-attack")
    star = SS.deterring_bond(Fraction(19, 64), Fraction(3, 4), G, FEE)
    attack["b_star"], attack["reserve_over_b_star"] = round(float(star), 1), round(S9_RESERVE / float(star), 3)
    return dict(honest=rows, attack=attack)


S6_ROWS = ((20_000, "before-commit", None, 400), (100_000, "before-commit", None, 400),
           (100_000, "before-commit", NOSHOW, 400), (400_000, "before-commit", NOSHOW, 400),
           (100_000, "after-commit", NOSHOW, 200))


def crash_label(pre: str, c_ppm: int, when: str, noshow: int | None) -> str:
    return f"{pre}S6-{c_ppm}-{when}-{noshow}"


def dry(world: World) -> dict:
    """Deterministic counts from honest ticks only, and how many output cells the falsified parent
    cell spoils at each tick number (a local computation: no process, no audit, no settlement)."""
    acc = row_account(world, 40)
    ms: dict[int, int] = {}
    for i in range(1200):
        m = world.wrong_cells(T0 + i, world.truth(T0 + i))
        ms[m] = ms.get(m, 0) + 1
    crashes = [sum(sched(crash_label("", c, when, ns), i, c, "crash") for i in range(n))
               for c, when, ns, n in S6_ROWS]       # the public crash schedules, counted
    return dict(account_40_ticks=acc, wrong_cells_over_1200_ticks=ms, scheduled_crashes=crashes)


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--role":
        a = json.loads(sys.argv[3])
        (role_source if sys.argv[2] == "source" else role_worker)(a)
        return
    world = World()
    if "--dry" in sys.argv:
        print(json.dumps(dry(world), indent=1))
        return
    quick = "--quick" in sys.argv
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    k = 20 if quick else 1
    pre = "smoke-" if quick else ""              # smoke runs use other labels, so other schedules and keys
    path = os.path.join(os.path.dirname(os.path.dirname(HERE)), "runs", "2026-12-13_pos_settle.json")
    out: dict = {}
    if not quick and os.path.exists(path):
        with open(path) as f:
            out = json.load(f)
    p = Fraction(19, 64)

    def s1():
        return dict(control=row_substitution(world, 600 // k, False, pre + "S1"),
                    tampered=row_substitution(world, 600 // k, True, pre + "S1"))

    def s5():
        rows = []
        for q_ppm in (PPM, 750_000, 500_000):
            star = SS.deterring_bond(p, Fraction(q_ppm, PPM), G, FEE)
            for mult in (Fraction(1, 2), Fraction(2)):
                row = row_reliability(world, q_ppm, int(star * mult), 1200 // k, f"{pre}S5-{q_ppm}-{mult}")
                row["b_star"] = round(float(star), 1)
                rows.append(row)
                print(row, flush=True)
        return rows

    def s6():
        rows = []
        for c_ppm, when, noshow, n in S6_ROWS:
            rows.append(row_crash(world, c_ppm, when, noshow, n // k, crash_label(pre, c_ppm, when, noshow)))
            print(rows[-1], flush=True)
        return rows

    todo = {"S1": s1, "S2": lambda: row_keys(world, 200 // (5 if quick else 1), 1000 // k, label=pre + "S2"),
            "S4": lambda: row_recovery(world, 40 if quick else 150, label=pre + "S4"),
            "S5": s5, "S6": s6, "S7": lambda: row_account(world, 400 // k, pre + "S7"),
            "S8": lambda: row_account(world, 400 // k, pre + "S8", AUDIT_PAY),
            "S9": lambda: row_funded(world, 1200 // k, 4800 // k, pre)}
    for name, fn in todo.items():
        if only and name not in only:
            continue
        t0 = time.time()
        out[name] = fn()
        out.setdefault("seconds", {})[name] = round(time.time() - t0, 1)
        print(name, json.dumps(out[name])[:3000], flush=True)
        if not quick:
            with open(path, "w") as f:
                json.dump(out, f, indent=1)
    print("done", out.get("seconds"))


if __name__ == "__main__":
    main()
