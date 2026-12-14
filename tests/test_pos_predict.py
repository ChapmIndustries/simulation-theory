"""Caching and prediction against Proof of Simulation (simtheory.pos_predict)."""

from fractions import Fraction

import pytest

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import pos_predict as PR

SEED = bytes(range(32))
W = H = 32
TILE = 16
KW = {"beacon_round": 10, "commit_deadline": 9, "open_deadline": 12, "d_ppm": 0}


def layer(world):
    return {(q, r): world.get(q, r) for r in range(H) for q in range(W)}


def tick_for(world, t, k=4, k_active=8):
    store = N.Store(world)
    return PR.ActiveTick(b"p" * 32, store.root, W, H, store, SEED, t, TILE, k=k,
                         k_active=k_active, **KW), store


def test_sparse_world_is_deterministic_and_has_the_asked_particles():
    a, b = PR.sparse_world(SEED, W, H, 5), PR.sparse_world(SEED, W, H, 5)
    assert a.cells == b.cells
    assert sum(map(bool, a.cells)) == 5 and L.totals(a)[0] == 5
    with pytest.raises(ValueError):
        PR.sparse_world(SEED, 2, 2, 5)


@pytest.mark.parametrize("world", [PR.sparse_world(SEED, W, H, 6),
                                   L.genesis_world(SEED, W, H, 1, 4)])
def test_a_cell_that_is_not_active_is_zero_at_the_next_tick(world):
    for t in range(6):
        nxt = L.step(world, SEED, t)[1]
        par = layer(world)
        for cells in P.regions(W, H, TILE):
            keys = sorted(cells, key=lambda c: (c[1], c[0]))
            act = set(PR.active_cells(par, keys, W, H))
            assert all(nxt.get(*c) == 0 for i, c in enumerate(keys) if i not in act)
        world = nxt


@pytest.mark.parametrize("particles", [3, 400])
def test_caching_worker_commits_the_reference_root_and_pays_less_on_a_hit(particles):
    world = PR.sparse_world(SEED, W, H, particles)
    cache: dict = {}
    hits = 0
    for t in range(5):
        tick, store = tick_for(world, t)
        for ri in range(4):
            job = tick.job(ri)
            w = PR.CachingWorker("c", cache)
            c = w.compute(job, store)
            ref = N.Worker("h").compute(job, store)
            assert c.root == ref.root
            if w.hit:
                hits += 1
                assert E.work_cost(c.cost) < E.work_cost(PR.CachingWorker("x").compute(job, store).cost)
        world = L.step(world, SEED, t)[1]
    assert (hits > 0) == (particles == 3)   # a dense region has tie-dependent cells: never cached


def test_caching_worker_reports_a_lying_store_instead_of_using_its_cache():
    world = PR.sparse_world(SEED, W, H, 0)
    tick, store = tick_for(world, 0)
    cache: dict = {}
    assert PR.CachingWorker("c", cache).compute(tick.job(0), store).root is not None
    bad = (3, 3)
    c = PR.CachingWorker("c", cache).compute(tick.job(0), N.LyingStore(world, bad))
    assert c.root is None and c.evidence == bad


def test_replayer_costs_nothing_and_refuses_another_region():
    world = PR.sparse_world(SEED, W, H, 0)
    tick, store = tick_for(world, 0)
    cells = tick.job(0).cells
    r = PR.Replayer("r", PR.vacuum_tree(cells))
    c = r.compute(tick.job(0), store)
    assert E.work_cost(c.cost) == 0 and c.root == N.Worker("h").compute(tick.job(0), store).root
    with pytest.raises(ValueError):
        r.compute(tick.job(1), store)


def one_particle_region():
    """A world, tick and region where the vacuum guess is wrong in exactly one cell."""
    world = PR.sparse_world(SEED, W, H, 1)
    for t in range(8):
        nxt = L.step(world, SEED, t)[1]
        for ri, cells in enumerate(P.regions(W, H, TILE)):
            if sum(1 for c in cells if nxt.get(*c)) == 1:
                return world, t, ri
        world = nxt
    raise AssertionError("no such region")


