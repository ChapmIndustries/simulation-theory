"""Proof of Simulation audit simulator: protocol pieces and deliberate cheaters."""

import pytest

from simtheory import ledger as L
from simtheory import lightcone as LC
from simtheory import pos as P

SEED = bytes(range(32))
W = H = 16
TILE = 8


@pytest.fixture(scope="module")
def setup():
    chain = L.Chain.start(SEED, W, H, 1, 4)
    chain.advance()  # audit tick 1 -> 2, so the parent is not genesis
    return chain.world, chain.blocks[-1].hash(), chain.blocks[-1].height


def make_round(setup, workers):
    parent, ph, tick = setup
    return P.Round(parent, ph, SEED, tick, TILE, workers)


def beacon(i: int) -> bytes:
    return L.H(b"test-beacon", L.u64(i))


@pytest.mark.parametrize("n", [1, 2, 3, 5, 7, 8, 13, 64])
def test_tree_root_matches_layer_root_and_proofs_verify(n):
    cells = {(q, 0): (q * 37) % 128 for q in range(n)}
    t = P.Tree(cells)
    assert t.root == LC.layer_root(cells)
    for i, c in enumerate(t.keys):
        leaf = P.leaf_hash(*c, t.values[i])
        assert P.verify_proof(t.root, n, i, leaf, t.proof(i))
        assert not P.verify_proof(t.root, n, i, P.leaf_hash(*c, t.values[i] ^ 1), t.proof(i))
        if n > 1:
            assert not P.verify_proof(t.root, n, (i + 1) % n, leaf, t.proof(i))


def test_recompute_cell_matches_reference_step(setup):
    parent, _, tick = setup
    nxt = L.step(parent, SEED, tick)[1]
    for r in range(H):
        for q in range(W):
            assert P.recompute_cell(parent, SEED, tick, (q, r)) == nxt.get(q, r)


def test_pick_cells_distinct_deterministic():
    ch = bytes(32)
    a = P.pick_cells(ch, 3, 64, 16)
    assert a == P.pick_cells(ch, 3, 64, 16)
    assert len(set(a)) == 16 and all(0 <= i < 64 for i in a)
    assert a != P.pick_cells(ch, 4, 64, 16)
    assert sorted(P.pick_cells(ch, 0, 10, 99)) == list(range(10))


def test_honest_workers_never_flagged(setup):
    rnd = make_round(setup, [P.Honest() for _ in range(4)])
    assert rnd.bad == [0, 0, 0, 0]
    for b in range(20):
        res = rnd.audit(beacon(b), k=16, d_ppm=500_000)
        assert not res.caught


def test_single_cell_cheat_caught_by_duplicate_and_bisection_finds_the_cell(setup):
    workers = [P.Honest() for _ in range(4)]
    workers[2] = P.SingleCell()
    rnd = make_round(setup, workers)
    assert rnd.bad == [0, 0, 1, 0]
    res = rnd.audit(beacon(0), k=0, d_ppm=P.PPM)  # duplicate every region, no spot audits
    v = res.verdicts[2]
    assert v.caught_by_duplicate and not v.caught_by_spot
    parent, _, tick = setup
    wrong = v.dispute_cell
    honest = L.step(parent, SEED, tick)[1]
    assert rnd.trees[2].values[rnd.trees[2].index[wrong]] != honest.get(*wrong)
    assert not any(res.verdicts[i].caught for i in (0, 1, 3))


def test_full_spot_audit_catches_any_bad_cell(setup):
    workers = [P.SingleCell(salt=bytes([i])) for i in range(4)]
    rnd = make_round(setup, workers)
    res = rnd.audit(beacon(1), k=TILE * TILE, d_ppm=0)
    assert all(v.caught_by_spot for v in res.verdicts)


def test_skiphash_conserves_totals_but_recomputation_catches_it(setup):
    parent, _, tick = setup
    rnd = make_round(setup, [P.SkipHash() for _ in range(4)])
    assert sum(rnd.bad) > 0
    cheat = L.World(W, H, bytearray(W * H))
    for cells, tree in zip(rnd.regions, rnd.trees):
        for c, v in zip(tree.keys, tree.values):
            cheat.cells[cheat.idx(*c)] = v
    honest = rnd.honest_next
    # Mass and momentum totals are identical: a totals-only validator would accept this block.
    assert L.totals(cheat) == L.totals(honest)
    assert cheat.cells != honest.cells
    res = rnd.audit(beacon(2), k=TILE * TILE, d_ppm=0)
    assert any(v.caught_by_spot for v in res.verdicts)


def test_adaptive_cheater_beats_precommit_challenge_but_not_postcommit(setup):
    parent, ph, tick = setup
    k = 8
    insecure = L.H(b"x-insecure", ph)  # known before commitment
    regs = P.regions(W, H, TILE)

    def predict(cells):
        ri = regs.index(cells)
        idx = P.pick_cells(insecure, ri, len(cells), k)
        keys = sorted(cells, key=lambda c: (c[1], c[0]))
        return {keys[i] for i in idx}

    rnd = make_round(setup, [P.Adaptive(predict) for _ in range(4)])
    assert all(b == TILE * TILE - k for b in rnd.bad)
    # Insecure protocol: the audit uses the challenge the cheater could predict -> never caught.
    res = rnd.audit(b"", k=k, d_ppm=0, ch=insecure)
    assert not res.caught
    # Post-commit challenge: the roots are hashed in, so the guesses are worthless.
    res = rnd.audit(beacon(3), k=k, d_ppm=0)
    assert all(v.caught_by_spot for v in res.verdicts)


def test_detection_rate_matches_hypergeometric(setup):
    workers = [P.FlipFraction(100_000, salt=bytes([i])) for i in range(4)]
    rnd = make_round(setup, workers)
    k, trials = 4, 300
    caught = [0] * 4
    for b in range(trials):
        res = rnd.audit(beacon(1000 + b), k=k, d_ppm=0)
        for v in res.verdicts:
            caught[v.region] += v.caught_by_spot
    for ri in range(4):
        p = P.p_spot(TILE * TILE, rnd.bad[ri], k)
        sd = (p * (1 - p) / trials) ** 0.5
        assert abs(caught[ri] / trials - p) < 4 * sd + 1e-9


def test_closed_forms():
    assert P.p_spot(100, 0, 10) == 0.0
    assert P.p_spot(100, 95, 10) == 1.0
    assert abs(P.p_spot(10**9, 50_000_000, 64) - (1 - 0.95 ** 64)) < 1e-6
    assert abs(P.p_tick(256, 1, 0, 0.1) - 0.1) < 1e-12
