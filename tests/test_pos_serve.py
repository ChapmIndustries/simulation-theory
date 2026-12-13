"""Accountable serving: signed responses, fraud proofs, signature canaries (simtheory.pos_serve)."""

import pytest

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_adaptive as A
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_serve as S

SEED = bytes(range(32))
W = H = 16
TILE = 8
HEIGHT = 4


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
    tick = N.Tick(ph, store.root, W, H, store, SEED, t, TILE, beacon_round=10,
                  commit_deadline=9, open_deadline=12, k=8, d_ppm=1_000_000)
    key = S.SourceKey(b"test-key", HEIGHT)
    reg = S.Registry()
    reg.register("src", key)
    job = tick.job(0)
    return parent, store, tick, key, reg, job, N.halo(job.cells, W, H)


def change(r: S.Response, **kw) -> S.Response:
    d = {f: getattr(r, f) for f in ("source", "worker", "tick", "region", "parent_root", "cells", "values",
                                    "proof", "sig")}
    d.update(kw)
    return S.Response(**d)


def test_signature_accepts_only_the_signed_message_under_the_registered_root():
    key = S.SourceKey(b"k", 3)
    msg = L.H(b"x-test", b"hello")
    for index in (0, 5, 7):
        sig = key.sign(msg, index)
        cost = P.Cost()
        assert S.verify_signature(key.root, key.n, msg, sig, cost)
        assert cost.hashes == 256 + 1 + 3 + 1
        assert not S.verify_signature(key.root, key.n, L.H(b"x-test", b"other"), sig)
        assert not S.verify_signature(S.SourceKey(b"k2", 3).root, key.n, msg, sig)
        assert not S.verify_signature(key.root, key.n, msg,
                                      S.Signature((index + 1) % 8, sig.reveal, sig.other, sig.path))
        assert not S.verify_signature(key.root, key.n, msg,
                                      S.Signature(index, sig.reveal, sig.other, sig.path[:-1]))
        assert not S.verify_signature(key.root, key.n, msg,
                                      S.Signature(index, sig.reveal, sig.other, (*sig.path, sig.path[0])))
        assert not S.verify_signature(key.root, key.n, msg,
                                      S.Signature(index, sig.reveal[:-1], sig.other, sig.path))
        assert not S.verify_signature(key.root, key.n, msg,
                                      S.Signature(8, sig.reveal, sig.other, sig.path))
        for b in (0, 100, 255):
            rev = list(sig.reveal)
            rev[b] = bytes(32)
            assert not S.verify_signature(key.root, key.n, msg,
                                          S.Signature(index, tuple(rev), sig.other, sig.path))
            oth = list(sig.other)
            oth[b] = bytes(32)
            assert not S.verify_signature(key.root, key.n, msg,
                                          S.Signature(index, sig.reveal, tuple(oth), sig.path))


def test_one_signature_does_not_sign_another_message():
    """A forger holding one signature knows one secret per bit; any other message needs at least
    one secret it has not seen."""
    key = S.SourceKey(b"k", 1)
    m1, m2 = L.H(b"x-test", b"a"), L.H(b"x-test", b"b")
    sig = key.sign(m1, 0)
    assert not S.verify_signature(key.root, key.n, m2, sig)
    with pytest.raises(ValueError):
        key.sign(b"short", 1)
    with pytest.raises(ValueError):
        key.sign(m1, 2)


def test_all_four_workers_commit_the_honest_root_from_an_honest_signed_source(env):
    _, store, _, key, reg, job, _ = env
    honest = N.Worker("h").compute(job, store).root
    costs = {}
    for cs in (True, False):
        for v in (True, False):
            c = S.SignedWorker("w", reg, cs, v).compute(job, S.SignedStore("src", store, key))
            assert c.root == honest
            costs[cs, v] = E.work_cost(c.cost)
    sig_cost = 2 + 256 + 1 + HEIGHT + 1
    assert costs[True, True] - costs[False, True] == sig_cost
    assert costs[True, False] - costs[False, False] == sig_cost


