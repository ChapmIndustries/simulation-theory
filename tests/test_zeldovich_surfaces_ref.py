"""HB. Native-free law 22 examples, independent arithmetic and driver controls."""

from __future__ import annotations

import csv
import subprocess
import sys
from dataclasses import replace
from fractions import Fraction
from hashlib import blake2b
from itertools import product
from math import isqrt, lcm
from pathlib import Path
from struct import pack
from typing import Any

import pytest

from experiments import zeldovich as hb
from impl import zeldovich_surfaces_ref as ref
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md import zeldovich_saddle as saddle
from simtheory.contracts.reactive_md import zeldovich_surfaces as prod

Q, F, BOX = 2**32, 2**40, 70 * 2**32
ZERO = (0, 0, 0)
BAND = Fraction(1, 10)
LAW = ref.ZELDOVICH_SURFACES
LIVE = prod.ZELDOVICH_SURFACES


def test_standalone_free_flight() -> None:
    program = """
import runpy, sys
m = runpy.run_path(sys.argv[1])
q = 1 << 32
raw = m["Launch"](70*q, (1,2,2), ((0,0,0), (3*q,0,0), (6*q,0,0)), ((0,0,0),)*3)
law = m["ZELDOVICH_SURFACES"]
a = law.genesis(m["prepare"](raw, 0, 0), 0)
assert law.undo(law.audit_block(a)) == a
assert not any(x.split(".")[0] in ("simtheory","impl","experiments") for x in sys.modules)
"""
    subprocess.run([sys.executable, "-I", "-S", "-B", "-c", program, str(Path(ref.__file__).resolve())], check=True)


def test_free_flight_bytes_and_seven_angstrom_limit() -> None:
    raw = ref.Launch(BOX, air.ONN, (ZERO, (3*Q, 0, 0), (6*Q, 0, 0)), (ZERO,) * 3)
    f = ref.prepare(raw, 0, 0)
    assert LAW.forces(f) == ref.Evaluation(0, (ZERO,) * 3, ())
    state = LAW.genesis(f, 0)
    out = LAW.audit_block(state)
    assert state.reference == 0 and out.counts == (8,) * 3 and out.energies == (0,) * 9
    assert out.state.height == 1 and out.state.frame == replace(f, tick=8)
    sheet = int.from_bytes(blake2b(bytes(air.ONN) + bytes(18), digest_size=16,
                                   person=b"st-rm34-sheet").digest(), "little")
    assert sheet < 2**128 - 1
    assert f.sheet == (3 if sheet % 3 == 0 else 0)

    def digest(data: bytes) -> bytes:
        return blake2b(data, digest_size=32, person=b"st-chem-v21").digest()

    def handle(tick: int) -> bytes:
        header = pack("<5Q", 0x434D0015, 22, BOX, tick, 3) + bytes(air.ONN)
        inner = digest(header + pack("<9q", 0, 0, 0, 3*Q, 0, 0, 6*Q, 0, 0) + bytes(72))
        marked = digest(b"encounter" + inner + bytes(10) + bytes([f.sheet]))
        return digest(b"state" + marked + bytes(18) + pack("<BQB", 0, 1, 1))

    assert state.root() == handle(0).hex() and out.state.root() == handle(8).hex()
    assert out.root() == digest(b"receipt" + handle(0) + handle(8) + bytes([8])*3 + bytes(81)).hex()
    at = replace(raw, x=(*raw.x[:2], (7*Q, 0, 0)))
    assert ref.prepare(at, 0, 0).sheet == f.sheet
    with pytest.raises(ValueError):
        ref.prepare(replace(at, x=(*at.x[:2], (7*Q, 1, 0))), 0, 0)
    with pytest.raises(ValueError):
        ref.prepare(replace(at, x=(*at.x[:2], (7*Q+1, 0, 0))), 0, 0)


