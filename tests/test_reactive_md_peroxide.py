"""RM-10. Check the integer stencil, calibration, and adaptive block independently."""

from dataclasses import replace
from fractions import Fraction
from math import cos, radians, sin

import pytest

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import SYNCHRONIZED as law
from simtheory.contracts.reactive_md import ADAPTIVE as old
from simtheory.contracts.reactive_md import PEROXIDE as v
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts import reactive_water5 as w
from simtheory.contracts.reactive_bend import H, O, Q, U, ZERO, State, Vector

BAND = Fraction(1, 10)


def point(x: float, y: float, z: float) -> Vector:
    return round(x * Q), round(y * Q), round(z * Q)


def frame(sp: tuple[int, ...], x: sub.Vecs, box: int = 16 * Q) -> State:
    return State(box, sp, tuple((a % box, c % box, d % box) for a, c, d in x), (ZERO,) * len(x))


def cluster(peroxide: bool, phi: float = 113.7, bend: float = 0) -> State:
    # Deliberately cross a seam with an exactly axial O-O edge.
    r, h, theta = (1.4518, 0.962, 100.0) if peroxide else (1.331, 0.971, 104.29)
    a, t = radians(theta + bend), radians(phi)
    first = point(h * cos(a), h * sin(a), 0)
    x = (first, ZERO, point(r, 0, 0))
    if not peroxide:
        return frame((H, O, O), x)
    last = point(r - h * cos(a), h * sin(a) * cos(t), h * sin(a) * sin(t))
    return frame((H, O, O, H), (*x, last))


def full_stencil(s: State) -> b.Evaluation:
    graph = b.neighbours(s.box, s.x)
    impulses = [[0, 0, 0] for _ in s.x]
    for (i, j), edge in graph.items():
        for axis in range(3):
            values: list[int] = []
            for delta in (-1, 1):
                d = list(edge)
                d[axis] += delta
                values.append(v.potential(s.species, {**graph, (i, j): sub.vector(*d)}))
            diff = values[0] - values[1]
            impulses[i][axis] += diff
            impulses[j][axis] -= diff
    return b.Evaluation(v.potential(s.species, graph), tuple(sub.vector(*k) for k in impulses), s.forces().bonds)


@pytest.mark.parametrize("peroxide,depth", [(False, 7580), (True, 11645)])
def test_well(peroxide: bool, depth: int) -> None:
    s = cluster(peroxide)
    f = v.forces(s)
    assert abs(1000 * f.potential + depth * U) * 100 <= U
    assert f.bonds == tuple((i, i + 1) for i in range(len(s.x) - 1))
    assert f.potential < v.forces(cluster(peroxide, bend=4)).potential


@pytest.mark.parametrize("n,energy", [(3, -4079085424856947319), (4, -6578193151258313174)])
def test_orthogonal_arms(n: int, energy: int) -> None:
    # Pre-fold 914ea88. Zero bend and twist cosines probe the slopes away from the wells.
    d = 3 * Q // 2
    x = ((0, Q, 0), ZERO, (d, 0, 0), (d, 0, Q))
    s = frame((H, O, O, H)[:n], x[:n])
    assert v.forces(s).potential == energy


def test_torsion_has_two_mirrored_wells() -> None:
    f, g = (v.forces(cluster(True, phi)) for phi in (113.7, -113.7))
    assert g.potential == f.potential
    assert g.kick == tuple((x, y, -z) for x, y, z in f.kick)
    for angle in (0, 95, 130, 180):
        assert v.forces(cluster(True, angle)).potential > f.potential


def test_water_worked_example() -> None:
    a = (2518621751, 3252845051, 0)
    s = frame((O, H, H), (ZERO, a, (a[0], -a[1], 0)))
    f = v.forces(s)
    assert f == w.local_evaluation(s.box, s.species, s.x)
    assert f.potential == -5814874900635093409
    assert f.kick == ((2, 0, 0), (-1, 0, 0), (-1, 0, 0))


@pytest.mark.parametrize("sp", [(H, H), (O, H), (O, O)])
def test_diatomics(sp: tuple[int, int]) -> None:
    cut = b.PARAM[sum(sp)][4] * Q // 100
    for d in (0, Q, cut - 1, cut, cut + 1, 3 * Q):
        s = frame(sp, (ZERO, (d, 0, 0)))
        assert v.forces(s) == s.forces()


