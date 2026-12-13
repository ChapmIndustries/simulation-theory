"""Authenticated settlement for Proof of Simulation (on top of ``pos_wire``)

ChatGPT's second review of PR 40 and PR 41 (docs/reviews/REVIEW_PRs40-41_Round2_ChatGPT_2026-12-13.md)
found that PR 41 authenticates what a source serves and nothing around it. This module closes the
findings it rated P1 and most of the P2s:

* **Channels** (P1-WIRE-01). Every connection starts with a handshake under a key the two parties
  share, with a fresh nonce from each side; every later frame carries a 32-byte tag over the
  session key, the direction, a frame counter, the frame kind and the payload. A frame that was
  changed, replayed, reordered, injected or taken from another session does not verify, and the
  reader treats the connection as broken. So an attacker on the path can do what cutting the
  wire does and nothing else. The pairwise keys stand in for a key agreement between identities
  registered on the ledger (the standard library has no public-key agreement; see "Limits").
* **Ledger state comes from the ledger** (P1-WIRE-01). A worker is configured with the registry
  it trusts and refuses an order whose key root is not the registered one.
* **Tickets and idempotent serving** (P1-WIRE-04). A source signs only for a job that carries the
  adjudicator's ticket for exactly that job, worker and source, and it answers a repeated request
  with the bytes it signed the first time, kept on disk. A request without a ticket, or a ticket
  replayed by someone else, consumes no one-time key.
* **Signing keys survive a restart** (P1-SERVE-03). The next unused key index is written to disk
  and forced out before the key signs, so a source restarted from its seed can skip a key but
  never use one twice.
* **One clock** (P1-WIRE-02). ``ClockCourt`` checks the claim window inside ``claim`` and
  ``assign`` themselves, refuses backdated assignments, frees a reserve only by the clock or by
  a paid claim, keeps open assignments in a queue ordered by expiry (P2-WIRE-04), and burns the
  reserves of a source that was removed for equivocation when they come free.
* **Recovery in pages, with acknowledgements** (P1-WIRE-03). A worker hands over its pending
  receipts a bounded page at a time, retires a receipt only when the adjudicator acknowledges
  it, and drops receipts whose window has closed.
* **A missing commitment is not a wrong one** (P1-WIRE-06). ``play_settle_tick`` charges a worker
  that sends no commitment a fixed no-show fee; a wrong root or withheld openings still cost the
  whole bond. Until it commits a worker has nothing to hide, so this gives a cheat nothing: the
  audit challenge is drawn after the commitment.
* An order is repeated safely after a reconnection: the worker answers a serial it has already
  committed to with the same commitment, and the audit questions are pure reads.

Limits, stated here so nobody has to find them: message authentication codes convince the two
ends of a channel, not a third party, so anything a court must judge (a served response) stays
signed. The adjudicator is one trusted process and keeps its court in memory. A source serves
one connection at a time. An attacker who can block a worker's connection from its commitment
until the opening deadline still costs that worker its bond.
"""

from __future__ import annotations

import hashlib
import heapq
import hmac
import os
import socket
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from fractions import Fraction
from typing import IO

try:
    import fcntl
except ImportError:                                # pragma: no cover  (Windows)
    fcntl = None  # type: ignore[assignment]

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_serve as S
from simtheory import pos_wire as Wr

Cell = P.Cell
TAG = 32
NONCE = 16
PAGE_BYTES = 1 << 19                    # receipts per recovery page: at most this many bytes, at least one
RECEIPT_ROOM = 4096                     # what a recovery page adds around one order and one answer, generously
HELLO, AUTH, ACK, PRUNE = range(32, 36)  # frame kinds added to pos_wire's
ADJ = "adjudicator"
_u = Wr._uint
_text = Wr._text


class AuthError(Wr.WireError):
    """A frame that does not carry the tag this session expects next."""


def pair_key(directory: bytes, a: str, b: str) -> bytes:
    """The key two participants share. ``directory`` stands in for a key agreement between
    identities registered on the ledger; each process is given only the keys of its own pairs."""
    x, y = sorted([a, b])
    return L.H(b"st-settle-pair", directory + _text(x) + _text(y))


def _mac(key: bytes, *parts: bytes) -> bytes:
    return hashlib.blake2b(b"".join(parts), key=key, digest_size=TAG, person=b"st-settle-mac").digest()


# -- authenticated channel ----------------------------------------------------------------------------