def test_bins_exact_endpoints_and_rejection() -> None:
    assert [ref.label(air.NOO, 0, w) for w in range(6)] == [2, 4, 4, 6, 6, 6]
    assert [ref.label(air.NOO[::-1], 0, w) for w in range(18)] == [2, 4, 4] + [0]*15
    for sp, tag in product((air.NOO, air.NOO[::-1], air.ONN, air.ONN[::-1]), (0, 2000, 2500, 3000)):
        weights = ref.probabilities(sp, tag)
        assert list(weights.items()) == list(prod.probabilities(sp, tag).items())
        n = lcm(*(v.denominator for v in weights.values()))
        end = 2**128 - 2**128 % n
        k = 0
        for sheet, weight in weights.items():
            stop = k + int(weight * n)
            for word in (k, stop-1, end-n+k, end-n+stop-1):
                assert ref.label(sp, tag, word) == prod.label(sp, tag, word) == sheet
            k = stop
        assert k == n
        if end < 2**128:
            assert ref.label(sp, tag, end) is prod.label(sp, tag, end) is None
        for address in (0, 1, 2**64 - 1):
            assert ref.draw(sp, tag, address) == prod.draw(sp, tag, address)
    for invalid in (True, -1, 2**64):
        with pytest.raises(ValueError):
            ref.draw(air.NOO, 0, invalid)
    with pytest.raises(ValueError):
        ref.draw((2, True, 1), 0, 1)


