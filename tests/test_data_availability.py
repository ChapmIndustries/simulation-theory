"""MC protocol examples, adversarial byte boundaries, custody and LC integration."""

import hashlib
import struct
from dataclasses import replace
from fractions import Fraction
from math import comb

import pytest

from experiments import data_availability as run
from simtheory import data_availability as da
from simtheory import em_spot as spot
from simtheory import replica_core as rc
from simtheory import sampled_challenge as lc


def flip(x, i=0):
    y = bytearray(x)
    y[i] ^= 1
    return bytes(y)


def rejects(f, *args):
    try:
        f(*args)
    except (ValueError, KeyError, RuntimeError):
        return True
    return False


def setup(width=3, side=16):
    chain = rc.start("em", side)
    initial = chain.world
    before = spot.Tree(initial)
    gate = lc.FullCheckpoint(initial)
    window = da.Window(gate, width, 1, 2, draw=bytes)
    block = chain.advance()
    return window, gate, before, chain.world, block


def publish(parent, state):
    after = spot.Tree(state)
    tip = spot.successor(parent, after)
    return after, da.Publication(tip, rc.snapshot(state)[32:])


def prepare(w, before, after, pub, missing=frozenset()):
    req, light, bulk = w.begin(pub.offer.encode())
    return (lc.serve(before, after, pub.offer.child, req),
            pub.light(light, missing), pub.bulk(bulk, missing))


def proposal(width=3):
    w, gate, old, state, block = setup(width)
    new, pub = publish(w.head, state)
    return w, gate, old, state, block, new, pub


def bad_fork(parent, state):
    for i in range(3):
        bad = state.copy()
        bad.bz[0][i] ^= 1
        after, pub = publish(parent, bad)
        if i not in spot.sample(pub.offer.child, 1, bytes(32)):
            return bad, after, pub
    raise AssertionError("no fixed miss among fixtures")


def test_unseen_erasure_blocks_valid_transition():
    w, gate, old, state, _, new, pub = proposal()
    tip = pub.offer.child
    lc_req, q, b = w.begin(pub.offer.encode())
    picks = da.sample(pub.offer, q)
    i = next(x for x in range(pub.offer.count) if x not in picks)
    gone = frozenset((i, i+pub.offer.count))
    light = pub.light(q, gone)
    assert da.check(pub.offer, q, light)
    assert gate.adjudicate(tip) is not None
    proof = lc.serve(old, new, tip, lc_req)
    assert spot.verify(gate.tip, tip, spot.sample(tip, 1, bytes(32)), proof)
    assert pub.bulk(b, gone) == b""
    assert not w.answer(proof, light, pub.bulk(b, gone))
    assert not w.answer(proof, light, rc.snapshot(state)[32:])
    assert all(w.close() == "waiting" for _ in range(6))
    assert w.canonical is gate and not w.pending and rejects(w.fetch, tip)


def test_backup_preserves_all_bytes_and_deadline():
    w, gate, old, state, block, new, pub = proposal()
    tip = pub.offer.child
    gone = frozenset(range(pub.offer.count))
    args = prepare(w, old, new, pub, gone)
    assert args[1][:1] == b"\x01"
    assert w.answer(*args) and w.pending == (lc.Pending(tip, 3),)
    for _ in range(2):
        assert w.fetch(tip) == (pub.offer.encode(), rc.snapshot(state))
        assert w.close() == "waiting" and w.canonical is gate
    wire, image = w.fetch(tip)
    assert gate.dispute(da.decode(gate.tip, wire).child.encode(), image) is None
    assert w.close() == "finalized"
    assert w.canonical.tip == tip and w.canonical.flat == block
    assert rejects(w.fetch, tip) and not w.pending


def test_mixed_copies_and_either_failure():
    *_, pub = proposal()
    offer = pub.offer
    q = da.query(offer, 4, bytes(32))
    assert da.sample(offer, q) == (0, 1, 2, 3)
    assert pub.coded[:10240] == pub.coded[10240:] and len(pub.coded) == 20480
    gone = frozenset((0, 2, 5, 7))
    answer = pub.light(q, gone)
    assert da.check(offer, q, answer)
    assert len(answer) == 4 * (1 + 2560 + 3*32)
    assert pub.bulk(da.bulk_query(offer), gone) == pub.coded[:10240]
    for i in range(4):
        both = frozenset((i, 4+i))
        assert pub.light(q, both) == b""
        assert not da.check(offer, q, b"")
        assert pub.bulk(da.bulk_query(offer), both) == b""


def test_challenged_erasure_even_with_bulk_copy():
    w, gate, old, _, _, new, pub = proposal()
    proof, _, slab = prepare(w, old, new, pub)
    assert not w.answer(proof, b"", slab)
    assert not w.pending and w.canonical is gate


def test_bad_light_path_cannot_be_retried():
    w, gate, old, _, _, new, pub = proposal()
    proof, light, slab = prepare(w, old, new, pub)
    assert not w.answer(proof, flip(light, -1), slab)
    assert not w.answer(proof, light, slab)
    assert rejects(w.begin, pub.offer.encode())
    assert not w.pending and w.head == gate.tip


