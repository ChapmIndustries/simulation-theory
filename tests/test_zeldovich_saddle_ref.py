"""GC checks for the text-only law-21 implementation and differential driver."""

from __future__ import annotations

import subprocess
import sys
from dataclasses import replace
from fractions import Fraction
from hashlib import blake2b
from itertools import product
from pathlib import Path
from struct import pack
from typing import Any

import pytest

from experiments import zeldovich as gc
from impl import zeldovich_saddle_ref as ref
from simtheory.contracts import reactive_bend as bend
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md import zeldovich_saddle as prod

Q = 1 << 32
ZERO = (0, 0, 0)
BAND = Fraction(1, 10)


def test_standalone() -> None:
    program = """
import runpy, sys
impl = runpy.run_path(sys.argv[1])
assert impl["DEN"] == 567991641571363260041441128218624
assert not any(name.split(".")[0] == "simtheory" for name in sys.modules)
"""
    subprocess.run([sys.executable, "-I", "-S", "-B", "-c", program, str(Path(ref.__file__).resolve())], check=True)


def test_stationary_commitments() -> None:
    # Build all three expected digests directly from the worked example.
    def h(data: bytes) -> bytes:
        return blake2b(data, digest_size=32, person=b"st-chem-v20").digest()

    def state(tick: int) -> bytes:
        frame = h(pack("<5Q", 0x434D0014, 21, 7 * Q, tick, 1) + bytes(49))
        return h(b"state" + frame + bytes(18) + pack("<BQB", 0, 1, 1))

    f = ref.Frame(7 * Q, (0,), (ZERO,), (ZERO,))
    a = ref.genesis(f, 0)
    r = ref.audit_block(a)
    assert a.root() == state(0).hex()
    assert r.state.root() == state(8).hex()
    assert r.root() == h(b"receipt" + state(0) + state(8) + bytes([8]) + bytes(81)).hex()
    assert r.state.frame == replace(f, tick=8)
    assert r.counts == (8,) and r.energies == (0,) * 9 and r.state.height == 1
    assert ref.undo(r) == a and ref.verify(a, r) == ref.apply_block(a) == r.state


