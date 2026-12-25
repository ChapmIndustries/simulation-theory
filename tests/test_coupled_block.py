"""Combined test 2. Hand values, dynamic-gauge mutation, replay and failure paths."""

from __future__ import annotations

from dataclasses import replace

import pytest

from simtheory.contracts.coupled_block import CoupledBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState, total_shadow_energy
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import EMPTY, Coin, Grid, Layer, Links

ONE = (1, 0)
I = (0, 1)
X: Coin = (ONE, ZERO, ZERO, ZERO)
MIX = Layer(mix=True)
TURN = Layer(routes={(1, 0): (1, 0, 2, 3), (0, 1): (1, 0, 2, 3)})
LAYERS = MIX, TURN, MIX, Layer()
T = ((0, 3, 2, 1),) * 4


def wave() -> CoupledBlock:
    em = EMState.vacuum(4, 4, RULESET_PLASMA)
    for y, sign in enumerate((1, -1, 1, -1)):
        em.ex[y] = [8 * sign] * 4
        em.bz[y] = [2 * sign] * 4
        em.pos[y] = [MASS] * 4
        em.neg[y] = [MASS] * 4
    links = Links(((1,) * 4, (3,) * 4) * 2, ((0,) * 4,) * 4)
    return CoupledBlock.start(em, {(0, 0): X}, links=links)


def test_fresh_em_before_every_hop_and_exact_four_block_cycle() -> None:
    initial = state = wave()
    grids = ((-4, -2, -8), (-8, 0, -4), (4, 4, 4), (8, 2, 0))
    cells = (
        {(1, 0): ((0, -1), ZERO, ZERO, ZERO), (0, 1): (ZERO, ONE, ZERO, ZERO)},
        {(1, 1): (ONE, (0, -1), ZERO, ZERO)},
        {(2, 1): ((-1, 1), ZERO, ZERO, ZERO), (1, 2): (ZERO, (1, 1), ZERO, ZERO)},
        {(3, 1): ((1, 1), ZERO, ZERO, ZERO), (1, 3): (ZERO, (1, 1), ZERO, ZERO)},
    )
    for t, layer in enumerate(LAYERS, 1):
        old = state.em
        state = state.step(layer)
        em, walk = state.em, state.walk
        assert em == old.step()
        assert (em.ex[0][0], em.bz[0][0], em.px[0][0]) == grids[t - 1]
        assert em.tick == walk.t == t
        assert em.gauss_residuals() == [[0] * 4] * 4
        assert em.token_totals() == (16 * MASS, 16 * MASS)
        assert total_shadow_energy(old, em) == 768 * MASS
        assert walk.cells == cells[t - 1]
        assert walk.weight() == walk.denominator == (2, 2, 4, 4)[t - 1]
    assert state.em.grids() == initial.em.grids()
    assert state.walk.links == initial.walk.links
    assert state.state_root() != initial.state_root()


def test_time_dependent_gauge_including_interference() -> None:
    plain = changed = wave()
    for t, layer in enumerate(LAYERS, 1):
        plain, changed = plain.step(layer), changed.step(layer, T)
        chi = (tuple((-t * x) % 4 for x in range(4)),) * 4
        assert changed.em == plain.em
        assert changed.walk == plain.walk.gauge(chi)
        if t == 2:
            assert changed.walk.cells == {(1, 1): ((-1, 0), I, ZERO, ZERO)}
        if t == 3:
            assert (changed.walk.site_weight((2, 1)), changed.walk.site_weight((1, 2))) == (2, 2)


def test_mutant_drops_only_temporal_phase() -> None:
    # Take the same fresh gauged links on every tick but feed the old source amplitudes.
    good = wave()
    mutant = good.walk
    for t, layer in enumerate(LAYERS[:3], 1):
        good = good.step(layer, T)
        mutant = replace(mutant, links=good.walk.links).step(layer)
        assert mutant.weight() == good.walk.denominator
        if t == 1:
            assert mutant == good.walk
        elif t == 2:
            assert mutant.cells == {(1, 1): ((-1, 0), (-1, 0), ZERO, ZERO)}
            assert mutant.cells != good.walk.cells
    assert mutant.cells == {(2, 1): ((0, 2), ZERO, ZERO, ZERO)}
    assert mutant.site_weight((2, 1)) == 4 != good.walk.site_weight((2, 1))


