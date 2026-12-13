"""Accountable serving between processes: canonical bytes, frames, journal, sockets (simtheory.pos_wire)."""

import os
import socket
import subprocess
import sys
import threading

import pytest

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_serve as S
from simtheory import pos_wire as Wr

SEED = bytes(range(32))
W = H = 16
TILE = 8
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def world():
    chain = L.Chain.start(SEED, W, H, 1, 4)
    chain.advance()
    chain.advance()
    return chain.world, chain.blocks[-1].hash(), chain.blocks[-1].height


@pytest.fixture()
def env(world):
    parent, ph, t = world
    store = N.Store(parent)

    def new_tick():
        return N.Tick(ph, store.root, W, H, store, SEED, t, TILE, beacon_round=10,
                      commit_deadline=9, open_deadline=12, k=8, d_ppm=1_000_000)

    key = S.SourceKey(b"wire-test-key", 5)
    reg = S.Registry()
    reg.register("src", key)
    job = new_tick().job(0)
    return parent, store, new_tick, key, reg, job, N.halo(job.cells, W, H)


def lying_store(parent, job, store):
    """A store whose lie changes the region's output (so an unverifying worker commits a wrong root)."""
    honest = N.Worker("h")
    honest.compute(job, store)
    for c in N.halo(job.cells, W, H):
        bad = N.LyingStore(parent, c)
        w = N.TrustingWorker("t")
        w.compute(job, bad)
        if w.tree.root != honest.tree.root:
            return bad
    raise AssertionError


def test_response_round_trip_is_canonical(env):
    _, store, _, key, _, job, need = env
    for src in (S.SignedStore("src", store, key), S.UnsignedStore("src", store, key)):
        r = src.serve(job, need, "w")
        raw = Wr.encode_response(r)
        assert Wr.decode_response(raw) == r
        assert Wr.encode_response(Wr.decode_response(raw)) == raw
    assert Wr.decode_job(Wr.encode_job(job)) == job


