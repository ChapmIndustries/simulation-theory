"""Authenticated settlement: channels, tickets, durable keys, the court's clock, recovery in pages
(simtheory.pos_settle). Source and worker run as threads here; experiments/pos_settle.py runs them
as separate processes."""

import dataclasses
import os
import random
import socket
import subprocess
import sys
import threading
import time
from fractions import Fraction

import pytest
from test_pos_wire import H, SEED, TILE, W, lying_store, world  # noqa: F401  (fixture)

from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_serve as S
from simtheory import pos_settle as SS
from simtheory import pos_wire as Wr

DIR = b"test-directory"
BOND = 20_000


def keys_for(me):
    return lambda who: SS.pair_key(DIR, me, who)


class Rig:
    """Adjudicator in the test thread; one source thread; one worker thread (restartable)."""

    def __init__(self, world, tmp_path, lie=False, window=4,  # noqa: F811
                 source_bond=26_000, page_bytes=SS.PAGE_BYTES,
                 key_height=5, **worker_kw):
        # The worker waits one second for the source by default and does not ask twice. On a busy CI
        # runner one stalled second made an honest tick end with flag "unavailable" and no root
        # (seen once on main, 2026-12-13). These tests are not about a slow source, so the rig
        # waits longer; the slow-source case has its own test below.
        worker_kw.setdefault("source_timeout", 30.0)
        self.parent, self.ph, self.t = world
        self.store = N.Store(self.parent)
        self.key = S.SourceKey(b"settle-test-key", key_height)
        self.reg = S.Registry()
        self.reg.register("src", self.key)
        base = lying_store(self.parent, self.tick(self.t).job(0), self.store) if lie else self.store
        self.src_dir = str(tmp_path / "src")
        self.source = SS.DurableSource(S.SignedStore("src", base, self.key), self.src_dir)
        self.counts = SS.SourceCounts()
        ls = Wr.listen()
        self.sport = ls.getsockname()[1]
        threading.Thread(target=SS.serve_source_auth, daemon=True,
                         args=(ls, "src", self.source, keys_for("src"), self.counts)).start()
        self.cfg = Wr.WorkerConfig("w", journal=str(tmp_path / "journal"), **worker_kw)
        self.page_bytes = page_bytes
        self.params = E.Params(reward=6000, dup_reward=6000, bond=BOND)
        self.books = E.Books()
        for who, bond in (("w", BOND), ("dup", BOND), ("src", source_bond)):
            self.books.mint(who, 10 ** 9)
            self.books.post_bond(who, bond)
        self.court = SS.ClockCourt(self.books, self.params, self.reg, window)
        self.start_worker()

    def start_worker(self, registry=None):
        lw = Wr.listen()
        self.wport = lw.getsockname()[1]
        self.wthread = threading.Thread(target=SS.serve_worker_auth, daemon=True, args=(
            lw, self.cfg, registry or self.reg, keys_for("w"), None, self.page_bytes))
        self.wthread.start()
        self.rw = self.dial(self.wport)

    def dial(self, port, retries=2):
        return SS.AuthWorker("w", port, 5.0, SS.pair_key(DIR, SS.ADJ, "w"),
                             SS.pair_key(DIR, SS.ADJ, "src"), retries)

    def tick(self, t):
        return N.Tick(self.ph, self.store.root, W, H, self.store, SEED, t, TILE, beacon_round=10,
                      commit_deadline=9, open_deadline=12, k=8, d_ppm=1_000_000)

    def play(self, t, serial, reserve=1000, worker=None, **kw):
        self.books.post_bond("w", BOND)
        return SS.play_settle_tick(self.books, self.params, self.reg, self.court, self.tick(t),
                                   worker or self.rw, b"beacon%d" % serial, [N.Worker("dup")], "src",
                                   reserve, self.sport, serial, **kw)

    def honest_root(self, t):
        w = N.Worker("h")
        w.compute(self.tick(t).job(0), self.store)
        return w.tree.root


@pytest.fixture()
def rig(world, tmp_path):  # noqa: F811
    r = Rig(world, tmp_path)
    yield r
    r.rw.bye()


# -- channels -----------------------------------------------------------------------------------------