class Channel:
    """One authenticated connection. Use ``Channel.dial`` or ``Channel.answer``."""

    def __init__(self, sock: socket.socket, session: bytes, initiator: bool, peer: str,
                 traffic: Wr.Traffic | None):
        self.sock, self.session, self.peer, self.traffic = sock, session, peer, traffic
        self.out_dir, self.in_dir = (b"\x00", b"\x01") if initiator else (b"\x01", b"\x00")
        self.n_out = self.n_in = 0

    @staticmethod
    def _session(key: bytes, a: str, b: str, na: bytes, nb: bytes) -> bytes:
        return _mac(key, b"session", _text(a), _text(b), na, nb)

    @classmethod
    def dial(cls, sock: socket.socket, me: str, peer: str, key: bytes,
             traffic: Wr.Traffic | None = None, deadline: float | None = None) -> Channel:
        mine = os.urandom(NONCE)
        Wr.send_frame(sock, HELLO, _text(me) + mine, traffic)
        who, theirs = _hello(sock, traffic, deadline)
        if who != peer:
            raise AuthError("answered by somebody else")
        ch = cls(sock, cls._session(key, me, peer, mine, theirs), True, peer, traffic)
        ch._confirm(deadline)
        return ch

    @classmethod
    def answer(cls, sock: socket.socket, me: str, key_of: Callable[[str], bytes | None],
               traffic: Wr.Traffic | None = None, deadline: float | None = None) -> Channel:
        who, theirs = _hello(sock, traffic, deadline)
        key = key_of(who)
        if key is None:
            raise AuthError("unknown peer")
        mine = os.urandom(NONCE)
        Wr.send_frame(sock, HELLO, _text(me) + mine, traffic)
        ch = cls(sock, cls._session(key, who, me, theirs, mine), False, who, traffic)
        ch._confirm(deadline)
        return ch

    def _confirm(self, deadline: float | None) -> None:
        self.send(AUTH)
        if self.recv(deadline)[0] != AUTH:
            raise AuthError("no key confirmation")

    def send(self, kind: int, payload: bytes = b"") -> None:
        tag = _mac(self.session, self.out_dir, _u(self.n_out, 8), bytes([kind]), payload)
        Wr.send_frame(self.sock, kind, payload + tag, self.traffic)
        self.n_out += 1

    def recv(self, deadline: float | None = None) -> tuple[int, bytes]:
        kind, data = Wr.recv_frame(self.sock, self.traffic, deadline)
        if len(data) < TAG:
            raise AuthError("frame without a tag")
        payload, tag = data[:-TAG], data[-TAG:]
        want = _mac(self.session, self.in_dir, _u(self.n_in, 8), bytes([kind]), payload)
        if not hmac.compare_digest(tag, want):
            raise AuthError("tag does not verify")
        self.n_in += 1
        return kind, payload

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass


def _hello(sock: socket.socket, traffic: Wr.Traffic | None, deadline: float | None) -> tuple[str, bytes]:
    kind, payload = Wr.recv_frame(sock, traffic, deadline)
    if kind != HELLO:
        raise AuthError("no hello")
    r = Wr._Reader(payload)
    who, nonce = r.text(), r.take(NONCE)
    r.end()
    return who, nonce


# -- serving tickets ----------------------------------------------------------------------------------

def job_digest(job: N.Job) -> bytes:
    """One hash over the whole job in its canonical bytes: box, parent root and size, seed, tick,
    region and its cell list."""
    return L.H(b"st-settle-job", Wr.encode_job(job))


def ticket(key: bytes, job: N.Job, worker: str, source: str, reserve: int) -> bytes:
    """The adjudicator's authorisation for ``source`` to serve this job to ``worker``, under the
    key the adjudicator shares with the source. It covers every field of the job (ChatGPT,
    P1-SETTLE-01: it used to cover tick, region and parent root only), and so, through
    ``check_job``, the one request the job permits."""
    return _mac(key, b"ticket", job_digest(job), _text(worker), _text(source), _u(reserve, 8))


def check_job(job: N.Job, need: list[Cell]) -> None:
    """What canonical bytes do not say (P2-WIRE-05): a sane box, distinct cells inside it, and the
    one request this job permits: the parent cells its region depends on, all of them, in the
    canonical order. A ticket for the job is therefore a ticket for exactly this request, and an
    answer kept for the job cannot be the answer to some other request."""
    if not (4 <= job.width <= L.MAX_SIDE and 4 <= job.height <= L.MAX_SIDE):
        raise Wr.WireError("box size")
    if job.n_parent != job.width * job.height or not job.cells or len(job.cells) > job.n_parent:
        raise Wr.WireError("job size")
    if len(set(job.cells)) != len(job.cells) or len(set(need)) != len(need) or not need:
        raise Wr.WireError("repeated or missing cells")
    if any(not (0 <= q < job.width and 0 <= r < job.height) for q, r in job.cells):
        raise Wr.WireError("cell outside the box")
    if need != N.halo(job.cells, job.width, job.height):
        raise Wr.WireError("not the request this job permits")


# -- a source whose keys and answers survive a restart ------------------------------------------------