def test_active_pick_adds_only_active_cells_and_is_deterministic():
    world, t, ri = one_particle_region()
    tick, store = tick_for(world, t, k=4, k_active=8)
    job = tick.job(ri)
    keys = sorted(job.cells, key=lambda c: (c[1], c[0]))
    act = set(PR.active_cells(layer(world), keys, W, H))
    assert 0 < len(act) <= 7
    tick.challenge = L.H(b"t", b"1")
    cost = P.Cost()
    idx = tick.pick(ri, len(keys), cost)
    assert idx == tick.pick(ri, len(keys), P.Cost())
    assert idx[:4] == P.pick_cells(tick.challenge, ri, len(keys), 4)
    assert len(set(idx)) == len(idx) and act <= set(idx) and set(idx[4:]) <= act
    assert cost.hashes > 4            # the auditor's read of the halo is paid for
    plain, _ = tick_for(world, t, k=4, k_active=0)
    plain.challenge = tick.challenge
    assert plain.pick(ri, len(keys), P.Cost()) == idx[:4]
    lying = PR.ActiveTick(b"p" * 32, store.root, W, H, N.LyingStore(world, keys[0]), SEED, t, TILE,
                          k=4, k_active=8, **KW)
    lying.challenge = tick.challenge
    assert lying.pick(ri, len(keys), P.Cost()) == idx[:4]
    with pytest.raises(N.ProtocolError):
        tick_for(world, t, k_active=-1)


def test_a_store_that_fails_the_auditors_read_cannot_get_a_region_finalised():
    """A store in league with a replayer must not be able to switch the active audits off."""
    world, t, ri = one_particle_region()
    params = E.Params(reward=6000, dup_reward=0, bond=1000)
    honest_store = N.Store(world)
    keys = sorted(P.regions(W, H, TILE)[ri], key=lambda c: (c[1], c[0]))
    paid = 0
    for j in range(20):
        tick = PR.ActiveTick(b"p" * 32, honest_store.root, W, H, N.LyingStore(world, keys[0]), SEED,
                             t, TILE, k=8, k_active=8, **KW)
        books = E.Books()
        books.mint("r", 10 ** 6)
        books.post_bond("r", params.bond)
        s = E.play_tick(books, params, tick, {ri: PR.Replayer("r", PR.vacuum_tree(keys))},
                        L.H(b"b", L.u64(j)))[ri]
        assert s.reason in ("caught", "store-fault")
        paid += s.paid
    assert paid == 0


@pytest.mark.parametrize("k_active,always", [(0, False), (8, True)])
def test_split_audit_catches_every_wrong_vacuum_guess_and_uniform_does_not(k_active, always):
    world, t, ri = one_particle_region()
    params = E.Params(reward=6000, dup_reward=0, bond=1000)
    caught = 0
    for j in range(40):
        tick, _ = tick_for(world, t, k=8, k_active=k_active)
        books = E.Books()
        books.mint("r", 10 ** 6)
        books.post_bond("r", params.bond)
        w = PR.Replayer("r", PR.vacuum_tree(tick.job(ri).cells))
        s = E.play_tick(books, params, tick, {ri: w}, L.H(b"b", L.u64(j)))[ri]
        caught += s.reason == "caught"
        assert (s.reason == "caught") != bool(s.paid)
    assert caught == 40 if always else caught < 20   # uniform: 8 of 256 per audit


def test_closed_forms():
    for n, bad, k in [(256, 1, 16), (256, 2, 8), (7, 1, 8), (14, 2, 8), (256, 0, 16), (0, 0, 8)]:
        assert float(PR.p_spot(n, bad, k)) == pytest.approx(P.p_spot(n, bad, k) if n else 0.0)
    d = Fraction(1, 4)
    assert PR.p_catch(256, 1, 16, d) == Fraction(19, 64)
    assert PR.p_catch(256, 1, 8, d, 7, 1, 8) == 1
    assert PR.p_catch(256, 0, 16, d) == 0
    # one particle in sixteen regions, uniform audit: the bond grows as one over the occupancy
    b1 = PR.deterring_bond(830, Fraction(1, 16) * Fraction(19, 64), 6000)
    assert round(b1) == 38_733
    assert PR.deterring_bond(830, Fraction(1, 64) * Fraction(19, 64), 6000) > 4 * b1
    with pytest.raises(ValueError):
        PR.deterring_bond(830, Fraction(0), 6000)
    assert PR.rational_harm(830, Fraction(1), 6000, 0) == 0
    assert PR.rational_harm(830, Fraction(19, 64), 6000, 20_000) == Fraction(830 * 45, 19 * 26_000)
    assert PR.rational_harm(10 ** 9, Fraction(1, 2), 1, 0) == 1
