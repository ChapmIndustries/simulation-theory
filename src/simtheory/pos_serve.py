"""Accountable serving: a served lie is paid for by whoever served it.

``pos_adaptive`` (PR 39) left one assumption outside the protocol: a worker that does not verify
its inputs is safe only while one of the sources it reads is honest, and when none is, the fooled
worker loses its bond while the attacker pays nothing. This module is the protocol change that
answers it. Nothing in it changes what a correct region is.

* A **source** (whoever serves parent openings) registers a key root and posts a bond.
* Every response is one batch (cells, values, one Merkle multiproof) **signed** with a one-time
  hash-based signature (Lamport, over the same BLAKE2b as everything else, so the cost model can
  count it). The signed message binds the source, the tick, the region and the parent root.
* A signed response that fails against the parent root is a **fraud proof** anyone can check with
  hashes alone (``judge``). The ledger (``Court``) reserves part of the source's bond for each job
  it is assigned; on a proven lie that reserve is taken: the worker the response was addressed
  to is repaid the loss the settlement recorded for it, or, if it verified and refused, is paid
  a bounty. A claim is paid once, to the assigned worker only.
* A response with no valid signature of a bonded source is not a response: the worker refuses.
* **Signature canaries**: now and then the assigned source corrupts one element of the signature
  of an otherwise correct response. A worker that reports it is paid; one that commits a root is
  slashed. Unlike the value canaries of PR 33, a second honest copy of the parent layer does not
  reveal this canary, because the signature is not public data: only checking it does.

What remains outside the protocol is stated in the run note: the worker must be able to file its
claim (liveness), and a worker that skips the Merkle check can still be led into a wrong region,
which then becomes final at the same rate as any cheat. What changes is who pays for it.

Credits are test tokens of the simulator. No real currency, chain or key material is involved.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_adaptive as A
from simtheory import pos_econ as E
from simtheory import pos_net as N

Cell = P.Cell
BITS = 256


# -- one-time signatures from the hash alone (Lamport), many keys under one root --------------------

def _secret(seed: bytes, index: int, bit: int, side: int) -> bytes:
    return L.H(b"st-serve-sk", seed + L.u64(index) + L.u32(bit) + bytes([side]))


def _pub_leaf(halves: list[bytes]) -> bytes:
    return L.H(b"st-serve-pk", b"".join(halves))


@dataclass(frozen=True)
class Signature:
    index: int                 # which one-time key
    reveal: tuple[bytes, ...]  # 256 secrets, one per message bit
    other: tuple[bytes, ...]   # 256 hashes of the secrets not revealed
    path: tuple[bytes | None, ...]  # Merkle path of the one-time public key


class SourceKey:
    """2**height one-time keys derived from ``seed``; ``root`` is what the source registers."""

    def __init__(self, seed: bytes, height: int):
        self.seed, self.n = seed, 1 << height
        level = [self._leaf(i) for i in range(self.n)]
        self.levels = [level]
        while len(level) > 1:
            level = [L.H(b"st-serve-node", level[k] + level[k + 1]) for k in range(0, len(level), 2)]
            self.levels.append(level)
        self.root = L.H(b"st-serve-root", L.u64(self.n) + level[0])
        self.next = 0
        self.used: set[int] = set()

    def _leaf(self, i: int) -> bytes:
        return _pub_leaf([L.H(b"st-serve-h", _secret(self.seed, i, b, s))
                          for b in range(BITS) for s in (0, 1)])

    def sign(self, msg: bytes, index: int | None = None, reuse: bool = False) -> Signature:
        """Sign a 32-byte message. Each key signs once: a used index is refused unless
        ``reuse=True`` (only a misbehaving source does that; see ``Court.equivocation``).
        ``index=None`` takes the next unused key."""
        if index is None:
            while self.next in self.used:
                self.next += 1
            index = self.next
        if not 0 <= index < self.n:
            raise ValueError("no one-time key left")
        if index in self.used and not reuse:
            raise ValueError("one-time key already used")
        self.used.add(index)
        bits = _bits(msg)
        reveal = tuple(_secret(self.seed, index, b, bits[b]) for b in range(BITS))
        other = tuple(L.H(b"st-serve-h", _secret(self.seed, index, b, 1 - bits[b]))
                      for b in range(BITS))
        path, i = [], index
        for level in self.levels[:-1]:
            path.append(level[i ^ 1])
            i //= 2
        return Signature(index, reveal, other, tuple(path))


def _bits(msg: bytes) -> list[int]:
    if len(msg) != 32:
        raise ValueError("message must be 32 bytes")
    return [(msg[b // 8] >> (b % 8)) & 1 for b in range(BITS)]


def _is_hash(x) -> bool:
    return isinstance(x, bytes) and len(x) == 32


def verify_signature(root: bytes, n_keys: int, msg: bytes, sig: Signature,
                     cost: P.Cost | None = None) -> bool:
    """True iff ``sig`` is a valid one-time signature of ``msg`` under the registered ``root``.
    Costs 256 + 1 + log2(n_keys) + 1 hashes."""
    if not isinstance(sig, Signature) or not isinstance(sig.index, int) or isinstance(sig.index, bool):
        return False
    if not all(isinstance(x, tuple) for x in (sig.reveal, sig.other, sig.path)):
        return False
    if not 0 <= sig.index < n_keys or len(sig.reveal) != BITS or len(sig.other) != BITS:
        return False
    if not all(_is_hash(x) for x in (*sig.reveal, *sig.other)):
        return False
    bits = _bits(msg)
    halves: list[bytes] = []
    for b in range(BITS):
        h = L.H(b"st-serve-h", sig.reveal[b])
        halves += [h, sig.other[b]] if bits[b] == 0 else [sig.other[b], h]
    node = _pub_leaf(halves)
    used = BITS + 1
    i, width = sig.index, n_keys
    for sib in sig.path:
        if width <= 1 or not _is_hash(sib):
            return False
        assert sib is not None
        node = L.H(b"st-serve-node", node + sib if i % 2 == 0 else sib + node)
        used += 1
        i, width = i // 2, width // 2
    if cost:
        cost.hashes += used + 1
    return width == 1 and L.H(b"st-serve-root", L.u64(n_keys) + node) == root


# -- signed responses --------------------------------------------------------------------------------

@dataclass(frozen=True)
class Response:
    """One batch of parent openings for one job, signed by the source that served it."""
    source: str
    worker: str                # whom it was served to; only that worker can claim on it
    tick: int
    region: int
    parent_root: bytes
    cells: tuple[Cell, ...]
    values: tuple[int, ...]
    proof: tuple[bytes, ...]
    sig: Signature | None

    def message(self) -> bytes:
        """What the signature covers: the source, the job, the key index and all the content."""
        body = b"".join(L.i64(q) + L.i64(r) + bytes([v & 0xFF])
                        for (q, r), v in zip(self.cells, self.values, strict=True))
        content = L.H(b"st-serve-body", L.u64(len(self.cells)) + body + b"".join(self.proof))
        idx = self.sig.index if self.sig is not None else 0
        return L.H(b"st-serve-msg", L.H(b"st-serve-id", self.source.encode())
                   + L.H(b"st-serve-id", self.worker.encode()) + L.u64(self.tick)
                   + L.u32(self.region) + self.parent_root + L.u64(idx) + content)


class SignedStore:
    """A bonded source: wraps any ``pos_net.Store`` (honest or lying) and signs what it serves."""

    def __init__(self, sid: str, base: N.Store, key: SourceKey):
        self.sid, self.base, self.key = sid, base, key

    def unsigned(self, job: N.Job, need: list[Cell], worker: str = "") -> Response:
        index_of = N.row_major_index(job.width)
        vals = []
        for c in need:
            op = self.base.open(c)
            if op is None:
                raise N.HaloError(c)
            vals.append(op[0])
        proof = A.multiproof(self.base.tree, [index_of(c) for c in need])
        return Response(self.sid, worker, job.tick, job.region, job.parent_root, tuple(need),
                        tuple(vals), tuple(proof), None)

    def serve(self, job: N.Job, need: list[Cell], worker: str = "") -> Response:
        r = self.unsigned(job, need, worker)
        index = self.key.next
        while index in self.key.used:
            index += 1
        sig = self.key.sign(_with_index(r, index).message(), index)
        return _with_sig(r, sig)


def _with_sig(r: Response, sig: Signature | None) -> Response:
    return Response(r.source, r.worker, r.tick, r.region, r.parent_root, r.cells, r.values, r.proof,
                    sig)


def _with_index(r: Response, index: int) -> Response:
    """``r`` carrying a placeholder signature with the key index the message must bind."""
    return _with_sig(r, Signature(index, (), (), ()))


class UnsignedStore(SignedStore):
    """Serves without a signature (an attacker with no bond, or a source hiding its identity)."""

    def serve(self, job, need, worker=""):
        return self.unsigned(job, need, worker)


class CanarySigner(SignedStore):
    """Serves correct content with one corrupted signature element: a signature canary. The
    element is chosen by ``salt`` so that a worker cannot know which one to check."""

    def __init__(self, sid: str, base: N.Store, key: SourceKey, salt: bytes):
        super().__init__(sid, base, key)
        self.salt = salt

    def serve(self, job, need, worker=""):
        r = super().serve(job, need, worker)
        assert r.sig is not None
        b = int.from_bytes(L.H(b"x-serve-canary", self.salt + L.u64(r.sig.index))[:8], "little") % BITS
        reveal = list(r.sig.reveal)
        reveal[b] = L.H(b"x-serve-canary", reveal[b])
        return _with_sig(r, Signature(r.sig.index, tuple(reveal), r.sig.other, r.sig.path))


@dataclass
class Registry:
    """What the ledger knows about sources: key root, number of keys, and (in ``books``) a bond
    held under the source's name."""
    keys: dict[str, tuple[bytes, int]] = field(default_factory=dict)

    def register(self, sid: str, key: SourceKey) -> None:
        """A registration is permanent: a source that needs new keys registers under a new name,
        so evidence signed with old keys stays checkable (ChatGPT, review of PR 40)."""
        if sid in self.keys and self.keys[sid] != (key.root, key.n):
            raise ValueError("source already registered with another key root")
        self.keys[sid] = (key.root, key.n)