def _write_durably(path: str, data: bytes) -> None:
    """Whole file or nothing, on disk before returning (file and directory both forced out)."""
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data + L.H(b"st-settle-file", data))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    d = os.open(os.path.dirname(path) or ".", os.O_RDONLY)
    try:
        os.fsync(d)
    finally:
        os.close(d)


def _read_checked(path: str) -> bytes | None:
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return None
    if len(data) < 32 or L.H(b"st-settle-file", data[:-32]) != data[-32:]:
        return None
    return data[:-32]


def _lock_file(f: IO[bytes]) -> bool:
    """Take an exclusive lock on an open file without waiting. It belongs to the open file, so a
    second open of the same path is refused, in this process or in another."""
    try:
        if fcntl is not None:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        else:                                      # pragma: no cover  (Windows)
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)  # type: ignore[attr-defined]
    except OSError:
        return False
    return True


class KeyState:
    """The next unused one-time key index, on disk. ``take`` records index + 1 durably before it
    returns index, so a crash can waste a key and can never hand one out twice. One object per
    directory; ``take`` is serialised by a lock, so threads sharing the object are safe (Grok,
    review of PR 52). The object owns the directory: it holds an exclusive lock on a file there
    until ``close`` or the end of the process, and a second signer on the same directory, in this
    process or another, is refused (ChatGPT, P2-SETTLE-01)."""

    def __init__(self, directory: str, n_keys: int):
        self._lock = threading.Lock()
        os.makedirs(directory, exist_ok=True)
        self._owner: IO[bytes] | None = open(os.path.join(directory, "owner"), "a+b")
        if not _lock_file(self._owner):
            self._owner.close()
            self._owner = None
            raise S.CourtError("another signer owns this key state")
        self.path, self.n = os.path.join(directory, "next-key"), n_keys
        raw = _read_checked(self.path)
        if raw is None and os.path.exists(self.path):
            self.close()
            raise S.CourtError("key state is damaged: refusing to sign")
        self.next = int.from_bytes(raw, "little") if raw else 0

    def close(self) -> None:
        """Give the directory up (the lock goes with the file handle)."""
        with self._lock:
            if self._owner is not None:
                self._owner.close()
                self._owner = None

    def __del__(self) -> None:
        owner = getattr(self, "_owner", None)
        if owner is not None:
            owner.close()

    def take(self) -> int:
        with self._lock:
            if self._owner is None:
                raise S.CourtError("this key state was closed")
            if self.next >= self.n:
                raise ValueError("no one-time key left")
            index = self.next
            _write_durably(self.path, _u(index + 1, 8))
            self.next = index + 1
            return index


class DurableSource:
    """Signs with indices from a ``KeyState`` and keeps every signed answer on disk under the
    digest of its whole job and its worker, so the same request always gets the same bytes and
    no other request can be given them."""

    def __init__(self, store: S.SignedStore, directory: str,
                 after_take: Callable[[int], None] | None = None):
        self.store, self.dir, self.after_take = store, directory, after_take
        self.state = KeyState(directory, store.key.n)
        self.signed = self.repeated = 0

    def _path(self, job: N.Job, worker: str) -> str:
        name = L.H(b"st-settle-ans", job_digest(job) + _text(worker))
        return os.path.join(self.dir, name.hex()[:32] + ".answer")

    def close(self) -> None:
        self.state.close()

    def serve(self, job: N.Job, need: list[Cell], worker: str) -> bytes:
        check_job(job, need)
        path = self._path(job, worker)
        raw = _read_checked(path)
        if raw is not None:
            self.repeated += 1
            return raw
        r = self.store.unsigned(job, need, worker)
        index = self.state.take()
        if self.after_take is not None:
            self.after_take(index)               # test hook: e.g. the process dies here
        sig = self.store.key.sign(S._with_index(r, index).message(), index)
        raw = Wr.encode_response(S._with_sig(r, sig))
        _write_durably(path, raw)
        self.signed += 1
        return raw


@dataclass
class SourceCounts:
    served: int = 0
    refused: int = 0          # no ticket, a ticket for something else, or a senseless job
    unauthenticated: int = 0  # connections that failed the handshake or a tag
    traffic: Wr.Traffic = field(default_factory=Wr.Traffic)


