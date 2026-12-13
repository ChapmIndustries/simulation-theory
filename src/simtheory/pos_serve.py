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
  hashes alone (``judge``): the source's bond is slashed. A worker that was slashed for a region
  computed on that response is repaid from it; a worker that verified and refused is paid a bounty.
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

    def _leaf(self, i: int) -> bytes:
        return _pub_leaf([L.H(b"st-serve-h", _secret(self.seed, i, b, s))
                          for b in range(BITS) for s in (0, 1)])

    def sign(self, msg: bytes, index: int | None = None) -> Signature:
        """Sign a 32-byte message. Each index must sign once only; ``index=None`` takes the next
        unused key. (Signing twice with one key is the source's own risk: see ``equivocated``.)"""
        if index is None:
            index, self.next = self.next, self.next + 1
        if not 0 <= index < self.n:
            raise ValueError("no one-time key left")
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
        sig = self.key.sign(_with_index(r, self.key.next).message())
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
        self.keys[sid] = (key.root, key.n)


def signature_ok(reg: Registry, job: N.Job, need: list[Cell], r: Response,
                 cost: P.Cost | None = None, worker: str | None = None) -> bool:
    """The worker's check: a registered source signed exactly this response to exactly this job
    (and, if ``worker`` is given, addressed it to that worker)."""
    if not isinstance(r, Response) or r.sig is None or r.source not in reg.keys:
        return False
    if not isinstance(r.worker, str) or (worker is not None and r.worker != worker):
        return False
    if (r.tick, r.region, r.parent_root) != (job.tick, job.region, job.parent_root):
        return False
    if list(r.cells) != list(need) or len(r.values) != len(r.cells):
        return False
    if not all(isinstance(v, int) and 0 <= v < 256 for v in r.values):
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
    if not isinstance(r, Response) or not signature_ok(reg, job, list(r.cells), r, cost):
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

    def __init__(self, wid: str, reg: Registry, check_sig: bool = True, verify: bool = True):
        super().__init__(wid, batch=True, lazy_ties=True, verify=verify)
        self.reg, self.check_sig = reg, check_sig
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


# -- settlement of claims ------------------------------------------------------------------------------

@dataclass
class Claim:
    accepted: bool = False
    verdict: str = ""
    repaid: int = 0      # to a worker slashed on the lie
    bounty: int = 0      # to a worker that refused the lie
    burned: int = 0


def settle_claim(books: E.Books, params: E.Params, reg: Registry, job: N.Job, claimant: str,
                 r: Response | None, slashed: int, cost: P.Cost | None = None) -> Claim:
    """File ``r`` as evidence against the source that signed it.

    Accepted only if ``judge`` says ``"lie"``, the response is addressed to ``claimant`` (so a
    third party that sees the evidence cannot collect on it; Grok, review of PR 40) and the
    source still has a bond. Then the whole
    bond of the source is taken: a claimant that was slashed ``slashed`` credits for this job is
    repaid up to that amount; a claimant that was not slashed (it refused the lie) receives the
    usual bounty share; the rest is burned. One bond pays one claim, so a source may be assigned
    only as many jobs per tick as it has bonds for (design rule, not modelled here)."""
    out = Claim()
    if r is None:
        out.verdict = "no-evidence"
        return out
    out.verdict = judge(reg, job, r, cost)
    bond = books.bond.get(r.source, 0) if isinstance(r, Response) else 0
    if out.verdict != "lie" or bond <= 0:
        return out
    if r.worker != claimant:
        out.verdict = "not-the-addressee"
        return out
    out.accepted = True
    if slashed > 0:
        out.repaid = min(bond, slashed)
    else:
        out.bounty = bond * params.bounty_ppm // E.PPM
    out.burned = bond - out.repaid - out.bounty
    books.bond[r.source] = 0
    books.balance[claimant] = books.balance.get(claimant, 0) + out.repaid + out.bounty
    books.burned += out.burned
    books.check()
    return out


def settle_equivocation(books: E.Books, params: E.Params, reg: Registry, reporter: str,
                        a: Response, b: Response) -> Claim:
    """Two different messages under one one-time key: the source's bond is taken, the reporter
    receives the bounty share, the rest is burned. Anyone may report it."""
    out = Claim(verdict="equivocation" if equivocated(reg, a, b) else "no-equivocation")
    bond = books.bond.get(a.source, 0) if isinstance(a, Response) else 0
    if out.verdict != "equivocation" or bond <= 0:
        return out
    out.accepted = True
    out.bounty = bond * params.bounty_ppm // E.PPM
    out.burned = bond - out.bounty
    books.bond[a.source] = 0
    books.balance[reporter] = books.balance.get(reporter, 0) + out.bounty
    books.burned += out.burned
    books.check()
    return out


@dataclass
class Outcome:
    settlement: E.Settlement
    claim: Claim
    canary: bool = False
    canary_reported: bool = False
    skipped_check: bool = False


def play_signed_tick(books: E.Books, params: E.Params, reg: Registry, tick: N.Tick, worker,
                     beacon: bytes, duplicates: list[N.Worker] | None = None,
                     canary: SignedStore | None = None) -> Outcome:
    """One tick for region 0 with signed serving, then the claim, all in ``books``.

    ``canary``: if given, the assigned source first serves the job through it (a signature
    canary). A worker that refuses with ``bad-signature`` is paid ``canary_reward`` and is then
    served normally; one that commits a root is slashed and the region is reassigned, as for the
    value canaries of ``pos_econ``. A canary is planted by the source on the ledger's schedule
    (committed beforehand as in ``pos_econ.canary_commitment``), so it is not a lie and no claim
    lies against it."""
    job = tick.job(0)
    if canary is not None:
        c = worker.compute(job, canary)
        books.spend(worker.wid, c.cost)
        if c.root is None and worker.flag == "bad-signature":
            books.mint(worker.wid, params.canary_reward)
        else:
            taken = sum(books.slash(worker.wid, E.AUDITORS, params.bounty_ppm))
            s = E.Settlement(0, worker.wid, None, slashed=taken, reason="skipped-check")
            books.check()
            return Outcome(s, Claim(verdict="canary"), canary=True, skipped_check=True)
    s = E.play_tick(books, params, tick, {0: worker}, beacon,
                    {0: list(duplicates)} if duplicates else None)[0]
    receipt = worker.receipt
    claim = Claim()
    if s.slashed or worker.flag == "bad-content":
        cost = P.Cost()
        claim = settle_claim(books, params, reg, job, worker.wid, receipt, s.slashed, cost)
        tick.audit_cost.add(cost)
    return Outcome(s, claim, canary=canary is not None, canary_reported=canary is not None)