def signature_ok(reg: Registry, job: N.Job, need: list[Cell], r: Response,
                 cost: P.Cost | None = None, worker: str | None = None) -> bool:
    """The worker's check: a registered source signed exactly this response to exactly this job
    (and, if ``worker`` is given, addressed it to that worker)."""
    if not isinstance(r, Response) or r.sig is None or r.source not in reg.keys:
        return False
    if not isinstance(r.source, str) or not isinstance(r.worker, str):
        return False
    if not isinstance(r.sig, Signature) or type(r.sig.index) is not int or r.sig.index < 0:
        return False
    if type(r.tick) is not int or type(r.region) is not int:
        return False
    if worker is not None and r.worker != worker:
        return False
    if not isinstance(r.cells, tuple) or not isinstance(r.values, tuple) or not isinstance(r.proof, tuple):
        return False
    if not all(isinstance(c, tuple) and len(c) == 2 and all(type(x) is int and abs(x) < 2 ** 62 for x in c)
               for c in r.cells):
        return False
    if (r.tick, r.region, r.parent_root) != (job.tick, job.region, job.parent_root):
        return False
    if list(r.cells) != list(need) or len(r.values) != len(r.cells):
        return False
    if not all(type(v) is int and 0 <= v < 256 for v in r.values):
        return False
    if not all(_is_hash(x) for x in r.proof):
        return False
    root, n = reg.keys[r.source]
    if cost:
        cost.hashes += 2   # body digest and message digest
    return verify_signature(root, n, r.message(), r.sig, cost)


