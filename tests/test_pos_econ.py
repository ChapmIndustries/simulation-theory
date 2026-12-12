"""Bond-and-slash accounting for Proof of Simulation (simtheory.pos_econ)."""

from fractions import Fraction

import pytest

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N
from simtheory import rollback as RB

SEED = bytes(range(32))
W = H = 16
TILE = 8
PRM = E.Params(reward=1000, dup_reward=900, bond=5000, bounty_ppm=400_000, canary_reward=300)


@pytest.fixture(scope="module")
def world():
    chain = L.Chain.start(SEED, W, H, 1, 4)
    chain.advance()
    parent = chain.world
    honest_next = L.step(parent, SEED, chain.blocks[-1].height)[1]
    return parent, chain.blocks[-1].hash(), chain.blocks[-1].height, honest_next


def new_tick(world, k=8, d_ppm=0):
    parent, ph, tick, _ = world
    store = N.Store(parent)
    return N.Tick(ph, store.root, W, H, store, SEED, tick, TILE, beacon_round=10,
                  commit_deadline=9, open_deadline=12, k=k, d_ppm=d_ppm)


def books_for(*workers):
    b = E.Books()
    for w in workers:
        b.mint(w.wid, 20_000)
        b.post_bond(w.wid, PRM.bond)
    return b


def honest_root(world, region):
    return P.Tree({c: world[3].get(*c) for c in P.regions(W, H, TILE)[region]}).root


BEACON = L.H(b"econ-test", b"0")


def test_books_conserve_and_slash_splits_exactly():
    b = E.Books()
    b.mint("a", 1001)
    b.post_bond("a", 1001)
    assert b.slash("a", "x", 333_333) == (0, 333, 668)
    assert (b.balance["x"], b.burned, b.bond["a"], b.minted) == (333, 668, 0, 1001)
    b.check()
    b.burned -= 1
    with pytest.raises(E.BooksError):
        b.check()


def test_bond_must_be_funded_and_amounts_valid():
    b = E.Books()
    b.mint("a", 10)
    with pytest.raises(E.BooksError):
        b.post_bond("a", 11)
    with pytest.raises(E.BooksError):
        b.mint("a", -1)
    with pytest.raises(E.BooksError):
        E.Params(reward=-1, dup_reward=0, bond=0)
    with pytest.raises(E.BooksError):
        E.Params(reward=1, dup_reward=0, bond=0, bounty_ppm=E.PPM + 1)


def test_unbonded_worker_is_not_given_work(world):
    w = N.Worker("w")
    with pytest.raises(E.BooksError):
        E.play_tick(E.Books(), PRM, new_tick(world), {0: w}, BEACON)


def test_honest_region_is_paid_and_expense_is_its_measured_work(world):
    w = N.Worker("w")
    b = books_for(w)
    before = b.worth("w")
    s = E.play_tick(b, PRM, new_tick(world), {0: w}, BEACON)[0]
    cost = E.work_cost(N.Worker("x").compute(new_tick(world).job(0), N.Store(world[0])).cost)
    assert (s.paid, s.slashed, s.reason) == (PRM.reward, 0, "")
    assert b.worth("w") - before == PRM.reward - cost and cost > 0
    assert b.minted == 20_000 + PRM.reward


def test_caught_by_duplicate_bond_goes_to_duplicate_and_burn(world):
    c, d = N.FlipCheater("c", 1), N.Worker("d")
    b = books_for(c, d)
    s = E.play_tick(b, PRM, new_tick(world, k=0, d_ppm=P.PPM), {0: c}, BEACON, {0: [d]})[0]
    assert s.reason == "caught" and s.paid == 0 and s.slashed == PRM.bond
    assert b.bond["c"] == 0 and b.burned == 3000
    assert b.balance["d"] == 15_000 + 2000 + PRM.dup_reward
    assert b.balance["c"] == 15_000
    b.check()


def test_caught_by_spot_audit_bounty_goes_to_auditors(world):
    c = N.FlipCheater("c", 64)
    b = books_for(c)
    s = E.play_tick(b, PRM, new_tick(world, k=64), {0: c}, BEACON)[0]
    assert s.reason == "caught" and b.balance[E.AUDITORS] == 2000 and b.burned == 3000


def test_free_rider_is_paid_without_duplicate_openings_and_hides_the_cheat(world):
    """The verifier's dilemma for duplicates: without openings, repeating the root is free money
    and the duplicate layer silently stops working."""
    c = N.FlipCheater("c", 1)
    t = new_tick(world, k=0, d_ppm=P.PPM)
    c.compute(t.job(0), t.store)
    f = N.FreeRider("f", c.tree.root)
    b = books_for(c, f)
    s = E.play_tick(b, PRM, t, {0: c}, BEACON, {0: [f]}, audit_duplicates=False)[0]
    assert s.reason == "" and s.paid == PRM.reward            # the wrong region is finalised
    assert b.balance["f"] == 15_000 + PRM.dup_reward and b.expense.get("f", 0) == 0