def pair(key_a=b"k" * 32, key_b=b"k" * 32, peer="b"):
    a, b = socket.socketpair()
    out = {}

    def answer():
        try:
            out["b"] = SS.Channel.answer(b, "b", lambda who: key_b if who == "a" else None)
        except (Wr.WireError, OSError) as e:
            out["err"] = e
            b.close()

    t = threading.Thread(target=answer)
    t.start()
    try:
        out["a"] = SS.Channel.dial(a, "a", peer, key_a, deadline=None)
    except (Wr.WireError, OSError) as e:
        out["dial_err"] = e
        a.close()
    t.join()
    return out, a, b


def test_channel_carries_frames_both_ways_and_counts_them():
    out, _, _ = pair()
    a, b = out["a"], out["b"]
    for i in range(5):
        a.send(Wr.TOP, bytes([i]) * i)
        assert b.recv() == (Wr.TOP, bytes([i]) * i)
        b.send(Wr.HASHES, b"x" * 64)
        assert a.recv() == (Wr.HASHES, b"x" * 64)
    assert b.peer == "a" and a.peer == "b"


def test_channel_refuses_a_wrong_key_and_a_wrong_name():
    out, _, _ = pair(key_b=b"j" * 32)
    assert "a" not in out and "b" not in out
    out, _, _ = pair(peer="c")
    assert isinstance(out["dial_err"], SS.AuthError)


@pytest.mark.parametrize("attack", ["flip-payload", "flip-tag", "kind", "replay", "reorder", "truncate",
                                    "other-session", "reflect"])
def test_channel_rejects_every_changed_frame(attack):
    out, sa, sb = pair()
    a, b = out["a"], out["b"]
    assert a.n_out == 1                              # frame 0 was the key confirmation
    tag = SS._mac(a.session, a.out_dir, (1).to_bytes(8, "little"), bytes([Wr.TOP]), b"hello")
    good = b"hello" + tag
    if attack == "flip-payload":
        Wr.send_frame(sa, Wr.TOP, b"jello" + tag)
    elif attack == "flip-tag":
        Wr.send_frame(sa, Wr.TOP, good[:-1] + bytes([good[-1] ^ 1]))
    elif attack == "kind":
        Wr.send_frame(sa, Wr.LEAF, good)
    elif attack == "truncate":
        Wr.send_frame(sa, Wr.TOP, good[:20])
    elif attack == "replay":
        Wr.send_frame(sa, Wr.TOP, good)
        assert b.recv() == (Wr.TOP, b"hello")
        Wr.send_frame(sa, Wr.TOP, good)
    elif attack == "reorder":
        second = b"world" + SS._mac(a.session, a.out_dir, (2).to_bytes(8, "little"), bytes([Wr.TOP]), b"world")
        Wr.send_frame(sa, Wr.TOP, second)
    elif attack == "other-session":
        other, sa2, _ = pair()
        t2 = SS._mac(other["a"].session, a.out_dir, (1).to_bytes(8, "little"), bytes([Wr.TOP]), b"hello")
        Wr.send_frame(sa, Wr.TOP, b"hello" + t2)
    elif attack == "reflect":                       # b's own frame sent back to b
        t3 = SS._mac(a.session, b.out_dir, (1).to_bytes(8, "little"), bytes([Wr.TOP]), b"hello")
        Wr.send_frame(sa, Wr.TOP, b"hello" + t3)
    with pytest.raises(SS.AuthError):
        b.recv()


# -- a tick over authenticated channels ---------------------------------------------------------------

def test_an_honest_tick_finalises_and_pays(rig):
    o = rig.play(rig.t, 0, fee=3200)
    assert o.root == rig.honest_root(rig.t) and o.settlement.paid == 6000 and o.fee == 3200
    assert not o.settlement.slashed and not o.claim.verdict
    assert rig.source.signed == 1 and rig.counts.refused == 0 and rig.rw.rejected == 0
    assert rig.rw.pending() == []


