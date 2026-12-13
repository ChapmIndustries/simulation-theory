"""Accountable serving between separate processes: canonical bytes, sockets, a claim journal.

``pos_serve`` (PR 40) made a served lie cost the liar, with every party a Python object in one
process. Its reviewers asked for the same protocol between a source, a worker and an adjudicator
that share nothing but bytes, with delay, disconnection and the recovery of a claim. This module
is that layer. Nothing in it changes what a correct region, a valid signature or a valid claim is.

* **Canonical encodings** of a job, a signed response, a commitment and audit openings. Every
  decoder is strict: exact length, bounded counts, no trailing bytes, and for anything it accepts
  ``encode(decode(b)) == b``. A response that cannot be decoded is not evidence.
* **Frames** over a stream socket: magic, kind, length, payload. A frame cut short by a broken
  connection never reaches a decoder.
* **Three roles.** ``serve_source`` answers ``SERVE`` requests from an injected signed store.
  ``serve_worker`` takes an order from the adjudicator, fetches from the source, checks, computes,
  commits, opens audited leaves, answers the bisection game and files its claim. ``RemoteWorker``
  is the adjudicator's handle on a worker process; it plugs into ``pos_econ.play_tick`` unchanged,
  so the audit and the books are the ones already tested.
* **Claim journal.** The worker writes the raw response to disk (write, fsync, rename) *before* it
  looks at it. A worker that dies afterwards can be replaced by a new process that knows only the
  journal directory and still files the claim (``PENDING``).
* **Serving fee.** ``play_wire_tick`` moves ``fee`` credits from the worker to the source when the
  region is finalised, and only then: a source that stalls or is refused earns nothing.

Time limits are real seconds on real sockets. The rule that keeps an honest worker whole is that
its patience with the source is shorter than the adjudicator's patience with it: a slow source
then produces a refusal ("unavailable", nobody slashed, nobody paid), never a missed commitment.

Credits are test tokens of the simulator. No real currency, chain or key material is involved.
"""

from __future__ import annotations

import os
import socket
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_serve as S

Cell = P.Cell
MAGIC = b"STW1"
MAX_FRAME = 1 << 20
PAGE_BYTES = MAX_FRAME - 64      # receipts per RECEIPTS frame: as many as fit under this
MAX_PAGES = 1 << 16
MAX_CELLS = 1 << 16
MAX_TEXT = 255
MAX_LATE = 64         # late answers a source keeps pending at once (Grok, review of PR 41)

# frame kinds
JOB, COMMIT, OPEN, OPENINGS, WITHHELD, TOP, HASHES, CHILDREN, LEAF, BYTE = range(1, 11)
RESULT, CLAIM, NONE, PENDING, SERVE, RESPONSE, STATS, BYE, ERROR, RECEIPTS = range(11, 21)


class WireError(Exception):
    """Bytes that are not a canonical encoding, or an object that has none."""


# -- strict reader and writers ----------------------------------------------------------------------

class _Reader:
    def __init__(self, b: bytes):
        if not isinstance(b, bytes | bytearray):
            raise WireError("not bytes")
        self.b, self.i = bytes(b), 0

    def take(self, n: int) -> bytes:
        if n < 0 or self.i + n > len(self.b):
            raise WireError("truncated")
        out = self.b[self.i:self.i + n]
        self.i += n
        return out

    def u8(self) -> int:
        return self.take(1)[0]

    def u16(self) -> int:
        return int.from_bytes(self.take(2), "little")

    def u32(self) -> int:
        return int.from_bytes(self.take(4), "little")

    def u64(self) -> int:
        return int.from_bytes(self.take(8), "little")

    def i64(self) -> int:
        return int.from_bytes(self.take(8), "little", signed=True)

    def flag(self) -> bool:
        v = self.u8()
        if v > 1:
            raise WireError("flag byte must be 0 or 1")
        return v == 1

    def text(self) -> str:
        raw = self.take(self.u8())
        try:
            return raw.decode("utf-8", "strict")
        except UnicodeDecodeError as e:
            raise WireError("text is not UTF-8") from e

    def blob(self) -> bytes:
        return self.take(self.u32())

    def cells(self) -> tuple[Cell, ...]:
        n = self.u32()
        if n > MAX_CELLS:
            raise WireError("too many cells")
        return tuple((self.i64(), self.i64()) for _ in range(n))

    def end(self) -> None:
        if self.i != len(self.b):
            raise WireError("trailing bytes")


def _uint(x: object, size: int) -> bytes:
    if type(x) is not int or not 0 <= x < 1 << (8 * size):
        raise WireError("integer out of range")
    return x.to_bytes(size, "little")