def test_free_rider_is_slashed_with_duplicate_openings_and_replacement_catches(world):
    c, d = N.FlipCheater("c", 1), N.Worker("d")
    t = new_tick(world, k=0, d_ppm=P.PPM)
    c.compute(t.job(0), t.store)
    f = N.FreeRider("f", c.tree.root)
    b = books_for(c, f, d)
    s = E.play_tick(b, PRM, t, {0: c}, BEACON, {0: [f, d]}, audit_duplicates=True)[0]
    assert s.verdict.duplicate_faults == ["f"] and s.verdict.duplicate_worker == "d"
    assert s.reason == "caught" and b.bond["f"] == 0 and b.balance["f"] == 15_000
    assert b.balance["d"] == 15_000 + 2000 + PRM.dup_reward


def test_free_rider_without_replacement_leaves_region_unresolved(world):
    w = N.Worker("w")
    t = new_tick(world, k=0, d_ppm=P.PPM)
    f = N.FreeRider("f", honest_root(world, 0))
    b = books_for(w, f)
    s = E.play_tick(b, PRM, t, {0: w}, BEACON, {0: [f]})[0]
    assert s.reason == "unresolved" and s.paid == 0 and b.bond["w"] == PRM.bond


def test_lying_duplicate_is_slashed_and_replacement_clears_honest_worker(world):
    w, liar, d = N.Worker("w"), N.FlipCheater("liar", 3), N.Worker("d")
    b = books_for(w, liar, d)
    s = E.play_tick(b, PRM, new_tick(world, k=0, d_ppm=P.PPM), {0: w}, BEACON, {0: [liar, d]})[0]
    assert s.verdict.duplicate_faults == ["liar"] and s.paid == PRM.reward
    assert b.bond["liar"] == 0 and b.bond["w"] == PRM.bond
    assert b.balance["d"] == 15_000 + PRM.dup_reward


def test_trusting_worker_is_right_and_cheaper_when_the_store_is_honest(world):
    t = new_tick(world)
    h, lazy = N.Worker("h"), N.TrustingWorker("l")
    ch, cl = h.compute(t.job(0), t.store), lazy.compute(t.job(0), t.store)
    assert ch.root == cl.root == honest_root(world, 0)
    assert E.work_cost(cl.cost) * 4 < E.work_cost(ch.cost)     # most of the work is verification
    b = books_for(lazy)
    assert E.play_tick(b, PRM, new_tick(world), {0: lazy}, BEACON)[0].paid == PRM.reward


def test_canary_honest_worker_reports_and_is_paid_twice(world):
    w = N.Worker("w")
    t = new_tick(world)
    cell = N.halo(t.job(0).cells, W, H)[5]
    b = books_for(w)
    s = E.play_tick(b, PRM, t, {0: w}, BEACON, canaries={0: cell})[0]
    assert s.canary_reported and s.paid == PRM.reward + PRM.canary_reward and s.slashed == 0


def test_canary_trusting_worker_is_slashed_and_its_region_not_finalised(world):
    lazy = N.TrustingWorker("l")
    t = new_tick(world)
    cell = N.halo(t.job(0).cells, W, H)[5]
    b = books_for(lazy)
    s = E.play_tick(b, PRM, t, {0: lazy}, BEACON, canaries={0: cell})[0]
    assert (s.reason, s.paid, s.slashed, s.verdict) == ("skipped-verification", 0, PRM.bond, None)
    assert 0 not in t.commits and b.balance[E.AUDITORS] == 2000


def test_fully_verifying_trusting_worker_behaves_honestly_on_a_canary(world):
    w = N.TrustingWorker("v", verify_ppm=E.PPM)
    t = new_tick(world)
    b = books_for(w)
    s = E.play_tick(b, PRM, t, {0: w}, BEACON, canaries={0: N.halo(t.job(0).cells, W, H)[0]})[0]
    assert s.canary_reported and s.slashed == 0


def test_canary_plan_is_deterministic_secret_bound_and_at_the_stated_rate():
    cells = [(q, 0) for q in range(50)]
    plan = [E.canary_cell(b"s1", 7, i, 0, cells, 100_000) for i in range(4000)]
    assert plan == [E.canary_cell(b"s1", 7, i, 0, cells, 100_000) for i in range(4000)]
    assert plan != [E.canary_cell(b"s2", 7, i, 0, cells, 100_000) for i in range(4000)]
    hits = [c for c in plan if c is not None]
    assert 330 < len(hits) < 470 and len(set(hits)) > 40      # 400 expected, spread over cells
    assert E.canary_cell(b"s1", 7, 0, 0, cells, 0) is None
    assert E.canary_commitment(b"s1") != E.canary_commitment(b"s2")