def serve_source_auth(lsock: socket.socket, sid: str, source: DurableSource,
                      key_of: Callable[[str], bytes | None], counts: SourceCounts | None = None,
                      patience: float = 5.0, extra: Callable[[], bytes] | None = None) -> None:
    """Answer ticketed ``SERVE`` requests until the adjudicator says ``BYE``. Each connection has
    ``patience`` seconds in all (P2-WIRE-02), then the next one is taken."""
    counts = counts if counts is not None else SourceCounts()
    adj_key = key_of(ADJ)
    assert adj_key is not None
    while True:
        conn, _ = lsock.accept()
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        deadline = time.monotonic() + patience
        with conn:
            try:
                ch = Channel.answer(conn, sid, key_of, counts.traffic, deadline)
                kind, payload = ch.recv(deadline)
                if kind == Wr.BYE and ch.peer == ADJ:
                    return
                if kind == Wr.STATS and ch.peer == ADJ:
                    ch.send(Wr.STATS, b"".join(_u(x, 8) for x in (
                        source.signed, source.repeated, counts.refused, counts.unauthenticated,
                        source.state.next, counts.traffic.sent, counts.traffic.received))
                        + (extra() if extra else b""))
                    continue
                if kind != Wr.SERVE or len(payload) < 8 + TAG:
                    raise Wr.WireError("not a request")
                _, _, wid, job, need = Wr.decode_serve(payload[8 + TAG:])
                reserve = int.from_bytes(payload[:8], "little")
                want = ticket(adj_key, job, ch.peer, sid, reserve)
                if wid != ch.peer or not hmac.compare_digest(want, payload[8:8 + TAG]):
                    raise Wr.WireError("no ticket for this job and worker")
                raw = source.serve(job, need, wid)       # checks the job and the request first
                counts.served += 1
                ch.send(Wr.RESPONSE, raw)
            except AuthError:
                counts.unauthenticated += 1
            except (Wr.WireError, N.HaloError, ValueError):
                counts.refused += 1
            except OSError:
                continue


def encode_ticketed_serve(reserve: int, tag: bytes, serial: int, attempt: int, wid: str,
                          job: N.Job, need: list[Cell]) -> bytes:
    """reserve (u64), the ticket (32 bytes), then ``pos_wire``'s request."""
    return _u(reserve, 8) + tag + Wr.encode_serve(serial, attempt, wid, job, need)


# -- the worker process -------------------------------------------------------------------------------

class TicketedSource(Wr.RemoteSource):
    """The worker's side of a source: an authenticated connection per attempt, the request
    carries the ticket, the raw answer is journalled before anything is done with it."""

    def __init__(self, order: Wr.Order, tag: bytes, me: str, key: bytes, journal: Wr.Journal | None,
                 timeout: float, retries: int, traffic: Wr.Traffic,
                 after_journal: Callable[[Wr.Order], None] | None = None):
        super().__init__(order, journal, timeout, retries, traffic, after_journal)
        self.tag, self.me, self.key = tag, me, key

    def serve(self, job: N.Job, need: list[Cell], worker: str = "") -> S.Response:
        raw = None
        o = self.order
        for attempt in range(self.retries + 1):
            self.attempts += 1
            deadline = time.monotonic() + self.timeout
            try:
                with Wr.connect(o.port, self.timeout) as s:
                    ch = Channel.dial(s, self.me, o.source, self.key, self.traffic, deadline)
                    ch.send(Wr.SERVE, encode_ticketed_serve(o.reserve, self.tag, o.serial, attempt,
                                                            worker, job, need))
                    kind, payload = ch.recv(deadline)
                if kind == Wr.RESPONSE:
                    raw = payload
                    break
            except (OSError, Wr.WireError):
                continue
        if raw is None:
            self.error = "unavailable"
            raise Wr.Unavailable(need[0])
        if len(raw) + len(o.encode()) + RECEIPT_ROOM > Wr.MAX_FRAME:
            # An answer that fits a frame but could not be handed on as a receipt in one frame
            # (Codex, review of PR 52) is refused like a malformed one: never used, never stored.
            self.error = "malformed"
            raise S.BadSignature(need[0])
        self.raw = raw
        if self.journal is not None:
            self.journal.put(o, raw)
        if self.after_journal is not None:
            self.after_journal(o)
        try:
            return Wr.decode_response(raw)
        except Wr.WireError:
            self.error = "malformed"
            raise S.BadSignature(need[0]) from None


def _one(payload: bytes, size: int) -> int:
    """A payload that is exactly one unsigned integer (P3-WIRE-02: nothing may follow)."""
    if len(payload) != size:
        raise Wr.WireError("payload size")
    return int.from_bytes(payload, "little")