def content_ok(job: N.Job, r: Response, cost: P.Cost | None = None) -> bool:
    """Do the served values and proof rebuild the job's parent root?"""
    index_of = N.row_major_index(job.width)
    if len(set(r.cells)) != len(r.cells):
        return False
    if not all(0 <= q < job.width and 0 <= rr < job.height for q, rr in r.cells):
        return False
    leaves = {index_of(c): P.leaf_hash(c[0], c[1], v) for c, v in zip(r.cells, r.values, strict=True)}
    if cost:
        cost.hashes += len(leaves)
    return A.verify_multiproof(job.parent_root, job.n_parent, leaves, list(r.proof), cost)


def judge(reg: Registry, job: N.Job, r: Response, cost: P.Cost | None = None) -> str:
    """The ledger's reading of a response filed as evidence, from hashes alone.

    ``"lie"``: a registered source validly signed, for this job, content that does not rebuild the
    parent root. ``"honest"``: validly signed and correct. ``"unsigned"``: no valid signature of a
    registered source for this job, so nobody can be held to it."""
    if not isinstance(r, Response) or not isinstance(r.cells, tuple) or not r.cells:
        return "unsigned"
    if not signature_ok(reg, job, list(r.cells), r, cost):
        return "unsigned"
    # A response to this job opens cells of this job's halo and nothing else (ChatGPT, PR 40).
    if not set(r.cells) <= set(N.halo(job.cells, job.width, job.height)):
        return "unsigned"
    return "honest" if content_ok(job, r, cost) else "lie"