@pytest.mark.parametrize("distance", [1.5, 1.8, 2.0, 2.3])
def test_blockers_and_zero_axis_impulses(distance: float) -> None:
    s = cluster(True, phi=92, bend=5)
    t = frame((*s.species, O), (*s.x, point(0, 0, -distance)))
    f = v.forces(t)
    assert f == full_stencil(t)
    assert tuple(map(sum, zip(*f.kick))) == ZERO
    if distance == 1.5:
        # Both O-O edges meet the same fully coordinated oxygen.
        assert f == w.local_evaluation(t.box, t.species, t.x)


def test_switching_graph_matches_full_stencil() -> None:
    s = frame(
        (O, H, O, H, H), (ZERO, point(-0.4, 1.4, 0), point(1.73, 0, 0), point(1.8, 0.8, 0.6), point(0, -0.4, 1.6))
    )
    assert v.forces(s) == full_stencil(s)


def test_remote_change_cannot_reach_kick_or_count() -> None:
    a = cluster(True, phi=83)
    near = tuple(sub.vector(*((k + 8 * Q) % a.box - 8 * Q for k in row)) for row in a.x)
    for x in (9, 15):
        p = frame((*a.species, H, O), (*near, (x * Q, 0, 0), ((x + 1) * Q, 0, 0)), 40 * Q)
        assert v.forces(p).kick[:4] == v.forces(a).kick
        assert v.schedule(p)[:4] == v.schedule(a)


def test_start_uses_new_stagger_and_energy() -> None:
    s = cluster(True, phi=84, bend=5)
    s = replace(s, p=((17, -5, 3),) * 4)
    f = full_stencil(s)
    st = v.start(s, BAND)
    assert st.cycle.frame.p == b.plus(sub.scale(s.p, 16), sub.scale(f.kick, 7))
    assert st.reference == st.cycle.numerator(f)
    assert st == v.genesis(st.cycle, BAND)
    assert st != law.State.start(s, BAND)
    with pytest.raises(ValueError):
        v.audit_block(replace(st, reference=st.reference + 1))


@pytest.mark.parametrize("mixed", [False, True])
def test_eight_phase_oracle(mixed: bool) -> None:
    s = cluster(True, phi=95, bend=3)
    if mixed:
        s = frame((*s.species, H), (*s.x, (8 * Q, 0, 0)))
        s = replace(s, p=(*s.p[:-1], (12345678, -123456789, 1)))
    st = v.start(s, BAND)
    post = v.audit_block(st)
    assert post.counts == (8,) * 4 + ((1,) if mixed else ())
    cycle = st.cycle
    f = full_stencil(cycle.frame)
    assert post.energies[0] == cycle.numerator(f)
    for k in range(8):
        cycle, shifts = cycle._advance(f)
        g = full_stencil(cycle.frame)
        assert post.energies[k + 1] == cycle.numerator(g)
        assert post.bounds[k] == sub.bound8(g.potential - f.potential, shifts, f.kick, g.kick)
        f = g
    assert post.state.cycle == cycle
    assert v.verify(st, post) == v.apply_block(st) == post.state
    assert v.undo(post) == st


def test_free_flight_and_posting_domain() -> None:
    s = frame((H,), ((-1, 0, 0),))
    m = b.MASS[H]
    st = v.start(replace(s, p=((12 * m, -20 * m, 4 * m),)), BAND)
    post = v.audit_block(st)
    assert post.counts == (1,) and post.energies == (140 * m * law.FACTOR,) * 9
    assert post.state.cycle.frame.x == ((15, s.box - 16, 0),)
    assert post.root() != old.audit_block(st).root()
    assert v.RULESET == 0x434D0007
    assert v.undo(post) == st
    with pytest.raises(ValueError):
        v.verify(st, replace(post, counts=(True,)))


def test_authenticate_every_field() -> None:
    st = v.start(cluster(False), BAND)
    post = v.audit_block(st)
    for fake in (
        replace(post, parent="0" * 64),
        replace(post, counts=(1, 8, 8)),
        replace(post, energies=(*post.energies[:-1], post.energies[-1] + 1)),
        replace(post, bounds=(1 + post.bounds[0], *post.bounds[1:])),
        replace(post, state=st),
    ):
        assert fake.root() != post.root()
        with pytest.raises(ValueError):
            v.verify(st, fake)
    with pytest.raises(ValueError):
        v.verify(st, replace(post, bounds=(False, *post.bounds[1:])))


