"""Independent geometry, witness size and fault checks for the sampled EM chain."""

from dataclasses import replace

import pytest

from simtheory import em_spot as spot
from simtheory.contracts.lattice_em import EMState
from simtheory.em_cone import EMCone


def fixture_pair(side=16):
    state = EMState.vacuum(side, side)
    state.pos[0][-1], state.neg[0][0] = 3, 2
    state.ex[0][-1], state.bz[-1][0] = 7, -19
    state.ey[side // 2][side // 2] = 13
    return state, state.step()


def proof_bytes(side, indices):
    active = set(indices)
    size = 40 * len(active)
    for _ in range((side * side).bit_length() - 1):
        size += 32 * sum((i ^ 1) not in active for i in active)
        active = {i // 2 for i in active}
    return size


@pytest.mark.parametrize("side", [16, 32, 64])
def test_wrapped_local_replay_and_exact_wire_size(side, monkeypatch):
    before, after = map(spot.Tree, fixture_pair(side))
    parent = spot.genesis(before)
    proposed = spot.successor(parent, after)
    assert proposed.parent == parent.hash()
    assert proposed.root == after.root
    assert spot.decode(parent, proposed.encode()) == proposed
    cells = (0, 1, side - 1, side, side * side // 2 + side // 2, side * side - 1)
    expected = {
        ((i // side + dy) % side) * side + (i + dx) % side
        for i in cells
        for dx in range(-2, 3)
        for dy in range(-2, 3)
        if abs(dx) + abs(dy) <= 2
    }
    assert spot.footprint(side, cells) == tuple(sorted(expected))
    proof = spot.openings(before, after, cells)
    assert len(proof) == proof_bytes(side, expected) + proof_bytes(side, cells)

    def forbidden(*args):
        pytest.fail("replica attempted a full-state operation")

    renders = []
    render = EMCone.render

    def observe(self, region, tick):
        result = render(self, region, tick)
        renders.append(self.stats)
        return result

    for method in ("step", "validate", "state_root"):
        monkeypatch.setattr(EMState, method, forbidden)
    monkeypatch.setattr(EMCone, "render", observe)
    assert spot.verify(parent, proposed, cells, proof)
    (work,) = renders
    assert (work.checkpoint_cells, work.cells_computed) == (len(expected), len(cells))
    assert work.donor_cells <= 5 * len(cells) and work.bz_cells <= 3 * len(cells)


def test_one_bad_owner_recommitted_hit_and_miss():
    old, good = fixture_pair()
    bad = good.copy()
    bad.bz[0][0] ^= 1
    assert old.token_totals() == bad.token_totals()
    assert old.gauss_residuals() == bad.gauss_residuals()
    before, after = spot.Tree(old), spot.Tree(bad)
    parent = spot.genesis(before)
    proposed = spot.successor(parent, after)
    assert proposed.root != spot.Tree(good).root
    # A neighbour's *input* cone contains (0,0), but its output is correct.
    for cells, valid in (((0,), False), ((0, 1, 255), False), ((1, 255), True)):
        assert spot.verify(parent, proposed, cells, spot.openings(before, after, cells)) is valid


def test_both_merkle_paths_and_exact_consumption():
    before, after = map(spot.Tree, fixture_pair())
    parent = spot.genesis(before)
    child = spot.successor(parent, after)
    cells = (0,)
    cut = proof_bytes(16, spot.footprint(16, cells))
    proof = spot.openings(before, after, cells)
    for offset in (0, cut - 1, cut, len(proof) - 1):
        changed = proof[:offset] + bytes([proof[offset] ^ 1]) + proof[offset + 1 :]
        with pytest.raises(ValueError):
            spot.verify(parent, child, cells, changed)
    for malformed in (b"", proof[:-1], proof + b"x", spot.openings(before, after, (1,))):
        with pytest.raises(ValueError):
            spot.verify(parent, child, cells, malformed)


def test_header_and_challenge_binding():
    before, after = map(spot.Tree, fixture_pair())
    parent = spot.genesis(before)
    child = spot.successor(parent, after)
    wire = child.encode()
    for invalid in (wire[:-1], wire + b"x", replace(child, parent=bytes(32)).encode(),
                    replace(child, side=32).encode(), replace(child, height=2).encode()):
        with pytest.raises(ValueError):
            spot.decode(parent, invalid)
    nonce = bytes(range(32))
    indices = spot.sample(child, 16, nonce)
    assert indices == tuple(sorted(set(indices))) == spot.sample(child, 16, nonce)
    assert len(indices) == 16 and 0 <= indices[0] < indices[-1] < 256
    assert indices != spot.sample(child, 16, nonce[::-1])
    assert indices != spot.sample(replace(child, root=bytes(32)), 16, nonce)
    assert indices != spot.sample(replace(child, parent=bytes(32)), 16, nonce)
    for k, salt in ((0, nonce), (17, nonce), (True, nonce), (1, nonce[:-1])):
        with pytest.raises(ValueError):
            spot.sample(child, k, salt)


@pytest.mark.parametrize("side", [32, 64])
def test_registered_hash_budget_for_every_k(side, monkeypatch):
    old, new = map(spot.Tree, fixture_pair(side))
    parent = spot.genesis(old)
    child = spot.successor(parent, new)
    original = spot.H
    calls = []

    def count(domain, data):
        calls.append(domain)
        return original(domain, data)

    monkeypatch.setattr(spot, "H", count)
    for k in range(1, 17):
        cells = spot.sample(child, k, bytes([k]) * 32)
        proof = spot.openings(old, new, cells)
        region = spot.footprint(side, cells)
        assert len(region) <= 13 * k
        calls.clear()
        assert spot.verify(parent, child, cells, proof)
        expected = sum(len({i >> shift for i in subset})
                       for subset in (region, cells) for shift in range((side**2).bit_length()))
        assert calls.count(b"jc-em-leaf") == len(region) + k
        assert calls.count(b"jc-em-pair") == expected - len(region) - k
        assert calls.count(b"jc-em-root") == 2
