"""WA-1. Worked examples, rejection boundaries and regression checks."""

from dataclasses import replace

import pytest

from simtheory.contracts import backreaction as law
from simtheory.contracts.backreaction import BackreactingBlock as Block
from simtheory.contracts.backreaction import shadow
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import EMPTY, GaugeWalk, Layer, Links

ONE, TWO = (1, 0), (2, 0)
EAST = ONE, ZERO, ZERO, ZERO
STREAM, MIX = Layer(), Layer(True)


def box(w=3, h=3):
    return EMState.vacuum(w, h, RULESET_PLASMA)


def single(units=4):
    return Block.start(box(), {(0, 0): EAST}, units=units)


def test_countercharge_and_local_gauss():
    s = single()
    assert s.background == ((-4, 0, 0), (0, 0, 0), (0, 0, 0))
    a = s.step(STREAM)
    assert a.em.ex == [[-4, 0, 0], [0] * 3, [0] * 3]
    assert a.em.gauss_residuals() == [[-4, 4, 0], [0] * 3, [0] * 3]
    assert a.background == s.background and a.gauss_residuals() == [[0] * 3] * 3
    assert a == Block(a.em, a.walk, a.units, a.background)
    em = a.em
    em.ey[0][2] += 1  # Equal and opposite local errors evade a global sum.
    with pytest.raises(ValueError, match="Gauss"):
        Block(em, a.walk, a.units, a.background)
    em = s.em
    em.ex[0][0] = 4
    with pytest.raises(ValueError, match="Gauss"):
        Block.start(em, s.walk.cells, units=4)


def test_circulating_currents_need_an_edge_check():
    # Both fluxes have zero divergence. Neither can be recovered from net charge motion.
    coin = TWO, ONE, ONE, (0, 3)
    s = Block.start(box(), {(x, y): coin for y in range(3) for x in range(3)}, units=4)
    a = s.step(STREAM)
    assert a.walk.cells == s.walk.cells
    assert a.em.ex == [[-12] * 3] * 3
    assert a.em.ey == [[32] * 3] * 3
    assert shadow(a.em) == MASS * 9 * (12**2 + 32**2)
    assert a.gauss_residuals() == [[0] * 3] * 3


def test_post_mix_weights_and_reversed_y_seam():
    s = Block.start(box(), {(0, 0): (TWO, ONE, ZERO, ZERO)}, units=-8)
    # Route the difference north-to-south and the sum east-to-west.
    a = s.step(Layer(True, {(0, 0): (2, 3, 0, 1)}))
    assert a.scale == -4 and a.walk.denominator == 10
    assert a.em.ex[0] == [0, 0, -36] and a.em.ey[2] == [-4, 0, 0]
    assert a.walk.cells == {(2, 0): (ZERO, ZERO, (3, 0), ZERO), (0, 2): (ZERO, ZERO, ZERO, ONE)}
    assert a.scale * a.walk.weight() == -40
    assert a.gauss_residuals() == [[0] * 3] * 3


@pytest.mark.parametrize("density", [0, MASS])
@pytest.mark.parametrize("q", [-1, 1])
@pytest.mark.parametrize("feedback", [False, True])
def test_crossed_strips(density, q, feedback):
    em = box(5, 5)
    em.pos = [[density] * 5 for _ in range(5)]
    em.neg = [[density] * 5 for _ in range(5)]
    cells = {(0, y): (ZERO, ZERO, TWO, ZERO) for y in range(5)}
    cells.update({(x, 0): (ZERO, ZERO, ZERO, ONE) for x in range(1, 5)})
    cells[0, 0] = ZERO, ZERO, TWO, ONE
    s = Block.start(em, cells, q, units=8 * q if feedback else 0)
    reverse = Layer(routes={(x, y): (2, 3, 0, 1) for y in range(5) for x in range(5)})
    a = s.step(STREAM)
    assert (a.em.ex[4][4], a.em.ey[4][4]) == ((32 * q, 8 * q) if feedback else (0, 0))
    b = a.step(reverse)
    assert b.walk.cells[0, 0][:2] == (TWO, (-1, 0) if feedback else ONE)
    c = b.step(MIX)
    assert c.walk.denominator == 50
    assert (c.walk.site_weight((1, 0)), c.walk.site_weight((0, 1))) == ((1, 9) if feedback else (9, 1))
    d = c.step(STREAM)
    assert d.em.bz[0][0] == (-11 * q if feedback else 0)
    for state in (s, a, b, c, d):
        assert state.gauss_residuals() == [[0] * 5] * 5