def test_band_checks_interior() -> None:
    s = frame((H, H, O), (ZERO, point(0.65, 0, 0), (6 * Q, 0, 0)))
    st = v.start(s, Fraction(1, 10**9))
    assert abs(v.audit_block(replace(st, band=BAND)).energies[-1] - st.reference) * 10**9 <= law.DEN
    with pytest.raises(ValueError):
        v.audit_block(st)


@pytest.mark.parametrize("offset", [2, 4])
def test_contact_with_coasting_atom_rejects(offset: int) -> None:
    s = frame((O, O), (ZERO, (-offset * Q, 2 * Q + 1, 0)))
    s = replace(s, p=(ZERO, (64 * b.MASS[O] * Q, 0, 0)))
    assert v.schedule(s) == (1, 8)
    st = v.genesis(sub.Subcycle(8, s), BAND)
    with pytest.raises(ValueError):
        v.audit_block(st)


def test_same_h_is_not_a_peroxide() -> None:
    # Both incident O-H edges are fully switched on. The common H
    # cannot be selected twice and cannot be an empty side either.
    s = frame((O, O, H), (ZERO, point(1.4, 0, 0), point(0.7, 0.65, 0)))
    assert v.forces(s) == w.local_evaluation(s.box, s.species, s.x)


def test_saturated_path_fragment_limits() -> None:
    s = cluster(True)
    x = s.x
    # Entire right OH translates together. Energy, kicks and graph must factorize.
    shifted = tuple(sub.vector((a + 4 * Q) % s.box, c, d) for a, c, d in x[2:])
    split = replace(s, x=(*x[:2], *shifted))
    left = v.forces(frame((H, O), x[:2]))
    right = v.forces(frame((O, H), shifted))
    f = v.forces(split)
    assert f.potential == left.potential + right.potential
    assert f.kick == left.kick + right.kick
    assert f.bonds == ((0, 1), (2, 3))
    # Move the terminal H instead, leaving the right oxygen in its original place.
    tail = replace(s, x=(*x[:3], shifted[1]))
    f = v.forces(tail)
    remnant = v.forces(frame((H, O, O), x[:3]))
    assert (f.potential, f.kick) == (remnant.potential, (*remnant.kick, ZERO))


def test_singular_geometries_and_boundary() -> None:
    for r in (0, Q, 2 * Q - 1, 2 * Q, 2 * Q + 1, 2 * Q + 2):
        s = frame((H, O, O, H), ((-Q, 0, 0), ZERO, (r, 0, 0), (r + Q, 0, 0)))
        assert v.forces(s) == full_stencil(s)


def test_ledger_rejects_inexact_policy_and_bad_type() -> None:
    from typing import Any

    s = cluster(False)
    for bad in (True, 0.1, Fraction(101, 1000), -1):
        value: Any = bad
        with pytest.raises(ValueError):
            v.start(s, value)
    st = v.start(s, BAND)
    with pytest.raises(ValueError):
        v.genesis(v.audit_block(st).state.cycle, BAND)
    wrong: Any = old.audit_block(law.State.start(s, BAND))
    with pytest.raises(ValueError):
        v.verify(st, wrong)


def test_registered_minima_and_temperature_draws() -> None:
    from experiments import reactive_md_rm10 as driver
    from simtheory import rm10_minima as minimizer

    driver.check_plan()
    data = minimizer.measure()
    assert data["pass"] and len(data["atomizations"]) == 6 and len(data["channels"]) == 8
    s = cluster(True, bend=2)
    old_j, new_j = s.forces().kick, v.forces(s).kick
    a = driver.redraw(s, old_j, 291230, 0)
    c = driver.redraw(s, new_j, 291230, 0)
    assert a.p != c.p
    assert b.plus(a.p, old_j) == b.plus(c.p, new_j)
    assert a == driver.redraw(s, old_j, 291230, 0)
    assert a != driver.redraw(s, old_j, 291230, 64)
    assert driver.temp(0) == 0


def test_mixed_replay_adversarial_graphs() -> None:
    from random import Random

    rng = Random(291232)
    for k in range(20):
        # Include overlapping periodic aliases, alternative ID order and
        # both odd and even local degrees. No integration of close cores.
        sp = [O, O, H, H, k % 2]
        rng.shuffle(sp)
        coords = tuple(sub.vector(*(rng.randrange(-Q, Q) for _ in range(3))) for _ in sp)
        s = frame(tuple(sp), coords, (7, 24, 43)[k % 3] * Q)
        assert v.forces(s) == full_stencil(s)