def equivocated(reg: Registry, a: Response, b: Response) -> bool:
    """Two different messages validly signed with the same one-time key of the same source."""
    if not isinstance(a, Response) or not isinstance(b, Response):
        return False
    if a.sig is None or b.sig is None or a.source != b.source or a.source not in reg.keys:
        return False
    if a.sig.index != b.sig.index or a.message() == b.message():
        return False
    root, n = reg.keys[a.source]
    return verify_signature(root, n, a.message(), a.sig) and verify_signature(root, n, b.message(), b.sig)


# -- workers -----------------------------------------------------------------------------------------

class BadSignature(N.HaloError):
    """The response carries no valid signature of a registered source for this job."""


class SignedWorker(A.EfficientWorker):
    """Worker for signed serving (batched proof, lazy tie bits).

    ``check_sig`` and ``verify`` choose what it checks: both (the reference honest worker), the
    signature only (it trusts the content but can hold the source to it), the content only (it
    knows its inputs are right but cannot tell a signature canary), or nothing.
    ``receipt`` is the last response it accepted or refused; ``flag`` says why it refused."""

    name = "signed"

    def __init__(self, wid: str, reg: Registry, check_sig: bool = True, verify: bool = True,
                 court: Court | None = None, min_reserve: int = 1):
        super().__init__(wid, batch=True, lazy_ties=True, verify=verify)
        self.reg, self.check_sig = reg, check_sig
        # With a court, a signature counts only if the ledger shows at least ``min_reserve``
        # credits of the signer's bond reserved for this very job (reading ledger state is free
        # in this cost model, like knowing the key roots).
        self.court, self.min_reserve = court, min_reserve
        self.receipt: Response | None = None
        self.flag = ""

    def fetch(self, store, job, need, cost):
        self.receipt, self.flag = None, ""
        if not need:
            return {}
        r = store.serve(job, need, self.wid)
        self.receipt = r
        if self.check_sig and not signature_ok(self.reg, job, need, r, cost, self.wid):
            self.flag = "bad-signature"
            raise BadSignature(need[0])
        if (self.check_sig and self.court is not None
                and self.court.backed(job, self.wid, r.source) < self.min_reserve):
            self.flag = "unbacked"
            raise BadSignature(need[0])
        if list(r.cells) != list(need) or len(r.values) != len(need):
            self.flag = "bad-content"
            raise N.HaloError(need[0])
        if self.verify and not content_ok(job, r, cost):
            self.flag = "bad-content"
            raise N.HaloError(need[0])
        return dict(zip(r.cells, r.values, strict=True))


class Served(N.Worker):
    """``inner`` computes, reading from ``source`` (its assigned signed source, honest or not)
    whatever plain store the tick hands over; a signed store passed explicitly (a canary) is used
    as given. With a lying ``source`` this is the eclipse of ``pos_adaptive``."""

    name = "served"

    def __init__(self, inner: SignedWorker, source: SignedStore):
        super().__init__(inner.wid)
        self.inner, self.source = inner, source

    def compute(self, job, store, known=None, known_root=None):
        src = store if isinstance(store, SignedStore) else self.source
        c = self.inner.compute(job, src, known, known_root)
        self.tree = self.inner.tree
        return c

    @property
    def receipt(self) -> Response | None:
        return self.inner.receipt

    @property
    def flag(self) -> str:
        return self.inner.flag


# -- settlement of claims: the ledger's side ------------------------------------------------------------

@dataclass
class Claim:
    accepted: bool = False
    verdict: str = ""
    repaid: int = 0      # to a worker slashed on the lie
    bounty: int = 0      # to a worker that refused the lie, or to the reporter of an equivocation
    burned: int = 0


class CourtError(Exception):
    pass


@dataclass
class Assignment:
    """One serving obligation: ``source`` serves ``worker`` for (tick, region), with ``reserve``
    credits of the source's bond set aside for this job alone."""
    tick: int
    region: int
    worker: str
    source: str
    reserve: int
    open: bool = True