def test_every_damaged_encoding_is_rejected_or_changes_the_object(env):
    _, store, _, key, reg, job, need = env
    r = S.SignedStore("src", store, key).serve(job, need, "w")
    raw = Wr.encode_response(r)
    assert S.judge(reg, job, r) == "honest"
    for i in range(600):
        u = int.from_bytes(L.H(b"x-wire-test", L.u64(i)), "little")
        if i % 3 == 0:
            bad = raw[:u % len(raw)]
        elif i % 3 == 1:
            bad = raw + bytes([u & 0xFF])
        else:
            pos = u % (len(raw) * 8)
            b = bytearray(raw)
            b[pos // 8] ^= 1 << (pos % 8)
            bad = bytes(b)
        try:
            x = Wr.decode_response(bad)
        except Wr.WireError:
            continue
        assert Wr.encode_response(x) == bad          # whatever decodes, re-encodes to itself
        assert x != r and S.judge(reg, job, x) != "honest"


def test_objects_without_an_encoding_are_refused(env):
    _, store, _, key, _, job, need = env
    r = S.SignedStore("src", store, key).serve(job, need, "w")
    d = {f: getattr(r, f) for f in ("source", "worker", "tick", "region", "parent_root", "cells",
                                    "values", "proof", "sig")}
    for kw in ({"values": r.values[:-1]}, {"tick": -1}, {"source": "x" * 300}, {"parent_root": b"short"},
               {"values": (*r.values[:-1], 256)}, {"proof": (*r.proof[:-1], None)},
               {"sig": S.Signature(r.sig.index, r.sig.reveal, r.sig.other, (None,))},
               {"cells": (*r.cells[:-1], (1 << 70, 0))}, {"worker": 7}):
        with pytest.raises(Wr.WireError):
            Wr.encode_response(S.Response(**{**d, **kw}))
    with pytest.raises(Wr.WireError):
        Wr.encode_response("not a response")


def test_commitment_openings_and_order_round_trip(env):
    _, store, _, key, _, job, _ = env
    w = N.Worker("w")
    c = w.compute(job, store)
    assert Wr.decode_commitment(Wr.encode_commitment(c, "flag")) == (c, "flag")
    refusal = N.Commitment(0, "w", None, (3, -4), P.Cost(1, 2, 3))
    assert Wr.decode_commitment(Wr.encode_commitment(refusal)) == (refusal, "")
    ops = w.openings([0, 5, 63])
    assert Wr.decode_openings(Wr.encode_openings(ops)) == ops
    assert Wr.decode_indices(Wr.encode_indices([0, 5, 63])) == [0, 5, 63]
    order = Wr.Order(job, "src", key.root, key.n, 26000, 4242, 9)
    assert Wr.Order.decode(order.encode()) == order
    for bad in (order.encode() + b"\x00", order.encode()[:-1], b""):
        with pytest.raises(Wr.WireError):
            Wr.Order.decode(bad)
    with pytest.raises(Wr.WireError):
        Wr.decode_commitment(Wr.encode_commitment(c)[:-1] + b"\x05")   # text length past the end
    with pytest.raises(Wr.WireError):
        Wr.decode_openings(b"\x01\x00\x07\x01\x02" + bytes(32))        # flag byte 2


def test_frames_reject_bad_magic_oversize_and_truncation():
    a, b = socket.socketpair()
    with a, b:
        t = Wr.Traffic()
        Wr.send_frame(a, Wr.SERVE, b"hello", t)
        assert Wr.recv_frame(b) == (Wr.SERVE, b"hello") and t.sent == 14
        a.sendall(b"XXXX" + bytes(5))
        with pytest.raises(Wr.WireError):
            Wr.recv_frame(b)
        a.sendall(Wr.MAGIC + bytes([1]) + (Wr.MAX_FRAME + 1).to_bytes(4, "little"))
        with pytest.raises(Wr.WireError):
            Wr.recv_frame(b)
        with pytest.raises(Wr.WireError):
            Wr.send_frame(a, 1, bytes(Wr.MAX_FRAME + 1))
    a, b = socket.socketpair()
    with b:
        Wr.send_frame(a, Wr.RESPONSE, bytes(1000), cut=500)
        a.close()
        with pytest.raises(ConnectionError):
            Wr.recv_frame(b)


def test_journal_keeps_whole_receipts_and_ignores_torn_ones(env, tmp_path):
    _, store, _, key, _, job, need = env
    raw = Wr.encode_response(S.SignedStore("src", store, key).serve(job, need, "w"))
    j = Wr.Journal(str(tmp_path / "j"))
    orders = [Wr.Order(job, "src", key.root, key.n, 100, 1, s) for s in (1, 2, 3)]
    for o in orders:
        j.put(o, raw)
    name = j._name(2)
    data = open(name, "rb").read()
    open(name, "wb").write(data[:len(data) // 2])                  # torn
    open(j._name(7) + ".tmp", "wb").write(b"half written")          # never renamed
    again = Wr.Journal(str(tmp_path / "j"))                         # what a new process sees
    assert [(o.serial, r) for o, r in again.pending()] == [(1, raw), (3, raw)]
    again.done(1)
    assert [o.serial for o, _ in again.pending()] == [3]


class Bench:
    """Source and worker served from threads of this process, over real loopback sockets."""

    def __init__(self, env, tmp_path, base=None, check_sig=True, verify=True, behaviour=None,
                 delay=0.0, source_timeout=5.0, retries=0, forge=None, after_journal=None):
        parent, store, new_tick, key, reg, job, need = env
        self.env, self.reg, self.key, self.new_tick, self.job = env, reg, key, new_tick, job
        self.stats = Wr.SourceStats()
        self.ssock, self.wsock = Wr.listen(), Wr.listen()
        self.sport = self.ssock.getsockname()[1]
        src = S.SignedStore("src", base or store, key)
        cfg = Wr.WorkerConfig("w", check_sig, verify, str(tmp_path / "journal"), source_timeout,
                              retries, forge=forge, after_journal=after_journal)
        self.threads = [
            threading.Thread(target=Wr.serve_source, args=(self.ssock, src, behaviour, delay, self.stats),
                             daemon=True),
            threading.Thread(target=Wr.serve_worker, args=(self.wsock, cfg), daemon=True)]
        for t in self.threads:
            t.start()
        self.rw = Wr.RemoteWorker("w", self.wsock.getsockname()[1], 10.0)
        self.params = E.Params(reward=6000, dup_reward=6000, bond=20_000)
        self.books = E.Books()
        for who in ("w", "dup", "src"):
            self.books.mint(who, 10 ** 9)
        self.serial = 0

    def tick(self, fee=0, reserve=26_000):
        for who, bond in (("w", 20_000), ("dup", 20_000), ("src", reserve)):
            self.books.post_bond(who, bond)
        court = S.Court(self.books, self.params, self.reg)
        self.serial += 1
        o = Wr.play_wire_tick(self.books, self.params, self.reg, court, self.new_tick(), self.rw,
                              L.H(b"x-wire-beacon", L.u64(self.serial)), [N.Worker("dup")], "src",
                              reserve, self.sport, self.serial, fee)
        return o, court

    def close(self):
        self.rw.bye()
        with Wr.connect(self.sport, 5.0) as s:
            Wr.send_frame(s, Wr.BYE)
        for t in self.threads:
            t.join(5)
        self.ssock.close()
        self.wsock.close()


def test_honest_tick_over_sockets_pays_reward_and_fee(env, tmp_path):
    b = Bench(env, tmp_path)
    honest = N.Worker("h")
    honest.compute(b.job, env[1])
    before, sbefore = b.books.worth("w"), b.books.worth("src")
    for _ in range(3):
        o, _ = b.tick(fee=3200)
        assert o.root == honest.tree.root and o.settlement.paid == 6000 and o.fee == 3200
        assert not o.claim.verdict and o.flag == ""
    assert b.books.worth("src") - sbefore == 3 * 3200
    work = E.work_cost(S.SignedWorker("x", b.reg).compute(
        b.job, S.SignedStore("src", env[1], S.SourceKey(b"wire-test-key", 5))).cost)
    assert b.books.worth("w") - before == 3 * (6000 - 3200 - work)
    assert b.stats.responses == 3 and b.rw.stats()[1] == b.stats.traffic.sent
    assert Wr.Journal(str(tmp_path / "journal")).pending() == []
    b.close()


def test_signed_lie_is_refused_and_the_claim_arrives_as_bytes(env, tmp_path):
    parent, store, _, _, _, job, _ = env
    b = Bench(env, tmp_path, base=lying_store(parent, job, store))
    sbefore = b.books.worth("src")
    o, _ = b.tick(fee=3200)
    assert o.root is None and o.flag == "bad-content"
    assert o.claim.accepted and o.claim.bounty == 13_000 and o.fee == 0 and o.claim_bytes > 16_000
    assert b.books.worth("src") - sbefore == -26_000
    # the claimed receipt stays in the journal until something retires it; an honest one does not
    assert len(Wr.Journal(str(tmp_path / "journal")).pending()) == 1
    b.close()


def test_unverifying_worker_is_repaid_when_caught(env, tmp_path):
    parent, store, _, _, _, job, _ = env
    b = Bench(env, tmp_path, base=lying_store(parent, job, store), verify=False)
    o, _ = b.tick()                       # duplicate rate is 100% in this fixture: always caught
    assert o.settlement.slashed == 20_000 and o.claim.accepted and o.claim.repaid == 20_000
    b.close()


def test_damaged_claim_is_rejected(env, tmp_path):
    parent, store, _, _, _, job, _ = env
    for forge, verdict in ((lambda s, raw: raw[:-1], "malformed"),
                           (lambda s, raw: raw[:300] + bytes([raw[300] ^ 1]) + raw[301:], "unsigned"),
                           (lambda s, raw: b"", "malformed")):
        b = Bench(env, tmp_path, base=lying_store(parent, job, store), forge=forge)
        sbefore = b.books.worth("src")
        o, _ = b.tick()
        assert not o.claim.accepted and o.claim.verdict == verdict
        assert b.books.worth("src") == sbefore
        b.close()


def test_cut_connection_is_retried_and_then_reported_unavailable(env, tmp_path):
    b = Bench(env, tmp_path, behaviour=lambda serial, attempt: "cut" if attempt == 0 else "ok", retries=1)
    o, _ = b.tick(fee=100)
    assert o.settlement.paid == 6000 and o.fee == 100 and b.stats.cut == 1 and b.stats.responses == 2
    b.close()
    b = Bench(env, tmp_path, behaviour=lambda serial, attempt: "cut", retries=2)
    before = b.books.worth("w")
    o, _ = b.tick(fee=100)
    assert o.root is None and o.flag == "unavailable" and b.stats.cut == 3
    assert not o.settlement.slashed and not o.settlement.paid and o.fee == 0 and not o.claim.verdict
    assert b.books.worth("w") == before
    b.close()


def test_late_source_costs_the_tick_and_does_not_block_the_next(env, tmp_path):
    b = Bench(env, tmp_path, behaviour=lambda serial, attempt: "late" if serial == 1 else "ok",
              delay=0.6, source_timeout=0.2)
    o, _ = b.tick(fee=100)
    assert o.flag == "unavailable" and not o.settlement.slashed and not o.settlement.paid
    o, _ = b.tick(fee=100)
    assert o.settlement.paid == 6000 and o.fee == 100
    b.close()


def test_dead_worker_is_slashed_and_a_new_one_recovers_the_claim_from_the_journal(env, tmp_path):
    parent, store, _, _, _, job, _ = env

    class Died(BaseException):
        pass

    def die(order):
        raise Died

    b = Bench(env, tmp_path, base=lying_store(parent, job, store), after_journal=die)
    threading.excepthook, hook = (lambda a: None), threading.excepthook
    try:
        wbefore, sbefore = b.books.worth("w"), b.books.worth("src")
        o, court = b.tick()
        b.threads[1].join(5)
    finally:
        threading.excepthook = hook
    assert o.root is None and o.settlement.slashed == 20_000 and not o.claim.verdict
    # a new worker that knows only the journal directory
    lsock = Wr.listen()
    t = threading.Thread(target=Wr.serve_worker,
                         args=(lsock, Wr.WorkerConfig("w", journal=str(tmp_path / "journal"))), daemon=True)
    t.start()
    rw = Wr.RemoteWorker("w", lsock.getsockname()[1], 5.0)
    held = rw.pending()
    assert [o_.serial for o_, _ in held] == [1]
    c = Wr.file_claim(court, job, "w", held[0][1])
    assert c.accepted and c.repaid == 20_000
    assert b.books.worth("w") == wbefore and b.books.worth("src") - sbefore == -26_000
    again = Wr.file_claim(court, job, "w", held[0][1])            # the same evidence a second time
    assert not again.accepted
    court.release(job)
    rw.bye()
    t.join(5)
    lsock.close()
    b.rw.close()
    with Wr.connect(b.sport, 5.0) as s:
        Wr.send_frame(s, Wr.BYE)


def test_claim_after_the_window_closed_is_not_paid(env, tmp_path):
    parent, store, _, key, reg, job, need = env
    books, params = E.Books(), E.Params(reward=6000, dup_reward=6000, bond=20_000)
    books.mint("src", 10 ** 6)
    books.post_bond("src", 26_000)
    court = S.Court(books, params, reg)
    court.assign(job, "w", "src", 26_000)
    raw = Wr.encode_response(S.SignedStore("src", lying_store(parent, job, store), key).serve(job, need, "w"))
    court.release(job)
    c = Wr.file_claim(court, job, "w", raw)
    assert not c.accepted and c.verdict == "no-open-assignment" and books.bond["src"] == 26_000
    assert Wr.file_claim(court, job, "w", None).verdict == "no-evidence"


def test_worker_answers_garbage_frames_with_an_error_and_keeps_serving(env, tmp_path):
    b = Bench(env, tmp_path)
    for kind, payload in ((Wr.JOB, b"garbage"), (Wr.OPEN, b"\x01"), (Wr.LEAF, b""), (99, b"")):
        assert b.rw._call(kind, payload)[0] in (Wr.ERROR, Wr.WITHHELD)
    o, _ = b.tick()
    assert o.settlement.paid == 6000
    b.close()


def test_three_processes_smoke_run():
    """The registered experiment with a few ticks per row: three real processes, every exact row."""
    env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, "src"))
    p = subprocess.run([sys.executable, os.path.join(ROOT, "experiments", "pos_procs.py"), "--smoke"],
                       capture_output=True, text=True, env=env, timeout=300)
    text = p.stdout
    for row in ("## P1.", "## P4.", "## P6.", "## P7."):
        part = text[text.index(row):].split("##")[1]
        assert "pass." in part and "FAIL" not in part, part
    p5 = text[text.index("## P5."):text.index("## P6.")]
    assert p5.count("| pass |") == 3
    p8 = text[text.index("## P8."):text.index("## P9.")]
    assert p8.count("pass.") == 2 and "FAIL" not in p8
    assert "Books out of balance in 0 of" in text


def test_windowed_court_keeps_reserves_until_the_window_has_passed(env):
    parent, store, _, key, reg, job, need = env
    books, params = E.Books(), E.Params(reward=6000, dup_reward=6000, bond=20_000)
    books.mint("src", 10 ** 6)
    books.post_bond("src", 60_000)
    court = Wr.WindowedCourt(books, params, reg, window=2)
    jobs = [N.Job(0, job.cells, W, H, job.parent_root, job.n_parent, SEED, job.tick + i) for i in range(4)]
    court.close_expired(jobs[0].tick)
    court.assign(jobs[0], "w", "src", 26_000)
    court.assign(jobs[1], "w", "src", 26_000)
    with pytest.raises(S.CourtError):
        court.assign(jobs[2], "w", "src", 26_000)                # two reserves are inside their windows
    assert court.withdraw("src", 10 ** 6) == 8_000 and books.bond["src"] == 52_000
    assert court.withdraw("src", 1) == 0
    with pytest.raises(S.CourtError):
        court.withdraw("src", -1)
    assert court.close_expired(jobs[0].tick + 2) == 0            # still open at t + window
    lie = Wr.encode_response(S.SignedStore("src", lying_store(parent, job, store), key).serve(jobs[0], need, "w"))
    court.record_loss(jobs[0], "w", 20_000)
    c = court.claim_at(jobs[0].tick + 2, jobs[0], "w", lie)      # the last tick of the window
    assert c.accepted and c.repaid == 20_000 and books.bond["src"] == 26_000
    assert court.close_expired(jobs[1].tick + 3) == 1            # job 1's window has passed
    assert court.close_expired(jobs[0].tick) == 0 and court.now == jobs[1].tick + 3   # no going back
    late = Wr.encode_response(S.SignedStore("src", lying_store(parent, job, store), key).serve(jobs[1], need, "w"))
    c = court.claim_at(jobs[1].tick + 3, jobs[1], "w", late)
    assert not c.accepted and c.verdict == "no-open-assignment"
    assert court.withdraw("src", 10 ** 6) == 26_000 and books.bond["src"] == 0
    books.check()


def test_a_source_that_trickles_bytes_cannot_hold_the_worker_past_its_deadline(env):
    import time
    _, _, _, key, _, job, need = env
    lsock = Wr.listen()

    def trickle():
        conn, _ = lsock.accept()
        with conn:
            Wr.recv_frame(conn)
            for b in Wr.MAGIC + bytes([Wr.RESPONSE]) + (1000).to_bytes(4, "little") + bytes(40):
                try:
                    conn.sendall(bytes([b]))
                except OSError:
                    return
                time.sleep(0.05)                       # each gap is far below the worker's patience

    th = threading.Thread(target=trickle, daemon=True)
    th.start()
    order = Wr.Order(job, "src", key.root, key.n, 100, lsock.getsockname()[1], 1)
    src = Wr.RemoteSource(order, None, timeout=0.3, retries=0, traffic=Wr.Traffic())
    t0 = time.monotonic()
    with pytest.raises(Wr.Unavailable):
        src.serve(job, need, "w")
    assert time.monotonic() - t0 < 1.0 and src.error == "unavailable"
    th.join(5)
    lsock.close()


def test_a_worker_that_trickles_bytes_cannot_hold_the_adjudicator_past_its_patience(env):
    import time
    *_, job, _ = env
    lsock = Wr.listen()

    def trickle():
        conn, _ = lsock.accept()
        with conn:
            Wr.recv_frame(conn)
            for b in Wr.MAGIC + bytes([Wr.COMMIT]) + (1000).to_bytes(4, "little") + bytes(40):
                try:
                    conn.sendall(bytes([b]))
                except OSError:
                    return
                time.sleep(0.05)                       # each gap is far below the timeout

    th = threading.Thread(target=trickle, daemon=True)
    th.start()
    rw = Wr.RemoteWorker("w", lsock.getsockname()[1], 0.3)
    rw.prepare("src", bytes(32), 2, 100, 1, 1)
    t0 = time.monotonic()
    c = rw.compute(job, None)
    assert c.root is None and time.monotonic() - t0 < 1.0     # a missed commitment, in time
    assert rw.sock is None
    th.join(5)
    lsock.close()


def test_pending_receipts_come_in_pages_when_they_do_not_fit_one_frame(env, tmp_path, monkeypatch):
    _, store, _, key, _, job, need = env
    raw = Wr.encode_response(S.SignedStore("src", store, key).serve(job, need, "w"))
    j = Wr.Journal(str(tmp_path / "journal"))
    for s in range(1, 41):
        j.put(Wr.Order(job, "src", key.root, key.n, 100, 1, s), raw)
    monkeypatch.setattr(Wr, "PAGE_BYTES", 3 * len(raw))         # two receipts per page
    lsock = Wr.listen()
    th = threading.Thread(target=Wr.serve_worker, daemon=True,
                          args=(lsock, Wr.WorkerConfig("w", journal=str(tmp_path / "journal"))))
    th.start()
    rw = Wr.RemoteWorker("w", lsock.getsockname()[1], 5.0)
    frames = rw.traffic.frames
    held = rw.pending()
    assert [o.serial for o, _ in held] == list(range(1, 41)) and all(r == raw for _, r in held)
    assert rw.traffic.frames - frames == 2 * 20                 # twenty pages, asked for one by one
    monkeypatch.setattr(Wr, "PAGE_BYTES", 1)                    # even then: one receipt per page
    assert len(rw.pending()) == 40
    monkeypatch.setattr(Wr, "PAGE_BYTES", Wr.MAX_FRAME - 64)
    for s in range(41, 41 + (Wr.MAX_FRAME // len(raw)) + 5):    # more than one frame can hold
        j.put(Wr.Order(job, "src", key.root, key.n, 100, 1, s), raw)
    assert len(rw.pending()) == 45 + Wr.MAX_FRAME // len(raw)
    rw.bye()
    th.join(5)
    lsock.close()