def _int64(x: object) -> bytes:
    if type(x) is not int or not -(1 << 63) <= x < 1 << 63:
        raise WireError("integer out of range")
    return x.to_bytes(8, "little", signed=True)


def _hash(x: object) -> bytes:
    if not isinstance(x, bytes) or len(x) != 32:
        raise WireError("not a 32-byte hash")
    return x


def _text(s: object) -> bytes:
    if not isinstance(s, str):
        raise WireError("not text")
    try:
        raw = s.encode("utf-8", "strict")
    except UnicodeEncodeError as e:
        raise WireError("text is not UTF-8") from e
    if len(raw) > MAX_TEXT:
        raise WireError("text too long")
    return bytes([len(raw)]) + raw


def _blob(b: bytes) -> bytes:
    return _uint(len(b), 4) + b


def _cells(cells: object) -> bytes:
    if not isinstance(cells, tuple | list) or len(cells) > MAX_CELLS:
        raise WireError("bad cell list")
    out = [_uint(len(cells), 4)]
    for c in cells:
        if not isinstance(c, tuple) or len(c) != 2:
            raise WireError("bad cell")
        out.append(_int64(c[0]) + _int64(c[1]))
    return b"".join(out)


# -- jobs ----------------------------------------------------------------------------------------------

def encode_job(j: N.Job) -> bytes:
    if not isinstance(j.seed, bytes) or len(j.seed) > 0xFFFF:
        raise WireError("bad seed")
    return b"".join([_uint(j.region, 4), _uint(j.tick, 8), _uint(j.width, 4), _uint(j.height, 4),
                     _uint(j.n_parent, 8), _hash(j.parent_root), _uint(len(j.seed), 2), j.seed,
                     _cells(j.cells)])


def _read_job(r: _Reader) -> N.Job:
    region, tick, width, height, n_parent = r.u32(), r.u64(), r.u32(), r.u32(), r.u64()
    root = r.take(32)
    seed = r.take(r.u16())
    return N.Job(region, list(r.cells()), width, height, root, n_parent, seed, tick)


def decode_job(b: bytes) -> N.Job:
    r = _Reader(b)
    j = _read_job(r)
    r.end()
    return j


# -- signed responses ---------------------------------------------------------------------------------

def encode_response(x: S.Response) -> bytes:
    """Canonical bytes of a response. Raises ``WireError`` for an object that has no encoding
    (wrong types, mismatched lengths, a missing path element): such an object is not a response."""
    if not isinstance(x, S.Response):
        raise WireError("not a response")
    if not isinstance(x.values, tuple) or not isinstance(x.cells, tuple) or len(x.values) != len(x.cells):
        raise WireError("values do not match cells")
    if not isinstance(x.proof, tuple) or len(x.proof) > MAX_CELLS:
        raise WireError("bad proof")
    out = [_text(x.source), _text(x.worker), _uint(x.tick, 8), _uint(x.region, 4),
           _hash(x.parent_root), _cells(x.cells), b"".join(_uint(v, 1) for v in x.values),
           _uint(len(x.proof), 4), b"".join(_hash(h) for h in x.proof)]
    if x.sig is None:
        out.append(b"\x00")
    else:
        g = x.sig
        if not isinstance(g, S.Signature) or not all(
                isinstance(t, tuple) for t in (g.reveal, g.other, g.path)):
            raise WireError("bad signature object")
        out += [b"\x01", _uint(g.index, 8),
                _uint(len(g.reveal), 2), b"".join(_hash(h) for h in g.reveal),
                _uint(len(g.other), 2), b"".join(_hash(h) for h in g.other),
                _uint(len(g.path), 1), b"".join(_hash(h) for h in g.path)]
    return b"".join(out)


def decode_response(b: bytes) -> S.Response:
    r = _Reader(b)
    source, worker, tick, region = r.text(), r.text(), r.u64(), r.u32()
    root = r.take(32)
    cells = r.cells()
    values = tuple(r.take(len(cells)))
    n = r.u32()
    if n > MAX_CELLS:
        raise WireError("proof too long")
    proof = tuple(r.take(32) for _ in range(n))
    sig: S.Signature | None = None
    if r.flag():
        index = r.u64()
        reveal = tuple(r.take(32) for _ in range(r.u16()))
        other = tuple(r.take(32) for _ in range(r.u16()))
        path = tuple(r.take(32) for _ in range(r.u8()))
        sig = S.Signature(index, reveal, other, path)
    r.end()
    return S.Response(source, worker, tick, region, root, cells, values, proof, sig)


# -- commitments and openings -------------------------------------------------------------------------