def test_signed_lie_is_a_fraud_proof_and_unsigned_lie_is_refused(env):
    parent, _store, _, key, reg, job, need = env
    lying = N.LyingStore(parent, need[3])
    ref = S.SignedWorker("w", reg)
    c = ref.compute(job, S.SignedStore("src", lying, key))
    assert c.root is None and ref.flag == "bad-content"
    assert S.judge(reg, job, ref.receipt) == "lie"
    fooled = S.SignedWorker("w", reg, verify=False)
    c = fooled.compute(job, S.SignedStore("src", lying, key))
    assert c.root is not None and S.judge(reg, job, fooled.receipt) == "lie"
    for st in (S.UnsignedStore("src", lying, key),
               S.SignedStore("src", lying, S.SourceKey(b"not-registered", HEIGHT)),
               S.SignedStore("nobody", lying, key)):
        w = S.SignedWorker("w", reg, verify=False)
        c = w.compute(job, st)
        assert c.root is None and w.flag == "bad-signature"
        assert S.judge(reg, job, w.receipt) == "unsigned"


def test_honest_source_cannot_be_framed(env):
    _, store, tick, key, reg, job, need = env
    reg.register("other", S.SourceKey(b"other", 1))
    src = S.SignedStore("src", store, key)
    r = src.serve(job, need)
    assert S.judge(reg, job, r) == "honest"
    job1 = tick.job(1)
    r1 = src.serve(job1, N.halo(job1.cells, W, H))
    vals = list(r.values)
    vals[0] ^= 1
    proof = list(r.proof)
    proof[0] = bytes(32)
    forged = [change(r, values=tuple(vals)), change(r, proof=tuple(proof)), change(r1, region=0),
              change(r, source="other"), change(r, tick=r.tick + 1), change(r, parent_root=bytes(32)),
              change(r, cells=r.cells[::-1]), change(r, sig=None), change(r, worker="thief"),
              change(r, cells=r.cells[:-1], values=r.values[:-1])]
    for f in forged:
        assert S.judge(reg, job, f) == "unsigned"
    assert S.judge(reg, job, "not a response") == "unsigned"


def test_claim_moves_the_cost_to_the_liar_and_keeps_the_books(env):
    parent, store, _, key, reg, job, need = env
    params = E.Params(reward=100, dup_reward=0, bond=500)
    books = E.Books()
    for who in ("src", "w"):
        books.mint(who, 10_000)
    books.post_bond("src", 800)
    lie = S.SignedStore("src", N.LyingStore(parent, need[0]), key).serve(job, need, "w")
    truth = S.SignedStore("src", store, key).serve(job, need, "w")
    books.mint("thief", 0)
    stolen = S.settle_claim(books, params, reg, job, "thief", lie, 0)     # evidence seen by a third party
    assert not stolen.accepted and stolen.verdict == "not-the-addressee" and books.bond["src"] == 800
    relabelled = change(lie, worker="thief")
    assert not S.settle_claim(books, params, reg, job, "thief", relabelled, 0).accepted
    assert not S.settle_claim(books, params, reg, job, "w", truth, 500).accepted
    assert not S.settle_claim(books, params, reg, job, "w", None, 500).accepted
    assert books.bond["src"] == 800
    cl = S.settle_claim(books, params, reg, job, "w", lie, 500)
    assert cl.accepted and (cl.repaid, cl.bounty, cl.burned) == (500, 0, 300)
    assert books.bond["src"] == 0 and books.balance["w"] == 10_500 and books.burned == 300
    assert not S.settle_claim(books, params, reg, job, "w", lie, 500).accepted   # one bond, one claim
    books.post_bond("src", 300)
    cl = S.settle_claim(books, params, reg, job, "w", lie, 500)
    assert (cl.repaid, cl.burned) == (300, 0)                                    # capped by the bond
    books.post_bond("src", 800)
    cl = S.settle_claim(books, params, reg, job, "w", lie, 0)                    # a refusing worker
    assert (cl.repaid, cl.bounty, cl.burned) == (0, 400, 400)
    books.check()


def _books(params, source_bond):
    books = E.Books()
    for who, bond in (("w", params.bond), ("dup", params.bond), ("src", source_bond)):
        books.mint(who, 10 ** 9)
        books.post_bond(who, bond)
    return books