def serve_worker_auth(lsock: socket.socket, cfg: Wr.WorkerConfig, registry: S.Registry,
                      key_of: Callable[[str], bytes | None], traffic: Wr.Traffic | None = None,
                      page_bytes: int = PAGE_BYTES, hook: Callable[[int], None] | None = None) -> None:
    """Serve the adjudicator until ``BYE``. A connection that breaks or fails authentication is
    dropped and the next one is accepted; what the worker has computed and committed stays."""
    traffic = traffic if traffic is not None else Wr.Traffic()
    adj_traffic = Wr.Traffic()
    journal = Wr.Journal(cfg.journal) if cfg.journal else None
    inner: S.SignedWorker | None = None
    src: TicketedSource | None = None
    order: Wr.Order | None = None
    commits: dict[int, tuple[bytes, bytes]] = {}      # serial -> (digest of the order, commitment)
    t_cpu = time.process_time()
    while True:
        conn, _ = lsock.accept()
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        with conn:
            try:
                ch = Channel.answer(conn, cfg.wid, lambda who: key_of(who) if who == ADJ else None,
                                    adj_traffic, time.monotonic() + 5.0)
            except (OSError, Wr.WireError):
                continue
            while True:
                try:
                    kind, payload = ch.recv()
                except (OSError, Wr.WireError):
                    break
                try:
                    if hook is not None:
                        hook(kind)                           # test hook: e.g. the process dies here
                    if kind == Wr.JOB:
                        if len(payload) < TAG:
                            raise Wr.WireError("no ticket")
                        o = Wr.Order.decode(payload[:-TAG])
                        od = L.H(b"st-settle-order", payload[:-TAG])
                        if o.serial in commits:               # the same order again: same answer
                            if commits[o.serial][0] != od:    # (ChatGPT, P2-SETTLE-03)
                                raise Wr.WireError("another order under a used serial")
                            ch.send(Wr.COMMIT, commits[o.serial][1])
                            continue
                        if registry.keys.get(o.source) != (o.key_root, o.n_keys):
                            raise Wr.WireError("the order names a key the ledger does not hold")
                        order = o
                        inner = S.SignedWorker(cfg.wid, registry, cfg.check_sig, cfg.verify,
                                               court=Wr._LedgerView(o),  # type: ignore[arg-type]
                                               min_reserve=cfg.min_reserve)
                        skey = key_of(o.source)
                        if skey is None:
                            raise Wr.WireError("no key for this source")
                        src = TicketedSource(o, payload[-TAG:], cfg.wid, skey, journal,
                                             cfg.source_timeout, cfg.retries, traffic, cfg.after_journal)
                        c = inner.compute(o.job, src)  # type: ignore[arg-type]
                        commits[o.serial] = (od, Wr.encode_commitment(c, inner.flag or src.error))
                        ch.send(Wr.COMMIT, commits[o.serial][1])
                    elif kind == Wr.OPEN:
                        if inner is None or inner.tree is None:
                            ch.send(Wr.WITHHELD)
                        else:
                            ch.send(Wr.OPENINGS, Wr.encode_openings(
                                inner.openings(Wr.decode_indices(payload)) or []))
                    elif kind == Wr.TOP and inner is not None and not payload:
                        ch.send(Wr.HASHES, inner.top())
                    elif kind == Wr.CHILDREN and inner is not None and len(payload) == 8:
                        left, right = inner.children(_one(payload[:4], 4), _one(payload[4:], 4))
                        ch.send(Wr.HASHES, left + right)
                    elif kind == Wr.LEAF and inner is not None:
                        ch.send(Wr.BYTE, bytes([inner.leaf(_one(payload, 4))]))
                    elif kind == Wr.RESULT:
                        caught = _one(payload, 1) == 1
                        raw = src.raw if src is not None else None
                        wants = inner is not None and (caught or inner.flag == "bad-content"
                                                       or cfg.forge is not None)
                        if wants and raw is not None and order is not None:
                            ch.send(Wr.CLAIM, cfg.forge(order.serial, raw) if cfg.forge else raw)
                        else:
                            ch.send(Wr.NONE)
                            if journal is not None and order is not None:
                                journal.done(order.serial)
                    elif kind == Wr.PENDING:
                        after = _one(payload, 8) if payload else -1
                        items = [(o, raw) for o, raw in (journal.pending() if journal else [])
                                 if o.serial > after]
                        page: list[bytes] = []
                        size = 5
                        for o, raw in items:
                            blob = Wr._blob(o.encode()) + Wr._blob(raw)
                            if page and size + len(blob) > page_bytes:
                                break
                            page.append(blob)
                            size += len(blob)
                        more = len(page) < len(items)
                        ch.send(Wr.RECEIPTS, _u(len(page), 4) + b"".join(page) + bytes([more]))
                    elif kind == ACK:
                        if journal is not None:
                            journal.done(_one(payload, 8))
                        ch.send(ACK)
                    elif kind == PRUNE:                      # receipts whose window has closed
                        before, n = _one(payload, 8), 0
                        for o, _raw in (journal.pending() if journal else []):
                            if o.job.tick < before and journal is not None:
                                journal.done(o.serial)
                                n += 1
                        ch.send(PRUNE, _u(n, 4))
                    elif kind == Wr.STATS and not payload:
                        cpu = int((time.process_time() - t_cpu) * 1e6)
                        ch.send(Wr.STATS, b"".join(_u(x, 8) for x in (
                            traffic.sent, traffic.received, cpu, adj_traffic.sent, adj_traffic.received)))
                    elif kind == Wr.BYE:
                        return
                    else:
                        ch.send(Wr.ERROR)
                except (Wr.WireError, N.ProtocolError, IndexError, ValueError):
                    try:
                        ch.send(Wr.ERROR)
                    except OSError:
                        break
                except OSError:
                    break