@pytest.mark.parametrize("sheet", [2, 4])
def test_one_path_and_fold(sheet: int) -> None:
    height = ref.height(sheet)
    assert height == prod.height(sheet) > 0
    for s, v, slope in (
        (5*Q//4, height, 0),
        (7*Q//4, round(Fraction(height, 2)), round(Fraction(-15*height, 4))),
    ):
        r = 7*Q//4
        assert ref.barrier(r, s, height) == (v, 0, slope)
        x = ((BOX-r, 0, 0), ZERO, (s, 0, 0))
        raw = air.Frame(BOX, air.NOO, x, (ZERO,)*3)
        nonce = next(n for n in range(4096) if ref.draw(air.NOO, 0, n) == sheet)
        a, z = hb._hb_start("one path", raw, 0, nonce, sheet, BAND)
        assert z.frame.forces().potential == raw.forces().potential + (v << 19)
        assert LAW.potential(raw.species, b.neighbours(BOX, x), sheet=sheet) == a.frame.forces().potential
    keys = [k*Q//4 + d for k in (6, 7, 8) for d in (-1024, -1, 0, 1, 1024)]
    for r, s in product(keys, repeat=2):
        assert ref.barrier(r, s, height) == saddle._barrier(r, s, height)


def test_radial_knots_and_neighbors() -> None:
    for kind, k, delta in product((2, 4, 5), range(401), (-1, 0, 1)):
        r = k * Q // 200 + delta
        if r >= 0:
            assert ref._radial(kind, r) == air.radial(kind, r)


def test_panel_coverage() -> None:
    radii: dict[int, set[int]] = {2: set(), 3: set()}
    unique: set[tuple[b.Vector, ...]] = set()
    cases = 0
    for i in range(384):
        raw, tag, labels = hb.hb_local(i)
        unique.add(raw.x)
        assert tuple(ref.probabilities(raw.species, tag)) == labels
        cases += len(labels)
        kind = i % 6
        if kind in radii:
            x = raw.x if raw.species == air.NOO else raw.x[::-1]
            u, v = x[kind-2], x[kind-1]
            h = raw.box // 2
            radii[kind].add(isqrt(sum(((a-c+h) % raw.box-h)**2 for a, c in zip(u, v, strict=True))))
    assert len(unique) == 384 and cases == 1088
    edges = {k*Q//4 + d for k in (6, 7, 8) for d in (-1024, -1, 0, 1, 1024)}
    assert radii[2] == radii[3] == edges


@pytest.mark.parametrize("index", [0, 1, 2, 3, 4, 5, 26, 29])
def test_switch_replay_and_coarse_entry(index: int) -> None:
    raw, tag, labels = hb.hb_local(index)
    roots: set[str] = set()
    for k, sheet in enumerate(labels):
        nonce = next(n for n in range(4096) if ref.draw(raw.species, tag, n) == sheet)
        a, z = hb._hb_start("switch", raw, tag, nonce, sheet, BAND)
        roots.add(z.root())
        with pytest.raises(ValueError):
            replace(z.frame, sheet=labels[k-1])
        assert z.frame.step().undo() == z.frame and z.frame.flip().flip() == z.frame
        assert z.frame.flip().energy() == z.frame.energy()
        hb._gc_state("coarse", LIVE.start(a.frame, BAND), LAW.start(z.frame, BAND))
        pair = hb._gc_block("forward", a, z)
        assert pair is not None
        receipt = pair[1]
        assert LAW.undo(receipt) == z
        assert LAW.apply_block(z) == LAW.verify(z, receipt) == receipt.state
        with pytest.raises(ValueError):
            LAW.verify(z, replace(receipt, parent="0"*64))
        forged = replace(receipt, energies=(*receipt.energies[:-1], receipt.energies[-1]+1))
        with pytest.raises(ValueError):
            LAW.undo(forged)
    assert len(roots) == len(labels)


def test_isolated_target_and_coincidence() -> None:
    for sp in (air.NOO, air.ONN, air.NOO[::-1], air.ONN[::-1]):
        for sheet in ref.probabilities(sp, 2500):
            nonce = next(n for n in range(4096) if ref.draw(sp, 2500, n) == sheet)
            for point in ((BOX//2, 0, 0), ZERO, (2*Q+1, 0, 0)):
                x = (point, ZERO, (BOX-Q, 0, 0))
                frame = ref.Frame(BOX, sp, x, (ZERO,)*3, 8, sheet=sheet, nonce=nonce, temperature=2500)
                edges = b.neighbours(BOX, x)
                evaluation = frame.forces()
                assert evaluation.potential == LAW.potential(sp, edges, sheet=sheet) == LIVE.potential(
                    sp, edges, sheet=sheet)
                assert all(sum(axis) == 0 for axis in zip(*evaluation.kick, strict=True))
                if point[0] == BOX//2:
                    bare = air.Frame(BOX, sp, x, frame.p).forces()
                    assert (evaluation.kick, evaluation.bonds) == (bare.kick, bare.bonds)


def test_driver_detects_interior_change(monkeypatch: pytest.MonkeyPatch) -> None:
    raw, tag, _ = hb.hb_local(0)
    a, z = hb._hb_start("fault", raw, tag, 0, ref.draw(raw.species, tag, 0), BAND)
    original = LAW.audit_block

    def perturbed(state: ref.Boundary) -> ref.Receipt:
        out = original(state)
        samples = list(out.energies)
        samples[4] += 1
        return replace(out, energies=tuple(samples))

    monkeypatch.setattr(type(LAW), "audit_block", staticmethod(perturbed))
    with pytest.raises(ArithmeticError, match="energy vector"):
        hb._gc_block("fault", a, z)


def test_policy_exactness_and_disputed_admission() -> None:
    x = (ZERO, (3*Q, 0, 0), (6*Q, 0, 0))
    raw = air.Frame(BOX, air.ONN, x, (ZERO,)*3)
    band = Fraction(1, ref.DEN)
    a, z = hb._hb_start("policy", raw, 0, 0, ref.draw(air.ONN, 0, 0), band)
    parent, peer = LIVE.apply_block(a), LAW.apply_block(z)
    assert hb._gc_block("tie", replace(parent, reference=1), replace(peer, reference=1)) is not None
    excessive = replace(peer, reference=2)
    assert hb._gc_block("over", replace(parent, reference=2), excessive, local=True) is None
    with pytest.raises(ArithmeticError, match="accepted"):
        hb._gc_block("one-sided", parent, excessive, local=True)
    with pytest.raises(ValueError):
        LAW.audit_block(replace(z, reference=1))
    with pytest.raises(ValueError):
        LAW.start(z.frame.step(), 0)


def test_archive_binding_without_integrating() -> None:
    archive = Path(f"{hb.RM34}_mirror.tsv")
    hb.require(archive, hb.HB_MIRROR)
    with archive.open(encoding="ascii", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    assert len(rows) == 64
    for row in rows:
        c, i = int(row["case"]), int(row["index"])
        launch = hb.surface_launch(c, i, True)[0]
        assert (launch.sheet, launch.nonce) == (int(row["sheet"]), int(row["nonce"]))
        raw = ref.Launch(launch.box, launch.species, launch.x, launch.p)
        z = LAW.genesis(ref.prepare(raw, 2500, launch.nonce), Fraction(1, 100))
        assert z.root() == row["start_root"] == row["return_root"]
    with pytest.raises(ArithmeticError, match="archive"):
        hb._hb_mirror({**rows[0], "nonce": "-1"})


@pytest.mark.parametrize("sheet", [2, 4, 6])
def test_unequal_halos_for_two_ends_of_one_edge(sheet: int) -> None:
    # Cells 0, 1 and 2. Only cell 1 can see both other sites.
    # Its extra site must not change the pair impulse or duplicate the energy.
    x = ((13*Q//2, 0, 0), (15*Q//2, 0, 0), (15*Q, 0, 0))
    nonce = next(i for i in range(4096) if ref.draw(air.NOO, 0, i) == sheet)
    f = ref.Frame(BOX, air.NOO, x, (ZERO,)*3, 8, sheet=sheet, nonce=nonce, temperature=0)
    alt = replace(f, x=(*x[:2], (BOX//2, 0, 0)))
    snap = f.forces()
    assert snap == alt.forces() and snap.kick[2] == ZERO
    assert snap.kick[0] != ZERO and snap.kick[0] == tuple(-x for x in snap.kick[1])
    assert snap.potential == LIVE.potential(air.NOO, b.neighbours(BOX, f.x), sheet=sheet)


def test_rejected_word_does_not_change_address(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[bytes] = []

    class Word:
        def digest(self) -> bytes:
            return bytes([255])*16 if len(seen) == 1 else (3).to_bytes(16, "little")

    def draw_word(data: bytes, *, digest_size: int, person: bytes) -> Word:
        assert digest_size == 16 and person == b"st-rm34-sheet"
        seen.append(data)
        return Word()

    ref._draw.cache_clear()
    try:
        monkeypatch.setattr(ref, "blake2b", draw_word)
        assert ref.draw(air.NOO[::-1], 0, 19) == 0
        assert seen == [pack("<3BHQQ", 1, 1, 2, 0, 19, k) for k in (0, 1)]
    finally:
        ref._draw.cache_clear()


def test_exact_types_and_drift_limit() -> None:
    raw = ref.Launch(BOX, air.ONN, (ZERO, (3*Q, 0, 0), (6*Q, 0, 0)), (ZERO,)*3)
    f = ref.prepare(raw, 0, 0)
    scale = 128 * 16383
    at = replace(f, p=((scale*Q, 0, 0), ZERO, ZERO))
    assert at.step().x[0] == (Q, 0, 0)
    with pytest.raises(ValueError):
        replace(at, p=((scale*Q, scale, 0), ZERO, ZERO)).step()
    with pytest.raises(ValueError):
        replace(f, p=((2**63, 0, 0), ZERO, ZERO))
    with pytest.raises(ValueError):
        replace(f, tick=2**64 - 1).step()
    with pytest.raises(ValueError):
        LAW.potential(air.ONN, {})
    rounded: Any = 0.0
    with pytest.raises(ValueError):
        LAW.genesis(f, rounded)
