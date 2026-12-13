"""Serving fees in escrow (pos_wire.EscrowCourt) and the charge for a missed commitment (pos_econ)."""

# ruff: noqa: F811

import os
import subprocess
import sys

import pytest
from test_pos_wire import H, SEED, W, env, lying_store, world  # noqa: F401  (fixtures)

from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_serve as S
from simtheory import pos_wire as Wr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def court_with(reg, window=2):
    books, params = E.Books(), E.Params(reward=6000, dup_reward=6000, bond=20_000)
    books.mint("src", 10 ** 6)
    books.mint("w", 10 ** 6)
    books.post_bond("src", 200_000)
    return books, Wr.EscrowCourt(books, params, reg, window)


def test_fee_is_held_for_the_window_and_then_reaches_the_source(env):
    *_, reg, job, _ = env
    books, court = court_with(reg)
    t = job.tick
    court.close_expired(t)
    court.hold_fee(t, "src", "w", 3200)
    assert books.balance["w"] == 10 ** 6 - 3200 and books.balance["src"] == 800_000
    assert books.balance[Wr.ESCROW] == 3200 and court.holding("src") == 3200
    court.close_expired(t + 2)                                   # still inside the window
    assert books.balance["src"] == 800_000
    court.close_expired(t + 3)
    assert books.balance["src"] == 803_200 and books.balance[Wr.ESCROW] == 0
    assert court.log == [("released", t, "src", 3200)] and court.holding("src") == 0
    books.check()


def test_hold_fee_refuses_what_the_payer_cannot_fund(env):
    *_, reg, job, _ = env
    books, court = court_with(reg)
    for amount in (0, -5, 10 ** 6 + 1):
        with pytest.raises(S.CourtError):
            court.hold_fee(job.tick, "src", "w", amount)
    assert Wr.ESCROW not in books.balance or books.balance[Wr.ESCROW] == 0


def test_an_accepted_claim_burns_the_fees_still_in_escrow_and_only_those(env):
    parent, store, _, key, reg, job, need = env
    books, court = court_with(reg, window=2)
    books.mint("src2", 10 ** 6)
    jobs = [N.Job(0, job.cells, W, H, job.parent_root, job.n_parent, SEED, job.tick + i) for i in range(5)]
    t = job.tick
    for i in range(4):
        court.close_expired(t + i)
        court.assign(jobs[i], "w", "src", 26_000)
        if i < 3:
            court.hold_fee(t + i, "src", "w", 3200)
    court.hold_fee(t + 3, "src2", "w", 1000)                     # another source's fee is not touched
    # at tick t + 3 the fee of tick t has been released; those of t + 1 and t + 2 are held
    assert books.balance["src"] == 800_000 + 3200 and court.holding("src") == 6400
    lie = Wr.encode_response(S.SignedStore("src", lying_store(parent, job, store), key).serve(jobs[3], need, "w"))
    court.record_loss(jobs[3], "w", 20_000)
    burned = books.burned
    c = court.claim_at(t + 3, jobs[3], "w", lie)
    assert c.accepted and c.repaid == 20_000 and c.forfeited == 6400
    assert books.burned == burned + 6000 + 6400 and court.holding("src") == 0
    assert court.holding("src2") == 1000 and court.forfeited == {"src": 6400}
    assert sorted(court.log) == [("forfeited", t + 1, "src", 3200), ("forfeited", t + 2, "src", 3200),
                                 ("released", t, "src", 3200)]
    court.close_expired(t + 10)
    assert books.balance["src"] == 803_200 and books.balance["src2"] == 10 ** 6 + 1000
    books.check()


def test_a_rejected_claim_burns_nothing(env):
    _, store, _, key, reg, job, need = env
    books, court = court_with(reg)
    court.close_expired(job.tick)
    court.assign(job, "w", "src", 26_000)
    court.hold_fee(job.tick, "src", "w", 3200)
    true = Wr.encode_response(S.SignedStore("src", store, key).serve(job, need, "w"))
    for raw in (true, true[:-1], None):
        c = court.claim_at(job.tick, job, "w", raw)
        assert not c.accepted and c.forfeited == 0
    assert court.holding("src") == 3200 and books.burned == 0


def test_equivocation_burns_the_fees_in_escrow(env):
    parent, store, _, key, reg, job, need = env
    books, court = court_with(reg)
    court.hold_fee(job.tick, "src", "w", 3200)
    a = S.SignedStore("src", store, key).serve(job, need, "w")
    b = S._with_sig(S.SignedStore("src", lying_store(parent, job, store), key).unsigned(job, need, "w"), None)
    b = S._with_index(b, a.sig.index)
    b = S._with_sig(b, key.sign(b.message(), index=a.sig.index, reuse=True))
    c = court.equivocation("w", a, b)
    assert c.accepted and c.forfeited == 3200 and court.holding("src") == 0
    books.check()


class Silent(N.Worker):
    def compute(self, job, store, known=None, known_root=None):
        return N.Commitment(job.region, self.wid, None, None, P.Cost())


class Mute(N.Worker):
    def openings(self, indices):
        return None


def settle(env, worker, miss):
    _, _, new_tick, *_ = env
    books = E.Books()
    params = E.Params(reward=6000, dup_reward=6000, bond=20_000, miss_charge=miss)
    for who in ("w", "dup"):
        books.mint(who, 10 ** 6)
        books.post_bond(who, 20_000)
    s = E.play_tick(books, params, new_tick(), {0: worker}, b"beacon", {0: [N.Worker("dup")]})[0]
    books.check()
    return books, s


def test_missed_commitment_costs_the_charge_when_one_is_set_and_the_bond_otherwise(env):
    books, s = settle(env, Silent("w"), None)
    assert (s.reason, s.slashed, books.bond["w"]) == ("caught", 20_000, 0)
    books, s = settle(env, Silent("w"), 6000)
    assert (s.reason, s.slashed, s.paid, books.bond["w"]) == ("missed", 6000, 0, 14_000)
    assert books.balance[E.REPAIRERS] == 6000 and books.burned == 0
    books, s = settle(env, Silent("w"), 50_000)                  # never more than the bond
    assert (s.reason, s.slashed, books.bond["w"]) == ("missed", 20_000, 0)
    books, s = settle(env, Silent("w"), 0)
    assert (s.reason, s.slashed, books.bond["w"]) == ("missed", 0, 20_000)


def test_withholding_after_the_beacon_still_costs_the_whole_bond(env):
    books, s = settle(env, Mute("w"), 6000)
    assert (s.reason, s.slashed, books.bond["w"]) == ("caught", 20_000, 0)
    books, s = settle(env, N.Worker("w"), 6000)
    assert (s.reason, s.slashed, s.paid) == ("", 0, 6000)


def test_negative_miss_charge_is_refused():
    with pytest.raises(E.BooksError):
        E.Params(reward=1, dup_reward=1, bond=1, miss_charge=-1)


def test_escrow_smoke_run():
    out = subprocess.run([sys.executable, os.path.join(ROOT, "experiments", "pos_escrow.py"), "--smoke"],
                         capture_output=True, text=True, timeout=300,
                         env={**os.environ, "PYTHONPATH": os.path.join(ROOT, "src")})
    assert out.returncode == 0, out.stderr[-2000:]
    text = out.stdout
    assert "Fees released 12 of 12; burned 0. pass." in text
    assert "| E2 | escrow | 26000 |" in text and "| 0 / 0 |" in text
    assert "differences 0 of 12" in text
    assert "worker's books [-6000]" in text and "worker per lie [7000]" in text
