"""Native-free checks of the reversible N–O–O surface and its ledger boundary."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from hashlib import blake2b
from itertools import permutations
from random import Random
from typing import Any

import pytest

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md.zeldovich_saddle import Frame

Q, BOX = b.Q, 70 * b.Q
LAW = md.ZELDOVICH_SADDLE


def chain(no: int = 13 * Q // 8, oo: int = 7 * Q // 4) -> Frame:
    """The N occupies the last cell. Its two oxygen neighbours are in the first."""
    return Frame(BOX, air.NOO, ((BOX - no, 0, 0), b.ZERO, (oo, 0, 0)), (b.ZERO,) * 3)


def unmodified(f: Frame) -> air.Frame:
    return air.Frame(f.box, f.species, f.x, f.p, f.tick)


def extra(f: Frame) -> int:
    return f.forces().potential - unmodified(f).forces().potential


def test_peak_and_support() -> None:
    peak = chain(7 * Q // 4, 5 * Q // 4)
    assert extra(peak) == round(Fraction(11 * air.F, 20)) << 19
    assert peak.forces().kick == unmodified(peak).forces().kick
    # r_NO = 13/8 gives (1 - 1/4)^3. The O–O switch is at half height.
    assert extra(chain()) / b.U == pytest.approx(0.55 * (3 / 4) ** 3 / 2, abs=3e-12)
    # At t=1/4 the quintic differs from a cubic taper with the same endpoints.
    assert extra(chain(7 * Q // 4, 13 * Q // 8)) / b.U == pytest.approx(0.55 * 459 / 512, abs=3e-12)
    for off in (
        chain(3 * Q // 2), chain(2 * Q), chain(2 * Q + 2),
        chain(oo=2 * Q), chain(oo=2 * Q + 2),
        replace(peak, species=air.ONN), replace(peak, species=(b.H, b.O, b.O)),
        replace(peak, species=peak.species[:2], x=peak.x[:2], p=peak.p[:2]),
    ):
        assert off.forces() == unmodified(off).forces()


def test_hb_supported_endpoint_and_taper_fold() -> None:
    """GF L30/L44 are equal-output changes. Check the values, not branch coverage."""
    from simtheory.contracts.reactive_md.zeldovich_saddle import _barrier

    lower, fold = 3 * Q // 2, 7 * Q // 4
    for h in (1, air.F - 1, air.F, round(Fraction(11 * air.F, 20))):
        for s in (lower, fold - 1, fold, fold + 1, 2 * Q - 1):
            assert _barrier(lower, s, h) == (0, 0, 0)
        # u = -1/2. Both value and slope are quantized before applying the taper.
        v = round(Fraction(27 * h, 64))
        dr = round(Fraction(27 * h, 4))
        assert _barrier(13 * Q // 8, fold, h) == (
            round(Fraction(v, 2)), round(Fraction(dr, 2)), round(Fraction(-15 * v, 4))
        )


def test_ie_oo_cutoff() -> None:
    """HF. A direct call can see radii that a legal neighbour graph removes."""
    from simtheory.contracts.reactive_md.zeldovich_saddle import HEIGHT, _barrier

    r = 7 * Q // 4
    assert HEIGHT == round(Fraction(11 * air.F, 20)) == 604731395277
    assert _barrier(r, 3 * Q // 2) == (HEIGHT, 0, 0)
    for s in (2 * Q, 2 * Q + 1, 2 * Q + 1449, 9 * Q // 4, 5 * Q // 2, 3 * Q):
        f = chain(r, s)
        assert f.forces() == unmodified(f).forces()
        # At +1449 the extended taper first leaks a slope with zero energy.
        assert _barrier(r, s) == (0, 0, 0)


def test_force_by_coordinate_differences() -> None:
    # Use axial displacements so the Q32 distance floor cannot dominate the derivative.
    h = 1 << 16
    for f in (chain(), chain(15 * Q // 8, 13 * Q // 8), chain(13 * Q // 8, 5 * Q // 4)):
        new, old = f.forces(), unmodified(f).forces()
        for i, (x, _, _) in enumerate(f.x):
            values: list[int] = []
            for dx in (-h, h):
                points = list(f.x)
                points[i] = ((x + dx) % BOX, 0, 0)
                values.append(extra(replace(f, x=tuple(points))))
            force = (values[0] - values[1]) * Q / (2 * h * b.U)
            assert (new.kick[i][0] - old.kick[i][0]) / 2**28 == pytest.approx(force, abs=2e-6)
            assert new.kick[i][1:] == (0, 0)
        assert new.bonds == old.bonds
        assert sum(v[0] for v in new.kick) == 0


def test_shared_oxygen_and_local_ownership(monkeypatch: pytest.MonkeyPatch) -> None:
    # Both O sites receive an N–O arm of length 13/8. O–O is 10/8.
    f = replace(chain(), x=((0, 0, 3 * Q // 2), (0, 5 * Q // 8, 0), (0, BOX - 5 * Q // 8, 0)))
    snap = LAW.forces(f)
    assert extra(f) / b.U == pytest.approx(2 * 0.55 * (3 / 4) ** 3, abs=3e-12)
    # At u = -1/2, H'(r) = 27/4. The two vertical projections are both 12/13.
    old = unmodified(f).forces()
    assert (snap.kick[0][2] - old.kick[0][2]) / 2**28 == pytest.approx(-2 * 0.55 * 27 / 4 * 12 / 13, abs=5e-9)
    assert snap.kick[0][:2] == (0, 0)
    assert LAW.potential(f.species, b.neighbours(f.box, f.x)) == snap.potential
    assert all(sum(p[k] for p in snap.kick) == 0 for k in range(3))
    for order in permutations(range(3)):
        g = replace(f, species=tuple(f.species[i] for i in order), x=tuple(f.x[i] for i in order))
        assert g.forces().potential == snap.potential
        assert g.forces().kick == tuple(snap.kick[i] for i in order)
    # An identical independent triad outside all three halos owns its own energy.
    x = tuple((x + 35 * Q, y, z) for x, y, z in f.x)
    neighbours = b.neighbours
    sizes: list[int] = []

    def inspect(box: int, positions: tuple[b.Vector, ...], cutoff: int) -> dict[b.Edge, b.Vector]:
        sizes.append(len(positions))
        return neighbours(box, positions, cutoff)

    monkeypatch.setattr(b, "neighbours", inspect)
    two = replace(f, species=f.species * 2, x=f.x + x, p=f.p * 2).forces()
    assert sizes and set(sizes) == {3}
    assert two.kick == snap.kick * 2
    assert two.potential == 2 * snap.potential
    assert two.bonds == snap.bonds + tuple((i + 3, j + 3) for i, j in snap.bonds)


def test_overlapping_paths_across_cells() -> None:
    # A chain crosses several 7 Å cells and the periodic seam. Compare
    # every local contribution with a whole-graph oracle used only here.
    from simtheory.contracts.reactive_md.zeldovich_saddle import _evaluate

    rng = Random(210031)
    species = (air.N, b.O, b.O, air.N, b.O, b.O, b.O, air.N) * 5
    for _ in range(12):
        xyz = tuple(((i*13*Q//8 + rng.randrange(-Q//8, Q//8)) % BOX,
                     rng.randrange(-Q//8, Q//8) % BOX,
                     rng.randrange(-Q//8, Q//8) % BOX) for i in range(len(species)))
        f = Frame(BOX, species, xyz, (b.ZERO,) * len(species))
        expected = _evaluate(species, b.neighbours(BOX, xyz), set(range(len(species))))
        assert f.forces() == expected
        assert extra(f) > 0
        assert all(sum(p[k] for p in expected.kick) == 0 for k in range(3))


def test_flip_is_physical_time_reversal() -> None:
    f = replace(chain(), p=((2**38, -123, 100), (22, 33, 44), (-11, -10, -9)))
    reverse = f.flip()
    assert reverse.flip() == f
    assert reverse.energy() == f.energy()
    assert reverse.momentum() == tuple(-v for v in f.momentum())
    assert reverse.x == f.x and reverse.tick == f.tick
    assert reverse.p == tuple(
        tuple(-v - 2 * w for v, w in zip(p, j, strict=True))
        for p, j in zip(f.p, f.forces().kick, strict=True)
    )
    assert f.step().undo() == f
    assert f.step().flip().step().flip() == replace(f, tick=2)


def test_contract_identity_and_replay() -> None:
    f = chain()
    assert (LAW.RULESET, LAW.ID, LAW.DOMAIN, LAW.N) == (0x434D0014, 21, b"st-chem-v20", 8)
    digest = blake2b(digest_size=32, person=LAW.DOMAIN)
    for n in (LAW.RULESET, LAW.ID, BOX, 0, 3):
        digest.update(n.to_bytes(8, "little"))
    digest.update(bytes(air.NOO))
    for v in (*f.x, *f.p):
        for c in v:
            digest.update(c.to_bytes(8, "little", signed=True))
    assert f.root() == digest.hexdigest() != unmodified(f).root()
    band = Fraction(1, 100)
    state = LAW.genesis(f, band)
    coarse = LAW.start(f, band)
    assert coarse.frame.p == tuple(tuple(7 * v for v in j) for j in f.forces().kick)
    receipt = LAW.audit_block(state)
    assert receipt.parent == state.root() and receipt.counts == (8, 8, 8)
    assert LAW.verify(state, receipt) == LAW.apply_block(state) == receipt.state
    assert LAW.undo(receipt) == state and receipt.state.height == 1
    assert len(receipt.energies) == 9
    for i, e in enumerate(receipt.energies):
        if i:
            f = f.step()
        assert e == f.energy() * LAW.DEN
        assert abs(e - state.reference) <= LAW.DEN * band
    assert receipt.state.frame == f


def test_reject_wrong_domain_and_corruption() -> None:
    f = chain()
    for species in ((3, b.O, b.O), (air.N, -1, b.O), (air.N, True, b.O)):
        with pytest.raises(ValueError):
            LAW.potential(species, b.neighbours(f.box, f.x))
        with pytest.raises(ValueError):
            replace(f, species=species)
    band = Fraction(1, 100)
    state = LAW.genesis(f, band)
    receipt = LAW.audit_block(state)
    # Treat the foreign payloads as dynamically decoded, untrusted input.
    wrong_frame: Any = unmodified(f)
    other: Any = md.ZELDOVICH.genesis(wrong_frame, band)
    wrong_receipt: Any = md.ZELDOVICH.audit_block(other)
    wrong_band: Any = 0
    for bad in (
        replace(receipt, parent="e" * 64),
        replace(receipt, parent="x" * 64),
        replace(receipt, energies=(True, *receipt.energies[1:])),
        replace(receipt, energies=receipt.energies[:-1]),
        replace(receipt, energies=(*receipt.energies[:3], 0, *receipt.energies[4:])),
        replace(receipt, state=replace(receipt.state, reference=0)),
    ):
        with pytest.raises(ValueError):
            LAW.verify(state, bad)
        with pytest.raises(ValueError):
            LAW.undo(bad)
    with pytest.raises(ValueError):
        LAW.audit_block(replace(state, reference=state.reference + 1))
    with pytest.raises(ValueError):
        LAW.audit_block(LAW.genesis(f, 0))
    with pytest.raises(ValueError):
        LAW.genesis(f.step(), band)
    with pytest.raises(ValueError):
        LAW.start(f.step(), band)
    with pytest.raises(ValueError):
        LAW.genesis(f, Fraction(11, 100))
    with pytest.raises(ValueError):
        replace(state, frame=f.step())
    with pytest.raises(ValueError):
        replace(state, band=wrong_band)
    with pytest.raises(ValueError):
        LAW.genesis(wrong_frame, band)
    with pytest.raises(ValueError):
        LAW.forces(wrong_frame)
    with pytest.raises(ValueError):
        LAW.audit_block(other)
    with pytest.raises(ValueError):
        LAW.verify(state, wrong_receipt)
    with pytest.raises(ValueError):
        LAW.undo(wrong_receipt)