# -- the adjudicator's side of a worker ---------------------------------------------------------------

class AuthWorker(Wr.RemoteWorker):
    """A worker reached through authenticated connections. A call that fails is repeated on a new
    connection, up to ``retries`` times; every question is safe to repeat."""

    name = "remote-auth"

    def __init__(self, wid: str, port: int, timeout: float, key: bytes, src_key: bytes,
                 retries: int = 2):
        N.Worker.__init__(self, wid)
        self.port, self.timeout, self.key, self.src_key, self.retries = port, timeout, key, src_key, retries
        self.traffic = Wr.Traffic()
        self.sock = None
        self.ch: Channel | None = None
        self.extras = None
        self.flag = ""
        self.root: bytes | None = None
        self.reconnects = self.rejected = 0

    def _call(self, kind: int, payload: bytes = b"") -> tuple[int, bytes]:
        for _ in range(self.retries + 1):
            deadline = time.monotonic() + self.timeout
            try:
                if self.ch is None:
                    s = Wr.connect(self.port, self.timeout)
                    try:
                        self.ch = Channel.dial(s, ADJ, self.wid, self.key, self.traffic, deadline)
                    except (OSError, Wr.WireError):
                        s.close()
                        raise
                    self.reconnects += 1
                self.ch.send(kind, payload)
                return self.ch.recv(deadline)
            except (OSError, Wr.WireError) as e:
                self.rejected += isinstance(e, AuthError)
                self.close()
        raise ConnectionError("worker does not answer")

    def close(self) -> None:
        if self.ch is not None:
            self.ch.close()
            self.ch = None

    def bye(self) -> None:
        try:
            if self.ch is None:
                self.ch = Channel.dial(Wr.connect(self.port, self.timeout), ADJ, self.wid, self.key)
            self.ch.send(Wr.BYE)
        except (OSError, Wr.WireError):
            pass
        self.close()

    def compute(self, job: N.Job, store: N.Store, known: dict[Cell, int] | None = None,
                known_root: bytes | None = None) -> N.Commitment:
        none = N.Commitment(job.region, self.wid, None, None, P.Cost())
        if self.extras is None:
            return none
        order = Wr.Order(job, *self.extras)
        tag = ticket(self.src_key, job, self.wid, order.source, order.reserve)
        try:
            kind, payload = self._call(Wr.JOB, order.encode() + tag)
            if kind != Wr.COMMIT:
                return none
            c, flag = Wr.decode_commitment(payload)
        except (OSError, Wr.WireError):
            return none
        if c.region != job.region or c.worker != self.wid:
            return none
        self.flag, self.root = flag, c.root
        return c

    def pending(self) -> list[tuple[Wr.Order, bytes]]:
        """Every receipt the worker holds, fetched a page at a time."""
        out: list[tuple[Wr.Order, bytes]] = []
        after: int | None = None
        while True:
            try:
                kind, payload = self._call(Wr.PENDING, b"" if after is None else _u(after, 8))
                if kind != Wr.RECEIPTS:
                    return out
                r = Wr._Reader(payload)
                page = [(Wr.Order.decode(r.blob()), r.blob()) for _ in range(r.u32())]
                more = r.flag()
                r.end()
            except (OSError, Wr.WireError):
                return out
            serials = [o.serial for o, _ in page]
            if any(b <= a for a, b in zip([-1 if after is None else after] + serials, serials, strict=False)):
                return out               # a page that does not move forward: stop, keep what came before
            out += page
            if not more or not page:
                return out
            after = serials[-1]

    def ack(self, serial: int) -> bool:
        try:
            return self._call(ACK, _u(serial, 8))[0] == ACK
        except (OSError, Wr.WireError):
            return False

    def prune(self, before_tick: int) -> int:
        try:
            kind, payload = self._call(PRUNE, _u(before_tick, 8))
            return _one(payload, 4) if kind == PRUNE else 0
        except (OSError, Wr.WireError):
            return 0

    def stats(self) -> tuple[int, ...]:  # type: ignore[override]
        """(to source, from source, CPU microseconds, to adjudicator, from adjudicator)."""
        _, payload = self._call(Wr.STATS)
        return tuple(int.from_bytes(payload[k:k + 8], "little") for k in range(0, len(payload), 8))


# -- the court's clock --------------------------------------------------------------------------------