def encode_commitment(c: N.Commitment, flag: str = "") -> bytes:
    out = [_uint(c.region, 4), _text(c.worker)]
    out.append(b"\x00" if c.root is None else b"\x01" + _hash(c.root))
    out.append(b"\x00" if c.evidence is None
               else b"\x01" + _int64(c.evidence[0]) + _int64(c.evidence[1]))
    out += [_uint(c.cost.cell_updates, 8), _uint(c.cost.tie_hashes, 8), _uint(c.cost.hashes, 8),
            _text(flag)]
    return b"".join(out)


def decode_commitment(b: bytes) -> tuple[N.Commitment, str]:
    r = _Reader(b)
    region, worker = r.u32(), r.text()
    root = r.take(32) if r.flag() else None
    evidence = (r.i64(), r.i64()) if r.flag() else None
    cost = P.Cost(r.u64(), r.u64(), r.u64())
    flag = r.text()
    r.end()
    return N.Commitment(region, worker, root, evidence, cost), flag


def encode_indices(idx: list[int]) -> bytes:
    return _uint(len(idx), 2) + b"".join(_uint(i, 4) for i in idx)


def decode_indices(b: bytes) -> list[int]:
    r = _Reader(b)
    out = [r.u32() for _ in range(r.u16())]
    r.end()
    return out


def encode_openings(ops: list[tuple[int, list[bytes | None]]]) -> bytes:
    out = [_uint(len(ops), 2)]
    for v, proof in ops:
        out += [_uint(v, 1), _uint(len(proof), 1)]
        out += [b"\x00" if h is None else b"\x01" + _hash(h) for h in proof]
    return b"".join(out)


def decode_openings(b: bytes) -> list[tuple[int, list[bytes | None]]]:
    r = _Reader(b)
    out: list[tuple[int, list[bytes | None]]] = []
    for _ in range(r.u16()):
        v = r.u8()
        out.append((v, [r.take(32) if r.flag() else None for _ in range(r.u8())]))
    r.end()
    return out


# -- the order a worker receives: the job and the ledger state it may rely on ------------------------

@dataclass(frozen=True)
class Order:
    """A job as the adjudicator hands it out, with what the ledger says about its source: the
    registered key root, the credits reserved for this job, and where the source listens.
    ``serial`` names the order in the worker's journal; it is not part of any signed message."""
    job: N.Job
    source: str
    key_root: bytes
    n_keys: int
    reserve: int
    port: int
    serial: int

    def encode(self) -> bytes:
        return b"".join([_blob(encode_job(self.job)), _text(self.source), _hash(self.key_root),
                         _uint(self.n_keys, 8), _uint(self.reserve, 8), _uint(self.port, 2),
                         _uint(self.serial, 8)])

    @staticmethod
    def decode(b: bytes) -> Order:
        r = _Reader(b)
        job = decode_job(r.blob())
        o = Order(job, r.text(), r.take(32), r.u64(), r.u64(), r.u16(), r.u64())
        r.end()
        return o


def encode_serve(serial: int, attempt: int, wid: str, job: N.Job, need: list[Cell]) -> bytes:
    return b"".join([_uint(serial, 8), _uint(attempt, 2), _text(wid), _blob(encode_job(job)),
                     _cells(need)])


def decode_serve(b: bytes) -> tuple[int, int, str, N.Job, list[Cell]]:
    r = _Reader(b)
    serial, attempt, wid = r.u64(), r.u16(), r.text()
    job = decode_job(r.blob())
    need = list(r.cells())
    r.end()
    return serial, attempt, wid, job, need


# -- frames --------------------------------------------------------------------------------------------

@dataclass
class Traffic:
    sent: int = 0
    received: int = 0
    frames: int = 0


def send_frame(sock: socket.socket, kind: int, payload: bytes = b"",
               traffic: Traffic | None = None, cut: int | None = None) -> None:
    """Send one frame. ``cut``: send only that many bytes of it (a connection that breaks)."""
    if len(payload) > MAX_FRAME:
        raise WireError("frame too large")
    data = MAGIC + bytes([kind]) + _uint(len(payload), 4) + payload
    if cut is not None:
        data = data[:cut]
    sock.sendall(data)
    if traffic is not None:
        traffic.sent += len(data)
        traffic.frames += 1


def _recv_exact(sock: socket.socket, n: int, deadline: float | None = None) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        if deadline is not None:
            left = deadline - time.monotonic()
            if left <= 0:
                raise TimeoutError("deadline passed inside a frame")
            sock.settimeout(left)
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("connection closed inside a frame")
        buf += chunk
    return bytes(buf)


def recv_frame(sock: socket.socket, traffic: Traffic | None = None,
               deadline: float | None = None) -> tuple[int, bytes]:
    """Receive one frame. ``deadline`` (a ``time.monotonic`` value) bounds the whole frame, so a
    peer that sends a byte now and then cannot hold the reader past it (Codex, review of PR 41)."""
    head = _recv_exact(sock, 9, deadline)
    if head[:4] != MAGIC:
        raise WireError("bad magic")
    size = int.from_bytes(head[5:9], "little")
    if size > MAX_FRAME:
        raise WireError("frame too large")
    payload = _recv_exact(sock, size, deadline)
    if traffic is not None:
        traffic.received += 9 + size
        traffic.frames += 1
    return head[4], payload


