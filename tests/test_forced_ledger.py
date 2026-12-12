"""Forced ledger (ruleset 3): FORCING v0.1 inside the block format; replay rejects forged forcing fields."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from simtheory import forced_ledger as F
from simtheory import ledger as L
from simtheory.contracts import forcing
from simtheory.contracts import lattice_gas as lg

SEED = bytes.fromhex("00" * 31 + "2a")
GOLDEN = Path(__file__).parent / "golden" / "forced_v0_1.json"
# 10 x 8 box with walls on rows 0 and 7 (a channel), force along e1 (k = 0), p ~ 0.3
W, HGT, A, D, K, THR = 10, 8, 1, 4, 0, 1288490189
WALLS = frozenset((q, r) for q in range(W) for r in (0, HGT - 1))


def make(n: int = 12, k: int = K, thr: int = THR, fast: bool = False) -> F.ForcedChain:
    c = F.ForcedChain.start(SEED, W, HGT, A, D, k, thr, WALLS)
    for _ in range(n):
        c.advance_fast() if fast else c.advance()
    return c


@pytest.fixture(scope="module")
def chain() -> F.ForcedChain:
    return make()


def test_replay_accepts_honest_chain(chain):
    assert chain.blocks[-1].force_firings > 0
    assert F.replay(chain, W, HGT, A, D, K, THR, WALLS)


def test_books_are_exact_every_block(chain):
    b0 = chain.blocks[0]
    for b in chain.blocks:
        assert b.mass == b0.mass
        assert b.force_impulse == (2 * b.force_firings * lg.OFFSETS[K][0], 2 * b.force_firings * lg.OFFSETS[K][1])
        for i in (0, 1):
            assert b.momentum[i] + b.obstacle_impulse[i] - b.force_impulse[i] == b0.momentum[i]


def test_force_actually_pushes_the_gas(chain):
    # The force adds e1 momentum; the walls (obstacle impulse) take some back, never all of it in 12 ticks.
    assert chain.blocks[-1].momentum[0] > chain.blocks[0].momentum[0]


def test_fast_engine_builds_the_identical_chain(chain):
    fast_chain = make(fast=True)
    assert [b.hash() for b in fast_chain.blocks] == [b.hash() for b in chain.blocks]


def test_threshold_zero_gives_ruleset_1_states():
    forced = make(n=8, thr=0)
    plain = L.Chain.start(SEED, W, HGT, A, D, WALLS)
    for _ in range(8):
        plain.advance()
    assert [b.state_root for b in forced.blocks] == [b.state_root for b in plain.blocks]
    assert forced.blocks[-1].force_firings == 0
    # but the headers are disjoint: different ruleset field and genesis commitment
    assert forced.blocks[0].parent_hash != plain.blocks[0].parent_hash
    assert forced.blocks[-1].hash() != plain.blocks[-1].hash()


def test_threshold_max_fires_every_eligible_cell():
    world = L.genesis_world(SEED, W, HGT, A, D, WALLS)
    eligible = sum(1 for s in world.cells if not s & lg.OBSTACLE and (s >> 3) & 1 and not s & 1)
    _, fired = F.force_world(world, forcing.key_from_seed(SEED), 0, 0, F.THRESHOLD_MAX)
    assert fired == eligible > 0


FORGERIES = {
    "force_dir": lambda b: replace(b, force_dir=(b.force_dir + 1) % 6),
    "force_threshold": lambda b: replace(b, force_threshold=b.force_threshold + 1),
    "force_firings": lambda b: replace(b, force_firings=b.force_firings + 1),
    "force_firings_down": lambda b: replace(b, force_firings=b.force_firings - 1),
    "force_impulse": lambda b: replace(b, force_impulse=(b.force_impulse[0] + 2, b.force_impulse[1])),
    # hide the force: claim the momentum came from nowhere (impulse 0) while keeping the state
    "hidden_force": lambda b: replace(b, force_impulse=(0, 0), force_firings=0),
    "momentum": lambda b: replace(b, momentum=(b.momentum[0] + 2, b.momentum[1])),
    # consistent books but a state the contract did not produce
    "state_root": lambda b: replace(b, state_root=bytes(32)),
    "ruleset": lambda b: replace(b, ruleset=L.RULESET_FHP1_V1),
}


@pytest.mark.parametrize("name", sorted(FORGERIES))
def test_forged_force_fields_rejected(chain, name):
    world = L.genesis_world(SEED, W, HGT, A, D, WALLS)
    blocks = chain.blocks
    at = 6
    for parent, blk in zip(blocks[: at - 1], blocks[1:at]):
        world = F.validate(world, parent, blk, SEED)
    forged = FORGERIES[name](blocks[at])
    with pytest.raises(L.InvalidBlock):
        F.validate(world, blocks[at - 1], forged, SEED)


def test_consistent_forgery_of_force_and_books_still_caught(chain):
    """Forge a firing count AND adjust impulse and momentum so the momentum book balances: the recomputed firing count catches it."""
    world = L.genesis_world(SEED, W, HGT, A, D, WALLS)
    for parent, blk in zip(chain.blocks[:4], chain.blocks[1:5]):
        world = F.validate(world, parent, blk, SEED)
    b = chain.blocks[5]
    forged = replace(b, force_firings=b.force_firings + 1, force_impulse=(b.force_impulse[0] + 2, b.force_impulse[1]),
                     momentum=(b.momentum[0] + 2, b.momentum[1]))
    with pytest.raises(L.InvalidBlock, match="firing count"):
        F.validate(world, chain.blocks[4], forged, SEED)


@pytest.mark.parametrize("k,thr", [(1, THR), (K, THR + 1), (K, 0)])
def test_replay_with_other_force_parameters_fails_at_genesis(chain, k, thr):
    with pytest.raises(L.InvalidBlock, match="genesis"):
        F.replay(chain, W, HGT, A, D, k, thr, WALLS)


def test_parameters_rejected():
    for k, thr in [(6, 0), (-1, 0), (0, F.THRESHOLD_MAX + 1), (0, -1), (True, 0), (0, 0.5)]:
        with pytest.raises(ValueError):
            F.genesis_params_hash(SEED, W, HGT, A, D, k, thr)  # type: ignore[arg-type]


def test_encode_rejects_out_of_range(chain):
    for bad in (replace(chain.blocks[1], force_dir=6), replace(chain.blocks[1], force_firings=-1),
                replace(chain.blocks[1], producer=b"x")):
        with pytest.raises(L.InvalidBlock):
            bad.encode()


def test_supplied_genesis_world_checked():
    w = L.genesis_world(SEED, W, HGT, A, D, WALLS)
    F.ForcedChain.start(SEED, W, HGT, A, D, K, THR, WALLS, world=w)
    w.cells[12] ^= 1
    with pytest.raises(ValueError):
        F.ForcedChain.start(SEED, W, HGT, A, D, K, THR, WALLS, world=w)


def test_golden_vectors(chain):
    g = json.loads(GOLDEN.read_text())
    assert (g["width"], g["height"], g["a"], g["d"], g["k"], g["threshold"]) == (W, HGT, A, D, K, THR)
    assert g["genesis_params"] == chain.blocks[0].parent_hash.hex()
    assert g["genesis_block_hash"] == chain.blocks[0].hash().hex()
    assert g["block_hash_12"] == chain.blocks[12].hash().hex()
    assert g["force_firings_12"] == chain.blocks[12].force_firings
    assert g["header_12"] == chain.blocks[12].encode().hex()


# ---- review of PR #28 (ChatGPT): strict representation, checkpoints, bounds, all directions ----

def _checkpoint(chain, at):
    world = L.genesis_world(SEED, W, HGT, A, D, WALLS)
    for parent, blk in zip(chain.blocks[: at - 1], chain.blocks[1:at]):
        world = F.validate(world, parent, blk, SEED)
    return world


MALFORMED = {
    "float height": lambda b: replace(b, height=float(b.height)),
    "float threshold": lambda b: replace(b, force_threshold=float(b.force_threshold)),
    "bool direction": lambda b: replace(b, force_dir=bool(b.force_dir)),
    "str producer": lambda b: replace(b, producer="x" * 32),
    "bytearray state root": lambda b: replace(b, state_root=bytearray(b.state_root)),
    "list momentum": lambda b: replace(b, momentum=list(b.momentum)),
    "3-vector impulse": lambda b: replace(b, force_impulse=(*b.force_impulse, 0)),
    "float firings": lambda b: replace(b, force_firings=float(b.force_firings)),
}


@pytest.mark.parametrize("name", sorted(MALFORMED))
def test_malformed_representation_rejected_even_when_numerically_equal(chain, name):
    world = _checkpoint(chain, 6)
    with pytest.raises(L.InvalidBlock):
        F.validate(world, chain.blocks[5], MALFORMED[name](chain.blocks[6]), SEED)


def test_malformed_tip_rejected_by_replay(chain):
    bad = F.ForcedChain(chain.seed, chain.k, chain.threshold, chain.world,
                        chain.blocks[:-1] + [replace(chain.blocks[-1], producer="y" * 32)])
    with pytest.raises(L.InvalidBlock):
        F.replay(bad, W, HGT, A, D, K, THR, WALLS)
    bad.blocks[0] = replace(chain.blocks[0], height=0.0)
    with pytest.raises(L.InvalidBlock):
        F.replay(bad, W, HGT, A, D, K, THR, WALLS)


def test_ruleset_1_validator_also_rejects_numerically_equal_floats():
    plain = L.Chain.start(SEED, W, HGT, A, D, WALLS)
    g = plain.world.copy()
    plain.advance()
    with pytest.raises(L.InvalidBlock):
        L.validate(g, plain.blocks[0], replace(plain.blocks[1], height=1.0), SEED)
    with pytest.raises(L.InvalidBlock):
        L.validate(g, plain.blocks[0], replace(plain.blocks[1], producer="z" * 32), SEED)


def test_other_producer_bytes_allowed(chain):
    world = _checkpoint(chain, 6)
    F.validate(world, chain.blocks[5], replace(chain.blocks[6], producer=b"\x01" * 32), SEED)


def test_checkpoint_accepts_honest_and_rejects_substituted_state(chain):
    world = _checkpoint(chain, 6)
    hist = chain.blocks[:6]
    F.validate_checkpoint(world, hist, chain.blocks[6], SEED, W, HGT, A, D, WALLS, trusted_parent_hash=hist[-1].hash())
    # same mass and momentum, different arrangement: swap two different fluid cells
    swapped = world.copy()
    c = swapped.cells
    i = next(i for i in range(len(c) - 1) if c[i] != c[i + 1] and not (c[i] | c[i + 1]) & lg.OBSTACLE)
    c[i], c[i + 1] = c[i + 1], c[i]
    assert L.totals(swapped) == L.totals(world)
    with pytest.raises(L.InvalidBlock, match="state root"):
        F.validate_checkpoint(swapped, hist, chain.blocks[6], SEED, W, HGT, A, D, WALLS, trusted_parent_hash=hist[-1].hash())


def test_checkpoint_authenticates_seed_history_and_parameters(chain):
    world = _checkpoint(chain, 6)
    hist = chain.blocks[:6]
    blk = chain.blocks[6]
    with pytest.raises(L.InvalidBlock, match="genesis commitment"):
        F.validate_checkpoint(world, hist, blk, bytes(32), W, HGT, A, D, WALLS, trusted_parent_hash=hist[-1].hash())
    with pytest.raises(L.InvalidBlock, match="genesis commitment"):
        F.validate_checkpoint(world, hist, blk, SEED, W, HGT, A, D + 1, WALLS, trusted_parent_hash=hist[-1].hash())
    with pytest.raises(L.InvalidBlock, match="hash-linked"):
        F.validate_checkpoint(world, hist[:3] + hist[4:], blk, SEED, W, HGT, A, D, WALLS, trusted_parent_hash=hist[-1].hash())
    with pytest.raises(L.InvalidBlock, match="genesis header"):
        F.validate_checkpoint(world, hist[1:], blk, SEED, W, HGT, A, D, WALLS, trusted_parent_hash=hist[-1].hash())
    with pytest.raises(L.InvalidBlock):
        F.validate_checkpoint(world, [], blk, SEED, W, HGT, A, D, WALLS, trusted_parent_hash=bytes(32))


def test_cumulative_overflow_is_an_invalid_transition(chain):
    """A parent whose force impulse sits just below the i64 limit: the next firing cannot be represented, so the
    transition is invalid (never wrapped or saturated), both when building and when validating."""
    world = _checkpoint(chain, 6)
    lim = (1 << 63) - 2
    parent = replace(chain.blocks[5], force_impulse=(lim, 0))
    parent.encode()  # representable
    honest = chain.blocks[6]
    fired = honest.force_firings - chain.blocks[5].force_firings
    assert fired > 0
    child = replace(honest, parent_hash=parent.hash(), force_impulse=(lim + 2 * fired, 0))
    with pytest.raises(L.InvalidBlock, match="i64"):
        F.validate(world, parent, child, SEED)
    builder = F.ForcedChain(SEED, K, THR, world.copy(), chain.blocks[:5] + [parent])
    with pytest.raises(L.InvalidBlock, match="i64"):
        builder.advance()
    assert len(builder.blocks) == 6  # nothing appended


@pytest.mark.parametrize("k", range(6))
@pytest.mark.parametrize("thr", [0, THR, F.THRESHOLD_MAX])
def test_every_direction_fast_equals_reference_and_replays(k, thr):
    ref, fst = make(n=5, k=k, thr=thr), make(n=5, k=k, thr=thr, fast=True)
    assert [b.hash() for b in ref.blocks] == [b.hash() for b in fst.blocks]
    assert F.replay(ref, W, HGT, A, D, k, thr, WALLS)
    last, b0 = ref.blocks[-1], ref.blocks[0]
    a, b = lg.OFFSETS[k]
    assert last.force_impulse == (2 * last.force_firings * a, 2 * last.force_firings * b)
    if thr:
        assert last.force_firings > 0
    for i in (0, 1):
        assert last.momentum[i] + last.obstacle_impulse[i] - last.force_impulse[i] == b0.momentum[i]


EXTRA_FORGERIES = {
    "parent_hash": lambda b: replace(b, parent_hash=bytes(32)),
    "height": lambda b: replace(b, height=b.height + 1),
    "mass": lambda b: replace(b, mass=b.mass + 1),
    "obstacle_impulse": lambda b: replace(b, obstacle_impulse=(b.obstacle_impulse[0] + 1, b.obstacle_impulse[1])),
}


@pytest.mark.parametrize("name", sorted(EXTRA_FORGERIES))
def test_other_header_fields_forged_rejected(chain, name):
    world = _checkpoint(chain, 6)
    with pytest.raises(L.InvalidBlock):
        F.validate(world, chain.blocks[5], EXTRA_FORGERIES[name](chain.blocks[6]), SEED)


def test_self_consistent_forged_history_fails_without_the_trusted_anchor(chain):
    """Review round 2, P1-03-R2: rebuild headers 1..5 around a substituted state. Every link and the parent root are
    then consistent, so only the trusted parent hash can refuse it."""
    world = _checkpoint(chain, 6)
    fake = world.copy()
    c = fake.cells
    i = next(i for i in range(len(c) - 1) if c[i] != c[i + 1] and not (c[i] | c[i + 1]) & lg.OBSTACLE)
    c[i], c[i + 1] = c[i + 1], c[i]
    forged = [chain.blocks[0]]
    for b in chain.blocks[1:6]:
        root = L.state_root(fake) if b.height == 5 else b.state_root
        forged.append(replace(b, parent_hash=forged[-1].hash(), state_root=root))
    # the forged history is internally consistent and matches the fake state, but ends at a different hash
    _, nxt, _, fired = F.step(fake, SEED, 5, K, THR)
    child = F.block_for(nxt, forged[-1], (0, 0), fired, K, THR)
    with pytest.raises(L.InvalidBlock, match="trusted parent hash"):
        F.validate_checkpoint(fake, forged, child, SEED, W, HGT, A, D, WALLS, trusted_parent_hash=chain.blocks[5].hash())
    with pytest.raises(L.InvalidBlock, match="trusted parent hash"):
        F.validate_checkpoint(world, chain.blocks[:6], chain.blocks[6], SEED, W, HGT, A, D, WALLS,
                              trusted_parent_hash=chain.blocks[5].hash().hex())  # type: ignore[arg-type]


def test_checkpoint_history_must_keep_ruleset_and_force_parameters(chain):
    world = _checkpoint(chain, 6)
    hist = list(chain.blocks[:6])
    hist[2] = replace(hist[2], force_threshold=0)
    for j in range(3, 6):
        hist[j] = replace(hist[j], parent_hash=hist[j - 1].hash())
    blk = replace(chain.blocks[6], parent_hash=hist[-1].hash())
    with pytest.raises(L.InvalidBlock, match="genesis force parameters"):
        F.validate_checkpoint(world, hist, blk, SEED, W, HGT, A, D, WALLS, trusted_parent_hash=hist[-1].hash())


def test_ruleset_1_encode_is_strict():
    plain = L.Chain.start(SEED, W, HGT, A, D, WALLS)
    plain.advance()
    b = plain.blocks[1]
    for bad in (replace(b, height=True), replace(b, momentum=(1, 2, 3)), replace(b, mass=1 << 64),
                replace(b, producer="p" * 32)):
        with pytest.raises(L.InvalidBlock):
            bad.encode()
