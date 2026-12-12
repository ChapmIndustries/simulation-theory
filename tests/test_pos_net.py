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
    root = N.Store(parent).root  # the trusted commitment from the accepted parent block
    return N.Tick(ph, root, W, H, store or N.Store(parent), SEED, tick, TILE, beacon_round=10,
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
        N.Tick(ph, N.Store(parent).root, W, H, N.Store(parent), SEED, tick, TILE, beacon_round=9,
               commit_deadline=9, open_deadline=12, k=8, d_ppm=0)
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
                                       known={c: parent.get(*c) for c in cells},
                                       known_root=t.parent_root)
    assert persistent.root == stateless.root
    ring = len(N.halo(cells, W, H)) - len(cells)
    assert ring == 4 * TILE + 2
    # every opening costs one leaf hash plus the path; persistent mode opens only the ring
    assert persistent.cost.hashes < stateless.cost.hashes


def test_self_consistent_fake_store_is_rejected(world):
    """Codex P1: a store serving a whole fake (but internally consistent) parent tree."""
    fake = L.World(W, H, bytearray(W * H))
    t = new_tick(world, store=N.Store(fake))
    for i in range(4):
        assert N.Worker(f"w{i}").compute(t.job(i), t.store).root is None


class Malformed(N.Worker):
    def openings(self, indices):
        return [(256, [])] * len(indices)


class Raises(N.Worker):
    def openings(self, indices):
        raise RuntimeError("no")


def test_malformed_or_raising_openings_count_as_caught(world):
    """Codex P1: bad openings become verdicts instead of aborting the audit."""
    t = new_tick(world, k=8)
    commit_all(t, [Malformed("m"), Raises("r"), N.Worker("w2"), N.Worker("w3")])
    t.reveal_beacon(10, 10, beacon(0))
    v = t.audit(11)
    assert v[0].bad_opening and v[1].withheld and not v[2].caught and not v[3].caught
    assert t.phase is N.Phase.DONE


class DropsTree(N.FlipCheater):
    def openings(self, indices):
        out = super().openings(indices)
        self.tree = None
        return out


class SwapsTree(N.FlipCheater):
    """Answers the dispute from an honest tree instead of the one it committed."""

    def __init__(self, wid, honest):
        super().__init__(wid, 1)
        self.honest_tree = P.Tree(honest)

    def openings(self, indices):
        out = super().openings(indices)
        self.tree = self.honest_tree
        return out


def test_dispute_answers_must_match_the_committed_root(world):
    """Codex P1: dropping or swapping the tree after commit cannot dodge the duplicate."""
    for cheater in (DropsTree("c", 1), SwapsTree("s", honest_vals(world, 0))):
        t = new_tick(world, k=0, d_ppm=P.PPM)
        commit_all(t, [cheater] + [N.Worker(f"w{i}") for i in range(1, 4)])
        t.reveal_beacon(10, 10, beacon(0))
        v = t.audit(11, duplicates={0: N.Worker("dup")})[0]
        assert v.caught and (v.failed_dispute or v.caught_by_duplicate)


def test_lying_duplicate_cannot_convict_an_honest_worker(world):
    t = new_tick(world, k=0, d_ppm=P.PPM)
    commit_all(t, [N.Worker(f"w{i}") for i in range(4)])
    t.reveal_beacon(10, 10, beacon(0))
    v = t.audit(11, duplicates={0: N.FlipCheater("liar", 3)})[0]
    assert v.duplicated and not v.caught
    # The bisection cleared one leaf only, so the region is not yet checked: the lying duplicate
    # is at fault and, with no replacement, the region stays unresolved rather than passing.
    assert v.duplicate_faults == ["liar"] and v.unresolved and not v.finalizable
    t = new_tick(world, k=0, d_ppm=P.PPM)
    commit_all(t, [N.Worker(f"w{i}") for i in range(4)])
    t.reveal_beacon(10, 10, beacon(0))
    v = t.audit(11, duplicates={0: [N.FlipCheater("liar", 3), N.Worker("d2")]})[0]
    assert v.duplicate_faults == ["liar"] and v.duplicate_worker == "d2" and v.finalizable


