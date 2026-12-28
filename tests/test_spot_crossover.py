"""Wire identity, cache independence, negative controls and scoring for KC."""

from dataclasses import replace
from hashlib import blake2b
from struct import pack, unpack

import pytest

from experiments import replica_runner as rr
from experiments import spot_crossover as bench
from simtheory import em_spot as spot
from simtheory import spot_trials
from simtheory.contracts.lattice_em import EMState


def rejected(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


def pair():
    state = rr.start("em", 16).world
    old = spot.Tree(state)
    new = spot.Tree(state.step(), old)
    tip = spot.genesis(old)
    return old, new, tip, spot.successor(tip, new)


def digest(tag, payload):
    return blake2b(payload, digest_size=32, person=b"jc-em-" + tag).digest()


def independent_tree(state):
    side = state.width
    values = [pack("<5q", *(g[y][x] for g in state.grids()))
              for y in range(side) for x in range(side)]
    levels = [[digest(b"leaf", pack("<I", i) + v) for i, v in enumerate(values)]]
    while len(levels[-1]) > 1:
        row = levels[-1]
        levels.append([digest(b"pair", a + b) for a, b in zip(row[::2], row[1::2], strict=True)])
    root = digest(b"root", pack("<IIQ", state.ruleset, side, state.tick) + levels[-1][0])
    return values, levels, root


def independent_proof(values, levels, cells):
    result = bytearray(b"".join(values[i] for i in sorted(cells)))
    active = set(cells)
    for row in levels[:-1]:
        for i in sorted(active):
            if i ^ 1 not in active:
                result.extend(row[i ^ 1])
        active = {i // 2 for i in active}
    return bytes(result)


def test_independent_codec_and_adjacent_pairing():
    world = rr.start("em", 32).world
    world.bz[-1][0] = -73
    old = spot.Tree(world)
    after = world.step()
    new = spot.Tree(after, old)
    tip = spot.genesis(old)
    child = spot.successor(tip, new)
    a, b, root = independent_tree(world)
    c, d, next_root = independent_tree(after)
    assert (old.root, new.root) == (root, next_root)
    for ids in ((0,), (1, 2, 31, 32, 1023), tuple(range(64)), tuple(range(1, 1024, 16))):
        region = {((i // 32 + dy) % 32) * 32 + (i + dx) % 32
                  for i in ids for dx in range(-2, 3) for dy in range(-2, 3) if abs(dx) + abs(dy) <= 2}
        proof = independent_proof(a, b, region) + independent_proof(c, d, ids)
        assert spot.openings(old, new, ids) == proof
        assert spot.verify(tip, child, ids, proof)


@pytest.mark.parametrize("edits", [(), (0,), (1, 2, 31, 255), tuple(range(256))])
def test_exact_dirty_paths_and_old_version(edits, monkeypatch):
    state = EMState.vacuum(16, 16)
    before = spot.Tree(state)
    snapshot = (before.owners, before.levels, before.root, before.proof((0, 255)))
    state.tick = 1
    for i in edits:
        state.bz[i // 16][i % 16] = i + 1
    expected = spot.Tree(state)
    calls = []
    original = spot.H

    def counted(domain, preimage):
        calls.append(domain)
        return original(domain, preimage)

    monkeypatch.setattr(spot, "H", counted)
    updated = spot.Tree(state, before)
    count = sum(len({i >> level for i in edits}) for level in range(9))
    assert updated.root == expected.root != before.root
    assert updated.levels == expected.levels and updated.owners == expected.owners
    assert updated.rehashed == count and updated.changed == len(edits)
    assert calls.count(b"jc-em-leaf") == len(edits)
    assert calls.count(b"jc-em-pair") == count - len(edits)
    assert calls.count(b"jc-em-root") == 1
    assert (before.owners, before.levels, before.root, before.proof((0, 255))) == snapshot
    # The new snapshot cannot change when either the state or a fork changes.
    state.bz[0][0] ^= 1
    fork = spot.Tree(state, updated)
    assert fork.changed == 1 and fork.root == spot.Tree(state).root != updated.root
    assert updated.proof((0, 255)) == expected.proof((0, 255))
    assert rejected(spot.Tree, EMState.vacuum(32, 32), before)
    state.pos[0][0] = -1
    assert rejected(spot.Tree, state, updated)


def test_reject_bad_parent_or_tick():
    _, _, tip, child = pair()
    assert rejected(spot.decode, tip, replace(child, parent=bytes(32)).encode())
    assert rejected(spot.decode, tip, replace(child, height=2).encode())
    assert rejected(spot.decode, tip, replace(child, side=32).encode())
    for offset in (0, 4):
        data = bytearray(child.encode())
        data[offset] ^= 1
        assert rejected(spot.decode, tip, bytes(data))


def test_each_authenticated_region_and_exact_end():
    old, new, tip, child = pair()
    ids = (0, 1, 16, 255)
    region = spot.footprint(16, ids)
    proof = spot.openings(old, new, ids)
    cut = len(old.proof(region))
    assert spot.verify(tip, child, ids, proof)
    for offset in (0, 40 * len(region), cut - 1, cut, cut + 40 * len(ids), len(proof) - 1):
        altered = proof[:offset] + bytes([proof[offset] ^ 1]) + proof[offset + 1:]
        assert rejected(spot.verify, tip, child, ids, altered)
    for size in (0, 1, cut - 1, cut, cut + 1, len(proof) - 1):
        assert rejected(spot.verify, tip, child, ids, proof[:size])
    assert rejected(spot.verify, tip, child, ids, proof + b"\0")
    assert rejected(spot.verify, tip, child, (1, 2, 16, 255), proof)


def test_replay_checks_each_owner_field():
    state = rr.start("em", 16).world
    old = spot.Tree(state)
    parent = spot.genesis(old)
    good = state.step()
    clean = spot.Tree(good, old)
    for field in range(5):
        bad = good.copy()
        bad.grids()[field][0][0] ^= 1
        after = spot.Tree(bad, clean)
        child = spot.successor(parent, after)
        for ids, expected in [((0, 1, 255), False), ((1, 255), True)]:
            proof = spot.openings(old, after, ids)
            assert spot.verify(parent, child, ids, proof) is expected


def test_canonical_challenges_and_limits():
    for cells in [(), (1, 1), (2, 1), (True,), (-1,), (1024,), tuple(range(65))]:
        assert rejected(spot.footprint, 32, cells)
    for side in (32, 64, 128, 256):
        assert spot_trials.Session(side, 1, 64).rows() == ((0, 64),)
        assert rejected(spot_trials.Session, side, 1, 65)
    assert rejected(spot_trials.Session, 16, 1, 17)
    assert rejected(spot_trials.Session, 512, 1, 1)


def test_sample_all_sixteen_bits_and_bind_inputs():
    tip = spot.Tip(256, 4, bytes(range(32)), b"x" * 32)
    for candidate in (tip, replace(tip, root=b"y" * 32), replace(tip, parent=bytes(32))):
        for nonce in (bytes(32), bytes(range(32))):
            for k in (1, 16, 64):
                want = set()
                counter = 0
                seed = digest(b"block", candidate.encode()) + pack("<I", k) + nonce
                while len(want) < k:
                    words = unpack("<16H", digest(b"pick", seed + pack("<Q", counter)))
                    for word in words:
                        want.add(word)
                        if len(want) == k:
                            break
                    counter += 1
                assert spot.sample(candidate, k, nonce) == tuple(sorted(want))
    assert max(spot.sample(tip, 64, bytes(32))) > 32767


def test_no_grid_work_at_maximum_size(monkeypatch):
    state = EMState.vacuum(256, 256)
    old = spot.Tree(state)
    state.tick = 1
    new = spot.Tree(state, old)
    parent = spot.genesis(old)
    child = spot.successor(parent, new)
    ids = tuple(sorted((*range(0, 63 * 997, 997), 65535)))
    assert len(ids) == 64
    region = spot.footprint(256, ids)
    proof = spot.openings(old, new, ids)
    counts = []
    original = spot.H

    def counted(tag, data):
        counts.append(tag)
        return original(tag, data)

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected full-grid operation")

    monkeypatch.setattr(spot, "H", counted)
    for method in ("step", "validate", "state_root", "grids"):
        monkeypatch.setattr(EMState, method, forbidden)
    monkeypatch.setattr(spot, "Tree", forbidden)
    assert spot.verify(parent, child, ids, proof)
    assert counts.count(b"jc-em-leaf") == len(region) + 64 <= 14 * 64
    assert counts.count(b"jc-em-pair") == sum(
        len({i >> depth for i in subset}) for subset in (region, ids) for depth in range(1, 17)
    )
    assert counts.count(b"jc-em-root") == 2


def test_loopback_extension_and_producer_equivalence():
    result = rr.run_spot(spot_trials.Session(128, 2, 64))
    world = rr.start("em", 128).world.step().step()
    assert result["root"] == spot.Tree(world).root.hex()
    assert result["flat"] == world.state_root().hex()
    assert result["received"] == 2 * 74
    assert rejected(rr.Job, "em", 256)


def test_plan_order_and_paired_scoring(tmp_path, monkeypatch):
    bench.check_plan()
    for side in bench.FORECAST:
        schedule = bench.orders(side)
        assert schedule == bench.orders(side) and len(schedule) == 32
        assert all(sorted(row) == sorted(bench.ARMS) for row in schedule)
        assert len({row.index(0) for row in schedule}) > 1
    rows = []
    for j in range(32):
        row = {a: [1, 1, 1, 1, 1, 1] for a in bench.ARMS}
        row[0] = [1000, 1000]
        row[16] = [100 if j < 31 else 100000, 10]
        rows.append(row)
    result = bench.score(64, rows)[2]
    assert result["ratio"] == .1 and result["crossing"] and not result["band"]
    assert result["totals"][0] > 1 and result["wins"] == 31
    assert not bench.score(32, rows)[2]["crossing"]
    assert rejected(bench.score, 64, rows[:-1])
    path = tmp_path / "incorrect"
    path.write_bytes(b"wrong")
    monkeypatch.setattr(bench, "PLAN", path)
    assert rejected(bench.check_plan)
    assert rejected(bench.reference, path)