@pytest.mark.parametrize("q", [-3, -1, 0, 1, 2])
def test_spacetime_covariance_both_axes_seams_and_nonzero_initial_gauge(q: int) -> None:
    state = wave()
    cells: dict[tuple[int, int], Coin] = {
        (0, 0): (ONE, (1, -1), I, (-2, 3)), (3, 1): (I, ZERO, (-1, 2), ONE),
    }
    plain = CoupledBlock.start(state.em, cells, q, links=state.walk.links)

    def chi(t: int) -> Grid:
        return tuple(tuple((x * y + 1 + t * t * x + (t + 1) * y) % 4 for x in range(4)) for y in range(4))

    def delta(t: int) -> Grid:
        a, b = chi(t), chi(t + 1)
        return tuple(tuple((b[y][x] - a[y][x]) % 4 for x in range(4)) for y in range(4))

    changed = CoupledBlock(plain.em, plain.walk.gauge(chi(0)))
    for t in range(16):
        layer = Layer(t % 3 != 0, {(0, 0): (3, 1, 0, 2), (3, 3): (1, 2, 3, 0)})
        base = (tuple((t + x) % 4 for x in range(4)),) * 4
        diff = delta(t)
        other = tuple(tuple((base[y][x] + diff[y][x]) % 4 for x in range(4)) for y in range(4))
        plain = plain.step(layer, base)
        changed = changed.step(layer, other)
        assert changed.walk == plain.walk.gauge(chi(t + 1))
        assert changed.em == plain.em
        assert changed.walk.weight() == changed.walk.denominator


def test_no_box_scan_during_step_and_winding_is_transported(monkeypatch: pytest.MonkeyPatch) -> None:
    # A uniform E changes winding on an odd torus even though every magnetic face stays zero.
    em = EMState.vacuum(5, 3, RULESET_PLASMA)
    em.ey = [[4] * 5 for _ in range(3)]
    state = CoupledBlock.start(em, {(0, 0): (ZERO, ZERO, ZERO, ONE)})

    def forbidden(*args: object) -> Links:
        raise AssertionError("snapshot lift in dynamics")

    monkeypatch.setattr(Links, "from_em", forbidden)
    after = state.step(Layer())
    assert after.walk.links.ay == ((3,) * 5,) * 3
    assert after.walk.cells == {(0, 2): (ZERO, ZERO, ZERO, I)}
    assert after.em.bz == em.bz


def test_joint_root_order_independence_binding_and_snapshot_isolation() -> None:
    state = wave()
    a, b = (0, 0), (1, 1)
    em, links = state.em, state.walk.links
    first = CoupledBlock.start(em, {a: X, b: X}, links=links)
    root = first.state_root()
    assert len(root) == 32
    assert root == CoupledBlock.start(em, {b: X, a: X, (2, 0): EMPTY}, links=links).state_root()
    em.ex[0][0] += 1
    first.em.pos[0][0] = 0
    assert first.state_root() == root and first.em == state.em
    changed_em = state.em
    changed_em.bz[0][0] += 4
    assert CoupledBlock(changed_em, first.walk).state_root() != root
    # Change only a curl-free part of the connection, keeping amplitudes fixed.
    for changed in (replace(first.walk, charge=-1), replace(first.walk, links=links.gauge(T)),
                    replace(first.walk, cells={a: X, b: (I, ZERO, ZERO, ZERO)})):
        assert CoupledBlock(state.em, changed).state_root() != root


def test_invalid_states_and_nonintegral_step_reject_atomically() -> None:
    state = wave()
    with pytest.raises(ValueError, match="v0.2"):
        CoupledBlock.start(EMState.vacuum(4, 4), {(0, 0): X})
    with pytest.raises(ValueError, match="dimension"):
        CoupledBlock.start(state.em, {(0, 0): X}, links=Links.from_em(EMState.vacuum(5, 4)))
    with pytest.raises(ValueError, match="clock"):
        CoupledBlock(state.em, replace(state.walk, t=1))
    with pytest.raises(ValueError, match="norm"):
        CoupledBlock(state.em, replace(state.walk, n0=2))
    with pytest.raises(ValueError, match="curl"):
        CoupledBlock.start(state.em, {(0, 0): X}, links=Links(((0,) * 4,) * 4, ((0,) * 4,) * 4))
    with pytest.raises(ValueError, match="route"):
        state.step(Layer(routes={(4, 0): (0, 1, 2, 3)}))
    with pytest.raises(ValueError):
        state.step(Layer(), ((0,),))
    for bad in (True, 1.0, 4, -1):
        with pytest.raises(ValueError):
            state.step(Layer(), ((bad,) * 4,) * 4)  # type: ignore[arg-type]
    with pytest.raises(OverflowError):
        CoupledBlock(state.em, replace(state.walk, charge=1 << 63))
    em = state.em
    em.ey[2][3] = 2
    invalid = CoupledBlock(em, state.walk)
    before = invalid.state_root()
    with pytest.raises(ValueError, match="divisible"):
        invalid.step(MIX)
    assert invalid.state_root() == before


def test_token_and_local_gauss_corruption_are_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    state = wave()
    old = state.state_root()
    for fault in ("tokens", "Gauss"):
        after = state.em.step()
        if fault == "tokens":
            after.pos[0][0] -= 1
            after.neg[0][0] -= 1
        else:
            after.ex[0][0] += 1  # equal and opposite residuals, invisible to a sum
        with monkeypatch.context() as m:
            m.setattr(EMState, "step", lambda self, result=after: result)
            with pytest.raises(ValueError, match=fault):
                state.step(MIX)
        assert state.state_root() == old


def test_registered_runner_and_digest_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    from experiments import coupled_block_run as run

    assert run.main() == 0
    monkeypatch.setattr(run, "DIGEST", "0" * 64)
    with pytest.raises(run.Mismatch, match="digest"):
        run.main()


