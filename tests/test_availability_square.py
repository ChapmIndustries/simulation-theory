"""Independent scalar oracle and erasure geometry for the square codec."""

from dataclasses import replace
from hashlib import shake_256
from itertools import combinations, permutations

import pytest

from experiments import availability_square as run
from simtheory import data_availability as mc
from simtheory import em_spot as spot
from simtheory import replica_core as rc
from simtheory import sampled_challenge as lc
from simtheory import square_proofs as sq
from simtheory.contracts import availability_square as od


def _lagrange_row(k, x):
    weights = []
    for i in range(k):
        w = 1
        for j in range(k):
            if j != i:
                w = w * (x - j) * pow(i - j, -1, 65537) % 65537
        weights.append(w)
    return weights


@pytest.mark.parametrize("k", [2, 4, 8])
def test_direct_bivariate_evaluation(k):
    slab = shake_256(b"OD scalar oracle").digest(2560 * k * k)
    square = od.encode(slab, k)
    assert len(square) == (2 * k) ** 2
    assert all(len(share) == 3840 for share in square)
    basis = [_lagrange_row(k, x) for x in range(2 * k)]
    for lane in (0, 1, 639, 640, 1279):
        data = [int.from_bytes(slab[p:p + 2], "little")
                for p in range(2 * lane, len(slab), 2560)]
        for r, wr in enumerate(basis):
            for c, wc in enumerate(basis):
                y = sum(wr[i] * wc[j] * data[i * k + j]
                        for i in range(k) for j in range(k)) % 65537
                assert square[2 * k * r + c][3 * lane:3 * lane + 3] == y.to_bytes(3, "little")


def test_full_field_parity_and_source_range():
    slab = b"".join(x.to_bytes(2, "little") * 1280 for x in (1, 0, 65535, 0))
    square = od.encode(slab, 2)
    # At x=2 the first row extrapolates to -1. Its parity must survive decoding.
    assert square[2] == b"\x00\x00\x01" * 1280
    kept = tuple(v if i in (2, 3, 14, 15) else None for i, v in enumerate(square))
    assert od.recover(kept, 2) == slab
    for bad in (65536, 65537):
        # The first constant is a valid field codeword outside the source
        # alphabet. The second must never silently reduce to zero.
        with pytest.raises(ValueError):
            od.recover((bad.to_bytes(3, "little") * 1280,) * 16, 2)
    with pytest.raises(ValueError):
        od.recover((*square[:-1], bytes(3840)), 2)