def test_moving_packet_front_and_terminal_sector():
    s = Block.start(box(15, 15), {(4, 6): EAST}, units=1024)
    for t, v in enumerate((1024, 256, 64, 16, 4, 1), 1):
        s = s.step(STREAM)
        assert s.em.ex[5 + t][4] == -v
        assert s.em.bz[4 + t][4] == (v if t > 1 else 0)
        assert shadow(s.em) == t * MASS * 1024**2
    rejected(s, STREAM, ValueError, "divisible")


def test_signed_phase_on_return_and_time_dependent_gauge(monkeypatch):
    # Quarter-turns expose a sign error invisible in WA-1's half-turn.
    cells = {(0, y): EAST for y in range(3)}
    s = Block.start(box(), cells, units=4)
    first = s.step(STREAM)
    reverse = Layer(routes={(1, y): (2, 1, 0, 3) for y in range(3)})
    chi = ((1, 0, 2), (3, 2, 1), (1, 2, 3))
    with monkeypatch.context() as m:
        m.setattr(Links, "from_em", None)  # No box-scale connection lift during a block.
        plain = first.step(reverse)
        changed = first.step(reverse, chi)
    assert plain.walk.cells[0, 0] == (ZERO, ZERO, (0, -1), ZERO)
    assert changed.walk == plain.walk.gauge(chi)
    assert changed.em == plain.em and plain.em.energy2() == 0


def rejected(s, layer, error, message, temporal=None):
    root, em, walk = s.state_root(), s.em, s.walk
    with pytest.raises(error, match=message):
        s.step(layer, temporal)
    assert (s.state_root(), s.em, s.walk) == (root, em, walk)


def test_complete_wide_sum_and_true_overflow():
    hi = (1 << 63) - 4
    em = box()
    em.ex = [[hi] * 3 for _ in range(3)]
    em.bz[0][0] = 4
    s = Block.start(em, {(0, 0): EAST}, units=4)
    with pytest.raises(OverflowError):
        em.step()  # The unsourced sum alone would overflow.
    a = s.step(STREAM)
    assert a.em.ex[0][0] == hi and a.em.ex[1][0] == hi - 4
    assert s.em == em
    em.ex = [[-(1 << 63)] * 3 for _ in range(3)]
    em.bz[0][0] = 0
    rejected(Block.start(em, {(0, 0): EAST}, units=4), STREAM, OverflowError, "int64")
    em = box()
    em.pos = [[MASS] * 3 for _ in range(3)]
    em.neg = [[MASS] * 3 for _ in range(3)]
    em.px[0][0], em.ex = (1 << 63) - 1, [[-4] * 3 for _ in range(3)]
    rejected(Block.start(em, {(0, 0): EAST}, units=4), STREAM, OverflowError, "int64")


def test_amplitude_and_clock_overflow():
    s = single(0)
    em = s.em
    em.tick = 125
    z = (1 << 62, 0)
    w = GaugeWalk(s.walk.links, {(0, 0): (z, z, ZERO, ZERO)}, 1, 125, 125, 1)
    rejected(Block(em, w, 0, s.background), MIX, OverflowError, "amplitude")
    em.tick = (1 << 64) - 1
    rejected(Block(em, replace(s.walk, t=em.tick), 0, s.background), STREAM, OverflowError, "clock")