def test_stale_cache_is_discarded(world):
    """ChatGPT v0.7 P1-04: a cache bound to another root (e.g. before a rollback) is not used."""
    parent = world[0]
    t = new_tick(world)
    cells = t.job(0).cells
    stale = {c: parent.get(*c) ^ 1 for c in cells}  # wrong values from a rolled-back history
    c = N.Worker("b").compute(t.job(0), t.store, known=stale, known_root=b"\x01" * 32)
    assert c.root == P.Tree(honest_vals(world, 0)).root


def test_commitments_are_immutable_and_assigned(world):
    parent, ph, tick, _ = world
    t = N.Tick(ph, N.Store(parent).root, W, H, N.Store(parent), SEED, tick, TILE, beacon_round=10,
               commit_deadline=9, open_deadline=12, k=8, d_ppm=0, assignment={0: "w0"})
    w = N.Worker("w0")
    first = w.compute(t.job(0), t.store)
    assert t.commit(5, w, first)
    assert not t.commit(6, w, first)                                  # no replacement
    intruder = N.Worker("x")
    assert not t.commit(5, intruder, intruder.compute(t.job(0), t.store))


def test_beacon_must_be_authentic_and_on_time(world):
    parent, ph, tick, _ = world
    good = beacon(7)
    t = N.Tick(ph, N.Store(parent).root, W, H, N.Store(parent), SEED, tick, TILE, beacon_round=11,
               commit_deadline=9, open_deadline=12, k=8, d_ppm=0,
               beacon_check=lambda rnd, b: rnd == 11 and b == good)
    with pytest.raises(N.ProtocolError):
        t.reveal_beacon(10, 11, good)        # after the commit deadline but before the round
    with pytest.raises(N.ProtocolError):
        t.reveal_beacon(11, 11, beacon(8))   # forged beacon
    t.reveal_beacon(11, 11, good)


def test_missing_duplicate_leaves_region_unresolved(world):
    """ChatGPT v0.7 P1-06: selection without an available duplicate blocks finality."""
    t = new_tick(world, k=0, d_ppm=P.PPM)
    commit_all(t, [N.Worker(f"w{i}") for i in range(4)])
    t.reveal_beacon(10, 10, beacon(0))
    v = t.audit(11, duplicates={0: N.Worker("dup")})
    assert v[0].finalizable and not v[1].finalizable and v[1].unresolved and not v[1].caught


def test_duplicate_that_cannot_compute_leaves_region_unresolved(world):
    t = new_tick(world, k=0, d_ppm=P.PPM)
    commit_all(t, [N.Worker(f"w{i}") for i in range(4)])
    t.reveal_beacon(10, 10, beacon(0))
    t.store = N.WithholdingStore(world[0], (3, 3))   # the duplicate's halo fetch now fails
    v = t.audit(11, duplicates={0: N.Worker("dup")})[0]
    assert v.unresolved and not v.finalizable


def test_commitment_must_name_its_submitter(world):
    parent, ph, tick, _ = world
    t = N.Tick(ph, N.Store(parent).root, W, H, N.Store(parent), SEED, tick, TILE, beacon_round=10,
               commit_deadline=9, open_deadline=12, k=8, d_ppm=0, assignment={0: "w0"})
    intruder = N.Worker("x")
    c = intruder.compute(t.job(0), t.store)
    c.worker = "w0"                                  # forged name
    assert not t.commit(5, intruder, c)


def test_opening_with_bit_7_set_is_malformed():
    """SPEC_CoreLedger v0.3 section 2: bit 7 must be 0 wherever a state byte is received."""
    from simtheory.pos_net import well_formed_opening
    assert well_formed_opening((0x7F, [None]))
    assert not well_formed_opening((0x80, [None]))
