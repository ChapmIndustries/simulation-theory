"""XE cross-checks outside the random denominator. No changes to older tests."""
from dataclasses import replace

import pytest

from experiments import backreaction_differential as xe
from impl import backreaction_ref as ref
from simtheory.contracts import backreaction as project
from simtheory.contracts.quantum_walk_gauge import Layer

BAD = (ValueError, TypeError, OverflowError)
Z = (0, 0)
E = ((1, 0), Z, Z, Z)
W = (Z, Z, (1, 0), Z)


def small(k=4, cells=None):
    return xe.Trial("edge", ref.EM.blank(3, 3), cells or {(0, 0): E}, 1, k, None, ())


def step_pair(a, mix=False, routes=None, tau=None):
    r, p = a.reference(), a.production()
    xe.compare(r, p, "parent")
    rr, receipt = r.transition(ref.Layer(mix, routes or {}), tau)
    pp = p.step(Layer(mix, routes or {}), tau)
    xe.compare(rr, pp, "successor")
    xe.edges(p, pp, receipt, "edges", None)
    return rr, receipt


def refused(r, p, mix=False, routes=None, tau=None):
    roots = xe.compare(r, p, "before")
    saved = r.em, p.em
    with pytest.raises(BAD):
        r.step(ref.Layer(mix, routes or {}), tau)
    with pytest.raises(BAD):
        p.step(Layer(mix, routes or {}), tau)
    assert (r.em, p.em) == saved
    assert xe.compare(r, p, "after") == roots


def test_equal_opposite_crossings_and_circulation():
    same_edge = small(cells={(0, 0): E, (1, 0): W})
    r, receipt = step_pair(same_edge)
    zero = ((0, 0, 0),)*3
    assert receipt.current == (zero, zero)
    assert r.walk.cells[0][:2] == (W, E)
    assert r.em.ex == [[0]*3]*3
    ring = small(cells={(x, 0): E for x in range(3)})
    r, receipt = step_pair(ring)
    assert receipt.current == (((4, 4, 4), zero[1], zero[2]), zero)
    assert r.walk.cells == ring.reference().walk.cells
    assert r.em.ex[0] == [-4, -4, -4] and r.gauss_residuals() == zero


def test_nonintegral_bad_route_and_phase():
    a = small(k=-1, cells={(0, 0): ((2, 0), Z, Z, Z)})
    r, p = a.reference(), a.production()
    refused(r, p, mix=True)
    refused(r, p, routes={(2, 2): (0, 0, 2, 3)})
    refused(r, p, routes={(3, 2): (0, 1, 2, 3)})
    refused(r, p, routes={(0, 0): (False, 1, 2, 3)})
    for tau in ((), ((0, 0, 4),)*3, ((1, 0, True),)*3):
        refused(r, p, tau=tau)


def test_seventh_step_is_atomic_in_both_gauges():
    for _, case in xe.registered():
        if case.k == 1024:
            r, p, _ = xe.trace(case)[-1]
            assert r.em.ex[11][4] == -1
            refused(r, p)


def test_final_sum_and_true_overflow():
    a = small()
    high = (1 << 63) - 4
    a.em.ex = [[high]*3 for _ in range(3)]
    a.em.bz[0][0] = 4
    assert step_pair(a)[0].em.ex[0][0] == high
    a.k = 0
    refused(a.reference(), a.production())


def test_checkpoint_roundtrip_and_bad_metadata():
    trial = xe.random_trial(5)
    r, p, roots = xe.trace(trial)[2]
    restored = ref.BackreactingBlock(r.em, r.walk, r.units, r.background)
    native = project.BackreactingBlock(p.em, p.walk, p.units, p.background)
    assert xe.compare(restored, native, "checkpoint") == roots
    mix, routes, tau = trial.schedule[2]
    xe.compare(restored.step(ref.Layer(mix, routes), tau),
               native.step(Layer(mix, routes), tau), "resumed")
    for bad in (list(r.background), r.background[:-1], ((True,),)):
        with pytest.raises(BAD):
            ref.BackreactingBlock(r.em, r.walk, r.units, bad)
        with pytest.raises(BAD):
            project.BackreactingBlock(p.em, p.walk, p.units, bad)
    for invalid in (0, r.walk.n0+1, 1 << 64):
        with pytest.raises(BAD):
            ref.BackreactingBlock(r.em, replace(r.walk, n0=invalid), r.units, r.background)
        with pytest.raises(BAD):
            project.BackreactingBlock(p.em, replace(p.walk, n0=invalid), p.units, p.background)


def test_countercharge_position_at_genesis():
    a = small()
    r, p = a.reference(), a.production()
    beta = ((0, -4, 0), (0, 0, 0), (0, 0, 0))
    # Even satisfying joint Gauss by moving E cannot repair a wrong injection.
    er, ep = r.em, p.em
    er.ex[0][0] = ep.ex[0][0] = 4
    with pytest.raises(BAD):
        ref.BackreactingBlock(er, r.walk, 4, beta)
    with pytest.raises(BAD):
        project.BackreactingBlock(ep, p.walk, 4, beta)


def test_clock_and_amplitude_boundaries():
    a = small(k=0)
    r, p = a.reference(), a.production()
    for clock, mixes, site, n0, mix in (
        ((1 << 64)-1, 0, E, 1, False),
        (124, 124, ((1 << 62, 0), (1 << 62, 0), Z, Z), 2, True),
    ):
        er, ep = r.em, p.em
        er.tick = ep.tick = clock
        dense = ((site, xe.EMPTY, xe.EMPTY), *r.walk.cells[1:])
        wr = replace(r.walk, cells=dense, tick=clock, m=mixes, n0=n0)
        wp = replace(p.walk, cells={(0, 0): site}, t=clock, mixes=mixes, n0=n0)
        refused(ref.BackreactingBlock(er, wr, 0, r.background),
                project.BackreactingBlock(ep, wp, 0, p.background), mix=mix)


@pytest.mark.parametrize("error", ["flux", "gauss", "inactive", "count", "bool", "K", "q", "beta"])
def test_invalid_genesis(error):
    a = small()
    if error == "flux":
        a.em.bz[0][0] = 1
    elif error == "gauss":
        a.em.ex[0][0] = 4
    elif error == "inactive":
        a.em.py[0][0] = 1
    elif error == "count":
        a.em.pos[0][0] = a.em.neg[0][0] = xe.M+1
    elif error == "bool":
        a.em.bz[1][0] = False
    elif error == "K":
        a.k = 1 << 63
    elif error == "q":
        a.q = -(1 << 63)-1
    elif error == "beta":
        a.k = -(1 << 63)
    with pytest.raises(BAD):
        a.reference()
    with pytest.raises(BAD):
        a.production()


@pytest.mark.parametrize("i", [*range(6), *range(2394, 2400)])
def test_seeded_examples(i):
    case = xe.random_trial(i)
    assert xe.trace(case) == xe.trace(xe.random_trial(i))


def test_registered_matrix():
    xe.match_wa(xe.wa_run())