def test_exact_domain_and_bad_schedule():
    rejected(single(-3), MIX, ValueError, "fractional")
    rejected(single(), Layer(routes={(3, 0): (2, 1, 3, 0)}), ValueError, "route")
    for g in (((0,),), ((True, 0, 0),) * 3, ((4, 0, 0),) * 3):
        rejected(single(), STREAM, ValueError, "temporal", g)
    em = box()
    em.ey = [[2] * 3 for _ in range(3)]
    rejected(Block.start(em, {(0, 0): EAST}, units=4), STREAM, ValueError, "divisible")


def test_codec_boundaries_and_copy_isolation():
    s = single()
    root = s.state_root()
    em = s.em
    a = Block.start(em, {(2, 1): EMPTY, (0, 0): EAST}, units=4)
    em.neg[0][0] = a.em.ex[0][0] = 99
    assert a == s and a.state_root() == root != single(8).state_root()
    with pytest.raises(TypeError):
        single(True)
    with pytest.raises(OverflowError):
        single(1 << 63)
    with pytest.raises(OverflowError):
        single(-(1 << 63))  # The positive countercharge would not fit.
    em = s.em
    em.ex[0] = memoryview(bytearray(3))
    with pytest.raises(TypeError, match="list"):
        Block(em, s.walk, 4, s.background)
    for bad in (list(s.background), ((0,) * 3,) * 2, ((0, 0, -4),) * 3, ((-3, -1, 0),) * 3):
        with pytest.raises(ValueError):
            Block(s.em, s.walk, 4, bad)
    a = s.step(STREAM)
    with pytest.raises(ValueError, match="charge"):
        Block(a.em, a.walk, 4, ((0,) * 3,) * 3)
    with pytest.raises(ValueError, match="norm"):
        Block(a.em, replace(a.walk, n0=2), 4, s.background)


def test_local_continuity_and_fault_rejection(monkeypatch):
    s = single()
    with monkeypatch.context() as m:
        m.setattr(law, "_current", lambda w, k: ([[0] * 3] * 3, [[0] * 3] * 3))
        rejected(s, STREAM, ValueError, "continuity")
    with monkeypatch.context() as m:
        m.setattr(GaugeWalk, "step", lambda w, layer: replace(w, charge=2, t=1))
        rejected(s, STREAM, ValueError, "metadata")
    original = EMState._plasma_current

    def broken(old, new):
        currents = original(old, new)
        new.neg[1][1] += 1
        new.pos[1][1] += 1
        return currents

    with monkeypatch.context() as m:
        m.setattr(EMState, "_plasma_current", broken)
        rejected(s, STREAM, ValueError, "ions")
    with monkeypatch.context() as m:
        m.setattr(law, "shadow", lambda em: 0)
        rejected(s, STREAM, ValueError, "work")


def test_impulse_corruption(monkeypatch):
    em = box()
    em.neg = [[MASS] * 3 for _ in range(3)]
    em.pos = [[MASS] * 3 for _ in range(3)]
    s = Block.start(em, {(0, 0): EAST}, units=4)
    original = EMState._plasma_current

    def wrong_kick(old, new):
        currents = original(old, new)
        new.py[0][1] += 1
        return currents

    monkeypatch.setattr(EMState, "_plasma_current", wrong_kick)
    rejected(s, STREAM, ValueError, "impulse")


def test_registered_experiment_and_hash_guard(monkeypatch, capsys):
    from experiments import walk_backreaction as run

    assert run.main() == 0
    # Supplemental regression fixture from the first run, not a preregistered prediction.
    assert "cc9e68ee9979e60fb83c37b1dfb9bd2ea6b9d861924ca90a78c04149d1b0d1f0" in capsys.readouterr().out
    with monkeypatch.context() as m:
        m.setattr(run, "DIGEST", "0" * 64)
        with pytest.raises(run.Mismatch, match="digest"):
            run.main()
    with monkeypatch.context() as m:
        m.setattr(run, "PACKET", run.PACKET[:-1])
        with pytest.raises(run.Mismatch, match="schedule"):
            run.main()
    with monkeypatch.context() as m:
        m.setattr(Block, "state_root", lambda s: bytes(32))
        with pytest.raises(run.Mismatch, match="joint root"):
            run.main()