def listen(host: str = "127.0.0.1") -> socket.socket:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((host, 0))
    s.listen(16)
    return s


def connect(port: int, timeout: float, host: str = "127.0.0.1") -> socket.socket:
    s = socket.create_connection((host, port), timeout=timeout)
    s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    s.settimeout(timeout)
    return s


# -- the worker's journal -----------------------------------------------------------------------------

class Journal:
    """Receipts on disk, one file per order: the order and the raw response as received.

    ``put`` writes a temporary file, forces it to disk and renames it, so a file under its final
    name is complete; a digest at the end catches anything else. ``pending`` is what a restarted
    worker still holds evidence for; ``done`` retires a receipt (the file is renamed, not removed).
    """

    def __init__(self, path: str):
        self.path = path
        os.makedirs(path, exist_ok=True)

    def _name(self, serial: int) -> str:
        return os.path.join(self.path, f"{serial:016d}.receipt")

    def put(self, order: Order, raw: bytes) -> None:
        body = _blob(order.encode()) + _blob(raw)
        tmp = self._name(order.serial) + ".tmp"
        with open(tmp, "wb") as f:
            f.write(body + L.H(b"st-wire-journal", body))
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self._name(order.serial))

    def pending(self) -> list[tuple[Order, bytes]]:
        out = []
        for name in sorted(os.listdir(self.path)):
            if not name.endswith(".receipt"):
                continue
            with open(os.path.join(self.path, name), "rb") as f:
                data = f.read()
            body, digest = data[:-32], data[-32:]
            if len(data) < 32 or L.H(b"st-wire-journal", body) != digest:
                continue                       # torn or damaged: not evidence
            try:
                r = _Reader(body)
                order, raw = Order.decode(r.blob()), r.blob()
                r.end()
            except WireError:
                continue
            out.append((order, raw))
        return out

    def done(self, serial: int) -> None:
        name = self._name(serial)
        if os.path.exists(name):
            os.replace(name, name + ".done")


# -- the worker process -------------------------------------------------------------------------------

class Unavailable(N.HaloError):
    """The source did not deliver a whole response in time, on any attempt."""


class _LedgerView:
    """What the order says the ledger holds for this job (stands in for reading the chain)."""

    def __init__(self, order: Order):
        self.order = order

    def backed(self, job: N.Job, worker: str, source: str) -> int:
        o = self.order
        same = (job.tick, job.region, job.parent_root) == (o.job.tick, o.job.region, o.job.parent_root)
        return o.reserve if same and source == o.source else 0


class RemoteSource:
    """The worker's side of a source: one connection per attempt, the raw answer journalled
    before anything is done with it."""

    def __init__(self, order: Order, journal: Journal | None, timeout: float, retries: int,
                 traffic: Traffic, after_journal: Callable[[Order], None] | None = None):
        self.order, self.journal, self.timeout, self.retries = order, journal, timeout, retries
        self.traffic, self.after_journal = traffic, after_journal
        self.sid = order.source
        self.raw: bytes | None = None
        self.error = ""
        self.attempts = 0

    def serve(self, job: N.Job, need: list[Cell], worker: str = "") -> S.Response:
        raw = None
        for attempt in range(self.retries + 1):
            self.attempts += 1
            deadline = time.monotonic() + self.timeout    # for the whole attempt, not per read
            try:
                with connect(self.order.port, self.timeout) as s:
                    send_frame(s, SERVE, encode_serve(self.order.serial, attempt, worker, job, need),
                               self.traffic)
                    kind, payload = recv_frame(s, self.traffic, deadline)
                if kind == RESPONSE:
                    raw = payload
                    break
            except (OSError, WireError):
                continue
        if raw is None:
            self.error = "unavailable"
            raise Unavailable(need[0])
        self.raw = raw
        if self.journal is not None:
            self.journal.put(self.order, raw)
        if self.after_journal is not None:
            self.after_journal(self.order)
        try:
            return decode_response(raw)
        except WireError:
            self.error = "malformed"
            raise S.BadSignature(need[0]) from None


@dataclass
class WorkerConfig:
    wid: str
    check_sig: bool = True
    verify: bool = True
    journal: str | None = None
    source_timeout: float = 1.0
    retries: int = 0
    min_reserve: int = 1
    # test hooks: what a misbehaving or unlucky worker process does
    after_journal: Callable[[Order], None] | None = None      # e.g. die here
    forge: Callable[[int, bytes], bytes] | None = None        # (serial, receipt) -> bytes to claim with


