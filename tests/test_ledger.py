"""Tests for SPEC_CoreLedger_v0.2 reference ledger and the FHP-I contract.

Letters in test names follow white paper 5.1: (a) determinism, (b) exact invariants.
"""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from simtheory import ledger as L
from simtheory.contracts import lattice_gas as lg

SEED = bytes.fromhex("00" * 31 + "2a")
GOLDEN = Path(__file__).parent / "golden" / "ledger_v0_2.json"


# ---- contract: collisions ----------------------------------------------------

def test_b_every_collision_conserves_mass_and_momentum():
    for s in range(64):
        for bit in (0, 1):
            out = lg.collide(s, bit)
            assert lg.mass(out) == lg.mass(s)
            assert lg.momentum(out) == lg.momentum(s)


def test_worked_example_whitepaper_4_1_1():
    # head-on pair {0, 3} with tie bit 1 -> {1, 4}; with bit 0 -> {5, 2}
    assert lg.collide(0b001001, 1) == 0b010010
    assert lg.collide(0b001001, 0) == 0b100100
    # symmetric triple {0, 2, 4} -> {1, 3, 5}
    assert lg.collide(0b010101, 0) == 0b101010
    assert lg.collide(0b010101, 1) == 0b101010
    # integer momenta in the (e1, e2) basis
    assert lg.momentum(0b000001) == (1, 0)
    assert lg.momentum(0b000100) == (-1, 1)
    assert lg.momentum(0b010101) == (0, 0)


def test_collision_table_is_rotation_symmetric():
    # rotating the input by 60 degrees rotates the output (with the matching tie bit)
    for s in range(64):
        for bit in (0, 1):
            assert lg._rot(lg.collide(s, bit), 1) == lg.collide(lg._rot(s, 1), bit)


def test_obstacle_bounce_back_reverses_channels():
    out = lg.collide(lg.OBSTACLE | 0b000011, 0)
    assert out == lg.OBSTACLE | 0b011000


def test_tie_bit_is_roughly_unbiased():
    ones = sum(lg.tie_bit(SEED, t, q, 0) for t in range(40) for q in range(100))
    assert abs(ones - 2000) < 4 * (4000 ** 0.5) / 2  # within 4 sigma


def test_single_particle_streams_along_its_channel():
    w = L.World(6, 6, bytearray(36))
    w.cells[w.idx(2, 2)] = 1 << 1  # channel 1 points along (0, 1)
    _, nxt, _ = L.step(w, SEED, 0)
    assert nxt.get(2, 3) == 1 << 1
    assert sum(nxt.cells) == 1 << 1


# ---- ledger --------------------------------------------------------------------

def test_b_conservation_periodic_box_1000_ticks():
    ch = L.Chain.start(SEED, 16, 16, 1, 3)
    m0, p0 = ch.blocks[0].mass, ch.blocks[0].momentum
    assert m0 > 0
    for _ in range(1000):
        b = ch.advance()
        assert b.mass == m0 and b.momentum == p0 and b.obstacle_impulse == (0, 0)


def test_b_obstacle_momentum_plus_impulse_conserved():
    obstacles = frozenset((q, 7) for q in range(4, 10))
    ch = L.Chain.start(SEED, 16, 16, 1, 3, obstacles)
    b0 = ch.blocks[0]
    total0 = (b0.momentum[0] + b0.obstacle_impulse[0], b0.momentum[1] + b0.obstacle_impulse[1])
    saw_impulse = False
    for _ in range(300):
        b = ch.advance()
        assert b.mass == b0.mass
        assert (b.momentum[0] + b.obstacle_impulse[0], b.momentum[1] + b.obstacle_impulse[1]) == total0
        saw_impulse |= b.obstacle_impulse != (0, 0)
    assert saw_impulse


def test_a_replay_reproduces_every_root():
    obstacles = frozenset({(3, 3), (4, 3)})
    ch = L.Chain.start(SEED, 8, 8, 1, 2, obstacles)
    for _ in range(50):
        ch.advance()
    assert L.replay(ch, 8, 8, 1, 2, obstacles)


def test_a_different_seed_different_root():
    a = L.Chain.start(SEED, 8, 8, 1, 2)
    b = L.Chain.start(bytes(32), 8, 8, 1, 2)
    assert a.blocks[0].state_root != b.blocks[0].state_root


def test_a_box_size_is_bound_into_root():
    w1 = L.World(4, 8, bytearray(32))
    w2 = L.World(8, 4, bytearray(32))
    assert L.state_root(w1) != L.state_root(w2)


def test_cell_address_is_deterministic_and_distinct():
    assert L.cell_address(1, 2) == L.cell_address(1, 2)
    assert L.cell_address(1, 2) != L.cell_address(2, 1)


def test_a_seed_is_bound_into_genesis():
    # Codex review on PR 5: two seeds that give the same airdrop must still give different genesis blocks.
    a = L.Chain.start((2997).to_bytes(32, "little"), 4, 4, 1, 100)
    b = L.Chain.start((7216).to_bytes(32, "little"), 4, 4, 1, 100)
    assert a.blocks[0].hash() != b.blocks[0].hash()


