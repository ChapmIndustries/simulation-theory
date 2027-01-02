"""RM-36g. Locality, derivative, conservation and receipt fixtures, no accelerator."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from itertools import permutations
from pathlib import Path

import pytest

from experiments import mixed_box as box
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import (
    NITROGEN_COMPETITION as law,
    activated_oxidation as ao,
    mixed,
    nitrogen_competition as nc,
    zeldovich_surfaces as surfaces,
)

Q = b.Q
SP = (2, 2, 1)


def address(connected: bool, target: bool) -> int:
    for seed in range(4096):
        x, n, _ = nc.marks(SP, seed, 2000)
        if bool(x & nc.OPEN) == connected and (n & 7 != 6) == target:
            return seed
    raise AssertionError("missing mark combination")


def frame(seed: int, r: int = 9 * Q // 4, s: int = Q) -> nc.Frame:
    mid = 9 * Q
    return nc.Frame(18 * Q, SP, ((mid - r, mid, mid), (mid, mid, mid), (mid + s, mid, mid)), (b.ZERO,) * 3, seed=seed)


def baseline(f: nc.Frame) -> b.Evaluation:
    return ao.activated(f.species, mixed.neighbours(f.box, f.x), seed=f.seed)


def test_barrier_and_label_domain() -> None:
    assert (law.ID, law.RULESET) == (30, 0x434D001D)
    assert surfaces.probabilities(surfaces.NNO, 2000)[3] == Fraction(3 * 10**12, 4 * 3830514693449)
    f = frame(address(False, True))
    old = baseline(f)
    peak = f.forces()
    assert peak.potential - old.potential == 6 * b.U
    assert peak.kick == old.kick and peak.bonds == old.bonds
    assert law.potential(SP, mixed.neighbours(f.box, f.x), seed=f.seed) == peak.potential
    for a in (True, False):
        for t in (True, False):
            k = frame(address(a, t))
            assert (baseline(k) == k.forces()) == (a or not t)
    for r, s in ((2 * Q, Q), (5 * Q // 2, Q), (9 * Q // 4, 2 * Q)):
        end = frame(f.seed, r, s)
        assert end.forces() == baseline(end)
    with pytest.raises(ValueError):
        nc.marks(SP, 0, 2000, (0, 1, 1))


def test_impulses_on_both_arms() -> None:
    # u = -1/2, t = 1/2. V = 6 * (3/4)^3 / 2.
    f = frame(address(False, True), 17 * Q // 8, 7 * Q // 4)
    e, old = f.forces(), baseline(f)
    assert e.potential - old.potential == 81 * b.U // 64
    a, c = 81 * Q // 16, -1215 * Q // 512
    # dV/dr=20.25 and dV/ds=-9.4921875 eV/A. Kicks are Q/16 per unit slope.
    dx = tuple(e.kick[i][0] - old.kick[i][0] for i in range(3))
    assert dx == (a // 4, (c - a) // 4, -c // 4)
    assert tuple(sum(row[k] for row in e.kick) for k in range(3)) == b.ZERO
    assert e.bonds == old.bonds


def test_local_ids_permutations_and_seam() -> None:
    f = frame(address(False, True), 17 * Q // 8, 7 * Q // 4)
    ref = f.forces()
    for ids in permutations(range(3)):
        g = mixed.neighbours(f.box, tuple(f.x[i] for i in ids))
        ev = nc.evaluate(tuple(SP[i] for i in ids), g, seed=f.seed, ids=ids)
        assert ev.potential == ref.potential
        assert ev.kick == tuple(ref.kick[i] for i in ids)
    seam = replace(f, x=tuple(((x - 9 * Q) % f.box, y, z) for x, y, z in f.x))
    assert seam.forces() == ref
    extra = replace(f, species=(*SP, 0), x=(*f.x, b.ZERO), p=(*f.p, b.ZERO))
    assert extra.forces() == b.Evaluation(ref.potential, (*ref.kick, b.ZERO), ref.bonds)


def test_receipts_and_wrong_domain() -> None:
    f = frame(address(False, True), 17 * Q // 8, 5 * Q // 4)
    assert f.step().undo() == f
    old = ao.FluxFrame(f.box, f.species, f.x, f.p, seed=f.seed)
    assert f.root() != old.root()
    state = law.genesis(f, Fraction(1, 10))
    receipt = law.audit_block(state)
    assert law.verify(state, receipt) == receipt.state
    assert receipt.state.frame.momentum() == f.momentum()
    assert law.undo(receipt) == state
    with pytest.raises(ValueError):
        law.verify(state, replace(receipt, parent="00" * 32))
    with pytest.raises(ValueError):
        ao.ACTIVATED_OXIDATION.forces(f)


def test_non_target_motifs_and_genesis() -> None:
    f = frame(address(False, True), 17 * Q // 8, 5 * Q // 4)
    for sp in ((2, 1, 0), (2, 0, 0), (2, 2, 0), (2, 2, 2), (2, 1, 1), (3, 2, 1)):
        test = replace(f, species=sp)
        assert test.forces() == baseline(test)
    box.freeze_g()
    for d in (0, 7, 8, 11):
        fresh = box.prepare(draw=d, competition=True)
        assert fresh.seed == 363233 + 1000 * d and type(fresh) is nc.Frame
        assert fresh.forces() == baseline(fresh)
        if d < 8:
            old = box.prepare(draw=d)
            assert (old.x, old.species, old.seed) == (fresh.x, fresh.species, fresh.seed)
    for d in (-1, 12):
        with pytest.raises(ArithmeticError):
            box.prepare(draw=d, competition=True)
    with pytest.raises(ArithmeticError):
        box.prepare(draw=8)


@pytest.mark.skipif(not Path(box.__file__).with_name("_rm36.so").exists(), reason="optional accelerator")
def test_native_paths_and_wire() -> None:
    box.freeze_g()
    changed = 0
    for i in range(96):
        seed = address(False, True) if i % 3 == 0 else i
        f = frame(seed, (201 + 7 * i % 49) * Q // 100, (119 + 11 * i % 81) * Q // 100)
        if i % 2:
            # A second central NO arm, a second approach and a boundary crossing.
            x = list(f.x)
            x.extend([(9 * Q, 9 * Q + 6 * Q // 5, 9 * Q), (9 * Q, 9 * Q, 9 * Q + 17 * Q // 8)])
            f = replace(f, species=(*SP, 1, 2), x=tuple(((a - 9 * Q) % f.box, c, d) for a, c, d in x), p=(b.ZERO,) * 5)
        changed += int(baseline(f) != f.forces())
        receipt = law.audit_block(law.genesis(f, Fraction(1, 10)))
        child, ev, wire, _ = box.advance(box.NATIVE, f, 8)
        assert box.graphs(box.NATIVE)[-1][1] == ev.bonds
        assert receipt.state.frame == child
        assert receipt.energies == tuple(
            int.from_bytes(wire[j : j + 16], "little", signed=True) for j in range(0, len(wire), 32)
        )
        origin = receipt.energies[0]
        assert box.vacuum_audit(box.NATIVE, wire, origin, 0) == box.audit(wire, origin, 0, 0, origin)
    assert changed >= 32
    corrupt = bytearray(wire)
    corrupt[48] ^= 1
    with pytest.raises(ArithmeticError, match="vacuum work"):
        box.vacuum_audit(box.NATIVE, bytes(corrupt), origin, 0)


def test_no_taper_tail() -> None:
    # At the X-N peak, V = 6 w(t). These dyadic polynomials fit Q40 exactly,
    # even at s = 2 - 1/512 A. Only the final kick needs ties-to-even rounding.
    seed = address(False, True)
    for numerator in (64, 192, 240, 255):
        t = Fraction(numerator, 256)
        f = frame(seed, s=3 * Q // 2 + numerator * Q // 512)
        e, old = f.forces(), baseline(f)
        w = 1 - 10 * t**3 + 15 * t**4 - 6 * t**5
        ds = -360 * t**2 * (1 - t)**2
        assert e.potential - old.potential == 6 * b.U * w
        kick = round(ds * Q / 16)
        assert b.plus(e.kick, old.kick, -1) == (b.ZERO, (kick, 0, 0), (-kick, 0, 0))


def test_public_potential_uses_temperature() -> None:
    # At this address only the incoming N changes sheet. The triplet
    # removes the 6 eV barrier while the target retains N+O2 label 4.
    seed = 164
    assert nc.marks(SP, seed, 2000)[:2] == (6, 4)
    assert nc.marks(SP, seed, 3000)[:2] == (14, 4)
    f = frame(seed)
    edges = mixed.neighbours(f.box, f.x)
    cold = law.potential(SP, edges, seed=seed, temperature=2000)
    hot = law.potential(SP, edges, seed=seed, temperature=3000)
    assert hot == baseline(f).potential
    assert cold - hot == 6 * b.U
