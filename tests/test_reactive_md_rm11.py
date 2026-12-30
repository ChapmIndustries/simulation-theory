"""RM-11. Compare local differences to the entire integer energy and replay by hand."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from hashlib import blake2b
from math import cos, radians, sin
from random import Random
from typing import Any

import pytest

from experiments import reactive_md_rm11 as run
from experiments import rm11_isolated as mol
from experiments import rm11_paths as path
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_bend import H, O, Q, U, ZERO, State, Vector
from simtheory.contracts.reactive_md import ADAPTIVE, ATCT, PEROXIDE, SYNCHRONIZED


def frame(sp: tuple[int, ...], pos: sub.Vecs, box: int = 16 * Q) -> State:
    return State(box, sp, tuple((x % box, y % box, z % box) for x, y, z in pos), (ZERO,) * len(pos))


def xyz(x: float, y: float = 0, z: float = 0) -> Vector:
    return round(Q * x), round(Q * y), round(Q * z)


def chain(oo: float = 1.4518, phi: float = 113.7, bend: float = 104.5, h: float = 0.96966) -> State:
    a, t = radians(bend), radians(phi)
    u, w = h * cos(a), h * sin(a)
    return frame((H, O, O, H), (xyz(u, w), ZERO, xyz(oo), xyz(oo - u, w * cos(t), w * sin(t))))


def oracle(s: State) -> b.Evaluation:
    # No sparsity assumption, no production force or schedule.
    g = b.neighbours(s.box, s.x)
    kick = [[0, 0, 0] for _ in s.x]
    for (i, j), u in g.items():
        for k in range(3):
            diff = 0
            for delta in (-1, 1):
                row = list(u)
                row[k] += delta
                diff -= delta * ATCT.potential(s.species, {**g, (i, j): sub.vector(*row)})
            kick[i][k] += diff
            kick[j][k] -= diff
    return b.Evaluation(ATCT.potential(s.species, g), tuple(sub.vector(*a) for a in kick), s.forces().bonds)


def test_historical_encodings_and_registration() -> None:
    # Source-file prefix hashes were retired with the monolithic modules.
    # Check their byte protocols directly on the same free-flight child.
    run.check_plan()
    s = frame((H,), ((Q, 0, 0),))
    st = ATCT.start(replace(s, p=((12 * b.MASS[H], 0, 0),)), run.BAND)
    postings = (ADAPTIVE.audit_block(st, fast=False), PEROXIDE.audit_block(st), ATCT.audit_block(st))
    for version, p in enumerate(postings, 6):
        assert p.state == postings[0].state
        assert p.counts == (1,) and p.bounds == (0,) * 8
        h = blake2b(digest_size=32, person=f"st-chem-v{version:02d}".encode())
        h.update((0x434D0000 + version).to_bytes(8, "little"))
        h.update(bytes.fromhex(st.root() + p.state.root()))
        h.update((1).to_bytes(8, "little") + bytes([1]))
        for value in p.energies + p.bounds:
            size = (abs(value).bit_length() + 7) // 8
            h.update(bytes([int(value < 0)]) + size.to_bytes(8, "little") + abs(value).to_bytes(size, "little"))
        assert h.hexdigest() == p.root()


def test_atomizations() -> None:
    expected = dict(H2=4478, O2=5117, OH=4411, H2O=9513, HO2=7200, H2O2=10936)
    for name, depth in expected.items():
        row = mol._atom(name)
        assert row["pass"] and row["agree"]
        assert all(abs(1000 * x["units"] + depth * U) * 10**5 <= U for x in row["starts"])


def test_primary_and_torsion() -> None:
    a = ATCT.forces(chain())
    assert a.bonds == ((0, 1), (1, 2), (2, 3))
    assert a.potential == ATCT.forces(chain(phi=-113.7)).potential
    assert a.potential < ATCT.forces(chain(phi=75.0)).potential
    assert a.potential < ATCT.forces(chain(bend=112.0)).potential
    assert a.potential < ATCT.forces(chain(oo=1.48)).potential
    assert a.potential < ATCT.forces(chain(h=1.0)).potential


def test_switch_and_fading_oo() -> None:
    for name, ref_drop in (("HO2", 0.070), ("H2O2", 0.441)):
        assert mol._scan(7, name, 1, False)["drawdown_eV"] > ref_drop
        assert mol._scan(8, name, 1, False)["pass"]
    for key in ("H-OO", "HOO-H"):
        assert mol._scan(8, *mol.CUTS[key], False)["pass"]
    s = chain(oo=1.8)
    a = ATCT.forces(s)
    assert a.bonds == ((0, 1), (2, 3))
    assert a.potential < ATCT.forces(chain(oo=2.01)).potential
    for kind, sp in enumerate(((H, H), (H, O), (O, O))):
        cut = (140, 168, 200)[kind]
        assert ATCT.forces(frame(sp, (ZERO, xyz((cut - 1) / 100)))).potential < 0
        assert ATCT.forces(frame(sp, (ZERO, xyz((cut + 1) / 100)))).potential == 0


def test_competing_arms() -> None:
    # All selected arms compressed, no outer pair. Check individual
    # three-body penalties after subtracting the two isolated arms.
    for a, mid, c, l, r, cost in (
        (O, H, O, 0.96, 0.96, 5000), (H, H, O, 0.74, 0.96, 4800),
        (H, H, H, 0.74, 0.74, 5000), (O, O, O, 1.20, 1.20, 5800),
    ):
        # Use independent graph coordinates to isolate this star.
        e = {(0, 1): xyz(-l), (1, 2): xyz(-r)}
        x = ATCT.potential((a, mid, c), e)
        y = sum(ATCT.potential((a, mid, c), {key: d}) for key, d in e.items())
        assert abs(1000 * (x - y) - cost * U) <= 500
    sp = (O, H, H, H)
    e = {(0, 1): xyz(0.96), (0, 2): xyz(0, 0.96), (0, 3): xyz(0, 0, 0.96)}
    triple = ATCT.potential(sp, e)
    triple -= sum(ATCT.potential(sp, {j: u for j, u in e.items() if j != i}) for i in e)
    triple += sum(ATCT.potential(sp, {j: u}) for j, u in e.items())
    assert 2 * triple == 13 * U


def test_shared_h_blocked_and_core() -> None:
    e = {(0, 1): xyz(-1.4), (0, 2): xyz(-0.7, 0.6), (1, 2): xyz(0.7, 0.6)}
    sp = (O, O, H)
    other = {key: d for key, d in e.items() if key != (0, 1)}
    assert ATCT.potential(sp, e) == ATCT.potential(sp, other)
    assert ATCT.potential(sp, {**e, (0, 1): xyz(-1.0)}) > ATCT.potential(sp, other)


def test_minimax() -> None:
    z = {(0, 0): 0, (0, 1): 9, (1, 0): 3, (1, 1): 1, (2, 0): 0, (2, 1): 0}
    route, high = path._route(z, (2, 1))
    assert route == [(0, 0), (1, 1), (2, 1)] and high == 1
    with pytest.raises(ValueError, match="fragment"):
        path._report([((1.0, 1.0), 0)], 0, b.U, 0)


def test_local_differences() -> None:
    cases = [chain(phi=77, bend=109, h=1.32), chain(1.79), chain(oo=0.0)]
    cases.append(frame((O, H, O, H, H), (ZERO, xyz(-0.4, 1.4), xyz(1.73), xyz(1.8, 0.8, 0.6), xyz(0, -0.4, 1.6))))
    for s in cases:
        f = ATCT.forces(s)
        assert f == oracle(s)
        assert tuple(map(sum, zip(*f.kick))) == ZERO
    assert ATCT.forces(cases[0]).kick[1][1] != 0


def test_periodic_and_singular() -> None:
    rng = Random(291233)
    for k in range(12):
        elements = [O, O, H, H, k % 2]
        rng.shuffle(elements)
        x = tuple(sub.vector(*(rng.randrange(-Q, Q) for _ in range(3))) for _ in elements)
        s = frame(tuple(elements), x, (7, 24, 43)[k % 3] * Q)
        assert ATCT.forces(s) == oracle(s)
        assert ATCT.forces(s) == ATCT.forces(replace(s, x=sub.wrap(s.x, ((Q, Q, Q),) * len(x), s.box, 1)))
    for k in (-1, 0, 1, 2):
        t = frame((O, O, H), (ZERO, (2 * Q + k, 0, 0), xyz(2, 1)))
        assert ATCT.forces(t) == oracle(t)


def test_far_spectators() -> None:
    a = chain(bend=108.0)
    x = tuple(sub.vector(*((j + 8 * Q) % a.box - 8 * Q for j in p)) for p in a.x)
    t = frame((*a.species, O, H), (*x, xyz(11), xyz(12)), 42 * Q)
    assert ATCT.forces(t).kick[:4] == ATCT.forces(a).kick
    assert ATCT.schedule(t)[:4] == ATCT.schedule(a)


def test_step_oracle() -> None:
    s = chain(phi=85, bend=102)
    t = frame((*s.species, H), (*s.x, xyz(8)))
    t = replace(t, p=(*t.p[:-1], (123456789, -66554433, 17)))
    f = oracle(t)
    st = ATCT.start(t, run.BAND)
    assert st.cycle.frame.p == b.plus(sub.scale(t.p, 16), sub.scale(f.kick, 7))
    assert st.reference == st.cycle.numerator(f)
    post = ATCT.audit_block(st)
    assert post.counts == (8, 8, 8, 8, 1)
    s0 = st.cycle
    for k in range(8):
        s0, shifts = s0._advance(f)
        g = oracle(s0.frame)
        assert post.energies[k + 1] == s0.numerator(g)
        assert post.bounds[k] == sub.bound8(g.potential - f.potential, shifts, f.kick, g.kick)
        f = g
    assert post.state.cycle == s0
    assert ATCT.verify(st, post) == ATCT.apply_block(st) == post.state
    assert ATCT.undo(post) == st


def test_posting_domain_and_authentication() -> None:
    s = frame((H,), ((-1, 0, 0),))
    m = b.MASS[H]
    st = ATCT.start(replace(s, p=((12 * m, -20 * m, 4 * m),)), run.BAND)
    p = ATCT.audit_block(st)
    assert p.counts == (1,) and p.energies == (140 * m * SYNCHRONIZED.FACTOR,) * 9
    assert p.state.cycle.frame.x == ((15, s.box - 16, 0),)
    assert ATCT.RULESET == 0x434D0008
    assert p.root() not in (ADAPTIVE.audit_block(st).root(), PEROXIDE.audit_block(st).root())
    wrong: Any = PEROXIDE.audit_block(st)
    with pytest.raises(ValueError):
        ATCT.verify(st, wrong)
    for fake in (replace(p, parent="0" * 64), replace(p, counts=(8,)), replace(p, state=st),
                 replace(p, energies=(*p.energies[:-1], 0)), replace(p, bounds=(1, *p.bounds[1:]))):
        assert fake.root() != p.root()
        with pytest.raises(ValueError):
            ATCT.verify(st, fake)
    with pytest.raises(ValueError):
        ATCT.verify(st, replace(p, counts=(True,)))
    with pytest.raises(ValueError, match="genesis"):
        ATCT.audit_block(replace(st, reference=st.reference + 1))


@pytest.mark.parametrize("offset", [2, 4])
def test_contact(offset: int) -> None:
    s = frame((O, O), (ZERO, (-offset * Q, 2 * Q + 1, 0)))
    s = replace(s, p=(ZERO, (64 * b.MASS[O] * Q, 0, 0)))
    assert ADAPTIVE.schedule(s) == (1, 8)
    st = ATCT.genesis(sub.Subcycle(8, s), run.BAND)
    with pytest.raises(ValueError, match="contact"):
        ATCT.audit_block(st)


def test_observations() -> None:
    s = chain(1.331)
    a = frame(s.species[:3], s.x[:3])
    q = run.Observations()
    for sample in (a, a, frame((O, O), (ZERO, xyz(1.79))), a):
        counts = run.wc.census(sample.species, sample.forces().bonds)[0]
        q.sample(sample, counts)
    data = q.summary()
    assert data["hoo_run_frames"] == {2: 1, 1: 1}
    assert data["oo_pair_frames_176_182"] == data["oo_pair_frames_160_200"] == 1


def test_band() -> None:
    s = frame((H, H), (ZERO, xyz(0.72)))
    st = ATCT.start(s, run.BAND)
    receipt = ATCT.audit_block(st)
    error = [abs(a - st.reference) for a in receipt.energies]
    assert error[-1] < 3 * 10**16 < max(error[1:-1])
    with pytest.raises(ValueError, match="energy band"):
        ATCT.audit_block(replace(st, band=Fraction(3 * 10**16, SYNCHRONIZED.DEN)))
