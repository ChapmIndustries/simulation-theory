"""Behaviour at the real MC/LC byte boundary and exact NC settlement."""

from fractions import Fraction as F
from hashlib import sha256
from itertools import product

import pytest

from experiments import publication_cost as timing
from experiments import watcher_incentives as run
from simtheory import data_availability as da
from simtheory import em_spot as spot
from simtheory import replica_core as rr
from simtheory import sampled_challenge as lc
from simtheory.contracts import watcher_incentives as w
from simtheory.watcher_court import Contest


def example(bad=True, missing=False, bad_light=False):
    chain = rr.start("em", 16)
    old = spot.Tree(chain.world)
    checkpoint = lc.FullCheckpoint(chain.world)
    chain.advance()
    if bad:
        chain.world.bz[0][0] ^= 1
    new = spot.Tree(chain.world)
    child = spot.successor(checkpoint.tip, new)
    pub = da.Publication.from_state(child, chain.world)
    nonce = next(i.to_bytes(32, "little") for i in range(100)
                 if 0 not in spot.sample(child, 16, i.to_bytes(32, "little")))
    draws = iter((nonce, sha256(nonce).digest()))
    c = Contest(checkpoint, pub.offer.encode(), draw=lambda n: next(draws)[:n])
    sample, light, bulk = c.requests
    slab = pub.bulk(bulk, frozenset((0, 4)) if missing else frozenset())
    opening = lc.serve(old, new, child, sample)
    response = pub.light(light)
    ok = c.admit(opening, response + (b"!" if bad_light else b""), slab)
    if not ok:
        assert not c.admit(opening, response, pub.bulk(bulk))
        return c, None
    offer, image = c.claim()
    witness = checkpoint.dispute(da.decode(checkpoint.tip, offer).child.encode(), image)
    return c, witness


def test_pins():
    for mod in (timing, run):
        assert sha256(mod.PLAN.read_bytes()).hexdigest() == mod.PIN


def test_direct():
    chain = rr.start("em", 16)
    parent = spot.genesis(spot.Tree(chain.world))
    chain.advance()
    state = chain.world
    state.ey[2][4] = -(1 << 63)
    state.bz[15][3] = (1 << 63)-1
    child = spot.successor(parent, spot.Tree(state))
    slab = rr.snapshot(state)[32:]
    pub = da.Publication.from_state(child, state)
    assert pub.coded == slab+slab
    ref = da.Publication(child, slab)
    assert pub.layers == ref.layers and pub.offer.encode() == ref.offer.encode()
    assert da.pin(pub.offer, pub.bulk(da.bulk_query(pub.offer), frozenset(range(4)))) == rr.snapshot(state)
    assert pub.bulk(da.bulk_query(pub.offer), frozenset((1, 5))) == b""
    q = da.query(pub.offer, 4, bytes(32))
    assert da.check(pub.offer, q, pub.light(q, frozenset(range(4))))


def test_metadata_and_pin():
    chain = rr.start("em", 16)
    state = chain.world
    tip = spot.genesis(spot.Tree(state))
    state.bz[0][0] ^= 1
    pub = da.Publication.from_state(tip, state)
    with pytest.raises(ValueError):
        da.pin(pub.offer, pub.bulk(da.bulk_query(pub.offer)))
    state.tick += 1
    with pytest.raises(ValueError):
        da.Publication.from_state(tip, state)


def test_sample_law():
    assert w.miss(256, 1) == F(15, 16)
    assert w.miss(256, 2) == F(240*239, 256*255)
    assert w.miss(256, 241) == 0 and w.miss(256, 0) == 1


def test_prior_selection():
    assert w.posterior(F(1, 16), F(1, 2)) == F(1, 31)
    assert w.value(F(1, 16), F(1, 2), 0) == 10
    assert w.value(F(1, 16), F(1, 2), 1) == F(3069, 16*31)-2
    assert w.gross(0) == 372 and w.gross(1) == F(3069, 16)


def test_entry_boundary():
    u = F(1, 2)
    low, high = (w.threshold(u, j) for j in range(2))
    assert 0 < low < high < F(1, 16)
    assert w.entry(low, u) == (0, 0)
    assert w.entry(high, u) == (1, 0)
    assert w.entry(F(1, 16), u) == (1, 1)
    assert w.entry(F(1, 4096), u) == (0, 0)