def test_two_worked_barriers() -> None:
    height = round(Fraction(11 << 40, 20))
    for s, expected in (
        (5 * Q // 4, (height, 0, 0)),
        (7 * Q // 4, (round(Fraction(height, 2)), 0, round(Fraction(-60 * height, 16)))),
    ):
        r = 7 * Q // 4
        assert ref.barrier(r, s) == prod._barrier(r, s) == expected
        f = ref.Frame(70 * Q, (2, 1, 1), ((70 * Q - r, 0, 0), ZERO, (s, 0, 0)), (ZERO,) * 3)
        bare = air.Frame(f.box, f.species, f.x, f.p).forces()
        assert ref.forces(f).potential - bare.potential == expected[0] << 19
        assert ref.potential(f.species, bend.neighbours(f.box, f.x)) == f.forces().potential


def test_all_radial_knot_neighborhoods_and_fold() -> None:
    for kind in range(6):
        for k in range(401):
            for dr in (-1, 0, 1):
                r = k * Q // 200 + dr
                if r >= 0:
                    assert ref.radial(kind, r) == air.radial(kind, r)
    radii = [k * Q // 4 + d for k in (6, 7, 8) for d in (-1024, -1, 0, 1, 1024)]
    for r, s in product(radii, repeat=2):
        assert ref.barrier(r, s) == prod._barrier(r, s)


@pytest.mark.parametrize("index", [0, 1, 2, 3, 4, 52, 108])
def test_coarse_entry_and_replay(index: int) -> None:
    f = gc.gc_local(index)
    g = ref.Frame(f.box, f.species, f.x, f.p)
    assert g.flip().flip() == g
    assert g.step().undo() == g
    assert g.step().flip().step().flip() == replace(g, tick=2)
    assert g.momentum() == f.momentum()
    left = prod.ZELDOVICH_SADDLE.start(f, BAND)
    right = ref.start(g, BAND)
    gc._gc_state("start", left, right)
    pair = gc._gc_block("coarse", left, right)
    assert pair is not None
    receipt = pair[1]
    assert ref.verify(right, receipt) == receipt.state
    assert ref.undo(receipt) == right
    with pytest.raises(ValueError):
        ref.undo(replace(receipt, energies=(receipt.energies[0] + 1, *receipt.energies[1:])))
    with pytest.raises(ValueError):
        ref.verify(right, replace(receipt, parent="0" * 64))


def test_geometry_extremes_and_zero_rows() -> None:
    # Coincident sites, zero attraction, seam, and a long overlapping chain.
    for box, sp, x in (
        (7 * Q, (), ()),
        (28 * Q, (2, 1, 1), ((7 * Q // 4, 0, 0), ZERO, ZERO)),
        (35 * Q, (0, 0, 1, 2), ((34 * Q, 0, 0), ZERO, (2 * Q + 1, 0, 0), (3 * Q, 0, 0))),
        (70 * Q, (2, 1, 1, 0) * 10, tuple((i * 13 * Q // 8, i % 3, 0) for i in range(40))),
    ):
        p = (ZERO,) * len(sp)
        f, g = prod.Frame(box, sp, x, p), ref.Frame(box, sp, x, p)
        u, v = f.forces(), g.forces()
        assert (u.potential, u.kick, u.bonds) == (v.potential, v.kick, v.bonds)
        assert g.energy() == f.energy() and g.root() == f.root()


def test_one_unit_halo_witness() -> None:
    # Reuse the law-15 regression geometry in tests/test_zeldovich_ref.py.
    # A zero-amplitude edge changes the equal-norm shortcut by one kick unit.
    box = 70 * Q
    h = box - (2 * Q + 1)
    sp = (2, 2, 2, 0)
    points = (ZERO, (4724464503, 0, 0), (9878425258, 0, 0))
    for last, expected in (
        ((h, 0, 0), -2831426207),
        ((h - 1, 0, 0), -2831426208),
        ((h, 1, 0), -2831426208),
    ):
        x = (*points, last)
        a = prod.Frame(box, sp, x, (ZERO,) * 4).forces()
        z = ref.Frame(box, sp, x, (ZERO,) * 4).forces()
        assert a.kick[0][0] == z.kick[0][0] == expected
        assert a.potential == z.potential


def test_exact_band_at_non_genesis() -> None:
    # A stationary frame exactly on the policy edge, then one numerator over.
    f = ref.Frame(7 * Q, (1,), (ZERO,), (ZERO,), 8)
    policy = Fraction(1, ref.DEN)
    a = ref.Boundary(f, -1, policy)
    live = prod.Boundary(prod.Frame(f.box, f.species, f.x, f.p, f.tick), -1, policy)
    assert gc._gc_block("at band", live, a) is not None
    assert gc._gc_block("past band", replace(live, reference=-2), replace(a, reference=-2), local=True) is None


def test_invalid_input_and_block_rejections() -> None:
    f = ref.Frame(7 * Q, (0,), (ZERO,), (ZERO,))
    for p in (64 * 1032, -64 * 1032, 192 * 1032, -192 * 1032):
        g = replace(f, p=((p, 0, 0),))
        assert g.step().x[0][0] == round(Fraction(p, 128 * 1032)) % f.box
    with pytest.raises(ValueError):
        replace(f, p=(((Q + 1) * 128 * 1032, 0, 0),)).step()
    with pytest.raises(ValueError):
        replace(f, tick=2**64 - 1).step()
    with pytest.raises(ValueError):
        f.undo()
    invalid: Any
    for invalid in ((3,), (True,), [1]):
        with pytest.raises(ValueError):
            replace(f, species=invalid)
        with pytest.raises(ValueError):
            ref.potential(invalid, {})
    for invalid in (True, 0.0, -1, Fraction(11, 100)):
        with pytest.raises(ValueError):
            ref.genesis(f, invalid)
    a = ref.genesis(f, BAND)
    with pytest.raises(ValueError):
        ref.audit_block(replace(a, reference=1))
    with pytest.raises(ValueError):
        replace(a, frame=f.step())
    out = ref.audit_block(a)
    for invalid in ((True,) + (0,) * 8, (0,) * 8, [0] * 9):
        with pytest.raises(ValueError):
            ref.verify(a, replace(out, energies=invalid))
    for invalid in ("A" * 64, "0" * 63, "g" * 64):
        with pytest.raises(ValueError):
            replace(out, parent=invalid).root()
    x = gc.gc_local(0)
    left, right = gc._gc_start("zero band", x, Fraction(0))
    assert gc._gc_block("zero band", left, right, local=True) is None


def test_driver_reports_forged_interior(monkeypatch: pytest.MonkeyPatch) -> None:
    a, z = gc._gc_start("test", gc.gc_local(2), BAND)
    audit = ref.audit_block

    def altered(state: ref.Boundary) -> ref.Receipt:
        out = audit(state)
        values = list(out.energies)
        values[4] += 1
        return replace(out, energies=tuple(values))

    monkeypatch.setattr(ref, "audit_block", altered)
    with pytest.raises(ArithmeticError, match="energy vector"):
        gc._gc_block("test", a, z)


def test_zero_norm_and_input_domain() -> None:
    # HH is fully switched off but exactly on the outer graph halo.
    f = ref.Frame(7 * Q, (0, 0), (ZERO, (2 * Q + 1, 0, 0)), (ZERO,) * 2)
    assert f.forces() == ref.Evaluation(0, (ZERO, ZERO), ())
    assert f.step().p == f.p
    with pytest.raises(ValueError):
        ref.barrier(True, Q)
    with pytest.raises(ValueError):
        ref.radial(0, -1)
    for box in (7 * Q - 2, 7 * Q + 1, 2**63):
        with pytest.raises(ValueError):
            replace(f, box=box)
    bad: Any
    for bad in ((ZERO,), (ZERO, (0, 0)), (ZERO, (False, 0, 0)), (ZERO, (f.box, 0, 0))):
        with pytest.raises(ValueError):
            replace(f, x=bad)
    with pytest.raises(ValueError):
        replace(f, p=(ZERO, (2**63, 0, 0)))


def test_foreign_types_and_clock() -> None:
    f = ref.Frame(7 * Q, (0,), (ZERO,), (ZERO,))
    a = ref.genesis(f, 0)
    foreign: Any = prod.Frame(f.box, f.species, f.x, f.p)
    live: Any = prod.ZELDOVICH_SADDLE.genesis(foreign, 0)
    receipt: Any = prod.ZELDOVICH_SADDLE.audit_block(live)
    with pytest.raises(ValueError):
        ref.genesis(foreign, 0)
    with pytest.raises(ValueError):
        ref.audit_block(live)
    with pytest.raises(ValueError):
        ref.verify(a, receipt)
    bad_band: Any = 0
    with pytest.raises(ValueError):
        replace(a, band=bad_band)
    for entry in (ref.genesis, ref.start):
        with pytest.raises(ValueError):
            entry(f.step(), 0)
    with pytest.raises(ValueError):
        ref.undo(ref.Receipt(a, a.root(), (0,) * 9))


def test_momentum_guard_is_independent_of_energy(monkeypatch: pytest.MonkeyPatch) -> None:
    # Inject one spurious kick unit. Energy remains well within the band.
    f = ref.Frame(7 * Q, (0,), (ZERO,), (ZERO,))
    state = ref.genesis(f, BAND)
    monkeypatch.setattr(ref, "forces", lambda _: ref.Evaluation(0, ((1, 0, 0),), ()))
    assert abs(f.step().energy()) < BAND
    with pytest.raises(ValueError, match="momentum"):
        ref.audit_block(state)