def test_lazy_worker_saves_work_and_commits_wrong_cells(world):
    t = new_tick(world)
    lazy = N.LazyWorker("z", 16)
    c = lazy.compute(t.job(0), t.store)
    full = N.Worker("h").compute(t.job(0), t.store)
    truth = {c2: world[3].get(*c2) for c2 in t.job(0).cells}
    bad = sum(lazy.tree.values[i] != truth[k] for i, k in enumerate(lazy.tree.keys))
    assert 0 < bad <= 16 and E.work_cost(c.cost) < E.work_cost(full.cost)
    assert N.LazyWorker("z", 64).compute(t.job(0), t.store).root is not None


def test_closed_forms():
    assert E.advantage(100, Fraction(1, 4), 300, 100) == 0
    assert E.min_bond(100, Fraction(1, 4), 300) == 100
    assert E.min_bond(10, Fraction(1, 2), 300) < 0
    assert E.corruption_cost(Fraction(1, 4), 300, 300) == 200
    with pytest.raises(ValueError):
        E.min_bond(1, Fraction(0), 1)
    with pytest.raises(ValueError):
        E.corruption_cost(Fraction(1), 1, 1)


def test_many_mixed_ticks_keep_the_books_exact(world):
    """Every credit stays accounted for through pay, slash, bounty, burn and re-bonding."""
    ws = [N.Worker("a"), N.FlipCheater("b", 2), N.TrustingWorker("c"), N.LazyWorker("d", 8)]
    dups = [N.Worker("e"), N.FlipCheater("g", 1)]
    b = E.Books()
    for w in ws + dups:
        b.mint(w.wid, 10 ** 6)
    for i in range(12):
        t = new_tick(world, k=4, d_ppm=500_000)
        for w in ws + dups:
            b.post_bond(w.wid, PRM.bond)
        halo0 = N.halo(t.job(2).cells, W, H)
        can = E.canary_cell(b"k", 1, i, 2, halo0, 300_000)
        E.play_tick(b, PRM, t, dict(enumerate(ws)), L.H(b"mix", L.u64(i)),
                    {r: [dups[(r + i) % 2], dups[(r + i + 1) % 2]] for r in range(4)},
                    canaries={2: can} if can else None)
        b.check()
    assert b.burned > 0 and b.balance.get(E.AUDITORS, 0) > 0


def test_store_fault_does_not_cost_the_honest_worker_its_bond(world):
    """Codex review of PR #33: a refusal with evidence is the store's fault, not a missed commit."""
    parent, ph, tick, _ = world
    good = N.Store(parent)
    cell = N.halo(P.regions(W, H, TILE)[0], W, H)[3]
    t = N.Tick(ph, good.root, W, H, N.LyingStore(parent, cell), SEED, tick, TILE, beacon_round=10,
               commit_deadline=9, open_deadline=12, k=8, d_ppm=0)
    w = N.Worker("w")
    b = books_for(w)
    s = E.play_tick(b, PRM, t, {0: w}, BEACON)[0]
    assert s.reason == "store-fault" and s.verdict.refused == cell
    assert (s.paid, s.slashed, b.bond["w"]) == (0, 0, PRM.bond)


def test_bounty_goes_to_duplicate_only_when_its_evidence_was_needed(world):
    """Grok review of PR #33: no bounty sniping by a cartel duplicate once the spot audit has
    caught the primary anyway."""
    c, d = N.FlipCheater("c", 64), N.Worker("d")
    b = books_for(c, d)
    s = E.play_tick(b, PRM, new_tick(world, k=64, d_ppm=P.PPM), {0: c}, BEACON, {0: [d]})[0]
    assert s.verdict.caught_by_spot and s.verdict.caught_by_duplicate
    assert b.balance[E.AUDITORS] == 2000 and b.balance["d"] == 15_000 + PRM.dup_reward


def test_cartel_pays_at_least_the_burned_share_when_its_duplicate_reports(world):
    """Self-dealing: even if primary and duplicate are one party, the burned share is lost."""
    c, d = N.FlipCheater("c", 1), N.Worker("d")
    b = books_for(c, d)
    before = b.worth("c") + b.worth("d")
    E.play_tick(b, PRM, new_tick(world, k=0, d_ppm=P.PPM), {0: c}, BEACON, {0: [d]})
    spent = b.expense["c"] + b.expense["d"]
    assert b.worth("c") + b.worth("d") + spent - before == PRM.dup_reward - 3000


