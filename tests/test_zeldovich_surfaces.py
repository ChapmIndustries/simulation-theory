"""Native-free law 22 checks, including both incoming orders and spectator channels."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import blake2b
from math import lcm
from struct import pack
from typing import Any

import pytest

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md import zeldovich_surfaces as z

Q, BOX = b.Q, 70 * b.Q
LAW = md.ZELDOVICH_SURFACES
NOO, ONN = air.NOO, air.ONN
OON, NNO = NOO[::-1], ONN[::-1]
PAIRS = ((NOO, 2), (NOO, 4), (NOO, 6), (OON, 2), (OON, 4), (OON, 0),
         (ONN, 3), (ONN, 0), (NNO, 3), (NNO, 0))


def chain(sp: air.Species, r: int = 13 * Q // 8, s: int = 5 * Q // 4) -> air.Frame:
    return air.Frame(BOX, sp, (((-r) % BOX, 0, 0), b.ZERO, (s, 0, 0)), (b.ZERO,) * 3)


def marked(f: air.Frame, sheet: int, t: int = 2500, first: int = 0) -> z.Frame:
    nonce = next(i for i in range(first, first + 4096) if z.draw(f.species, t, i) == sheet)
    out = z.prepare(f, t, nonce)
    assert (out.nonce, out.temperature, out.sheet) == (nonce, t, sheet)
    assert (out.species, out.box, out.x, out.p, out.tick) == (f.species, f.box, f.x, f.p, f.tick)
    return out


def bare(f: z.Frame) -> air.Frame:
    return air.Frame(f.box, f.species, f.x, f.p, f.tick)


def extra(f: z.Frame) -> int:
    return f.forces().potential - bare(f).forces().potential


@pytest.mark.parametrize("t", [0, 2000, 2500, 3000])
def test_exact_populations_and_rejection_boundaries(t: int) -> None:
    # Q(0) here denotes the convention with unresolved fine structure.
    qo, qno = Fraction(9), Fraction(4)
    if t:
        with localcontext() as ctx:
            ctx.prec = 60
            o = 5 + 3 * (Decimal("-227.8") / t).exp() + (Decimal("-326.6") / t).exp()
            no = 2 + 2 * (Decimal("-177.1") / t).exp()
            qo = Fraction(round(o * 10**12), 10**12)
            qno = Fraction(round(no * 10**12), 10**12)
    for sp, q, active, closed in (
        (NOO, Fraction(12), (2, 4), 6), (OON, qo * qno, (2, 4), 0),
        (ONN, qo, (3,), 0), (NNO, 4 * qno, (3,), 0),
    ):
        prob = z.probabilities(sp, t)
        expected = {g: g / q for g in active}
        expected[closed] = 1 - sum(expected.values(), Fraction())
        assert prob == expected and all(type(x) is Fraction for x in prob.values())
        for g in active:
            assert prob[g] * q == g
        n = lcm(*(v.denominator for v in expected.values()))
        limit = 2**128 - 2**128 % n
        start = 0
        for g, p in expected.items():
            stop = start + int(p * n)
            for w in (start, stop - 1, limit - n + start, limit - n + stop - 1):
                assert z.label(sp, t, w) == g
            start = stop
        assert start == n
        if limit < 2**128:
            assert z.label(sp, t, limit) is None
            assert z.label(sp, t, 2**128 - 1) is None


@pytest.mark.parametrize("sheet,kcal", [(2, "8.07"), (4, "15.01")])
def test_calibrated_linear_cut_and_vanishing_switches(sheet: int, kcal: str) -> None:
    # The quoted TS1 energy includes the base excess, measured relative to isolated O2.
    s = 2 * round(Fraction("1.20752") * Q / 2)
    f = marked(chain(NOO, 7 * Q // 4, s), sheet)
    ground = chain(NOO, 3 * Q, s).forces().potential
    target = Fraction(kcal) * 4184 / (Fraction("6.02214076e23") * Fraction("1.602176634e-19"))
    assert (f.forces().potential - ground) / b.U == pytest.approx(float(target), abs=5e-11)
    assert f.forces().kick == bare(f).forces().kick
    for r, d in ((3 * Q // 2, s), (2 * Q, s), (3 * Q, s), (13 * Q // 8, 2 * Q)):
        off = replace(f, x=chain(NOO, r, d).x)
        assert off.forces() == bare(off).forces()
    # Half-height O-O taper, NO at u = -1/2.
    cut = replace(f, x=chain(NOO, 13 * Q // 8, 7 * Q // 4).x)
    assert extra(cut) / b.U == pytest.approx(extra(f) / b.U * 27 / 128, abs=3e-12)


@pytest.mark.parametrize("sheet", [2, 4])
def test_cartesian_force_and_both_entrances(sheet: int) -> None:
    for r, s in ((13 * Q // 8, 7 * Q // 4), (15 * Q // 8, 13 * Q // 8), (13 * Q // 8, 15 * Q // 8)):
        forward = marked(chain(NOO, r, s), sheet)
        reverse = marked(replace(bare(forward), species=OON, x=forward.x[::-1]), sheet)
        snap = forward.forces()
        assert reverse.forces().kick == snap.kick[::-1]
        assert reverse.forces().potential == snap.potential
        assert snap.bonds == bare(forward).forces().bonds
        assert all(sum(v[k] for v in snap.kick) == 0 for k in range(3))
        h = 1 << 16
        for i, (coord, _, _) in enumerate(forward.x):
            values: list[int] = []
            for dx in (-h, h):
                points = list(forward.x)
                points[i] = ((coord + dx) % BOX, 0, 0)
                values.append(extra(replace(forward, x=tuple(points))))
            force = (values[0] - values[1]) * Q / (2 * h * b.U)
            kick = snap.kick[i][0] - bare(forward).forces().kick[i][0]
            assert kick / 2**28 == pytest.approx(force, abs=2e-6)
    # Two equal 5-12-13 arms about the seam, with each oxygen eligible as center.
    x = ((0, 0, 3 * Q // 2), (0, 5 * Q // 8, 0), (0, BOX - 5 * Q // 8, 0))
    two = marked(replace(chain(NOO), x=x), sheet)
    one = marked(chain(NOO), sheet)
    assert extra(two) == 2 * extra(one) > 0
    swapped = replace(two, x=(x[0], x[2], x[1]))
    a, d = two.forces(), swapped.forces()
    assert d.potential == a.potential and d.kick == (a.kick[0], a.kick[2], a.kick[1])


@pytest.mark.parametrize("sp,sheet", [(NOO, 6), (OON, 0), (ONN, 0), (NNO, 0)])
def test_closed_repulsion_and_no_rebinding(sp: air.Species, sheet: int) -> None:
    target = chain(sp, 3 * Q).forces()
    f = marked(chain(sp), sheet)
    pair = air.KINDS[sp[0]][sp[1]]
    rep, _, slope, _ = air.radial(pair, 13 * Q // 8)
    snap = f.forces()
    assert snap.potential == target.potential + (rep << 19) > target.potential
    assert snap.kick[0] == (b.nearest(slope, 1 << 12), 0, 0)
    assert snap.kick[0][0] < 0 and snap.kick[2] == target.kick[2]
    assert snap.bonds == target.bonds == ((1, 2),)
    # The incoming site can approach either end and cannot bind, even below the inner radius.
    x = ((BOX - Q, 0, 0), (5 * Q // 4, 0, 0), b.ZERO)
    opposite = replace(f, x=x).forces()
    assert opposite.bonds == ((1, 2),) and opposite.kick[0][0] < 0
    both = replace(f, x=((0, Q, 0), b.ZERO, (Q, 0, 0))).forces()
    assert both.bonds == ((1, 2),) and both.kick[0][1] > 0
    assert all(sum(v[k] for v in both.kick) == 0 for k in range(3))


@pytest.mark.parametrize("sp,sheet", PAIRS)
def test_locality_and_remapped_indices(sp: air.Species, sheet: int, monkeypatch: pytest.MonkeyPatch) -> None:
    f = marked(chain(sp), sheet)
    assert LAW.forces(f).potential == LAW.potential(sp, b.neighbours(BOX, f.x), sheet=sheet)
    if sheet == 3:
        assert f.forces() == bare(f).forces()
    distant = replace(f, x=((35 * Q, 0, 0), *f.x[1:]), tick=1)
    with pytest.raises(ValueError):
        z.prepare(replace(bare(distant), tick=0), f.temperature, f.nonce)
    # The target's local indices change to 0,1 as the incoming atom leaves the halo.
    expected = bare(distant).forces()
    neighbours = b.neighbours
    sizes: list[int] = []

    def track(box: int, positions: tuple[b.Vector, ...], cutoff: int = 2 * Q + 1) -> dict[b.Edge, b.Vector]:
        sizes.append(len(positions))
        return neighbours(box, positions, cutoff)

    monkeypatch.setattr(b, "neighbours", track)
    assert distant.forces() == expected
    assert sizes and max(sizes) <= 2


@pytest.mark.parametrize("sp,sheet", PAIRS)
def test_mark_survives_flip_block_and_replay(sp: air.Species, sheet: int) -> None:
    f = marked(replace(chain(sp), p=((2**36, -7, 55), (-6, -21, 19), (7, 19, -33))), sheet)
    flip = f.flip()
    assert flip == replace(f, p=tuple(
        sub.vector(*(-v - 2 * w for v, w in zip(p, j, strict=True)))
        for p, j in zip(f.p, f.forces().kick, strict=True)
    ))
    assert flip.flip() == f and flip.energy() == f.energy()
    assert f.step().undo() == f
    assert f.step().flip().step().flip() == replace(f, tick=2)
    band = Fraction(1, 100)
    state = LAW.genesis(f, band)
    coarse = LAW.start(f, band)
    assert coarse.frame == replace(f, p=tuple(
        sub.vector(*(16 * v + 7 * w for v, w in zip(p, j, strict=True)))
        for p, j in zip(f.p, f.forces().kick, strict=True)
    ))
    receipt = LAW.audit_block(state)
    assert receipt.parent == state.root() and receipt.counts == (8, 8, 8)
    assert LAW.verify(state, receipt) == LAW.apply_block(state) == receipt.state
    assert LAW.undo(receipt) == state
    for i, energy in enumerate(receipt.energies):
        if i:
            f = f.step()
        assert energy == f.energy() * LAW.DEN
        assert f.sheet == sheet and f.nonce == flip.nonce and f.temperature == flip.temperature
        assert f.momentum() == state.frame.momentum()
    assert receipt.state.frame == f


def test_domain_and_mark_binding() -> None:
    assert LAW is z.ZELDOVICH_SURFACES
    assert (LAW.ID, LAW.RULESET, LAW.DOMAIN, LAW.N) == (22, 0x434D0015, b"st-chem-v21", 8)
    # No collision yet. Changing the label has no mechanical signature at this point.
    incoming = chain(NOO, 3 * Q)
    nonce = next(i for i in range(4096) if z.draw(NOO, 2500, i) == z.draw(NOO, 3000, i) == 2)
    f = z.prepare(incoming, 2500, nonce)
    alternate = marked(incoming, 4)
    other_nonce = marked(incoming, 2, first=f.nonce + 1)
    other_temp = z.prepare(incoming, 3000, nonce)
    states = [LAW.genesis(x, Fraction(1, 100)) for x in (f, alternate, other_nonce, other_temp)]
    receipts = [LAW.audit_block(s) for s in states]
    assert len({s.reference for s in states}) == 1
    assert len({x.root() for x in (incoming, f, alternate, other_nonce, other_temp)}) == 5
    assert len({s.root() for s in states}) == len({r.root() for r in receipts}) == 4
    forged = replace(receipts[0], state=receipts[1].state)
    with pytest.raises(ValueError):
        LAW.verify(states[0], forged)
    with pytest.raises(ValueError):
        LAW.undo(forged)
    with pytest.raises(ValueError):
        LAW.audit_block(LAW.genesis(f, 0))


def test_reject_incompatible_inputs() -> None:
    f = marked(chain(NOO), 2)
    with pytest.raises(ValueError):
        replace(f, sheet=4)
    forged: Any = 2.0
    with pytest.raises(ValueError):
        replace(f, sheet=forged)
    for sp in ((b.H, b.O, b.O), (air.N, b.O), (air.N, True, b.O)):
        with pytest.raises(ValueError):
            z.probabilities(sp, 2500)
        with pytest.raises(ValueError):
            LAW.potential(sp, {}, sheet=2)
    for word in (True, -1, 2**128):
        with pytest.raises(ValueError):
            z.label(NOO, 2500, word)
    for nonce in (True, -1, 2**64):
        with pytest.raises(ValueError):
            z.draw(NOO, 2500, nonce)
        with pytest.raises(ValueError):
            replace(f, nonce=nonce)
    for temp in (False, -1, 2100):
        with pytest.raises(ValueError):
            z.probabilities(NOO, temp)
        with pytest.raises(ValueError):
            replace(f, temperature=temp)
    for sheet in (True, 0, 3, 99):
        with pytest.raises(ValueError):
            LAW.potential(NOO, {}, sheet=sheet)
    with pytest.raises((TypeError, ValueError)):
        LAW.potential(NOO, {})
    with pytest.raises(ValueError):
        LAW.start(f.step(), 0)
    foreign: Any = bare(f)
    with pytest.raises(ValueError):
        LAW.start(foreign, 0)
    with pytest.raises(ValueError):
        LAW.genesis(foreign, 0)
    with pytest.raises(ValueError):
        LAW.forces(foreign)
    with pytest.raises(ValueError):
        z.prepare(replace(foreign, tick=1), 2500, f.nonce)
    with pytest.raises(ValueError):
        z.prepare(f, 2500, f.nonce)


def test_rejection_uses_next_local_word(monkeypatch: pytest.MonkeyPatch) -> None:
    # Force the exceptional residual tail on the first attempt only.
    seen: list[bytes] = []

    class Stub:
        def digest(self) -> bytes:
            return b"\xff" * 16 if len(seen) == 1 else bytes(16)

    def hash_word(data: bytes, *, digest_size: int, person: bytes) -> Stub:
        assert digest_size == 16 and person == b"st-rm34-sheet"
        seen.append(data)
        return Stub()

    z._draw.cache_clear()
    try:
        monkeypatch.setattr(z, "blake2b", hash_word)
        assert z.draw(NOO, 2500, 91) == 2
        assert len(seen) == 2 and seen[0][:-8] == seen[1][:-8]
        assert [int.from_bytes(w[-8:], "little") for w in seen] == [0, 1]
    finally:
        z._draw.cache_clear()


def test_closed_coincidence_has_zero_radial_impulse() -> None:
    f = marked(chain(NOO, 0, 3 * Q), 6)
    assert f.forces().kick == (b.ZERO,) * 3
    assert f.forces().potential == air.radial(4, 0)[0] << 19


def test_hb_exact_counters_and_partitions() -> None:
    # NOO has period six. Last complete cycle and first residual word.
    cap = 2**128 - 4
    assert tuple(z.label(NOO, 3000, w) for w in range(cap - 6, cap + 1)) == (2, 4, 4, 6, 6, 6, None)
    o, no = Fraction(8616258095683, 10**12), Fraction(3863221875907, 10**12)
    assert z.probabilities(ONN, 2500)[3] == 3 / o
    assert z.probabilities(NNO, 2500)[3] == 3 / (4 * no)
    assert z.probabilities(OON, 2500)[0] == 1 - 6 / (o * no)
    # Independent byte construction and residue lookup, including the largest u64.
    for nonce in range(2**64 - 32, 2**64):
        data = pack("<3BHQQ", *NOO, 3000, nonce, 0)
        word = int.from_bytes(blake2b(data, digest_size=16, person=b"st-rm34-sheet").digest(), "little")
        assert word < cap
        assert z.draw(NOO, 3000, nonce) == (2, 4, 4, 6, 6, 6)[word % 6]


def test_hb_seam_distance_and_mark_bytes() -> None:
    # The first arm reaches exactly 7 Å across the seam. One transverse Q32
    # unit on either arm violates the *squared* bound but not the floored one.
    x = (b.ZERO, (BOX - 7 * Q, 0, 0), (0, 7 * Q, 0))
    launch = air.Frame(BOX, NOO, x, ((-17, 18, -19),) * 3)
    f = z.prepare(launch, 2000, 0x0123456789ABCDEF)
    for k in (1, 2):
        points = list(x)
        points[k] = (*x[k][:2], 1)
        with pytest.raises(ValueError):
            z.prepare(replace(launch, x=tuple(points)), 2000, f.nonce)
    with pytest.raises(ValueError):
        replace(f, sheet=4 if f.sheet != 4 else 2)
    with pytest.raises(ValueError):
        z.prepare(replace(launch, tick=1), 2000, f.nonce)
    domain = b"st-chem-v21"
    for g in (f, f.step()):
        flat = [c for row in (*g.x, *g.p) for c in row]
        payload = pack("<5Q3B18q", 0x434D0015, 22, BOX, g.tick, 3, *NOO, *flat)
        inner = blake2b(payload, digest_size=32, person=domain).digest()
        mark = pack("<QHB", 0x0123456789ABCDEF, 2000, f.sheet)
        assert g.root() == blake2b(b"encounter" + inner + mark, digest_size=32, person=domain).hexdigest()


@pytest.mark.parametrize("sp,sheet", [(NOO, 6), (OON, 0), (NNO, 0), (ONN, 0)])
def test_hb_closed_triangle(sp: air.Species, sheet: int) -> None:
    # Two 3:4:5 repulsive arms meet at the incoming site. The original pair
    # straddles a cell seam. Each endpoint must retain its own projected kick.
    x = (b.ZERO, (3 * Q // 4, Q, 0), (BOX - 3 * Q // 4, Q, 0))
    f = marked(replace(chain(sp), x=x), sheet)
    pair = air.Frame(BOX, sp[1:], x[1:], (b.ZERO,) * 2).forces()
    want = pair.potential
    recoil: list[b.Vector] = []
    for j, sign in ((1, 1), (2, -1)):
        rep, _, slope, _ = air.radial(air.KINDS[sp[0]][sp[j]], 5 * Q // 4)
        want += rep << 19
        recoil.append((round(Fraction(sign * 3 * slope, 5 * 4096)), round(Fraction(4 * slope, 5 * 4096)), 0))
    a, c = recoil
    snap = f.forces()
    assert snap.potential == LAW.potential(sp, b.neighbours(BOX, x), sheet=sheet) == want
    assert snap.bonds == tuple((i + 1, j + 1) for i, j in pair.bonds)
    assert snap.kick == ((a[0] + c[0], a[1] + c[1], 0), *b.plus(pair.kick, tuple(recoil), -1))


@pytest.mark.parametrize("sheet,kcal", [(2, "8.07"), (4, "15.01")])
def test_hb_quantized_amplitude(sheet: int, kcal: str) -> None:
    # Law 15 supplies only the uncorrected energy. Verify single Q40 units.
    s = 2 * round(Fraction("1.20752") * Q / 2)
    line = chain(NOO, 7 * Q // 4, s)
    bare_delta = line.forces().potential - chain(NOO, 3 * Q, s).forces().potential
    target = Fraction(kcal) * 4184 / (Fraction("6.02214076e23") * Fraction("1.602176634e-19"))
    h = round((target - Fraction(bare_delta, b.U)) * air.F)
    assert z.height(sheet) == h
    assert extra(marked(line, sheet)) == h << 19
    assert LAW.potential(NOO, b.neighbours(BOX, line.x), sheet=sheet) == line.forces().potential + (h << 19)


@pytest.mark.parametrize("sheet", [2, 4, 6])
def test_hb_kick_then_tied_drift(sheet: int) -> None:
    # Construct p so p+2J gives half-unit ties in all three axes. The
    # transverse motion wraps across zero, so inverse drift must wrap too.
    first = marked(chain(NOO), sheet)
    kick = first.forces().kick
    after = tuple((64 * air.MASS[s], -192 * air.MASS[s], 320 * air.MASS[s]) for s in NOO)
    f = replace(first, p=b.plus(after, sub.scale(kick, 2), -1))
    want_x = tuple((x, BOX - 2, 2) for x, _, _ in f.x)
    end = replace(f, p=after, x=want_x, tick=1)
    assert f.step() == end
    assert end.undo() == f
    assert f.flip() == replace(f, p=sub.scale(after, -1))
    assert LAW.start(f, 0).frame == replace(f, p=b.plus(sub.scale(f.p, 16), sub.scale(kick, 7)))