class ClockCourt(Wr.WindowedCourt):
    """A windowed court in which the deadline is part of every transition, whoever calls it.

    * ``assign`` refuses a job whose window has already closed.
    * ``claim`` (and so ``file_claim`` and ``claim_at``) refuses a claim after the window even if
      nobody has advanced the clock's bookkeeping since.
    * A reserve comes free in two ways only: the window passes, or a claim is paid. ``release``
      before that is refused.
    * When the reserves of a source removed for equivocation come free, they are burned."""

    def __init__(self, books: E.Books, params: E.Params, reg: S.Registry, window: int):
        super().__init__(books, params, reg, window)
        self._due: list[tuple[int, int, int]] = []
        self.noshows: dict[tuple[int, int, str], int] = {}

    def record_noshow(self, job: N.Job, worker: str, fee: int) -> None:
        """The settlement's record that no commitment came from ``worker`` on this job and that it
        paid ``fee`` for that (ChatGPT, P1-SETTLE-02: the fee used to be charged past the court).
        The rule for a worker that later proves the source lied to it on this job: the fee
        stands, because the missing commitment was the worker's own failure and not a loss the
        lie caused, and the claim is paid once as any report of a lie is, with the bounty. The
        worker is not marked caught: it committed nothing. So a worker that holds a lie earns
        the fee less by staying silent than by reporting it, and nothing more by a claim after a
        no-show than by a claim without one."""
        self.noshows[(job.tick, job.region, worker)] = fee
        self.record_loss(job, worker, fee, caught=False)

    def _expire(self, a: S.Assignment) -> None:
        a.open = False
        self.reserved[a.source] -= a.reserve
        if a.source in self.banned:
            x = min(a.reserve, self.books.bond.get(a.source, 0))
            self.books.bond[a.source] -= x
            self.books.burned += x

    def close_expired(self, now: int) -> int:
        self.now = max(self.now, now)
        n = 0
        while self._due and self._due[0][0] < self.now:
            _, t, region = heapq.heappop(self._due)
            a = self.assignments[(t, region)]
            if a.open:
                self._expire(a)
                n += 1
        return n

    def assign(self, job: N.Job, worker: str, source: str, reserve: int) -> S.Assignment:
        if job.tick + self.window < self.now:
            raise S.CourtError("the claim window of this job has already closed")
        a = super().assign(job, worker, source, reserve)
        heapq.heappush(self._due, (job.tick + self.window, job.tick, job.region))
        return a

    def claim(self, job: N.Job, claimant: str, r: S.Response | None,
              cost: P.Cost | None = None) -> S.Claim:
        self.close_expired(self.now)
        return super().claim(job, claimant, r, cost)

    def release(self, job: N.Job) -> None:
        a = self.assignments.get((job.tick, job.region))
        if a is not None and a.open:
            raise S.CourtError("a reserve is freed by the clock or by a paid claim, not by hand")

    def withdraw(self, source: str, amount: int) -> int:
        self.close_expired(self.now)
        if source in self.banned:
            return 0
        return super().withdraw(source, amount)


# -- settlement ---------------------------------------------------------------------------------------

class _Committed(N.Worker):
    """A worker whose commitment has already arrived: the audit asks the same remote worker."""

    def __init__(self, w: N.Worker, c: N.Commitment):
        super().__init__(w.wid)
        self._w, self._c = w, c

    def compute(self, job, store, known=None, known_root=None):
        return self._c

    def openings(self, indices):
        return self._w.openings(indices)

    def top(self):
        return self._w.top()

    def children(self, level, i):
        return self._w.children(level, i)

    def leaf(self, i):
        return self._w.leaf(i)


def play_settle_tick(books: E.Books, params: E.Params, reg: S.Registry, court: ClockCourt,
                     tick: N.Tick, worker: AuthWorker, beacon: bytes, duplicates: list[N.Worker],
                     source: str, reserve: int, port: int, serial: int, fee: int = 0,
                     noshow: int | None = None, deliver: bool = True,
                     audit_pay: int = 0) -> Wr.WireOutcome:
    """``pos_wire.play_wire_tick`` with three changes. The court's clock is advanced to this
    tick first. A worker from which no commitment arrives pays ``noshow`` credits (None: the
    old rule, its whole bond) and the region is left for reassignment. A claim that reaches the
    court is acknowledged, whatever the verdict, so the worker can retire its receipt.
    ``deliver=False`` models a claim that does not arrive (the receipt stays with the worker).
    ``audit_pay`` credits are minted to the auditors for every commitment they audit, whatever
    the verdict, so that being paid does not depend on what they find."""
    job = tick.job(0)
    court.close_expired(job.tick)
    court.assign(job, worker.wid, source, reserve)
    root, n_keys = reg.keys[source]
    worker.prepare(source, root, n_keys, reserve, port, serial)
    c = worker.compute(job, tick.store)
    if c.root is None and c.evidence is None and noshow is not None:
        x = min(noshow, books.bond.get(worker.wid, 0))
        books.bond[worker.wid] -= x
        books.balance[E.AUDITORS] = books.balance.get(E.AUDITORS, 0) + x
        court.record_noshow(job, worker.wid, x)
        books.check()
        s = E.Settlement(0, worker.wid, None, slashed=x, reason="no-show")
        return Wr.WireOutcome(s, S.Claim(), flag=worker.flag or "no-show")
    s = E.play_tick(books, params, tick, {0: _Committed(worker, c)}, beacon,
                    {0: list(duplicates)} if duplicates else None)[0]
    caught = s.reason == "caught"
    if audit_pay and s.verdict is not None:
        books.mint(E.AUDITORS, audit_pay)
    court.record_loss(job, worker.wid, s.slashed, caught)
    out = Wr.WireOutcome(s, S.Claim(), flag=worker.flag, root=worker.root)
    if fee and s.paid >= params.reward and not s.slashed and books.balance.get(worker.wid, 0) >= fee:
        books.balance[worker.wid] -= fee
        books.balance[source] = books.balance.get(source, 0) + fee
        out.fee = fee
    raw = worker.result(caught)
    if raw is not None and deliver:
        cost = P.Cost()
        out.claim = Wr.file_claim(court, job, worker.wid, raw, cost)
        out.claim_bytes = len(raw)
        tick.audit_cost.add(cost)
        worker.ack(serial)
    books.check()
    return out