def serve_worker(lsock: socket.socket, cfg: WorkerConfig, traffic: Traffic | None = None) -> None:
    """Serve one adjudicator connection until ``BYE`` or the connection ends."""
    traffic = traffic if traffic is not None else Traffic()
    journal = Journal(cfg.journal) if cfg.journal else None
    conn, _ = lsock.accept()
    conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    inner: S.SignedWorker | None = None
    src: RemoteSource | None = None
    order: Order | None = None
    t_cpu = time.process_time()
    with conn:
        while True:
            try:
                kind, payload = recv_frame(conn)
            except (OSError, WireError):
                return
            try:
                if kind == JOB:
                    order = Order.decode(payload)
                    reg = S.Registry()
                    reg.keys[order.source] = (order.key_root, order.n_keys)
                    inner = S.SignedWorker(cfg.wid, reg, cfg.check_sig, cfg.verify,
                                           court=_LedgerView(order),  # type: ignore[arg-type]
                                           min_reserve=cfg.min_reserve)
                    src = RemoteSource(order, journal, cfg.source_timeout, cfg.retries, traffic,
                                       cfg.after_journal)
                    c = inner.compute(order.job, src)  # type: ignore[arg-type]
                    send_frame(conn, COMMIT, encode_commitment(c, inner.flag or src.error))
                elif kind == OPEN:
                    if inner is None or inner.tree is None:
                        send_frame(conn, WITHHELD)
                    else:
                        ops = inner.openings(decode_indices(payload))
                        send_frame(conn, OPENINGS, encode_openings(ops or []))
                elif kind == TOP and inner is not None:
                    send_frame(conn, HASHES, inner.top())
                elif kind == CHILDREN and inner is not None:
                    r = _Reader(payload)
                    left, right = inner.children(r.u32(), r.u32())
                    send_frame(conn, HASHES, left + right)
                elif kind == LEAF and inner is not None:
                    send_frame(conn, BYTE, bytes([inner.leaf(_Reader(payload).u32())]))
                elif kind == RESULT:
                    caught = payload == b"\x01"
                    raw = src.raw if src is not None else None
                    wants = inner is not None and (caught or inner.flag == "bad-content"
                                                   or cfg.forge is not None)
                    if wants and raw is not None and order is not None:
                        send_frame(conn, CLAIM, cfg.forge(order.serial, raw) if cfg.forge else raw)
                    else:
                        send_frame(conn, NONE)
                        # Nothing to claim: the receipt is retired. A receipt that was sent as a
                        # claim stays pending, since nothing here says the ledger received it;
                        # filing it again is harmless (the court pays an assignment once).
                        if journal is not None and order is not None:
                            journal.done(order.serial)
                elif kind == PENDING:
                    # One page of receipts from position ``start`` on, as many as fit in a frame
                    # (always at least one), then a byte saying whether more follow. Sending the
                    # whole journal in one frame failed once it passed MAX_FRAME, which lost
                    # every receipt (Codex, review of PR 51).
                    items = journal.pending() if journal is not None else []
                    start = _Reader(payload).u32() if payload else 0
                    page: list[bytes] = []
                    size = 0
                    for o, raw in items[start:]:
                        b = _blob(o.encode()) + _blob(raw)
                        if page and size + len(b) > PAGE_BYTES:
                            break
                        page.append(b)
                        size += len(b)
                    more = start + len(page) < len(items)
                    send_frame(conn, RECEIPTS, _uint(len(page), 4) + b"".join(page)
                               + (b"\x01" if more else b"\x00"))
                elif kind == STATS:
                    cpu = int((time.process_time() - t_cpu) * 1e6)
                    send_frame(conn, STATS, _uint(traffic.sent, 8) + _uint(traffic.received, 8)
                               + _uint(cpu, 8))
                elif kind == BYE:
                    return
                else:
                    send_frame(conn, ERROR)
            except (WireError, N.ProtocolError, IndexError, OSError):
                try:
                    send_frame(conn, ERROR)
                except OSError:
                    return


# -- the source process -------------------------------------------------------------------------------

@dataclass
class SourceStats:
    responses: int = 0
    response_bytes: int = 0
    cut: int = 0
    late: int = 0
    traffic: Traffic = field(default_factory=Traffic)


