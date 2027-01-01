"""Native-free laws 24 and 25 differential, ledger and frozen sampling checks."""

from __future__ import annotations

import math
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256

import pytest

from experiments import mixed_box as run
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import mixed, nitrogen as air, zeldovich_surfaces as z

Q = b.Q
SIDE = 18 * Q
LAW = md.SCREENED_OXIDATION
FLUX = md.ACTIVATED_OXIDATION
SP = (1, 3, 1, 1)
X = tuple[int, int, int]


def line(r: int = 9 * Q // 4, s: int = 5 * Q // 4, t: int = 5 * Q // 4) -> tuple[X, ...]:
    return ((SIDE - s, 0, 0), b.ZERO, (r, 0, 0), (r + t, 0, 0))


def extra(x: tuple[X, ...], sp: tuple[int, ...] = SP) -> tuple[int, tuple[X, ...]]:
    edges = mixed.neighbours(SIDE, x)
    left = LAW.evaluate(sp, edges)
    right = md.MIXED_CHEMISTRY.evaluate(sp, edges)
    assert left.bonds == right.bonds
    assert LAW.potential(sp, edges) == left.potential
    assert LAW.evaluate(sp, dict(reversed(list(edges.items())))) == left
    assert sum(a for a, _, _ in left.kick) == sum(a for _, a, _ in left.kick) == sum(a for _, _, a in left.kick) == 0
    return left.potential - right.potential, b.plus(left.kick, right.kick, -1)


def test_peak_tapers_and_closed_support() -> None:
    h = b.nearest(2068 * (1 << 40), 1000)
    assert extra(line()) == (h << 19, (b.ZERO,) * 4)
    for x in (line(2 * Q), line(5 * Q // 2), line(s=2 * Q), line(t=2 * Q), line(t=3 * Q)):
        assert extra(x) == (0, (b.ZERO,) * 4)
    assert extra(line(t=7 * Q // 4))[0] == b.nearest(h, 2) << 19
    assert extra(line(s=7 * Q // 4, t=7 * Q // 4))[0] == b.nearest(b.nearest(h, 2), 2) << 19
    assert extra(line(17 * Q // 8))[0] == b.nearest(27 * h, 64) << 19
    # Reflect through the seam and permute endpoints.
    x = line(17 * Q // 8, 7 * Q // 4, 7 * Q // 4)
    value, kick = extra(x)
    order = (3, 2, 0, 1)
    assert extra(tuple(x[j] for j in order), tuple(SP[j] for j in order)) == (value, tuple(kick[j] for j in order))
    # Two equally strong outward oxygen arms both contribute.
    z = (*x, (x[2][0], 7 * Q // 4, 0))
    assert extra(z, (*SP, 1))[0] == 2 * value


def test_product_rule_all_three_edges_and_kick_signs() -> None:
    x = line(17 * Q // 8, 7 * Q // 4, 7 * Q // 4)
    x = (x[0], x[1], x[2], (x[2][0], 7 * Q // 4, 0))
    _, pulse = extra(x)
    step = Q // (1 << 16)
    for j in range(4):
        for k in range(3):

            def value(delta: int, i: int = j, axis: int = k) -> int:
                moved = list(x)
                u, v, w = ((v + delta * (h == axis)) % SIDE for h, v in enumerate(x[i]))
                moved[i] = (u, v, w)
                return extra(tuple(moved))[0]

            slope = (value(step) - value(-step)) * Q / (2 * step * b.U)
            assert -pulse[j][k] / (1 << 28) == pytest.approx(slope, abs=5e-6)
    assert pulse[0][0] and pulse[1][0] and pulse[2][0] and pulse[3][1]


def test_distinct_sites_and_inactive_channels() -> None:
    # A folded triangle cannot count the spectator again as the donor.
    x = ((Q, 0, 0), b.ZERO, (9 * Q // 4, 0, 0))
    assert extra(x, (1, 3, 1)) == (0, (b.ZERO,) * 3)
    assert extra(line(), (1, 3, 1, 0)) == (0, (b.ZERO,) * 4)
    x2 = (*line(), (9 * Q, 9 * Q, 9 * Q))
    assert extra(x2, (*SP, 2))[0] == extra(line())[0]
    for i, name in enumerate(run.CELLS):
        seed = 910031 + i
        f, b1, e1 = run.launch(name, seed)
        g, b2, e2 = run.launch(name, seed, mixed.ScreenedFrame)
        assert (b1, e1, f.x, f.p) == (b2, e2, g.x, g.p)
        assert f.momentum() == b.ZERO and f.forces() == g.forces()
        assert run.reference(name) > 0 and run.coefficient(name) > run.reference(name)


def test_screened_receipt_and_type_boundary() -> None:
    f = mixed.ScreenedFrame(SIDE, SP, line(17 * Q // 8), (b.ZERO,) * 4, seed=472, temperature=2500)
    assert f.identity == (b"st-chem-v23", 0x434D0017, 24)
    original = mixed.Frame(f.box, f.species, f.x, f.p, seed=472, temperature=2500)
    assert len({f.root(), original.root(), replace(f, seed=473).root(), replace(f, temperature=2000).root()}) == 4
    assert f.step().undo() == f
    parent = LAW.genesis(f, Fraction(1, 10))
    receipt = LAW.audit_block(parent)
    assert LAW.verify(parent, receipt) == LAW.apply_block(parent)
    assert LAW.undo(receipt) == parent
    assert receipt.ruleset == 0x434D0017 and receipt.domain == LAW.DOMAIN
    started = LAW.start(f, Fraction(1, 10)).frame
    assert isinstance(started, mixed.ScreenedFrame) and started.seed == 472 and started.temperature == 2500
    with pytest.raises(ValueError):
        md.MIXED_CHEMISTRY.start(f, Fraction(1, 10))
    with pytest.raises(ValueError):
        LAW.start(original, Fraction(1, 10))
    with pytest.raises(ValueError):
        LAW.verify(parent, replace(receipt, energies=(0,) * 9))


def test_prereg_and_paired_initial_state() -> None:
    assert (
        sha256((run.ROOT / "runs/2026-12-31_rm36b_REGISTRATION.md").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        == run.FRESH
    )
    assert (
        sha256(
            (run.ROOT / "runs/2026-12-31_rm36b_qct_REGISTRATION.md").read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest()
        == run.QCT_PIN
    )
    old = run.prepare(fresh=True)
    new = run.prepare(fresh=True, screened=True)
    assert old.x == new.x != run.prepare().x and old.forces() == new.forces()
    assert old.seed == new.seed == 362233 and old.root() != new.root()
    assert run.NEW_BATH.seed == 362232
    a = run.contact(old, old.forces(), run.NEW_BATH)[0]
    z = run.contact(new, new.forces(), run.NEW_BATH)[0]
    assert a.p == z.p and a.momentum() == z.momentum()
    assert tuple(z.species.count(i) for i in range(4)) == (67, 103, 32, 24)


def test_activated_marks_3000_and_carbon_bins(monkeypatch: pytest.MonkeyPatch) -> None:
    # At 3000 K the N preparation uses that temperature and the permanent ID.
    seed, ids = 0x98AB, (51, 77, 10)
    sp = (2, 3, 1)
    n = z.draw(air.NOO, 3000, seed + 51)
    assert n == 4 and z.draw(air.NOO, 2000, seed + 51) == 6
    assert mixed.marks(sp, seed, 3000, ids) == (n, -1, -1)
    assert mixed.BINS == 2**20 and 0 < mixed.WIDTHS[2] < mixed.BINS
    # Digest 5f1b28ca4b6f38f1, first three little-endian 20-bit fields.
    fields = (531295, 310434, 79983)
    monkeypatch.setattr(mixed, "WIDTHS", fields)
    assert mixed.sheet(seed, 77) == 0
    for bit in range(3):
        monkeypatch.setattr(mixed, "WIDTHS", tuple(w + (i == bit) for i, w in enumerate(fields)))
        assert mixed.flux_marks(sp, seed, 3000, ids) == (n, 1 << bit, -1)
    assert mixed.flux_marks(sp, seed, 3000)[1] != mixed.flux_marks(sp, seed, 3000, ids)[1]
    with pytest.raises(ValueError, match="site ids"):
        FLUX.evaluate(sp, {}, ids=(0, 0, 1))


def _increment(sp: tuple[int, ...], x: tuple[X, ...]) -> tuple[int, tuple[X, ...]]:
    edges = mixed.neighbours(SIDE, x)
    base = mixed.evaluate(sp, edges)
    ev = FLUX.evaluate(sp, edges)
    assert base.bonds == ev.bonds
    assert all(sum(v[k] for v in ev.kick) == 0 for k in range(3))
    return ev.potential - base.potential, b.plus(ev.kick, base.kick, -1)


@pytest.mark.parametrize("mask", range(8))
def test_activated_channel_peaks_and_oh_exclusion(mask: int, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(mixed, "WIDTHS", tuple(mixed.BINS if mask & (1 << i) else 0 for i in range(3)))
    assert mixed.sheet(0, 1) == mask
    closed = 6 * b.U
    kb = Fraction("0.00008617333262145")
    o2 = round(24000 * kb * 2**40) << 19 if mask & 1 else closed
    ho2 = round(9030 * kb * 2**40) << 19 if mask & 2 else closed
    atom = 0 if mask & 4 else closed
    x = line()
    assert _increment(SP[:3], x[:3]) == (atom, (b.ZERO,) * 3)
    assert _increment(SP, x) == (o2, (b.ZERO,) * 4)
    # Hydrogenation at either end of the donor switches the activation energy.
    for j in (2, 3):
        assert _increment((*SP, 0), (*x, (x[j][0], Q, 0))) == (ho2, (b.ZERO,) * 5)
    for j in (0, 2):
        # A bound H on either oxygen suppresses the bare-atom term.
        assert _increment((*SP[:3], 0), (*x[:3], (x[j][0], Q, 0))) == (0, (b.ZERO,) * 4)
    for boundary in (line(2 * Q), line(5 * Q // 2), line(s=2 * Q)):
        assert _increment(SP, boundary) == (0, (b.ZERO,) * 4)
    assert _increment(SP, line(t=17 * Q // 8)) == (atom, (b.ZERO,) * 4)
    # A folded three-site triangle cannot double-count the bound O as an O2 partner.
    folded = ((Q, 0, 0), b.ZERO, (9 * Q // 4, 0, 0))
    assert _increment(SP[:3], folded) == (atom, (b.ZERO,) * 3)


def test_activated_competing_half_tapers(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(mixed, "WIDTHS", (mixed.BINS, mixed.BINS, 0))
    x = line(t=15 * Q // 8)
    h = 7 * Q // 4 - Q // 5
    # O-O, incoming O-H and donor O-H are each halfway through the taper.
    coords = (*x, (x[2][0], h, 0), (x[3][0], SIDE - h, 0))
    o2, ho2 = mixed.PEAKS

    def half(v: int) -> int:
        return round(Fraction(v, 2))

    bare = half(half(mixed.CLOSED))
    donor = half(ho2) + half(half(half(o2 - ho2)))
    assert _increment((*SP, 0, 0), coords)[0] == (bare + donor) << 19


def test_activated_product_rule_and_id_remap(monkeypatch: pytest.MonkeyPatch) -> None:
    # Closed O, open O2 and HO2. All three tapers vary simultaneously.
    monkeypatch.setattr(mixed, "WIDTHS", (900000, 300000, 500000))
    seed = 0x98AB
    assert mixed.sheet(seed, 1) == 3 and mixed.sheet(seed, 2) == 5
    a, c, j, k = line(17 * Q // 8, 7 * Q // 4, 15 * Q // 8)
    h = 7 * Q // 4 - Q // 5
    sp = (*SP, 0, 0, 0, 1)
    x = (a, c, j, k, (a[0], h, 0), (j[0], h, 0), (k[0], SIDE - h, 0), (j[0], 0, 19 * Q // 10))
    edges = mixed.neighbours(SIDE, x)
    whole = FLUX.evaluate(sp, edges, seed=seed)
    assert FLUX.evaluate(sp, dict(reversed(list(edges.items()))), seed=seed) == whole
    order = (7, 4, 1, 5, 3, 0, 2, 6)
    local = FLUX.evaluate(
        tuple(sp[i] for i in order), mixed.neighbours(SIDE, tuple(x[i] for i in order)), seed=seed, ids=order
    )
    assert local.potential == whole.potential
    assert local.kick == tuple(whole.kick[i] for i in order)
    step = Q // 2**16
    pulse = b.plus(whole.kick, mixed.evaluate(sp, edges).kick, -1)
    assert all(any(v) for v in pulse)
    for i, v in enumerate(pulse):
        for axis in range(3):

            def energy_at(delta: int, site: int = i, coord: int = axis) -> int:
                moved = list(x)
                d, e, f = ((p + delta * (m == coord)) % SIDE for m, p in enumerate(x[site]))
                moved[site] = (d, e, f)
                graph = mixed.neighbours(SIDE, tuple(moved))
                return FLUX.potential(sp, graph, seed=seed) - mixed.evaluate(sp, graph).potential

            slope = (energy_at(step) - energy_at(-step)) * Q / (2 * step * b.U)
            assert math.isclose(-v[axis] / 2**28, slope, abs_tol=5e-6)


def test_activated_receipt_and_inverse() -> None:
    f = mixed.FluxFrame(SIDE, SP, line(17 * Q // 8), (b.ZERO,) * 4, seed=803, temperature=3000)
    old = mixed.ScreenedFrame(SIDE, SP, f.x, f.p, seed=f.seed, temperature=f.temperature)
    assert f.identity == (FLUX.DOMAIN, FLUX.RULESET, FLUX.ID) == (b"st-chem-v24", 0x434D0018, 25)
    assert f.forces() == FLUX.evaluate(SP, mixed.neighbours(SIDE, f.x), seed=803, temperature=3000)
    assert len({old.root(), f.root(), replace(f, seed=804).root(), replace(f, temperature=2500).root()}) == 4
    assert f.step().undo() == f
    parent = FLUX.start(f, Fraction(1, 10))
    assert isinstance(parent.frame, mixed.FluxFrame) and parent.frame.seed == 803 and parent.frame.temperature == 3000
    receipt = FLUX.audit_block(parent)
    assert receipt.domain == FLUX.DOMAIN and receipt.ruleset == FLUX.RULESET
    assert FLUX.verify(parent, receipt) == FLUX.apply_block(parent)
    assert FLUX.undo(receipt) == parent
    with pytest.raises(ValueError):
        LAW.verify(LAW.start(old, Fraction(1, 10)), receipt)
    with pytest.raises(ValueError):
        FLUX.start(old, 0)
    with pytest.raises(ValueError):
        FLUX.verify(parent, replace(receipt, energies=(0,) * 9))
