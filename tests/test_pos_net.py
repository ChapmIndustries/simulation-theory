"""Proof of Simulation with independent workers (simtheory.pos_net)."""

import pytest

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_net as N

SEED = bytes(range(32))
W = H = 16
TILE = 8


@pytest.fixture(scope="module")
def world():
    chain = L.Chain.start(SEED, W, H, 1, 4)
    chain.advance()
    parent = chain.world
    honest_next = L.step(parent, SEED, chain.blocks[-1].height)[1]
    return parent, chain.blocks[-1].hash(), chain.blocks[-1].height, honest_next


def new_tick(world, k=8, d_ppm=0, store=None):
    parent, ph, tick, _ = world
    return N.Tick(ph, store or N.Store(parent), SEED, tick, TILE, beacon_round=10,
                  commit_deadline=9, open_deadline=12, k=k, d_ppm=d_ppm)


def honest_vals(world, region):
    return {c: world[3].get(*c) for c in P.regions(W, H, TILE)[region]}


def commit_all(t, workers, now=5, processes=0):
    done = N.run_workers([(w, t.job(i)) for i, w in enumerate(workers)], t.store, processes)
    for w, c in done:
        t.commit(now, w, c)
    return [w for w, _ in done]


def beacon(i):
    return L.H(b"test-beacon", L.u64(i))


def test_independent_worker_matches_reference_step(world):
    t = new_tick(world)
    for i, w in enumerate(commit_all(t, [N.Worker(f"w{i}") for i in range(4)])):
        assert w.tree.root == P.Tree(honest_vals(world, i)).root


def test_workers_in_separate_processes_agree(world):
    t = new_tick(world)
    ws = commit_all(t, [N.Worker(f"w{i}") for i in range(4)], processes=2)
    assert [w.tree.root for w in ws] == [P.Tree(honest_vals(world, i)).root for i in range(4)]


def test_honest_round_passes_under_many_beacons(world):
    for b in range(5):
        t = new_tick(world, k=8)
        commit_all(t, [N.Worker(f"w{i}") for i in range(4)])
        t.reveal_beacon(10, 10, beacon(b))
        assert not any(v.caught for v in t.audit(11))


def test_lying_store_is_detected_by_worker_with_evidence(world):
    parent = world[0]
    bad = (3, 2)  # inside region 0's halo
    t = new_tick(world, store=N.LyingStore(parent, bad))
    c = N.Worker("w0").compute(t.job(0), t.store)
    assert c.root is None and c.evidence == bad
    c3 = N.Worker("w3").compute(t.job(3), t.store)  # region 3's halo does not touch (3, 2)
    assert c3.root is not None


def test_cheater_with_every_cell_audited_is_caught(world):
    t = new_tick(world, k=64)
    commit_all(t, [N.FlipCheater("c", 1)] + [N.Worker(f"w{i}") for i in range(1, 4)])
    t.reveal_beacon(10, 10, beacon(0))
    v = t.audit(11)
    assert v[0].caught_by_spot and not any(x.caught for x in v[1:])


def test_forged_opening_is_rejected(world):
    t = new_tick(world, k=64)
    commit_all(t, [N.ForgedOpening("f", 3, honest_vals(world, 0))]
               + [N.Worker(f"w{i}") for i in range(1, 4)])
    t.reveal_beacon(10, 10, beacon(0))
    v = t.audit(11)[0]
    assert v.bad_opening and v.caught and not v.caught_by_spot


def test_selective_abort_counts_as_caught(world):
    t = new_tick(world, k=64)
    commit_all(t, [N.Withholder("a", 2, honest_vals(world, 0))]
               + [N.Worker(f"w{i}") for i in range(1, 4)])
    t.reveal_beacon(10, 10, beacon(0))
    v = t.audit(11)[0]
    assert v.withheld and v.caught


def test_late_openings_count_as_withheld(world):
    t = new_tick(world)
    commit_all(t, [N.Worker(f"w{i}") for i in range(4)])
    t.reveal_beacon(10, 10, beacon(0))
    assert all(v.withheld for v in t.audit(13))


def test_duplicate_catches_sparse_cheat_unless_colluding(world):
    cheater = N.FlipCheater("c", 1)
    t = new_tick(world, k=0, d_ppm=P.PPM)
    commit_all(t, [cheater] + [N.Worker(f"w{i}") for i in range(1, 4)])
    t.reveal_beacon(10, 10, beacon(0))
    v = t.audit(11, duplicates={0: N.Worker("dup")})[0]
    assert v.duplicated and v.caught_by_duplicate

    t = new_tick(world, k=0, d_ppm=P.PPM)
    commit_all(t, [cheater] + [N.Worker(f"w{i}") for i in range(1, 4)])
    t.reveal_beacon(10, 10, beacon(0))
    v = t.audit(11, duplicates={0: N.ColludingDuplicate("cartel", cheater)})[0]
    assert v.duplicated and not v.caught


def test_beacon_state_machine_rules(world):
    parent, ph, tick, _ = world
    with pytest.raises(N.ProtocolError):
        N.Tick(ph, N.Store(parent), SEED, tick, TILE, beacon_round=9, commit_deadline=9,
               open_deadline=12, k=8, d_ppm=0)
    t = new_tick(world)
    w = N.Worker("w0")
    assert not t.commit(10, w, w.compute(t.job(0), t.store))      # after the commit deadline
    with pytest.raises(N.ProtocolError):
        t.reveal_beacon(9, 10, beacon(0))                          # too early
    with pytest.raises(N.ProtocolError):
        t.reveal_beacon(10, 11, beacon(0))                         # wrong round
    with pytest.raises(N.ProtocolError):
        t.audit(11)                                                # no challenge yet
    t.reveal_beacon(10, 10, beacon(0))
    with pytest.raises(N.ProtocolError):
        t.commit(10, w, w.compute(t.job(0), t.store))              # commits closed
    v = t.audit(11)
    assert all(x.missed_commit for x in v)


def test_withholding_store_is_reported(world):
    t = new_tick(world, store=N.WithholdingStore(world[0], (8, 8)))
    c = N.Worker("w3").compute(t.job(3), t.store)
    assert c.root is None and c.evidence == (8, 8)


def test_persistent_worker_fetches_only_the_ring(world):
    parent = world[0]
    t = new_tick(world)
    cells = t.job(0).cells
    stateless = N.Worker("a").compute(t.job(0), t.store)
    persistent = N.Worker("b").compute(t.job(0), t.store,
                                       known={c: parent.get(*c) for c in cells})
    assert persistent.root == stateless.root
    ring = len(N.halo(cells, W, H)) - len(cells)
    assert ring == 4 * TILE + 2
    # every opening costs one leaf hash plus the path; persistent mode opens only the ring
    assert persistent.cost.hashes < stateless.cost.hashes
