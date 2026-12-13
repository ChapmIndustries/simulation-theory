"""Adaptive strategies and cheaper honest work (simtheory.pos_adaptive)."""

from fractions import Fraction

import pytest

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_adaptive as A
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory.contracts import lattice_gas as lg

SEED = bytes(range(32))
W = H = 16
TILE = 8


@pytest.fixture(scope="module")
def world():
    chain = L.Chain.start(SEED, W, H, 1, 4)
    chain.advance()
    chain.advance()
    return chain.world, chain.blocks[-1].hash(), chain.blocks[-1].height


def tick_for(world):
    parent, ph, t = world
    store = N.Store(parent)
    return N.Tick(ph, store.root, W, H, store, SEED, t, TILE, beacon_round=10,
                  commit_deadline=9, open_deadline=12, k=8, d_ppm=0), store


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 13, 16, 37])
def test_multiproof_accepts_every_subset_shape_and_rejects_changes(n):
    tree = P.Tree({(q, 0): (q * 7) % 64 for q in range(n)})
    subsets = [[0], [n - 1], list(range(n)), list(range(0, n, 2)), list(range(n // 2, n))]
    for idx in subsets:
        idx = sorted(set(idx))
        leaves = {i: tree.levels[0][i] for i in idx}
        proof = A.multiproof(tree, idx)
        assert A.verify_multiproof(tree.root, n, leaves, proof)
        bad = dict(leaves)
        bad[idx[0]] = P.leaf_hash(idx[0], 0, 63 - tree.values[idx[0]])
        assert not A.verify_multiproof(tree.root, n, bad, proof)
        assert not A.verify_multiproof(tree.root, n, leaves, proof + [bytes(32)])   # padded
        if proof:
            assert not A.verify_multiproof(tree.root, n, leaves, proof[:-1])          # truncated
        assert not A.verify_multiproof(tree.root, n + 1, leaves, proof)             # wrong size
    assert not A.verify_multiproof(tree.root, n, {}, [])
    assert not A.verify_multiproof(tree.root, n, {n: bytes(32)}, [])


def test_multiproof_costs_fewer_hashes_than_single_proofs(world):
    _, store = tick_for(world)
    idx = list(range(0, 64))
    single, batch = P.Cost(), P.Cost()
    for i in idx:
        P.verify_proof(store.root, store.n, i, store.tree.levels[0][i], store.tree.proof(i), single)
    assert A.verify_multiproof(store.root, store.n, {i: store.tree.levels[0][i] for i in idx},
                               A.multiproof(store.tree, idx), batch)
    assert batch.hashes * 4 < single.hashes


def test_tie_matters_is_exactly_where_the_table_differs():
    for s in range(64):
        assert A.tie_matters(s) == (lg.collide(s, 0) != lg.collide(s, 1))
        assert not A.tie_matters(s | lg.OBSTACLE)


@pytest.mark.parametrize("batch,lazy", [(True, True), (True, False), (False, True)])
def test_efficient_worker_commits_the_honest_root_for_less(world, batch, lazy):
    tick, store = tick_for(world)
    for ri in range(len(tick.regions)):
        h = N.Worker("h").compute(tick.job(ri), store)
        e = A.EfficientWorker("e", batch, lazy).compute(tick.job(ri), store)
        assert e.root == h.root
        assert E.work_cost(e.cost) < E.work_cost(h.cost)


def test_efficient_worker_names_every_planted_or_withheld_cell(world):
    tick, store = tick_for(world)
    job = tick.job(0)
    for c in N.halo(job.cells, W, H):
        got = A.EfficientWorker("e").compute(job, E.CanaryStore(store, c))
        assert got.root is None and got.evidence == c
    c = N.halo(job.cells, W, H)[5]
    got = A.EfficientWorker("e").compute(job, N.WithholdingStore(world[0], c))
    assert got.root is None and got.evidence == c


def test_dodger_reports_a_canary_only_when_it_has_an_independent_source(world):
    tick, store = tick_for(world)
    job = tick.job(0)
    c = N.halo(job.cells, W, H)[3]
    planted = E.CanaryStore(store, c)
    seen = A.Dodger("d", store).compute(job, planted)
    assert seen.root is None and seen.evidence == c
    blind = A.Dodger("d", None).compute(job, planted)
    assert blind.root is not None                       # computed on the planted value
    quiet = A.Dodger("d", store).compute(job, store)
    assert quiet.root == N.Worker("h").compute(job, store).root
    assert E.work_cost(quiet.cost) == E.work_cost(N.TrustingWorker("t").compute(job, store).cost)


def test_eclipsed_worker_sees_only_the_attackers_store(world):
    tick, store = tick_for(world)
    job = tick.job(0)
    liar = N.LyingStore(world[0], N.halo(job.cells, W, H)[3])
    refused = A.Eclipsed(N.Worker("h"), liar).compute(job, store)
    assert refused.root is None and refused.evidence == liar.bad
    saved = A.Eclipsed(A.Dodger("d", store), liar).compute(job, store)
    assert saved.root is None and saved.evidence == liar.bad
    fooled = A.Eclipsed(A.Dodger("d", liar), liar)
    assert fooled.compute(job, store).root is not None and fooled.tree is not None


def test_learner_is_deterministic_and_settles_on_the_best_arm():
    def run():
        lr = A.Learner([0, 1, 2], warmup=5, eps_ppm=100_000)
        picks = []
        for _ in range(300):
            a = lr.choose()
            picks.append(a)
            lr.observe(a, {0: 10, 1: 30, 2: -50}[a])
        return lr, picks
    a, pa = run()
    b, pb = run()
    assert pa == pb and a.best() == 1 == b.best()
    assert a.pulls[1] > 200 and min(a.pulls.values()) >= 5


@pytest.mark.parametrize("batch,lazy", [(True, True), (True, False), (False, True)])
def test_efficient_worker_with_a_cache_covering_the_whole_halo(batch, lazy):
    """One region covering the whole periodic box, persistent mode (Codex review of PR #39)."""
    chain = L.Chain.start(SEED, W, H, 1, 4)
    chain.advance()
    store = N.Store(chain.world)
    tick = N.Tick(chain.blocks[-1].hash(), store.root, W, H, store, SEED, chain.blocks[-1].height,
                  W, beacon_round=10, commit_deadline=9, open_deadline=12, k=8, d_ppm=0)
    job = tick.job(0)
    known = {c: chain.world.get(*c) for c in job.cells}
    h = N.Worker("h").compute(job, store, known, store.root)
    e = A.EfficientWorker("e", batch, lazy).compute(job, store, known, store.root)
    assert e.root == h.root and e.root is not None
    stale = A.EfficientWorker("e", batch, lazy).compute(job, store, known, bytes(32))
    assert stale.root == h.root          # a cache for another root is ignored, inputs are fetched
    assert E.work_cost(stale.cost) > E.work_cost(e.cost)


def test_a_wrong_cell_never_pays_for_the_physics_it_saves():
    """The dominance bound of the run note, checked on 40 ticks x 4 regions of a 32 x 32 box:
    all the physics work left to an efficient worker (updates + needed tie hashes) costs less
    than the expected loss from ONE wrong cell with no bond and the duplicate in the cartel."""
    reward, k, tile, size = 6000, 16, 16, 32
    chain = L.Chain.start(SEED, size, size, 1, 4)
    worst = 0
    for _ in range(40):
        chain.advance()
        store = N.Store(chain.world)
        tick = N.Tick(chain.blocks[-1].hash(), store.root, size, size, store, SEED,
                      chain.blocks[-1].height, tile, beacon_round=10, commit_deadline=9,
                      open_deadline=12, k=k, d_ppm=0)
        for ri in range(4):
            c = A.EfficientWorker("e").compute(tick.job(ri), store).cost
            worst = max(worst, c.cell_updates + c.tie_hashes)
    n = tile * tile
    assert worst * n < k * reward                      # worst < (k / n) * reward = 375
    # One cell costs at most 1 update + 6 tie hashes: guessing it pays only below 1.9% error.
    e = A.guess_break_even(7, n, k, reward, 0)
    assert e == Fraction(7 * 256, 16 * 6000) and float(e) < 0.02
    assert A.guess_break_even(7, n, k, reward, 20_000) < Fraction(1, 200)