def test_mixed_conducting_and_insulating_edges_on_a_rectangular_box() -> None:
    # Deliberately nonuniform on both axes. Compare every link to the electric integral.
    em = EMState.vacuum(5, 3, RULESET_PLASMA)
    for y in range(3):
        for x in range(5):
            em.pos[y][x] = em.neg[y][x] = MASS if x + y < 4 else 0
            em.ex[y][x] = 4 * (2 * x - y + 1)
            em.ey[y][x] = 4 * (x * y - x - 2)
    em.bz[0][0], em.bz[1][4] = 7, -7
    old = CoupledBlock.start(em, {(4, 2): (ONE, I, ONE, I)})
    t = tuple(tuple((x + y * y) % 4 for x in range(5)) for y in range(3))
    new = old.step(Layer(), t)
    after = new.em
    assert after.gauss_residuals() == em.gauss_residuals() != [[0] * 5] * 3
    assert after.neg != em.neg
    for y in range(3):
        for x in range(5):
            for d, field in enumerate((em.ex, em.ey)):
                (i, j), k = old.walk.links.hop((x, y), d)
                want = (k - field[y][x] // 4 + t[j][i] - t[y][x]) % 4
                assert new.walk.links.hop((x, y), d) == ((i, j), want)
            assert new.walk.links.curl(x, y) == after.bz[y][x] % 4


def test_post_step_faults_and_amplitude_bounds(monkeypatch: pytest.MonkeyPatch) -> None:
    state = wave()
    for grid, error in (("px", "EM link"), ("bz", "curl")):
        bad = state.em.step()
        getattr(bad, grid)[1][2] += 1
        with monkeypatch.context() as m:
            m.setattr(EMState, "step", lambda self, result=bad: result)
            with pytest.raises(ValueError, match=error):
                state.step(MIX)
    # A synthetic checkpoint of norm 2**126. Reject the asymmetric negative endpoint.
    em = state.em
    em.tick = 126
    cells: dict[tuple[int, int], Coin] = {(0, 0): ((-(1 << 63), 0), ZERO, ZERO, ZERO)}
    with pytest.raises(OverflowError, match="amplitude"):
        CoupledBlock(em, replace(state.walk, cells=cells, t=126, mixes=126))
    em.tick = 2**64 - 1
    with pytest.raises(ValueError, match="norm"):
        CoupledBlock(em, replace(state.walk, t=em.tick, mixes=em.tick))


def test_runner_rejects_incomplete_cases_schedule_and_constant_roots(monkeypatch: pytest.MonkeyPatch) -> None:
    from experiments import coupled_block_run as run

    table = run.targets()
    del table["X", 1]
    with monkeypatch.context() as m:
        m.setattr(run, "targets", lambda: table)
        with pytest.raises(run.Mismatch, match="case set"):
            run.main()
    with monkeypatch.context() as m:
        m.setattr(run, "SCHEDULE", run.SCHEDULE[:-1])
        with pytest.raises(run.Mismatch, match="layers"):
            run.main()
    with monkeypatch.context() as m:
        m.setattr(CoupledBlock, "state_root", lambda self: bytes(32))
        with pytest.raises(run.Mismatch, match="fixture"):
            run.main()


def test_every_root_against_closed_form_bytes() -> None:
    """Build the two preimages from predicted grids and paths, without either state_root codec."""
    from hashlib import blake2b, sha256

    from experiments import coupled_block_run as run

    def words(values: tuple[int, ...], signed: bool = True) -> bytes:
        return b"".join(v.to_bytes(8, "little", signed=signed) for v in values)

    def predicted_em(t: int) -> bytes:
        e, b, p = run.FIELDS[t]
        data = words((0x454D0002, 4, 4, t), signed=False)
        for even, odd in ((e, -e), (0, 0), (b, -b), (MASS, MASS), (MASS, MASS), (p, -p), (0, 0)):
            data += words(((even,) * 4 + (odd,) * 4) * 2)
        return blake2b(data, digest_size=32, person=b"st-em-root").digest()

    digest = sha256()
    for name, n0 in (("X", 1), ("Y", 2), ("K", 3)):
        for q in (1, -1, 0, 2):
            coin = run.INPUTS[name]
            paths = run.paths(coin, q)
            for gauged in (False, True):
                history = run.trace(coin, q, gauged)
                for t in range(5):
                    slope = -t if gauged else 0
                    c = run.FIELDS[t][1] // 2
                    data = predicted_em(t) + words((q, t, (0, 1, 1, 2, 2)[t], n0))
                    for y, sign in enumerate((1, -1, 1, -1)):
                        for x in range(4):
                            data += bytes(((sign * c + slope) % 4, 0))
                            for z in paths[t].get((x, y), EMPTY):
                                data += words(run.turn(z, q * slope * x))
                    wanted = blake2b(data, digest_size=32, person=b"st-coupled-v01").digest()
                    assert history[t].state_root() == wanted, (name, q, gauged, t)
                    digest.update(wanted)
    assert digest.hexdigest() == run.ROOTS_SHA256