def test_unbound_and_malformed_queries():
    *_, pub = proposal()
    offer = pub.offer
    request = da.query(offer, 2, bytes(32))
    other = replace(offer, root=flip(offer.root))
    for q in (0, -1, 5, True, 1.0):
        assert rejects(da.query, offer, q, bytes(32))
    for seed in (b"", bytes(31), bytes(33), bytearray(32)):
        assert rejects(da.query, offer, 2, seed)
    for malformed in (request[1:], request+b"x", flip(request), flip(request, 4),
                      da.query(other, 2, bytes(32)), bytearray(request)):
        assert rejects(pub.light, malformed)
        assert not da.check(offer, malformed, pub.light(request))
    assert rejects(pub.bulk, da.bulk_query(other))
    assert rejects(pub.bulk, bytearray(da.bulk_query(offer)))


def test_bad_header_spends_slot_before_draw():
    w, gate, old, _, _, new, pub = proposal()
    wire = pub.offer.encode()
    for x in (wire[1:], wire+b"x", flip(wire), flip(wire, 25), bytearray(wire)):
        assert rejects(w.begin, x)
        assert rejects(w.begin, wire)
        assert w.close() == "waiting"
    calls = []
    w = da.Window(gate, 1, 1, 2, draw=lambda n: calls.append(n) or bytes([len(calls)])*n)
    assert rejects(w.begin, flip(wire)) and not calls
    w.close()
    args = prepare(w, old, new, pub)
    assert calls == [32, 32]
    assert w.answer(*args) and w.close() == "finalized"


def test_packet_tampering_and_wrong_position():
    *_, pub = proposal()
    offer = pub.offer
    req = da.query(offer, 2, bytes(32))
    good = pub.light(req)
    stride = len(good)//2
    assert da.check(offer, req, good)
    for x in (good[:-1], good+b"x", bytearray(good), flip(good), flip(good, 1),
              flip(good, -1), bytes([2])+good[1:], good[stride:]+good[:stride], good[:stride]*2):
        assert not da.check(offer, req, x)
    assert not da.check(replace(offer, root=flip(offer.root)), req, good)


def test_publication_inconsistent_with_child():
    w, gate, old, state, _, new, pub = proposal()
    slab = rc.snapshot(state)[32:]
    # Perfectly valid repetition tree and paths for a different EM image.
    liar = da.Publication(pub.offer.child, flip(slab, 37))
    proof, light, wrong = prepare(w, old, new, liar)
    assert da.check(liar.offer, da.query(liar.offer, 2, bytes(32)), light)
    assert not w.answer(proof, light, wrong)
    assert w.head == gate.tip and not w.pending


def test_codeword_and_lc_roots_both_required():
    *_, pub = proposal()
    offer = pub.offer
    slab = pub.bulk(da.bulk_query(offer))
    for x in (bytearray(slab), b"", slab[:-1], slab+b"x", flip(slab)):
        assert rejects(da.pin, offer, x)
    assert rejects(da.pin, replace(offer, root=flip(offer.root)), slab)
    assert rejects(da.pin, replace(offer, child=replace(offer.child, parent=bytes(32))), slab)
    # A root over nonidentical halves cannot be pinned from the correct first half.
    uneven = da._layers(offer.child, slab+flip(slab))[-1][0]
    assert rejects(da.pin, replace(offer, root=uneven), slab)
    # The state domain is checked even for a freshly committed extension.
    invalid = bytearray(slab)
    struct.pack_into("<q", invalid, 3*16*16*8, -1)
    malformed = da.Publication(offer.child, bytes(invalid))
    assert rejects(da.pin, malformed.offer, bytes(invalid))


def test_failed_lc_sample_clears_custody():
    w, gate, old, _, _, new, pub = proposal(1)
    proof, response, slab = prepare(w, old, new, pub)
    assert not w.answer(flip(proof), response, slab)
    assert rejects(w.fetch, pub.offer.child)
    assert w.close() == "waiting" and w.canonical is gate


def test_valid_data_wrong_physics_rejected_at_maturity():
    w, gate, old, state, _ = setup(2)
    bad, fork, pub = bad_fork(gate.tip, state)
    assert w.answer(*prepare(w, old, fork, pub))
    assert w.close() == "waiting"
    tree, descendant = publish(w.head, bad.step())
    assert w.answer(*prepare(w, fork, tree, descendant))
    assert len(w.pending) == 2
    assert w.close() == "rejected" and w.canonical is gate and not w.pending
    assert rejects(w.fetch, pub.offer.child) and rejects(w.fetch, descendant.offer.child)