def _mangler(direction, index, how):
    """Change the ``index``-th frame travelling in ``direction`` on the first connection only."""
    seen = {}

    def mangle(conn, d, kind, payload):
        n = seen[(conn, d)] = seen.get((conn, d), -1) + 1
        if conn != 0 or d != direction or n != index:
            return [(kind, payload)]
        if how == "flip":
            b = bytearray(payload)
            b[len(b) // 2] ^= 0x10
            return [(kind, bytes(b))]
        if how == "twice":
            return [(kind, payload), (kind, payload)]
        if how == "kind":
            return [(kind ^ 1, payload)]
        if how == "drop":
            return []
        return None                                  # cut

    return mangle


@pytest.mark.parametrize("how", ["flip", "twice", "kind", "cut"])
@pytest.mark.parametrize("direction,index", [(0, 2), (1, 2), (0, 3), (1, 3), (0, 4), (1, 5)])
def test_a_changed_frame_between_adjudicator_and_worker_costs_nothing(rig, how, direction, index):
    """Frames 0 and 1 of a connection are the handshake; 2 is the order or the commitment, later
    ones are audit questions and answers. Whatever is changed is refused, the adjudicator asks
    again on a new connection, and the tick ends exactly as an undisturbed one."""
    port, _, seen = SS.tamper_proxy(rig.wport, _mangler(direction, index, how))
    rw = rig.dial(port)
    o = rig.play(rig.t, 7, worker=rw, noshow=100)
    assert o.flag == "", o.flag
    assert o.root == rig.honest_root(rig.t) and o.settlement.paid == 6000 and not o.settlement.slashed
    if index <= 3:                                   # a later frame can be the last one of the tick
        assert seen[0] >= 2 and rw.reconnects >= 2   # the disturbed connection was replaced
    assert rig.source.signed == 1                    # and the source signed once all the same
    rw.close()


def test_a_source_slower_than_the_workers_wait_ends_the_tick_unavailable_and_costs_nothing(world, tmp_path):  # noqa: F811
    """The cause of the intermittent failure of the test above: the reply came after the wait."""
    r = Rig(world, tmp_path, source_timeout=0.2)
    serve = r.source.serve

    def slow(*a, **k):
        time.sleep(0.5)
        return serve(*a, **k)

    r.source.serve = slow
    o = r.play(r.t, 7, noshow=100)
    assert o.root is None and o.flag == "unavailable"
    assert o.settlement.paid == 0 and not o.settlement.slashed and o.settlement.reason == "store-fault"
    r.rw.bye()


def test_a_frame_withheld_on_the_path_times_out_and_is_asked_again(rig):
    port, _, _ = SS.tamper_proxy(rig.wport, _mangler(1, 2, "drop"))
    rw = SS.AuthWorker("w", port, 0.5, SS.pair_key(DIR, SS.ADJ, "w"), SS.pair_key(DIR, SS.ADJ, "src"))
    o = rig.play(rig.t, 3, worker=rw, noshow=100)
    assert o.settlement.paid == 6000 and not o.settlement.slashed and rw.reconnects == 2
    rw.close()


def test_a_changed_frame_between_worker_and_source_is_refused_and_retried(world, tmp_path):  # noqa: F811
    r = Rig(world, tmp_path, retries=1)
    port, _, seen = SS.tamper_proxy(r.sport, _mangler(1, 2, "flip"))     # the signed response itself
    real, r.sport = r.sport, port
    o = r.play(r.t, 0)
    assert o.settlement.paid == 6000 and seen[0] == 2
    assert r.source.signed == 1 and r.source.repeated == 1              # same bytes the second time
    r.sport = real
    r.rw.bye()


def test_nobody_without_the_key_can_give_a_worker_an_order(rig):
    with Wr.connect(rig.wport, 2.0) as s:
        with pytest.raises((Wr.WireError, OSError)):
            SS.Channel.dial(s, SS.ADJ, "w", b"z" * 32, deadline=None)
    with Wr.connect(rig.wport, 2.0) as s:              # the old, unauthenticated protocol
        s.settimeout(1.0)
        job = rig.tick(rig.t).job(0)
        Wr.send_frame(s, Wr.JOB, Wr.Order(job, "src", b"\x01" * 32, 4, 5, rig.sport, 0).encode())
        with pytest.raises((Wr.WireError, OSError)):
            Wr.recv_frame(s)
    assert rig.play(rig.t, 0).settlement.paid == 6000   # and the worker is none the worse


def test_a_worker_refuses_an_order_naming_a_key_its_ledger_does_not_hold(world, tmp_path):  # noqa: F811
    r = Rig(world, tmp_path)
    r.rw.bye()
    other = S.Registry()
    other.register("src", S.SourceKey(b"somebody else", 3))
    r.start_worker(registry=other)
    o = r.play(r.t, 0, noshow=100)
    assert o.settlement.reason == "no-show" and r.source.signed == 0
    r.rw.bye()


# -- the source: tickets, repeats, restarts -----------------------------------------------------------

def ask(rig, job, need, tag, me="w", serial=0, reserve=1000, wid=None):
    with Wr.connect(rig.sport, 2.0) as s:
        ch = SS.Channel.dial(s, me, "src", SS.pair_key(DIR, me, "src"))
        ch.send(Wr.SERVE, SS.encode_ticketed_serve(reserve, tag, serial, 0, wid or me, job, need))
        try:
            return ch.recv(None)
        except (OSError, Wr.WireError):
            return None


def test_a_source_signs_only_for_a_ticketed_job_and_only_once(rig):
    job = rig.tick(rig.t).job(0)
    need = N.halo(job.cells, W, H)
    adj_src = SS.pair_key(DIR, SS.ADJ, "src")
    good = SS.ticket(adj_src, job, "w", "src", 1000)
    other_job = rig.tick(rig.t + 1).job(0)
    bad = [
        dict(tag=bytes(32)),                                               # no ticket
        dict(tag=SS.ticket(b"q" * 32, job, "w", "src", 1000)),             # made with another key
        dict(tag=SS.ticket(adj_src, other_job, "w", "src", 1000)),         # a ticket for another job
        dict(tag=SS.ticket(adj_src, job, "w", "src", 999)),                # for another reserve
        dict(tag=good, me="mallory"),                                      # somebody else's ticket
        dict(tag=good, me="mallory", wid="w"),                             # and claiming to be w
        dict(tag=SS.ticket(adj_src, job, "w", "other", 1000)),             # for another source
    ]
    for kw in bad * 20:
        assert ask(rig, job, need, **kw) is None
    assert rig.source.state.next == 0 and rig.source.signed == 0 and rig.counts.refused == 140
    answers = {ask(rig, job, need, good, serial=i)[1] for i in range(25)}
    assert len(answers) == 1 and rig.source.state.next == 1 and rig.source.repeated == 24
    assert S.judge(rig.reg, job, Wr.decode_response(answers.pop())) == "honest"


def test_a_ticket_covers_the_whole_job_and_the_one_request_it_permits(rig):
    """ChatGPT P1-SETTLE-01: a genuine ticket with altered job fields, or with another cell subset."""
    job = rig.tick(rig.t).job(0)
    need = N.halo(job.cells, W, H)
    adj_src = SS.pair_key(DIR, SS.ADJ, "src")
    good = SS.ticket(adj_src, job, "w", "src", 1000)
    altered = [dataclasses.replace(job, seed=job.seed + b"x"), dataclasses.replace(job, cells=job.cells[:-1]),
               dataclasses.replace(job, cells=job.cells[1:] + job.cells[:1]),
               dataclasses.replace(job, width=job.width + 1, n_parent=(job.width + 1) * job.height),
               dataclasses.replace(job, n_parent=job.n_parent + 1)]
    for j in altered:
        assert SS.job_digest(j) != SS.job_digest(job)
        for n in (need, N.halo(j.cells, j.width, j.height)):
            try:
                assert ask(rig, j, n, good) is None
            except Wr.WireError:
                pass
    subsets = [need[:-1], need[1:], need[:1], list(reversed(need)), need[1:] + need[:1]]
    for n in subsets:                                  # the right job, another request
        assert ask(rig, job, n, good) is None
    assert rig.source.state.next == 0 and rig.source.signed == 0
    first = ask(rig, job, need, good)[1]
    for n in subsets:                                  # and not the kept answer either
        assert ask(rig, job, n, good) is None
    assert ask(rig, job, need, good)[1] == first and rig.source.state.next == 1
    assert list(Wr.decode_response(first).cells) == need


def test_an_order_under_a_used_serial_gets_the_old_commitment_only_if_it_is_the_same_order(rig):
    o = rig.play(rig.t, 5)
    assert o.settlement.paid
    root, n_keys = rig.reg.keys["src"]
    rig.rw.prepare("src", root, n_keys, 1000, rig.sport, 5)
    assert rig.rw.compute(rig.tick(rig.t).job(0), rig.store).root == o.root          # the same order again
    rig.rw.prepare("src", root, n_keys, 1000, rig.sport, 5)
    assert rig.rw.compute(rig.tick(rig.t + 1).job(0), rig.store).root is None        # another order, same serial
    rig.rw.prepare("src", root, n_keys, 999, rig.sport, 5)
    assert rig.rw.compute(rig.tick(rig.t).job(0), rig.store).root is None            # another reserve


def test_a_source_refuses_a_senseless_job_even_with_a_ticket(rig):
    job = rig.tick(rig.t).job(0)
    need = N.halo(job.cells, W, H)
    adj_src = SS.pair_key(DIR, SS.ADJ, "src")
    far = [c for c in ((q, r) for q in range(W) for r in range(H)) if c not in need][:3]
    for j, n in [(job, need + far), (job, [need[0], need[0]]), (job, []),
                 (dataclasses.replace(job, cells=job.cells + [job.cells[0]]), need),
                 (dataclasses.replace(job, n_parent=7), need),
                 (dataclasses.replace(job, cells=[(W, 0)]), [(0, 0)])]:
        try:
            tag = SS.ticket(adj_src, j, "w", "src", 1000)
            assert ask(rig, j, n, tag) is None
        except Wr.WireError:
            pass                                       # not even encodable
    assert rig.source.state.next == 0


def test_a_restarted_source_never_signs_twice_with_one_key(world, tmp_path):  # noqa: F811
    r = Rig(world, tmp_path, key_height=6)
    seen, raws = [], {}
    for i in range(40):
        if i % 4 == 3:                                 # "restart": a new object from the same seed and directory
            fresh_key = S.SourceKey(b"settle-test-key", 6)
            assert fresh_key.used == set()             # memory forgot everything
            r.source.close()                           # the old process is gone, and its lock with it
            r.source = SS.DurableSource(S.SignedStore("src", r.store, fresh_key), r.src_dir)
        job = r.tick(1000 + i // 2).job(0)            # every job is asked for twice
        raw = r.source.serve(job, N.halo(job.cells, W, H), "w")
        raws.setdefault(job.tick, raw)
        assert raw == raws[job.tick]
        seen.append(Wr.decode_response(raw).sig.index)
    assert sorted(set(seen)) == list(range(20)) and r.source.state.next == 20
    a, b = (Wr.decode_response(raws[1000 + k]) for k in (0, 1))
    assert not S.equivocated(r.reg, a, b)
    r.rw.bye()


def test_key_state_wastes_a_key_rather_than_reuse_one_and_refuses_a_damaged_file(tmp_path):
    d = str(tmp_path / "k")
    st = SS.KeyState(d, 4)
    assert [st.take(), st.take()] == [0, 1]
    st.close()
    st1 = SS.KeyState(d, 4)
    assert st1.take() == 2                            # a restart continues after the last index handed out
    st1.close()
    st2 = SS.KeyState(d, 4)
    assert st2.take() == 3
    with pytest.raises(ValueError):
        st2.take()
    st2.close()
    with open(st2.path, "r+b") as f:
        f.write(b"\x00")
    with pytest.raises(S.CourtError):
        SS.KeyState(d, 4)


def test_key_state_hands_out_each_index_once_to_concurrent_threads(tmp_path):
    st = SS.KeyState(str(tmp_path / "k"), 400)
    got = []

    def grab():
        for _ in range(50):
            got.append(st.take())

    ts = [threading.Thread(target=grab) for _ in range(8)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    st.close()
    assert sorted(got) == list(range(400)) and SS.KeyState(str(tmp_path / "k"), 400).next == 400


def test_a_second_signer_on_the_same_key_state_is_refused(tmp_path):
    d = str(tmp_path / "k")
    st = SS.KeyState(d, 8)
    assert st.take() == 0
    with pytest.raises(S.CourtError):
        SS.KeyState(d, 8)                              # the same process
    code = ("import sys; from simtheory import pos_settle as SS, pos_serve as S\n"
            "try:\n    SS.KeyState(sys.argv[1], 8)\nexcept S.CourtError:\n    sys.exit(7)\n")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(sys.path))       # the child finds the package as we do
    assert subprocess.run([sys.executable, "-c", code, d], env=env).returncode == 7     # another process
    assert st.take() == 1                              # the owner is not disturbed
    st.close()
    with pytest.raises(S.CourtError):
        st.take()                                      # a closed state signs nothing
    assert subprocess.run([sys.executable, "-c", code, d], env=env).returncode == 0     # free again
    assert SS.KeyState(d, 8).take() == 2


def test_audit_pay_is_minted_for_every_audited_commitment(rig):
    before = rig.books.balance.get(E.AUDITORS, 0)
    o = rig.play(rig.t, 0, audit_pay=1500)
    assert o.settlement.paid and rig.books.balance[E.AUDITORS] - before == 1500
    rig.books.check()


# -- the court's clock --------------------------------------------------------------------------------

def lie_for(rig, t, worker="w"):
    job = rig.tick(t).job(0)
    bad = lying_store(rig.parent, job, rig.store)
    return job, S.SignedStore("src", bad, rig.key).serve(job, N.halo(job.cells, W, H), worker)


def test_the_claim_window_holds_at_every_entry_point(rig):
    c = rig.court
    for n, entry in enumerate(["claim", "file_claim", "claim_at"]):
        t = 10 * (n + 1)
        c.close_expired(t)
        job, r = lie_for(rig, t)
        c.assign(job, "w", "src", 1000)
        with pytest.raises(S.CourtError):
            c.release(job)                             # nobody closes a window by hand
        assert c.withdraw("src", 10 ** 9) == 25_000    # all but the reserve can leave
        rig.books.post_bond("src", 26_000)
        c.now = t + c.window + 1                       # the clock has moved; nobody "closed" anything
        raw = Wr.encode_response(r)
        if entry == "claim":
            got = c.claim(job, "w", r)
        elif entry == "file_claim":
            got = Wr.file_claim(c, job, "w", raw)
        else:
            got = c.claim_at(c.now, job, "w", raw)
        assert (got.accepted, got.verdict) == (False, "no-open-assignment")
        assert c.reserved["src"] == 0
    job, r = lie_for(rig, 50)
    c.close_expired(50)
    c.assign(job, "w", "src", 1000)
    assert c.claim_at(50 + c.window, job, "w", Wr.encode_response(r)).accepted   # the last tick inside


def test_backdated_assignments_are_refused(rig):
    rig.court.close_expired(100)
    with pytest.raises(S.CourtError):
        rig.court.assign(rig.tick(100 - rig.court.window - 1).job(0), "w", "src", 10)
    rig.court.assign(rig.tick(100 - rig.court.window).job(0), "w", "src", 10)


def test_a_removed_source_loses_its_reserves_when_they_come_free(rig):
    c = rig.court
    job, r = lie_for(rig, 5)
    c.assign(job, "w", "src", 4000)
    x = rig.source.store.unsigned(job, N.halo(job.cells, W, H), "w")
    i = 9
    y = S._with_sig(x, rig.key.sign(S._with_index(x, i).message(), i))
    z0 = S._with_index(S.Response(**{**x.__dict__, "worker": "v"}), i)
    z = S._with_sig(z0, rig.key.sign(z0.message(), i, reuse=True))
    burned = rig.books.burned
    assert c.equivocation("w", y, z).accepted
    assert rig.books.bond["src"] == 4000 and c.withdraw("src", 10 ** 6) == 0
    c.close_expired(5 + c.window + 1)
    assert rig.books.bond["src"] == 0 and rig.books.burned == burned + 11_000 + 4000
    rig.books.check()


def test_court_invariants_hold_under_random_operations(rig):
    c, books = rig.court, rig.books
    rng = random.Random(20261213)
    jobs = {t: lie_for(rig, t) for t in range(0, 30)}
    paid = set()
    for _ in range(3000):
        op = rng.choice(["assign", "claim", "advance", "withdraw", "bond", "release"])
        t = rng.randrange(30)
        job, r = jobs[t]
        try:
            if op == "assign":
                c.assign(job, "w", "src", rng.choice([1, 500, 5000]))
            elif op == "claim":
                c.record_loss(job, "w", rng.choice([0, 20_000]))
                before = c.now
                got = [c.claim, lambda j, w, x: Wr.file_claim(c, j, w, Wr.encode_response(x))][rng.randrange(2)](job, "w", r)
                if got.accepted:
                    assert t + c.window >= before and t not in paid   # inside the window, and once
                    paid.add(t)
            elif op == "advance":
                c.close_expired(c.now + rng.choice([0, 0, 0, 0, 0, 1]))
            elif op == "withdraw":
                c.withdraw("src", rng.choice([1, 1000, 10 ** 6]))
            elif op == "bond":
                books.post_bond("src", rng.choice([5000, 26_000]))
            else:
                c.release(job)
        except S.CourtError:
            pass
        books.check()
        open_now = [a for a in c.assignments.values() if a.open]
        assert c.reserved.get("src", 0) == sum(a.reserve for a in open_now)
        assert all(a.tick + c.window >= c.now for a in open_now)        # nothing open past its window
        assert books.bond["src"] >= c.reserved.get("src", 0)             # every open reserve is covered
    assert len(paid) >= 5 and c.now > 30 + c.window                   # some paid; in the end all expired


# -- recovery ------------------------------------------------------------------------------------------

def test_150_pending_claims_are_recovered_in_pages_and_paid_once(world, tmp_path):  # noqa: F811
    n = 150
    r = Rig(world, tmp_path, lie=True, window=10_000, source_bond=n * 100, page_bytes=200_000, key_height=8)
    jobs = {}
    for i in range(n):
        o = r.play(100 + i, i, reserve=100, deliver=False)         # refused the lie; the claim never arrived
        assert o.flag == "bad-content" and not o.claim.verdict
        jobs[i] = r.tick(100 + i).job(0)
    held = r.rw.pending()
    assert len(held) == n
    total = sum(len(Wr._blob(o.encode()) + Wr._blob(raw)) for o, raw in held)
    assert total > 2.9 * Wr.MAX_FRAME                                # PR 41 put all of this in one frame
    r.rw.bye()                                                       # the worker goes away and comes back
    r.wthread.join(5)
    r.start_worker()
    w_before, s_before = r.books.balance["w"], r.books.bond["src"]
    v1 = SS.recover_claims(r.court, r.rw, jobs, lose_ack=lambda s: s % 3 == 0)
    assert v1 == {"lie": n}
    assert len(r.rw.pending()) == n // 3                             # those whose acknowledgement was lost
    v2 = SS.recover_claims(r.court, r.rw, jobs)
    assert v2 == {"no-open-assignment": n // 3}                      # filed again: paid nothing
    assert r.rw.pending() == []
    assert r.books.balance["w"] - w_before == n * 50 and s_before - r.books.bond["src"] == n * 100
    assert r.rw.traffic.frames > 2 * (total // 200_000)              # it took many frames, each within the limit
    r.books.check()
    r.rw.bye()


def _fake_peer(me, peer, handler):
    """A one-connection server named ``me`` that answers ``peer`` with ``handler(kind, payload)``."""
    ls = Wr.listen()

    def run():
        conn, _ = ls.accept()
        with conn:
            try:
                ch = SS.Channel.answer(conn, me, lambda who: SS.pair_key(DIR, me, who) if who == peer else None)
                while True:
                    ch.send(*handler(*ch.recv()))
            except (OSError, Wr.WireError):
                pass

    threading.Thread(target=run, daemon=True).start()
    return ls.getsockname()[1]


def test_a_worker_that_repeats_a_recovery_page_does_not_hold_the_adjudicator(rig):
    """Codex, review of PR 52: the same page with "more" set, for ever."""
    job = rig.tick(rig.t).job(0)
    root, n_keys = rig.reg.keys["src"]
    blob = lambda serial: Wr._blob(Wr.Order(job, "src", root, n_keys, 1, 1, serial).encode()) + Wr._blob(b"x")  # noqa: E731
    asked = []

    def handler(kind, payload):
        asked.append(payload)
        return Wr.RECEIPTS, SS._u(2, 4) + blob(3) + blob(4) + b"\x01"

    port = _fake_peer("w", SS.ADJ, handler)
    got = rig.dial(port, retries=0).pending()
    assert [o.serial for o, _ in got] == [3, 4] and len(asked) == 2      # the second copy is refused

    port = _fake_peer("w", SS.ADJ, lambda k, p: (Wr.RECEIPTS, SS._u(2, 4) + blob(4) + blob(4) + b"\x01"))
    assert rig.dial(port, retries=0).pending() == []                     # serials must rise inside a page too


def test_an_answer_too_large_to_hand_on_as_a_receipt_is_refused_unstored(rig, tmp_path):
    """Codex, review of PR 52: it fits a frame, its receipt would not."""
    job = rig.tick(rig.t).job(0)
    root, n_keys = rig.reg.keys["src"]
    order_for = lambda port: Wr.Order(job, "src", root, n_keys, 1000, port, 0)  # noqa: E731
    for size, error in ((Wr.MAX_FRAME - 1000, "malformed"),):
        port = _fake_peer("src", "w", lambda k, p, size=size: (Wr.RESPONSE, bytes(size)))
        journal = Wr.Journal(str(tmp_path / "j"))
        src = SS.TicketedSource(order_for(port), bytes(32), "w", SS.pair_key(DIR, "w", "src"), journal,
                                2.0, 0, Wr.Traffic())
        with pytest.raises(S.BadSignature):
            src.serve(job, N.halo(job.cells, W, H), "w")
        assert src.error == error and journal.pending() == [] and getattr(src, "raw", None) is None


def test_receipts_whose_window_has_closed_are_dropped(world, tmp_path):  # noqa: F811
    r = Rig(world, tmp_path, lie=True, window=3, source_bond=1000)
    for i in range(6):
        r.play(100 + i, i, reserve=100, deliver=False)
    assert len(r.rw.pending()) == 6
    assert r.rw.prune(104 - r.court.window) == 1 and len(r.rw.pending()) == 5
    r.rw.bye()


# -- a missing commitment --------------------------------------------------------------------------------

def test_a_missing_commitment_costs_the_no_show_fee_and_a_wrong_root_the_bond(world, tmp_path):  # noqa: F811
    r = Rig(world, tmp_path)
    dead = Wr.listen()
    port = dead.getsockname()[1]
    dead.close()
    gone = SS.AuthWorker("w", port, 0.3, b"k" * 32, b"k" * 32, retries=0)
    o = r.play(r.t, 0, worker=gone, noshow=250)
    assert (o.settlement.reason, o.settlement.slashed, r.books.bond["w"]) == ("no-show", 250, BOND - 250)
    o = r.play(r.t + 1, 1, worker=gone, noshow=None)                    # the rule before this change
    assert o.settlement.slashed == BOND
    r.rw.bye()
    r2 = Rig(world, tmp_path / "b", lie=True, verify=False)             # a worker that does not check
    o = r2.play(r2.t, 0, noshow=250)
    assert o.settlement.slashed in (0, BOND)                            # caught or not: never the small fee
    r2.rw.bye()


def test_a_no_show_is_recorded_by_the_court_and_a_later_proof_of_a_lie_is_paid_once(world, tmp_path):  # noqa: F811
    """ChatGPT P1-SETTLE-02: the worker holds the source's signed lie, dies before committing,
    pays the no-show fee, comes back and files its receipt."""
    state = {"die": True}

    def after_journal(order):
        if state["die"]:
            raise Wr.WireError("the worker dies here, receipt on disk, nothing committed")

    r = Rig(world, tmp_path, lie=True, window=5, source_bond=5000, after_journal=after_journal)
    job = r.tick(r.t).job(0)
    w0, b0, s0, a0 = r.books.balance["w"], r.books.bond["w"], r.books.bond["src"], r.books.balance.get(E.AUDITORS, 0)
    o = r.play(r.t, 0, reserve=1000, noshow=250)
    assert (o.settlement.reason, o.settlement.slashed) == ("no-show", 250) and not o.claim.verdict
    k = (job.tick, job.region, "w")
    assert r.court.noshows == {k: 250} and r.court.losses[k] == 250 and k not in r.court.caught
    assert r.court.assignments[(job.tick, job.region)].open           # the claim window is still running
    state["die"] = False
    held = r.rw.pending()
    assert len(held) == 1
    assert SS.recover_claims(r.court, r.rw, {0: job}) == {"lie": 1}
    # the fee stands; the claim is paid as any report of a lie: bounty, once, nothing repaid
    assert r.books.balance["w"] - w0 == 500 and b0 - r.books.bond["w"] == 250
    assert s0 - r.books.bond["src"] == 1000 and r.books.balance[E.AUDITORS] - a0 == 250
    assert Wr.file_claim(r.court, job, "w", held[0][1]).verdict == "no-open-assignment"
    assert r.rw.pending() == []
    r.books.check()
    # the same lie reported at once earns the same bounty and costs no fee
    r2 = Rig(world, tmp_path / "b", lie=True, window=5, source_bond=5000)
    w0 = r2.books.balance["w"]
    o2 = r2.play(r2.t, 0, reserve=1000, noshow=250)
    assert o2.claim.accepted and o2.claim.bounty == 500 and o2.settlement.slashed == 0
    r.rw.bye()
    r2.rw.bye()


def test_closed_forms():
    p = Fraction(19, 64)
    assert SS.deterring_bond(p, Fraction(1), 10_000, 3200) == Fraction(45 * 13_200, 19)
    assert float(SS.deterring_bond(p, Fraction(1, 2), 10_000, 3200)) == pytest.approx(62_526.3, abs=0.1)
    assert float(SS.crash_break_even(713, 20_000)) == pytest.approx(0.0344, abs=1e-4)
    assert SS.crash_break_even(713, 250) > Fraction(7, 10)
    assert P.Cost().hashes == 0
    for bad_p, bad_q in ((Fraction(0), Fraction(1)), (p, Fraction(0)), (Fraction(3, 2), Fraction(1))):
        with pytest.raises(ValueError):
            SS.deterring_bond(bad_p, bad_q, 10_000, 3200)