class Court:
    """The ledger's record of serving obligations and what it does with claims (ChatGPT, review
    of PR 40: P0-SERVE-01, P1-SERVE-01 to 03).

    * A source serves a job only under an ``Assignment`` that reserves part of its bond for that
      job. Reserved credits cannot back another job, so an underbonded or overcommitted source
      cannot be assigned, and a worker can see (``backed``) that the response in front of it is
      covered before relying on it.
    * A worker's loss is whatever the tick's settlement recorded (``record_loss``); a claim
      cannot state its own amount.
    * A claim is paid only to the assigned worker, on a response addressed to it by the assigned
      source for that job, once: the assignment closes and the (source, key index) is consumed
      for good, so the same evidence cannot be paid again after the source posts a new bond.
    * Two messages under one one-time key cost the source its whole bond (``equivocation``).
    """

    def __init__(self, books: E.Books, params: E.Params, reg: Registry):
        self.books, self.params, self.reg = books, params, reg
        self.assignments: dict[tuple[int, int], Assignment] = {}
        self.reserved: dict[str, int] = {}
        self.losses: dict[tuple[int, int, str], int] = {}
        self.caught: set[tuple[int, int, str]] = set()
        self.consumed: set[tuple[str, int]] = set()
        self.banned: set[str] = set()

    def free(self, source: str) -> int:
        """Bond of ``source`` not reserved for any open job."""
        return self.books.bond.get(source, 0) - self.reserved.get(source, 0)

    def assign(self, job: N.Job, worker: str, source: str, reserve: int) -> Assignment:
        key = (job.tick, job.region)
        if source not in self.reg.keys or source in self.banned:
            raise CourtError("source is not registered or has been removed")
        if key in self.assignments:
            raise CourtError("job already has a serving assignment")
        if reserve <= 0 or self.free(source) < reserve:
            raise CourtError("source cannot reserve that much for this job")
        self.reserved[source] = self.reserved.get(source, 0) + reserve
        a = self.assignments[key] = Assignment(job.tick, job.region, worker, source, reserve)
        return a

    def backed(self, job: N.Job, worker: str, source: str) -> int:
        """Credits reserved for exactly this job, worker and source (0 if none)."""
        a = self.assignments.get((job.tick, job.region))
        if a is None or not a.open or (a.worker, a.source) != (worker, source):
            return 0
        return a.reserve

    def record_loss(self, job: N.Job, worker: str, amount: int, caught: bool | None = None) -> None:
        """Called by the tick's settlement, never by a claimant. ``caught``: the worker committed
        a wrong root on this job (default: it did iff it lost something). A caught worker is
        repaid its loss and never paid a bounty, even when its bond, and so its loss, is zero
        (Codex, review of PR 40)."""
        k = (job.tick, job.region, worker)
        if amount > 0:
            self.losses[k] = self.losses.get(k, 0) + amount
        if caught if caught is not None else amount > 0:
            self.caught.add(k)

    def release(self, job: N.Job) -> None:
        """Close an assignment without a claim (after the claim window) and free its reserve."""
        a = self.assignments.get((job.tick, job.region))
        if a is not None and a.open:
            a.open = False
            self.reserved[a.source] -= a.reserve

    def claim(self, job: N.Job, claimant: str, r: Response | None,
              cost: P.Cost | None = None) -> Claim:
        """File ``r`` as evidence that the assigned source lied to ``claimant`` on this job."""
        out = Claim()
        if r is None:
            out.verdict = "no-evidence"
            return out
        out.verdict = judge(self.reg, job, r, cost)
        if out.verdict != "lie":
            return out
        assert r.sig is not None
        a = self.assignments.get((job.tick, job.region))
        if a is None or not a.open:
            out.verdict = "no-open-assignment"
            return out
        if r.source != a.source:
            out.verdict = "not-the-assigned-source"
        elif claimant != a.worker or r.worker != claimant:
            out.verdict = "not-the-addressee"
        elif (r.source, r.sig.index) in self.consumed:
            out.verdict = "already-settled"
        if out.verdict != "lie":
            return out
        loss = self.losses.get((job.tick, job.region, claimant), 0)
        reserve = min(a.reserve, self.books.bond.get(a.source, 0))
        out.accepted = True
        if (job.tick, job.region, claimant) in self.caught:
            out.repaid = min(reserve, loss)
        else:
            out.bounty = reserve * self.params.bounty_ppm // E.PPM
        out.burned = reserve - out.repaid - out.bounty
        a.open = False
        self.reserved[a.source] -= a.reserve
        self.consumed.add((r.source, r.sig.index))
        self.books.bond[a.source] -= reserve
        self.books.balance[claimant] = self.books.balance.get(claimant, 0) + out.repaid + out.bounty
        self.books.burned += out.burned
        self.books.check()
        return out

    def equivocation(self, reporter: str, x: Response, y: Response) -> Claim:
        """Two different messages under one one-time key: the source loses its whole bond (the
        reporter receives the bounty share of the part not reserved for open jobs; reserves stay
        in place for the workers they protect) and can be assigned no further job."""
        out = Claim(verdict="equivocation" if equivocated(self.reg, x, y) else "no-equivocation")
        if out.verdict != "equivocation" or x.source in self.banned:
            return out
        self.banned.add(x.source)
        free = max(0, self.free(x.source))
        out.accepted = True
        out.bounty = free * self.params.bounty_ppm // E.PPM
        out.burned = free - out.bounty
        self.books.bond[x.source] -= free
        self.books.balance[reporter] = self.books.balance.get(reporter, 0) + out.bounty
        self.books.burned += out.burned
        self.books.check()
        return out