def test_griefing_duplicates_pay_a_bond_each_and_never_cost_the_primary_its_bond(world):
    w = N.Worker("w")
    liars = [N.FlipCheater(f"g{i}", 2, salt=bytes([i])) for i in range(3)]
    b = books_for(w, *liars)
    s = E.play_tick(b, PRM, new_tick(world, k=0, d_ppm=P.PPM), {0: w}, BEACON, {0: liars})[0]
    assert s.reason == "unresolved" and b.bond["w"] == PRM.bond
    assert all(b.bond[x.wid] == 0 for x in liars) and b.burned == 3 * 3000


def test_duplicate_canary_slashes_a_trusting_duplicate_and_the_next_one_takes_over(world):
    c = N.FlipCheater("c", 1)
    lazy, d = N.TrustingWorker("l"), N.Worker("d")
    t = new_tick(world, k=0, d_ppm=P.PPM)
    cell = N.halo(t.job(0).cells, W, H)[7]
    b = books_for(c, lazy, d)
    s = E.play_tick(b, PRM, t, {0: c}, BEACON, {0: [lazy, d]}, dup_canaries={"l": cell, "d": cell})[0]
    assert s.dup_canary_faults == ["l"] and b.bond["l"] == 0
    assert s.verdict.duplicate_worker == "d" and s.reason == "caught"
    assert b.balance["d"] == 15_000 + PRM.canary_reward + 2000 + PRM.dup_reward
    b.check()


def test_redo_charge_is_paid_from_the_bond_before_bounty_and_burn(world):
    prm = E.Params(reward=1000, dup_reward=900, bond=5000, bounty_ppm=400_000, redo_charge=1500)
    c = N.FlipCheater("c", 64)
    b = books_for(c)
    E.play_tick(b, prm, new_tick(world, k=64), {0: c}, BEACON)
    assert (b.balance[E.REPAIRERS], b.balance[E.AUDITORS], b.burned) == (1500, 1400, 2100)
    b.check()


def test_late_cheat_repair_is_charged_to_the_bond_and_shortfall_is_reported(world):
    """A cheat found K ticks late: the dependency-graph repair is priced and taken from the bond."""
    parent, _, tick, _ = world
    honest = [parent]
    for i in range(6):
        honest.append(L.step(honest[-1], SEED, tick + i)[1])
    bad = parent.copy()
    bad.cells[bad.idx(3, 3)] ^= 1
    accepted = [bad]
    for i in range(6):
        accepted.append(L.step(accepted[-1], SEED, tick + i)[1])
    fixed, rep = RB.repair(accepted, tick, SEED, 0, parent)
    assert all(f.cells == h.cells for f, h in zip(fixed, honest))
    charge = E.repair_charge(rep)
    assert charge > 0
    for bond, short in ((charge + 1000, 0), (charge - 10, 10)):
        b = E.Books()
        b.mint("c", bond)
        b.post_bond("c", bond)
        prm = E.Params(reward=1000, dup_reward=0, bond=bond, bounty_ppm=500_000)
        assert E.settle_late_cheat(b, prm, "c", rep) == short
        assert b.balance[E.REPAIRERS] == charge - short and b.bond["c"] == 0
        assert b.balance.get(E.AUDITORS, 0) + b.burned == bond - (charge - short)
    with pytest.raises(E.BooksError):
        E.Books().slash("x", "y", 0, repair=-1)


def test_duplicate_assignment_is_stake_weighted_so_sybil_names_buy_nothing():
    """An attacker with capital for 3 bonds among 12 bonded identities is drawn first 3/12 of the
    time, whether it also registers 50 unbonded names or not; unbonded names are never drawn."""
    b = E.Books()
    honest = [f"h{i}" for i in range(9)]
    cartel = [f"a{i}" for i in range(3)]
    sybils = [f"s{i}" for i in range(50)]            # names without a bond
    for w in honest + cartel:
        b.mint(w, PRM.bond)
        b.post_bond(w, PRM.bond)
    for w in sybils:
        b.mint(w, PRM.bond - 1)                      # almost a bond is not a bond
    pool = honest + cartel + sybils
    assert E.cartel_share(b, PRM, set(cartel + sybils), pool) == Fraction(3, 12)
    first = 0
    n = 6000
    for i in range(n):
        order = E.assign_duplicates(L.H(b"assign", L.u64(i)), 0, pool, b, PRM, primary="h0")
        assert len(order) == 11 and "h0" not in order and not set(order) & set(sybils)
        first += order[0] in cartel
    assert abs(first / n - 3 / 11) < 0.02            # 3 of the 11 others (primary excluded)
    assert E.assign_duplicates(b"c", 0, pool, b, PRM, "h0") == E.assign_duplicates(b"c", 0, pool, b, PRM, "h0")
    assert E.assign_duplicates(b"c", 0, sybils, b, PRM, "h0") == []
    with pytest.raises(E.BooksError):
        E.cartel_share(b, PRM, set(), sybils)