def recover_claims(court: ClockCourt, worker: AuthWorker, jobs: dict[int, N.Job],
                   lose_ack: Callable[[int], bool] | None = None) -> dict[str, int]:
    """File every receipt the worker still holds (``jobs``: serial -> job, the adjudicator's own
    record) and acknowledge each. ``lose_ack(serial)`` models an acknowledgement that is lost, so
    the receipt is filed again next time. Returns verdict -> count."""
    verdicts: dict[str, int] = {}
    for order, raw in worker.pending():
        job = jobs.get(order.serial)
        if job is None:
            v = "unknown-order"
        else:
            v = Wr.file_claim(court, job, worker.wid, raw).verdict
        verdicts[v] = verdicts.get(v, 0) + 1
        if not (lose_ack and lose_ack(order.serial)):
            worker.ack(order.serial)
    return verdicts


# -- closed forms -------------------------------------------------------------------------------------

def deterring_bond(p: Fraction, q: Fraction, gain: int, fee: int) -> Fraction:
    """Source reserve at which lying has zero expected profit, when a wrong root is caught with
    probability p and the caught worker's claim reaches the court in time with probability q:
    (1 - p)(G + f) = p q B. No finite reserve deters when a wrong root is never caught or a claim
    never arrives; those are refused."""
    if not (0 < p <= 1 and 0 < q <= 1) or gain < 0 or fee < 0:
        raise ValueError("need 0 < p <= 1, 0 < q <= 1 and gain, fee >= 0")
    return (1 - p) * (gain + fee) / (p * q)


def crash_break_even(margin: Fraction | int, loss: int) -> Fraction:
    """Largest chance per job of a missing commitment at which honest work still pays, when a
    good job earns ``margin`` and a missing commitment costs ``loss``."""
    return Fraction(margin) / (Fraction(margin) + loss)


# -- fault injection: something on the path ------------------------------------------------------------

def tamper_proxy(upstream: int, mangle: Callable[[int, int, int, bytes], list[tuple[int, bytes]] | None],
                 host: str = "127.0.0.1") -> tuple[int, threading.Thread, list[int]]:
    """A relay between a client and the service on port ``upstream`` that reads whole frames and
    passes on whatever ``mangle(connection, direction, kind, payload)`` returns (direction 0:
    client to service): a list of frames to forward, or None to cut the connection. Returns
    (port to dial, thread, [connections seen]). Ends when ``mangle`` raises ``StopIteration``."""
    lsock = Wr.listen(host)
    seen = [0]

    def pump(a: socket.socket, b: socket.socket, n: int, direction: int) -> None:
        try:
            while True:
                kind, payload = Wr.recv_frame(a)
                frames = mangle(n, direction, kind, payload)
                if frames is None:
                    break
                for k, p in frames:
                    Wr.send_frame(b, k, p)
        except (OSError, Wr.WireError, StopIteration):
            pass
        for s in (a, b):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

    def run() -> None:
        lsock.settimeout(0.2)
        while not stop.is_set():
            try:
                c, _ = lsock.accept()
            except OSError:
                continue
            try:
                u = Wr.connect(upstream, 5.0, host)
            except OSError:
                c.close()
                continue
            u.settimeout(None)
            c.settimeout(None)
            n = seen[0]
            seen[0] += 1
            threading.Thread(target=pump, args=(c, u, n, 0), daemon=True).start()
            threading.Thread(target=pump, args=(u, c, n, 1), daemon=True).start()

    stop = threading.Event()
    t = threading.Thread(target=run, daemon=True)
    t.stop = stop  # type: ignore[attr-defined]
    t.start()
    return lsock.getsockname()[1], t, seen