def test_window():
    assert w.WINDOW == w.PREP + 5 == 6
    assert w.delivery(0) == 0
    assert w.delivery(1) == F(31, 32) and w.delivery(2) == F(1023, 1024)
    assert F(1, 2**(w.WINDOW-1-w.PREP)) > F(1, 32)


def test_race():
    assert w.first(0, 0, 1) is None
    assert w.first(16, 0, 1) == 0
    assert w.first(2, 1, 0) == 1
    assert w.first(17, 2, 1) == 0
    assert w.first(7, 1, 1) == 1
    assert w.first(4, 4, 0) == 0
    results = [w.first(a, b, o) for a, b, o in product(range(32), range(32), range(2))]
    assert [results.count(x) for x in (0, 1, None)] == [1023, 1023, 2]


def test_no_early_proof():
    c, proof = example()
    assert c.post(0, proof) == "ignored"
    assert c.status == "pending" and c.funds == w.Funds()


def test_last_slot():
    c, proof = example()
    for j in range(5):
        assert c.close() == "pending"
        assert c.slot == j+2
    assert c.post(1, proof) == "proved"
    assert c.funds == w.Funds(0, 0, (9, 393), 128)
    assert c.canonical.tip.height == 0 and c.close() == "proved"
    with pytest.raises(ValueError):
        c.claim()


def test_no_double_pay():
    c, proof = example()
    c.close()
    assert c.post(0, proof) == "proved"
    assert c.funds == w.Funds(0, 0, (393, 9), 128)
    assert c.post(0, proof) == c.post(1, proof) == "ignored"
    assert c.funds == w.Funds(0, 0, (393, 9), 128)


def test_after_window():
    c, proof = example()
    for _ in range(6):
        c.close()
    assert c.status == "rejected"
    assert c.post(1, proof) == "ignored"
    assert c.funds == w.Funds(0, 0, (9, 9), 512) and c.canonical.tip.height == 0


def test_false_then_valid():
    c, proof = example()
    c.close()
    assert c.post(0, proof[:-1]) == "false"
    assert c.funds == w.Funds(512, 0, (0, 9), 9)
    assert c.post(0, proof) == "ignored"
    assert c.post(1, proof) == "proved"
    assert c.funds == w.Funds(0, 0, (0, 393), 137)


def test_clean_under_attack():
    _, wrong = example()
    c, no_proof = example(False)
    assert no_proof is None
    c.close()
    assert c.post(0, wrong) == "false"
    assert c.post(1, b"") == "false"
    for _ in range(5):
        c.close()
    assert c.status == "finalized" and c.canonical.tip.height == 1
    assert c.funds == w.Funds(0, 512, (0, 0), 18)


@pytest.mark.parametrize("missing,bad_light", [(True, False), (False, True)])
def test_defective_service(missing, bad_light):
    c, _ = example(missing=missing, bad_light=bad_light)
    assert c.status == "unadmitted" and c.funds is None
    assert c.post(0, b"") == "ignored" and c.close() == "unadmitted"


def test_reject_bad_inputs():
    c, proof = example()
    c.close()
    for seat in (-1, 2, True, 0.0):
        with pytest.raises(ValueError):
            c.post(seat, proof)
    assert c.funds == w.Funds()
    with pytest.raises(ValueError):
        w.Funds().false(0).false(0)
    with pytest.raises(ValueError):
        w.Funds().proved(0).mature("finalized")
    with pytest.raises(ValueError):
        w.Funds().mature("waiting")
    with pytest.raises(ValueError):
        w.Funds(511)
    with pytest.raises(ValueError):
        w.posterior(F(1), F(0))
    with pytest.raises(ValueError):
        w.posterior(0.5, F(1))
    with pytest.raises(ValueError):
        w.first(32, 0, 0)
    with pytest.raises(ValueError):
        w.miss(256, True)


def test_band():
    assert run.band(5, F(0)) and not run.band(6, F(0))
    assert run.band(16384, F(1, 2))
    assert not run.band(16800, F(1, 2))