def test_watcher_can_post_at_deadline_and_preserve_prefix():
    w, gate, old, state, block, new, pub = proposal(3)
    assert w.answer(*prepare(w, old, new, pub))
    first = w.head
    assert w.close() == "waiting"
    bad, fork, liar = bad_fork(first, state.step())
    assert w.answer(*prepare(w, new, fork, liar))
    second = w.head
    assert w.close() == "waiting"
    tree, desc = publish(second, bad.step())
    assert w.answer(*prepare(w, fork, tree, desc))
    third = w.head
    watcher = lc.FullCheckpoint(rc.start("em", 16).world)
    first_header, image = w.fetch(first)
    assert watcher.dispute(da.decode(watcher.tip, first_header).child.encode(), image) is None
    watcher = watcher.adjudicate(first)
    header, image = w.fetch(second)
    evidence = watcher.dispute(da.decode(first, header).child.encode(), image)
    assert evidence and w.post(flip(evidence)) == 0 and len(w.pending) == 3
    assert w.post(evidence) == 2
    assert rejects(w.fetch, second) and rejects(w.fetch, third)
    assert w.pending == (lc.Pending(first, 3),) and w.fetch(first)[1] == rc.snapshot(state)
    assert w.canonical is gate and w.post(evidence) == 0
    assert w.close() == "finalized" and w.canonical.flat == block


def test_last_chance_removes_outstanding_child():
    w, gate, old, state, _ = setup(2)
    bad, fork, pub = bad_fork(gate.tip, state)
    assert w.answer(*prepare(w, old, fork, pub))
    assert w.close() == "waiting"
    tip = w.head
    tree, desc = publish(tip, bad.step())
    args = prepare(w, fork, tree, desc)
    _, image = w.fetch(tip)
    proof = gate.dispute(tip.encode(), image)
    assert w.post(proof) == 1 and not w.answer(*args)
    assert rejects(w.fetch, tip) and rejects(w.fetch, desc.offer.child)
    assert w.close() == "waiting" and w.canonical is gate


def test_no_answer_or_late_data():
    w, gate, old, _, _, new, pub = proposal(1)
    args = prepare(w, old, new, pub)
    assert w.close() == "waiting" and not w.answer(*args) and w.canonical is gate
    assert w.answer(*prepare(w, old, new, pub)) and w.close() == "finalized"


def test_loss_of_local_custody_stops_promotion():
    w, gate, old, _, _, new, pub = proposal(1)
    assert w.answer(*prepare(w, old, new, pub))
    del w._held[w.head]  # simulate local storage failure after receipt
    assert rejects(w.close) and w.canonical is gate


def test_successive_publications_keep_each_snapshot():
    w, _, old, state, _ = setup(2)
    for _ in range(5):
        new, pub = publish(w.head, state)
        assert w.answer(*prepare(w, old, new, pub))
        assert w.close() == ("waiting" if state.tick == 1 else "finalized")
        assert w.fetch(pub.offer.child)[1] == rc.snapshot(state)
        old, state = new, state.step()
    assert w.close() == "finalized" and w.canonical.tip.height == 5


def test_independent_repetition_tree():
    w, _, old, state, _, new, pub = proposal()
    def h(domain, x):
        return hashlib.blake2b(x, person=domain, digest_size=32).digest()
    raw = rc.snapshot(state)[32:]*2
    child_hash = h(b"jc-em-block", pub.offer.child.encode())
    leaves = [h(b"mc-leaf", child_hash + struct.pack("<I", j) + raw[2560*j:2560*(j+1)])
              for j in range(8)]
    assert leaves[0] != leaves[4]
    while len(leaves) > 1:
        leaves = [h(b"mc-node", a+b) for a, b in zip(leaves[::2], leaves[1::2], strict=True)]
    assert pub.offer.root == leaves[0]
    assert w.answer(*prepare(w, old, new, pub))


@pytest.mark.parametrize("side", spot.TREE_SIDES)
def test_independent_da_sampling(side):
    offer = da.Offer(spot.Tip(side, 1, bytes(32), b"r"*32), b"x"*32)
    n = side**2//64
    q = min(64, n)
    req = da.query(offer, q, bytes(range(32)))
    picks = []
    for j in range(100):
        block = hashlib.blake2b(req + struct.pack("<Q", j), person=b"mc-pick", digest_size=32).digest()
        for (i,) in struct.iter_unpack("<I", block):
            if i % n not in picks:
                picks.append(i % n)
        if len(picks) >= q:
            break
    assert da.sample(offer, req) == tuple(sorted(picks[:q]))


def test_registration_and_integer_cutoffs(tmp_path, monkeypatch):
    run.check_plan()
    monkeypatch.setattr(run, "PLAN", tmp_path/"absent.md")
    run.PLAN.write_bytes(b"altered")
    assert rejects(run.check_plan)
    for p in map(Fraction, ("0", "1/840", "1/3", "839/840", "1")):
        for n in (1, 7, 16):
            cdf = [sum(comb(n, i)*p**i*(1-p)**(n-i) for i in range(j+1)) for j in range(n+1)]
            expected = tuple(next(j for j, x in enumerate(cdf) if x >= Fraction(k, 840)) for k in (1, 839))
            assert run.interval(n, p) == expected