def test_fooled_worker_is_repaid_and_verifying_worker_is_paid_a_bounty(env):
    parent, _, tick, key, reg, job, need = env
    params = E.Params(reward=6000, dup_reward=6000, bond=20_000)
    liar = S.SignedStore("src", N.LyingStore(parent, need[0]), key)
    # d_ppm = 100%: the honest duplicate always catches the wrong region
    books = _books(params, 26_000)
    w = S.Served(S.SignedWorker("w", reg, verify=False), liar)
    before = books.worth("w")
    o = S.play_signed_tick(books, params, reg, tick, w, b"beacon", [N.Worker("dup")])
    assert o.settlement.slashed == 20_000 and o.claim.accepted and o.claim.repaid == 20_000
    assert books.bond["src"] == 0
    assert books.worth("w") - before == -E.work_cost(tick.commits[0].cost)
    books.check()


def test_verifying_worker_refuses_and_collects(env):
    parent, _, tick, key, reg, job, need = env
    params = E.Params(reward=6000, dup_reward=6000, bond=20_000)
    liar = S.SignedStore("src", N.LyingStore(parent, need[0]), key)
    books = _books(params, 26_000)
    w = S.Served(S.SignedWorker("w", reg), liar)
    o = S.play_signed_tick(books, params, reg, tick, w, b"beacon", [N.Worker("dup")])
    assert w.tree is None and o.settlement.slashed == 0
    assert o.claim.accepted and o.claim.bounty == 13_000 and books.bond["src"] == 0
    books.check()


def test_signature_canary_pays_the_checker_and_slashes_the_skipper(env):
    _, store, tick, key, reg, _job, _ = env
    params = E.Params(reward=6000, dup_reward=6000, bond=20_000, canary_reward=5000)
    honest = S.SignedStore("src", store, key)
    canary = S.CanarySigner("src", store, key, b"salt")
    books = _books(params, 26_000)
    ref = S.Served(S.SignedWorker("w", reg), honest)
    o = S.play_signed_tick(books, params, reg, tick, ref, b"beacon", [N.Worker("dup")], canary=canary)
    assert o.canary_reported and not o.skipped_check
    assert o.settlement.paid == 6000 and books.bond["src"] == 26_000


def test_signature_canary_slashes_a_worker_that_verified_the_data_only(env):
    _, store, tick, key, reg, job, _ = env
    params = E.Params(reward=6000, dup_reward=6000, bond=20_000, canary_reward=5000)
    canary = S.CanarySigner("src", store, key, b"salt")
    books = _books(params, 26_000)
    skip = S.Served(S.SignedWorker("w", reg, check_sig=False), S.SignedStore("src", store, key))
    o = S.play_signed_tick(books, params, reg, tick, skip, b"beacon", [N.Worker("dup")], canary=canary)
    assert o.skipped_check and o.settlement.slashed == 20_000 and not o.claim.accepted
    assert skip.tree is not None and skip.tree.root == A.EfficientWorker("e").compute(job, store).root
    assert books.bond["src"] == 26_000    # a canary is not a lie
    books.check()


def test_two_messages_under_one_key_are_equivocation(env):
    parent, store, _, key, reg, job, need = env
    a = S.SignedStore("src", store, key).unsigned(job, need)
    b = S.SignedStore("src", N.LyingStore(parent, need[0]), key).unsigned(job, need)
    sa = change(a, sig=key.sign(change(a, sig=S.Signature(2, (), (), ())).message(), 2))
    sb = change(b, sig=key.sign(change(b, sig=S.Signature(2, (), (), ())).message(), 2))
    sc = change(b, sig=key.sign(change(b, sig=S.Signature(3, (), (), ())).message(), 3))
    assert S.equivocated(reg, sa, sb)
    assert not S.equivocated(reg, sa, sa) and not S.equivocated(reg, sa, sc)
    params = E.Params(reward=100, dup_reward=0, bond=0)
    books = E.Books()
    books.mint("src", 1000)
    books.post_bond("src", 800)
    assert not S.settle_equivocation(books, params, reg, "anyone", sa, sc).accepted
    cl = S.settle_equivocation(books, params, reg, "anyone", sa, sb)
    assert cl.accepted and (cl.bounty, cl.burned) == (400, 400) and books.bond["src"] == 0
    assert not S.settle_equivocation(books, params, reg, "anyone", sa, sb).accepted
    books.check()