def test_eight_erasure_orbits():
    # All C(16,8) masks, one numerical decode per row/column permutation
    # orbit. Permutations preserve the peeling schedule up to relabelling.
    slab = shake_256(b"OD distance").digest(4 * 2560)
    square = od.encode(slab, 2)
    relabel = list(permutations(range(4)))
    covered = set()
    for mask in combinations(range(16), 8):
        if mask in covered:
            continue
        received = tuple(None if i in mask else v for i, v in enumerate(square))
        assert od.recover(received, 2) == slab
        for rows in relabel:
            for cols in relabel:
                covered.add(tuple(sorted(4 * rows[i // 4] + cols[i % 4] for i in mask)))
    assert len(covered) == 12870


def test_peeling_boundary():
    slab = shake_256(b"OD rectangle").digest(4 * 2560)
    square = od.encode(slab, 2)
    # Erase a 3x3 rectangle, then restore one of its corners.
    received = tuple(v if i // 4 == 3 or i % 4 == 3 else None for i, v in enumerate(square))
    with pytest.raises(ValueError):
        od.recover(received, 2)
    assert od.recover((square[0], *received[1:]), 2) == slab
    # The four bilinear equations at (0,0),(1,1),(2,3),(3,2) have
    # determinant ±7. A unique global solution need not be peelable.
    isolated = tuple(v if i in (0, 5, 11, 14) else None for i, v in enumerate(square))
    with pytest.raises(ValueError):
        od.recover(isolated, 2)


def _flip(data, offset=0):
    changed = bytearray(data)
    changed[offset] ^= 1
    return bytes(changed)


def _variant(pub, idx, word):
    cells = list(pub.views[0])
    cells[idx] = word
    return sq.Publication.commit(pub.offer.legacy, tuple(cells))


@pytest.fixture
def example():
    parent, child, image = run.fixture(16)
    prior = mc.Publication(child, image[32:]).offer
    return parent, sq.Publication(prior, image[32:]), image


def test_bind_offer_and_queries(example):
    parent, pub, _ = example
    offer = pub.offer
    raw = offer.encode()
    assert len(raw) == 156 and sq.decode(parent, raw) == offer
    for wire in (raw[:-1], raw + b"x", bytearray(raw), _flip(raw), _flip(raw, 27)):
        with pytest.raises(ValueError):
            sq.decode(parent, wire)
    req = sq.query(offer, 16, bytes(32))
    assert sq.sample(offer, req) == tuple(range(16))
    assert sq.check(offer, req, pub.light(req))
    for q in (True, 1.5, 0, -1, 17):
        with pytest.raises(ValueError):
            sq.query(offer, q, bytes(32))
    for seed in (bytes(31), bytes(33), bytearray(32)):
        with pytest.raises(ValueError):
            sq.query(offer, 1, seed)
    for bad in (req[:-1], req+b"x", bytearray(req), _flip(req), _flip(req, 12), _flip(req, 36)):
        assert not sq.check(offer, bad, pub.light(req))


def test_sample_and_axis_openings(example):
    _, pub, image = example
    offer = pub.offer
    assert sq.pin(offer, pub.views[0]) == image
    req = sq.query(offer, 3, bytes(32))
    clean = pub.light(req)
    stride = od.SHARE + 2*5*32
    assert len(clean) == 3*stride and sq.check(offer, req, clean)
    for bad in (clean[:-1], clean+b"x", bytearray(clean), _flip(clean), _flip(clean, -1),
                _flip(clean, od.SHARE), clean[stride:]+clean[:stride]):
        assert not sq.check(offer, req, bad)
    pos = sq.sample(offer, req)[-1]
    assert not sq.check(offer, req, pub.light(req, frozenset({pos})))
    assert not sq.verify_conflict(offer, pub.conflict(0, 0))
    for p, value in enumerate(pub.views[0]):
        bad_pub = _variant(pub, p, _flip(value))
        for axis, idx in enumerate(divmod(p, 4)):
            proof = bad_pub.axis_proof(axis, idx)
            assert len(proof) == 9 + 2*3840 + 4*32
            assert sq.verify_axis(bad_pub.offer, proof)
            assert not sq.verify_axis(offer, proof)
            assert not sq.verify_axis(offer, pub.axis_proof(axis, idx))
            assert not sq.verify_axis(bad_pub.offer, bad_pub.axis_proof(axis, idx ^ 1))
            for off in (0, 4, 5, 9, 9+od.SHARE, -128, -1):
                assert not sq.verify_axis(bad_pub.offer, _flip(proof, off))
            for wrong in (proof[:-1], proof+b"x", bytearray(proof)):
                assert not sq.verify_axis(bad_pub.offer, wrong)


def test_distinct_commitments_and_noncanonical_limbs(example):
    parent, pub, image = example
    honest = pub.views[0]
    # The two views are valid product words. Their claims conflict at (0,0).
    other = od.encode(_flip(image[32:]), 2)
    assert {i for i in range(16) if honest[i] != other[i]} == {
        r*4+c for r in (0, 2, 3) for c in (0, 2, 3)
    }
    split = sq.Publication.commit(pub.offer.legacy, honest, other)
    for a in (0, 1):
        for i in range(4):
            assert not sq.verify_axis(split.offer, split.axis_proof(a, i))
    proof = split.conflict(0, 0)
    assert sq.verify_conflict(split.offer, proof)
    assert not sq.verify_conflict(pub.offer, proof)
    assert not sq.verify_conflict(split.offer, split.conflict(1, 1))
    assert not sq.check(split.offer, sq.query(split.offer, 16, bytes(32)), b"")
    for bad in (proof[:-1], proof+b"x", bytearray(proof), _flip(proof, 4),
                _flip(proof, 12), _flip(proof, -1)):
        assert not sq.verify_conflict(split.offer, bad)
    for source in (honest, other):
        with pytest.raises(ValueError):
            sq.pin(split.offer, source)
    for limb in (65536, 65537, 2**24-1):
        malformed = _variant(pub, 0, limb.to_bytes(3, "little") + honest[0][3:])
        req = sq.query(malformed.offer, 16, bytes(32))
        assert not sq.check(malformed.offer, req, malformed.light(req))
        assert sq.verify_axis(malformed.offer, malformed.axis_proof(0, 0))
        with pytest.raises(ValueError):
            sq.pin(malformed.offer, malformed.views[0])
    wrong = sq.Publication(pub.offer.legacy, _flip(image[32:]))
    with pytest.raises(ValueError, match="repetition"):
        sq.pin(wrong.offer, other)
    prior = mc.Publication(pub.offer.legacy.child, _flip(image[32:])).offer
    with pytest.raises(ValueError, match="owner"):
        sq.pin(sq.Publication(prior, _flip(image[32:])).offer, other)
    alien = replace(pub.offer.legacy.child, parent=_flip(parent.hash()))
    alien_offer = replace(pub.offer, legacy=replace(pub.offer.legacy, child=alien))
    with pytest.raises(ValueError):
        sq.decode(parent, alien_offer.encode())


@pytest.mark.parametrize("wrong_transition", (False, True))
def test_only_full_replay_promotes(wrong_transition):
    chain = rc.start("em", 16)
    gate = lc.FullCheckpoint(chain.world)
    window = mc.Window(gate, 2, 1, 2, draw=bytes)
    before = spot.Tree(chain.world)
    chain.advance()
    state = chain.world
    if wrong_transition:
        # Pick a deliberately unsampled mismatch to exercise audited replay.
        for i in range(16):
            state = chain.world.copy()
            state.bz[0][i] ^= 1
            if i not in spot.sample(spot.successor(gate.tip, spot.Tree(state)), 1, bytes(32)):
                break
        else:
            pytest.fail("fixture lacks a missed transition")
    after = spot.Tree(state)
    tip = spot.successor(gate.tip, after)
    slab = rc.snapshot(state)[32:]
    legacy = mc.Publication(tip, slab)
    pub = sq.Publication(legacy.offer, slab)
    parsed = sq.decode(window.head, pub.offer.encode())
    partial = tuple(v if p in (10, 11, 14, 15) else None for p, v in enumerate(pub.views[0]))
    image = sq.pin(parsed, partial)
    assert image == rc.snapshot(state)
    req, light, _ = window.begin(parsed.legacy.encode())
    assert window.answer(lc.serve(before, after, tip, req), legacy.light(light), image[32:])
    assert window.fetch(tip)[1] == image
    assert window.close() == "waiting" and window.canonical is gate
    assert window.close() == ("rejected" if wrong_transition else "finalized")
    assert window.canonical.tip == (gate.tip if wrong_transition else tip)
    assert not window.pending


def test_plan_and_input_limits(tmp_path, monkeypatch):
    run.check_plan()
    changed = tmp_path / "plan"
    changed.write_bytes(run.PLAN.read_bytes() + b" ")
    monkeypatch.setattr(run, "PLAN", changed)
    with pytest.raises(ValueError):
        run.check_plan()
    for k in (True, 0, 1, 3, 256, 2.0):
        with pytest.raises(ValueError):
            od.encode(b"", k)
    for bad in (bytes(10239), bytearray(10240), bytes(10241)):
        with pytest.raises(ValueError):
            od.encode(bad, 2)
    for raw in ([None]*16, (None,)*17, (bytes(3841),)*16, (bytearray(3840),)*16):
        with pytest.raises(ValueError):
            od.recover(raw, 2)


def test_carry_and_last_limb():
    # Largest legal interpolation input and the worst 128-product dot sum.
    maxword = b"\x00\x00\x01" * od.LANES
    assert od.parity((maxword,)*128) == (maxword,)*128
    assert od._reduce(od._wide(maxword)*65536*128) == b"\x80\x00\x00"*od.LANES
    z = int.from_bytes(shake_256(b"carry").digest(5*od.LANES), "little")
    z &= (2**39-1) * od._UNIT
    expected = b"".join((((z >> (40*i)) % 2**40) % od.P).to_bytes(3, "little")
                        for i in range(od.LANES))
    assert od._reduce(z) == expected


def test_independent_wire_and_budget(example, monkeypatch):
    from hashlib import blake2b
    from struct import pack, unpack

    def h(tag, message):
        return blake2b(message, person=tag, digest_size=32).digest()

    def root(values, tag):
        while len(values) > 1:
            values = [h(tag, values[p]+values[p+1]) for p in range(0, len(values), 2)]
        return values[0]

    _, pub, _ = example
    cells = pub.views[0]
    prior = pub.offer.legacy.encode()
    axes = []
    for a in (0, 1):
        for i in range(4):
            ctx = h(b"od-context", prior + pack("<BI", a, i))
            line = cells[i::4] if a else cells[4*i:4*i+4]
            leaves = [h(b"od-cell", ctx + pack("<I", j) + v) for j, v in enumerate(line)]
            axes.append(root(leaves, b"od-inner"))
    wire = b"OD03" + prior + root(axes, b"od-outer")
    assert wire == pub.offer.encode()
    nonce = bytes(range(32))
    req = b"ODQ3" + h(b"od-offer", wire) + pack("<I", 8) + nonce
    assert req == sq.query(pub.offer, 8, nonce)
    distinct = []
    for i in range(1024):
        words = unpack("<8I", h(b"od-pick", req + pack("<Q", i)))
        distinct = list(dict.fromkeys(distinct + [w % 16 for w in words]))
        if len(distinct) >= 8:
            break
    assert sq.sample(pub.offer, req) == tuple(sorted(distinct[:8]))
    monkeypatch.setattr(sq, "H", lambda t, msg: bytes(32) if t == b"od-pick" else h(t, msg))
    with pytest.raises(ValueError, match="budget"):
        sq.sample(pub.offer, req)


def test_all_coordinate_masks_and_recovered_source():
    for d in (4, 8, 16, 32, 64, 128, 256):
        tip = spot.Tip(4*d, 1, bytes(32), bytes(32))
        offer = sq.Offer(mc.Offer(tip, bytes(32)), bytes(32))
        req = sq.query(offer, min(64, d*d), bytes(32))
        picks = sq.sample(offer, req)
        assert max(picks) >= d*d//2 and min(picks) < d*d//2
    # Only the parity quadrant is available. The unique completion is
    # constant 65536 and cannot be converted into a canonical source.
    parity = b"\x00\x00\x01"*1280
    with pytest.raises(ValueError, match="non-u16"):
        od.recover(tuple(parity if i in (10, 11, 14, 15) else None for i in range(16)), 2)