@dataclass
class Outcome:
    settlement: E.Settlement
    claim: Claim
    canary: bool = False
    canary_reported: bool = False
    skipped_check: bool = False


def canary_report_ok(reg: Registry, job: N.Job, worker, cost: P.Cost | None = None) -> bool:
    """Evidence for a canary report, checked by the ledger rather than taken from the worker's
    word: the worker committed no root and hands in a response for this job whose signature does
    not verify. (Whether a canary was planted on this job is the planter's committed schedule.)"""
    r = worker.receipt
    if r is None or not isinstance(r, Response):
        return False
    return not signature_ok(reg, job, list(r.cells), r, cost, worker.wid)


def play_signed_tick(books: E.Books, params: E.Params, reg: Registry, tick: N.Tick, worker,
                     beacon: bytes, duplicates: list[N.Worker] | None = None,
                     canary: SignedStore | None = None, court: Court | None = None,
                     source: str | None = None) -> Outcome:
    """One tick for region 0 with signed serving, then the claim, all in ``books``.

    The job is assigned to ``source`` (default: the worker's own source) with that source's whole
    free bond reserved (a registered source with no free bond is not served: the outcome
    is ``unbacked`` and the worker neither computes nor is charged), the settlement's slash is recorded as the worker's loss, and a claim is
    filed if the worker was slashed or refused bad content.

    ``canary``: if given, the assigned source first serves the job through it (a signature
    canary). A worker that commits no root and hands in the badly signed response is paid
    ``canary_reward`` and is then served normally; one that commits a root is slashed and the
    region is reassigned, as for the value canaries of ``pos_econ``. A canary is planted by the
    source on the ledger's schedule (committed beforehand as in ``pos_econ.canary_commitment``),
    so it is not a lie and no claim lies against it."""
    job = tick.job(0)
    court = court or Court(books, params, reg)
    source = source or worker.source.sid
    reserve = court.free(source)
    if source in reg.keys and reserve <= 0:
        # A registered source with nothing left to reserve backs nothing: a lie it signed could
        # not be repaid, so the job is not served at all (Codex, PR 43). An unregistered source
        # is left to the worker's own signature check, which refuses it.
        return Outcome(E.Settlement(0, worker.wid, None, reason="unbacked"),
                       Claim(verdict="unbacked"))
    if source in reg.keys:
        court.assign(job, worker.wid, source, reserve)
    if canary is not None:
        c = worker.compute(job, canary)
        books.spend(worker.wid, c.cost)
        if c.root is None and canary_report_ok(reg, job, worker):
            books.mint(worker.wid, params.canary_reward)
        else:
            taken = sum(books.slash(worker.wid, E.AUDITORS, params.bounty_ppm))
            s = E.Settlement(0, worker.wid, None, slashed=taken, reason="skipped-check")
            books.check()
            court.release(job)
            return Outcome(s, Claim(verdict="canary"), canary=True, skipped_check=True)
    s = E.play_tick(books, params, tick, {0: worker}, beacon,
                    {0: list(duplicates)} if duplicates else None)[0]
    caught = s.reason == "caught"
    court.record_loss(job, worker.wid, s.slashed, caught)
    claim = Claim()
    if caught or worker.flag == "bad-content":
        cost = P.Cost()
        claim = court.claim(job, worker.wid, worker.receipt, cost)
        tick.audit_cost.add(cost)
    court.release(job)
    return Outcome(s, claim, canary=canary is not None, canary_reported=canary is not None)