def serve_source(lsock: socket.socket, store: S.SignedStore,
                 behaviour: Callable[[int, int], str] | None = None,
                 delay: float = 0.0, stats: SourceStats | None = None,
                 extra: Callable[[], bytes] | None = None) -> None:
    """Answer ``SERVE`` requests from ``store`` until ``BYE``.

    ``behaviour(serial, attempt)`` says what happens to an answer: ``"ok"``; ``"cut"`` (the
    response is signed and half of its frame is sent before the connection closes); ``"late"``
    (sent whole after ``delay`` seconds). ``extra()`` is appended to the answer to ``STATS``."""
    stats = stats if stats is not None else SourceStats()
    while True:
        conn, _ = lsock.accept()
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        with conn:
            try:
                kind, payload = recv_frame(conn, stats.traffic)
                if kind == BYE:
                    return
                if kind == STATS:
                    send_frame(conn, STATS, b"".join(_uint(x, 8) for x in (
                        stats.responses, stats.response_bytes, stats.cut, stats.late,
                        stats.traffic.sent, stats.traffic.received)) + (extra() if extra else b""))
                    continue
                if kind != SERVE:
                    send_frame(conn, ERROR)
                    continue
                serial, attempt, wid, job, need = decode_serve(payload)
                raw = encode_response(store.serve(job, need, wid))
                what = behaviour(serial, attempt) if behaviour else "ok"
                stats.responses += 1
                stats.response_bytes += len(raw)
                if what == "cut":
                    stats.cut += 1
                    send_frame(conn, RESPONSE, raw, stats.traffic, cut=(9 + len(raw)) // 2)
                    continue
                if what == "late":
                    # Answer later without holding up the next request: the open connection is
                    # handed to a thread that sends the whole response after ``delay`` seconds.
                    stats.late += 1
                    if threading.active_count() > MAX_LATE:
                        continue                 # too many answers pending: drop this one
                    threading.Thread(target=_send_late, args=(conn.dup(), raw, delay),
                                     daemon=True).start()
                    continue
                send_frame(conn, RESPONSE, raw, stats.traffic)
            except (OSError, WireError, N.HaloError, ValueError):
                continue


def _send_late(conn: socket.socket, raw: bytes, delay: float) -> None:
    time.sleep(delay)
    try:
        send_frame(conn, RESPONSE, raw)
    except OSError:
        pass
    finally:
        conn.close()


# -- the adjudicator's handle on a worker process ----------------------------------------------------

class RemoteWorker(N.Worker):
    """A worker reached through a socket. Every failure to answer in time is what the protocol
    already says it is: no commitment, openings withheld, a failed dispute."""

    name = "remote"

    def __init__(self, wid: str, port: int, timeout: float):
        super().__init__(wid)
        self.timeout = timeout
        self.traffic = Traffic()
        self.sock: socket.socket | None = connect(port, timeout)
        self.extras: tuple[str, bytes, int, int, int, int] | None = None
        self.flag = ""
        self.root: bytes | None = None

    def prepare(self, source: str, key_root: bytes, n_keys: int, reserve: int, port: int,
                serial: int) -> None:
        self.extras = (source, key_root, n_keys, reserve, port, serial)
        self.flag, self.root = "", None

    def _call(self, kind: int, payload: bytes = b"") -> tuple[int, bytes]:
        if self.sock is None:
            raise ConnectionError("worker is gone")
        try:
            send_frame(self.sock, kind, payload, self.traffic)
            # One deadline for the whole reply: a worker that sends a byte now and then cannot
            # hold the adjudicator past its patience (Codex, review of PR 51).
            out = recv_frame(self.sock, self.traffic, time.monotonic() + self.timeout)
            self.sock.settimeout(self.timeout)
            return out
        except (OSError, WireError):
            self.close()
            raise

    def close(self) -> None:
        if self.sock is not None:
            try:
                self.sock.close()
            finally:
                self.sock = None

    def bye(self) -> None:
        if self.sock is not None:
            try:
                send_frame(self.sock, BYE)
            except OSError:
                pass
            self.close()

    def compute(self, job: N.Job, store: N.Store, known: dict[Cell, int] | None = None,
                known_root: bytes | None = None) -> N.Commitment:
        none = N.Commitment(job.region, self.wid, None, None, P.Cost())
        if self.extras is None:
            return none
        try:
            kind, payload = self._call(JOB, Order(job, *self.extras).encode())
            if kind != COMMIT:
                return none
            c, flag = decode_commitment(payload)
        except (OSError, WireError):
            return none
        if c.region != job.region or c.worker != self.wid:
            return none
        self.flag, self.root = flag, c.root
        return c

    def openings(self, indices: list[int]) -> list[tuple[int, list[bytes | None]]] | None:
        try:
            kind, payload = self._call(OPEN, encode_indices(indices))
            return decode_openings(payload) if kind == OPENINGS else None
        except (OSError, WireError):
            return None

    def top(self) -> bytes:
        kind, payload = self._call(TOP)
        if kind != HASHES:
            raise N.ProtocolError("no answer")
        return payload

    def children(self, level: int, i: int) -> tuple[bytes, bytes]:
        kind, payload = self._call(CHILDREN, _uint(level, 4) + _uint(i, 4))
        if kind != HASHES or len(payload) != 64:
            raise N.ProtocolError("no answer")
        return payload[:32], payload[32:]

    def leaf(self, i: int) -> int:
        kind, payload = self._call(LEAF, _uint(i, 4))
        if kind != BYTE or len(payload) != 1:
            raise N.ProtocolError("no answer")
        return payload[0]

    def result(self, caught: bool) -> bytes | None:
        """Tell the worker how its region was settled; it answers with a claim or with nothing."""
        try:
            kind, payload = self._call(RESULT, b"\x01" if caught else b"\x00")
        except (OSError, WireError):
            return None
        return payload if kind == CLAIM else None

    def pending(self) -> list[tuple[Order, bytes]]:
        """Receipts a (restarted) worker still holds, fetched page by page; a malformed answer
        ends the list at the last whole page."""
        out: list[tuple[Order, bytes]] = []
        try:
            for _ in range(MAX_PAGES):
                kind, payload = self._call(PENDING, _uint(len(out), 4))
                if kind != RECEIPTS:
                    break
                r = _Reader(payload)
                page = []
                for _ in range(r.u32()):
                    page.append((Order.decode(r.blob()), r.blob()))
                more = r.flag()
                r.end()
                out += page
                if not more or not page:
                    break
        except (OSError, WireError):
            pass
        return out

    def stats(self) -> tuple[int, int, int]:
        """(bytes the worker sent to the source, bytes it received from it, CPU microseconds)."""
        kind, payload = self._call(STATS)
        r = _Reader(payload)
        return r.u64(), r.u64(), r.u64()


# -- settlement ---------------------------------------------------------------------------------------

def file_claim(court: S.Court, job: N.Job, claimant: str, raw: bytes | None,
               cost: P.Cost | None = None) -> S.Claim:
    """A claim as the ledger receives it: bytes. Anything that is not a canonical response is
    rejected before the court looks at it."""
    if raw is None:
        return S.Claim(verdict="no-evidence")
    try:
        r = decode_response(raw)
    except WireError:
        return S.Claim(verdict="malformed")
    return court.claim(job, claimant, r, cost)


@dataclass
class WireOutcome:
    settlement: E.Settlement
    claim: S.Claim
    fee: int = 0
    claim_bytes: int = 0
    flag: str = ""
    root: bytes | None = None


def play_wire_tick(books: E.Books, params: E.Params, reg: S.Registry, court: S.Court,
                   tick: N.Tick, worker: RemoteWorker, beacon: bytes,
                   duplicates: list[N.Worker], source: str, reserve: int, port: int,
                   serial: int, fee: int = 0) -> WireOutcome:
    """One tick for region 0 with the worker in another process, settled in ``books``.

    The job is assigned to ``source`` with ``reserve`` credits set aside; the audit is
    ``pos_econ.play_tick``; a finalised region moves ``fee`` from the worker to the source; the
    worker is told the result and may answer with a claim, which is judged from its bytes. With
    an ``EscrowCourt`` the fee goes into escrow instead of straight to the source. The
    assignment stays open: the caller closes the claim window with ``court.release(job)``."""
    job = tick.job(0)
    court.assign(job, worker.wid, source, reserve)
    root, n_keys = reg.keys[source]
    worker.prepare(source, root, n_keys, reserve, port, serial)
    s = E.play_tick(books, params, tick, {0: worker}, beacon,
                    {0: list(duplicates)} if duplicates else None)[0]
    caught = s.reason == "caught"
    court.record_loss(job, worker.wid, s.slashed, caught)
    out = WireOutcome(s, S.Claim(), flag=worker.flag, root=worker.root)
    if fee and s.paid >= params.reward and not s.slashed and books.balance.get(worker.wid, 0) >= fee:
        if isinstance(court, EscrowCourt):
            court.hold_fee(job.tick, source, worker.wid, fee)
        else:
            books.balance[worker.wid] -= fee
            books.balance[source] = books.balance.get(source, 0) + fee
        out.fee = fee
    raw = worker.result(caught)
    if raw is not None:
        cost = P.Cost()
        out.claim = file_claim(court, job, worker.wid, raw, cost)
        out.claim_bytes = len(raw)
        tick.audit_cost.add(cost)
    books.check()
    return out


# -- a claim window on the tick clock -----------------------------------------------------------------

class WindowedCourt(S.Court):
    """A court whose assignments stay open for ``window`` ticks after their own.

    A claim on the job of tick t is accepted through tick t + window and refused from
    t + window + 1 on, whether or not anybody has called ``close_expired`` in between. While an
    assignment is open its reserve cannot be withdrawn; everything else can."""

    def __init__(self, books: E.Books, params: E.Params, reg: S.Registry, window: int):
        super().__init__(books, params, reg)
        if window < 0:
            raise S.CourtError("window must not be negative")
        self.window = window
        self.now = 0

    def close_expired(self, now: int) -> int:
        """Advance the court's clock to tick ``now`` (it never runs backwards) and release every
        assignment whose window has passed. Returns how many were released."""
        self.now = max(self.now, now)
        n = 0
        for a in self.assignments.values():
            if a.open and a.tick + self.window < self.now:
                a.open = False
                self.reserved[a.source] -= a.reserve
                n += 1
        return n

    def claim_at(self, now: int, job: N.Job, claimant: str, raw: bytes | None,
                 cost: P.Cost | None = None) -> S.Claim:
        """A claim arriving as bytes at tick ``now``."""
        self.close_expired(now)
        return file_claim(self, job, claimant, raw, cost)

    def withdraw(self, source: str, amount: int) -> int:
        """Move up to ``amount`` of the source's bond back to its balance. Only credits not
        reserved for an open assignment can leave. Returns what was moved."""
        if amount < 0:
            raise S.CourtError("cannot withdraw a negative amount")
        x = max(0, min(amount, self.free(source)))
        if x:
            self.books.bond[source] -= x
            self.books.balance[source] = self.books.balance.get(source, 0) + x
            self.books.check()
        return x


# -- serving fees held until the claim window has passed ---------------------------------------------

ESCROW = "escrow"         # the account in the books that holds fees not yet released


class EscrowCourt(WindowedCourt):
    """A windowed court that also holds every serving fee for the length of the claim window.

    The fee for the job of tick t is taken from the worker at once and reaches the source only
    when tick t + window has passed (``close_expired``), the same edge at which the job's
    reserve is freed. If a claim against the source is accepted, or it is caught signing two
    messages with one key, every fee of that source still in escrow is burned. An honest source
    signs no lie, so no claim against it can be accepted and it loses nothing but the wait.

    Why: paid at once, a lying source keeps the fee of every lie that is not caught on the spot,
    which adds (1 - p) f to what a lie is worth (PR 41, P3). Held for W ticks, the fee of an
    uncaught lie survives only if none of the next W lies is caught either."""

    def __init__(self, books: E.Books, params: E.Params, reg: S.Registry, window: int):
        super().__init__(books, params, reg, window)
        self.held: list[tuple[int, str, int]] = []     # (tick, source, amount), oldest first
        self.released: dict[str, int] = {}
        self.forfeited: dict[str, int] = {}
        self.log: list[tuple[str, int, str, int]] = []  # ("released" | "forfeited", tick, source, amount)

    def holding(self, source: str) -> int:
        return sum(a for _, s, a in self.held if s == source)

    def hold_fee(self, tick: int, source: str, payer: str, amount: int) -> None:
        """Take ``amount`` from ``payer`` and hold it for ``source`` as the fee of ``tick``."""
        if amount <= 0 or self.books.balance.get(payer, 0) < amount:
            raise S.CourtError("payer cannot fund the fee")
        self.books.balance[payer] -= amount
        self.books.balance[ESCROW] = self.books.balance.get(ESCROW, 0) + amount
        self.held.append((tick, source, amount))
        self.books.check()

    def close_expired(self, now: int) -> int:
        n = super().close_expired(now)
        keep = []
        for tick, source, amount in self.held:
            if tick + self.window < self.now:
                self.books.balance[ESCROW] -= amount
                self.books.balance[source] = self.books.balance.get(source, 0) + amount
                self.released[source] = self.released.get(source, 0) + amount
                self.log.append(("released", tick, source, amount))
            else:
                keep.append((tick, source, amount))
        self.held = keep
        return n

    def _forfeit(self, source: str) -> int:
        x = self.holding(source)
        if x:
            self.log += [("forfeited", t, s, a) for t, s, a in self.held if s == source]
            self.held = [h for h in self.held if h[1] != source]
            self.books.balance[ESCROW] -= x
            self.books.burned += x
            self.forfeited[source] = self.forfeited.get(source, 0) + x
            self.books.check()
        return x

    def claim(self, job: N.Job, claimant: str, r: S.Response | None,
              cost: P.Cost | None = None) -> S.Claim:
        a = self.assignments.get((job.tick, job.region))
        out = super().claim(job, claimant, r, cost)
        if out.accepted and a is not None:
            out.forfeited = self._forfeit(a.source)
        return out

    def equivocation(self, reporter: str, x: S.Response, y: S.Response) -> S.Claim:
        out = super().equivocation(reporter, x, y)
        if out.accepted:
            out.forfeited = self._forfeit(x.source)
        return out