def test_replay_rejects_wrong_seed():
    ch = L.Chain.start(SEED, 8, 8, 1, 2)
    for _ in range(3):
        ch.advance()
    forged = L.Chain(bytes(32), ch.world, ch.blocks)
    with pytest.raises(L.InvalidBlock, match="genesis"):
        L.replay(forged, 8, 8, 1, 2)


# ---- adversarial blocks (roadmap Phase 1 exit test 5) ------------------------

@pytest.fixture
def honest():
    obstacles = frozenset({(5, 5), (6, 5)})
    ch = L.Chain.start(SEED, 12, 12, 1, 3, obstacles)
    for _ in range(20):
        ch.advance()
    parent_world = ch.world.copy()
    parent = ch.blocks[-1]
    ch.advance()
    return parent_world, parent, ch.blocks[-1], ch.world


def test_honest_block_validates(honest):
    pw, parent, blk, world = honest
    assert L.validate(pw, parent, blk, SEED).cells == world.cells


def test_rejects_block_that_changes_mass(honest):
    pw, parent, blk, world = honest
    bad = world.copy()
    i = next(k for k, s in enumerate(bad.cells) if not s & lg.OBSTACLE and lg.mass(s) < 6)
    bad.cells[i] |= next(1 << c for c in range(6) if not bad.cells[i] >> c & 1)
    forged = replace(blk, state_root=L.state_root(bad), mass=blk.mass + 1)
    with pytest.raises(L.InvalidBlock):
        L.validate(pw, parent, forged, SEED)


def test_rejects_wrong_collision_that_conserves_totals(honest):
    # Swap the outcome of one head-on collision: same mass, same momentum, wrong channels.
    pw, parent, blk, world = honest
    post, _, _ = L.step(pw, SEED, parent.height)
    k = next(
        (k for k, s in enumerate(pw.cells) if s in (0b001001, 0b010010, 0b100100)), None
    )
    assert k is not None, "fixture should contain a head-on pair"
    q, r = k % pw.width, k // pw.width
    s = pw.cells[k]
    other = lg.collide(s, 1 - lg.tie_bit(SEED, parent.height, q, r))
    post.cells[k] = other
    nxt = bytearray(len(pw.cells))
    for rr in range(pw.height):
        for qq in range(pw.width):
            nbs = [post.get(qq - dq, rr - dr) for dq, dr in lg.OFFSETS]
            nxt[rr * pw.width + qq] = lg.stream_into(nbs, pw.cells[rr * pw.width + qq])
    bad = L.World(pw.width, pw.height, nxt)
    assert L.totals(bad) == L.totals(world)  # totals alone cannot catch it
    forged = replace(blk, state_root=L.state_root(bad))
    with pytest.raises(L.InvalidBlock, match="state root"):
        L.validate(pw, parent, forged, SEED)


def test_rejects_root_that_does_not_match_cells(honest):
    pw, parent, blk, _ = honest
    forged = replace(blk, state_root=bytes(32))
    with pytest.raises(L.InvalidBlock, match="state root"):
        L.validate(pw, parent, forged, SEED)


def test_rejects_wrong_obstacle_impulse(honest):
    pw, parent, blk, _ = honest
    forged = replace(blk, obstacle_impulse=(blk.obstacle_impulse[0] + 1, blk.obstacle_impulse[1]))
    with pytest.raises(L.InvalidBlock):
        L.validate(pw, parent, forged, SEED)


@pytest.mark.parametrize("producer", [b"", bytes(33)])
def test_rejects_producer_of_wrong_width(honest, producer):
    pw, parent, blk, _ = honest
    with pytest.raises(L.InvalidBlock, match="producer"):
        L.validate(pw, parent, replace(blk, producer=producer), SEED)


def test_rejects_wrong_parent(honest):
    pw, parent, blk, _ = honest
    with pytest.raises(L.InvalidBlock, match="parent"):
        L.validate(pw, parent, replace(blk, parent_hash=bytes(32)), SEED)


# ---- golden vectors (any second implementation must reproduce these) ----------

def _golden_run():
    ch = L.Chain.start(SEED, 8, 8, 1, 2, frozenset({(3, 3)}))
    for _ in range(10):
        ch.advance()
    return {
        "seed": SEED.hex(), "width": 8, "height": 8, "a": 1, "d": 2, "obstacles": [[3, 3]],
        "genesis_root": ch.blocks[0].state_root.hex(),
        "root_after_10": ch.blocks[10].state_root.hex(),
        "block_hash_10": ch.blocks[10].hash().hex(),
    }


def test_a_golden_vectors():
    data = _golden_run()
    if not GOLDEN.exists():  # first run writes the file; commit it
        GOLDEN.parent.mkdir(exist_ok=True)
        GOLDEN.write_text(json.dumps(data, indent=2) + "\n")
    assert json.loads(GOLDEN.read_text()) == data


def test_obstacle_outside_the_box_is_rejected():
    """Spec v0.3 section 6: an out-of-box obstacle would change the commitment but not the physics."""
    seed = bytes(32)
    for bad in [(8, 0), (0, 8), (-1, 3)]:
        with pytest.raises(ValueError):
            L.Chain.start(seed, 8, 8, 1, 2, frozenset({bad}))
        with pytest.raises(ValueError):
            L.genesis_params_hash(seed, 8, 8, 1, 2, frozenset({bad}))
