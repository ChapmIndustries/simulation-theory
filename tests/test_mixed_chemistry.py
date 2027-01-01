"""Native-free composition, locality and replay checks for law 23."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon, hoco_path, mixed, nitrogen as air, zeldovich_surfaces as z

Q, BOX = b.Q, 16 * b.Q
H, O, C, N = b.H, b.O, carbon.C, air.N
LAW = md.MIXED_CHEMISTRY


def _seed(sheet: int) -> int:
    return next(i for i in range(1, 1000) if z.draw(air.NOO, 2000, i) == sheet)


def _balance(f: b.Evaluation) -> None:
    assert all(sum(v[k] for v in f.kick) == 0 for k in range(3))


def test_transfer_exact_and_empty_graph() -> None:
    sp = (H, H, O, H)
    x = ((BOX - 9 * Q // 10, 0, 0), b.ZERO, (6 * Q // 5, 0, 0), (6 * Q // 5, Q, 0))
    f = mixed.Frame(BOX, sp, x, (b.ZERO,) * len(sp))
    expected = md.TRANSFER.forces(b.State(BOX, sp, x, f.p))
    ev = LAW.forces(f)
    assert (ev.kick, ev.potential) == (expected.kick, expected.potential)
    assert ev.potential != md.ATCT.potential(sp, b.neighbours(BOX, x))
    assert ev.potential == LAW.potential(sp, LAW.neighbours(BOX, x))
    assert LAW.evaluate(sp, {}) == b.Evaluation(0, f.p, ())
    _balance(ev)


def test_hoco_basin_and_ho_replacement_across_seam() -> None:
    sp = (C, O, O, H)
    x = (b.ZERO, (BOX - Q // 2, Q, 0), (13 * Q // 10, 0, 0), (15 * Q // 10, Q, 0))
    f = mixed.Frame(BOX, sp, x, (b.ZERO,) * 4)
    baseline = hoco_path.PathFrame(BOX, sp, x, f.p).forces()
    assert baseline.potential != md.HOCO_SADDLE.potential(sp, LAW.neighbours(BOX, x))
    old = carbon.Frame(BOX, sp[1:], x[1:], f.p[1:]).forces()
    new = md.TRANSFER.forces(b.State(BOX, sp[1:], x[1:], f.p[1:]))
    ev = f.forces()
    assert ev.potential == baseline.potential + new.potential - old.potential
    assert ev.kick == b.plus(baseline.kick, (b.ZERO, *b.plus(new.kick, old.kick, -1)))
    assert ev.bonds == baseline.bonds
    _balance(ev)


@pytest.mark.parametrize("sheet", [2, 4, 6])
def test_marked_barrier_and_spectator(sheet: int) -> None:
    x = ((BOX - 13 * Q // 8, 0, 0), b.ZERO, (7 * Q // 4, 0, 0))
    f = mixed.Frame(BOX, air.NOO, x, (b.ZERO,) * 3, seed=_seed(sheet))
    original = air.Frame(BOX, f.species, x, f.p)
    surface = z.prepare(original, 2000, f.seed)
    assert surface.sheet == sheet
    ev = f.forces()
    tr = md.TRANSFER.forces(b.State(BOX, f.species[1:], x[1:], f.p[1:]))
    expected = surface.forces()
    if sheet == 6:
        # Closed shell. Subtract the original isolated oxygen pair.
        ref = air.Frame(BOX, f.species[1:], x[1:], f.p[1:]).forces()
        assert ev.potential == expected.potential + tr.potential - ref.potential
        assert ev.kick == b.plus(expected.kick, (b.ZERO, *b.plus(tr.kick, ref.kick, -1)))
        assert not any(0 in e for e in ev.bonds)
    else:
        # Open shell. Compare the exact barrier increment, including both derivatives.
        ref = original.forces()
        old = carbon.Frame(BOX, f.species, x, f.p).forces()
        oo = carbon.Frame(BOX, f.species[1:], x[1:], f.p[1:]).forces()
        assert expected.potential != ref.potential
        assert ev.potential == old.potential + tr.potential - oo.potential + expected.potential - ref.potential
        assert ev.kick == b.plus(b.plus(old.kick, (b.ZERO, *b.plus(tr.kick, oo.kick, -1))),
                                  b.plus(expected.kick, ref.kick, -1))
    _balance(ev)


def test_ie_no_sheet_splitting_beyond_oo_support() -> None:
    """The mixed search admits O–O at 2.25 Å. Both open sheets must add zero."""
    x = ((BOX - 7 * Q // 4, 0, 0), b.ZERO, (9 * Q // 4, 0, 0))
    f = mixed.Frame(BOX, air.NOO, x, (b.ZERO,) * 3, seed=_seed(2))
    assert (1, 2) in mixed.neighbours(BOX, x)
    assert (1, 2) not in b.neighbours(BOX, x)
    assert f.forces() == replace(f, seed=_seed(4)).forces()



def test_parallel_paths_keep_permanent_site_ids() -> None:
    sp = (C, O, O, H, N, O, O, H, H, O)
    x = (b.ZERO, (BOX - Q // 2, Q, 0), (13 * Q // 10, 0, 0), (15 * Q // 10, Q, 0),
         (5 * Q, 0, 0), (5 * Q + 13 * Q // 8, 0, 0), (5 * Q + 23 * Q // 8, 0, 0),
         (0, 8 * Q, 0), (Q, 8 * Q, 0), (2 * Q, 8 * Q, 0))
    seed = 36
    whole = mixed.Frame(BOX, sp, x, (b.ZERO,) * len(sp), seed=seed).forces()
    parts: list[b.Evaluation] = []
    links: list[b.Edge] = []
    for i, j in ((0, 4), (4, 7), (7, 10)):
        ids = tuple(range(i, j))
        part = LAW.evaluate(sp[i:j], LAW.neighbours(BOX, x[i:j]), seed=seed, ids=ids)
        parts.append(part)
        links.extend((a + i, c + i) for a, c in part.bonds)
    assert whole.potential == sum(p.potential for p in parts)
    assert whole.kick == tuple(v for p in parts for v in p.kick)
    assert whole.bonds == tuple(links)
    assert mixed.marks(sp, seed, 2000)[4] == z.draw(air.NOO, 2000, seed + 4)
    # A carbon-nitrogen contact is counted exactly once, even for a closed N.
    cn = (N, C)
    d = {(0, 1): (Q, 0, 0)}
    assert LAW.evaluate(cn, d, seed=_seed(6)) == carbon._evaluate(cn, d, {0, 1})
    _balance(whole)


def test_shared_oxygen_carries_both_path_and_sheet_terms() -> None:
    sp = (N, C, O, O, H, O)
    x = ((13 * Q // 10, 0, 13 * Q // 8), b.ZERO, (BOX - Q // 2, Q, 0),
         (13 * Q // 10, 0, 0), (15 * Q // 10, Q, 0), (13 * Q // 10, BOX - 5 * Q // 4, 0))
    edges = LAW.neighbours(BOX, x)
    assert md.HOCO_PATH.potential(sp, edges) != md.HOCO_SADDLE.potential(sp, edges)
    a, c = (LAW.evaluate(sp, edges, seed=_seed(s)) for s in (2, 4))
    local = air.Frame(BOX, air.NOO, (x[0], x[3], x[5]), (b.ZERO,) * 3)
    p, q = (z.prepare(local, 2000, _seed(s)).forces() for s in (2, 4))
    assert a.potential - c.potential == p.potential - q.potential != 0
    d = b.plus(p.kick, q.kick, -1)
    assert b.plus(a.kick, c.kick, -1) == (d[0], b.ZERO, b.ZERO, d[1], b.ZERO, d[2])
    _balance(a)
    _balance(c)


def test_domains_and_reversal() -> None:
    assert (LAW.ID, LAW.RULESET, LAW.DOMAIN) == (23, 0x434D0016, b"st-chem-v22")
    f = mixed.Frame(BOX, (N, O, O), ((6 * Q, 0, 0), b.ZERO, (6 * Q // 5, 0, 0)),
                    (b.ZERO,) * 3, seed=19, temperature=2500)
    assert len({f.root(), replace(f, seed=18).root(), replace(f, temperature=2000).root(),
                carbon.Frame(BOX, f.species, f.x, f.p).root()}) == 4
    assert f.step().undo() == f
    state = LAW.start(f, Fraction(1, 100))
    assert state.frame == replace(f, p=sub.scale(f.forces().kick, 7))
    receipt = LAW.audit_block(state)
    assert LAW.verify(state, receipt) == receipt.state
    assert LAW.undo(receipt) == state
    with pytest.raises(ValueError):
        LAW.start(f.step(), 0)


def test_fail_closed() -> None:
    for sp, seed, temp, ids in (
        ((H, 4), 0, 2000, None), ((N, O), 0, 1800, None), ((N, O), 0, 2500, (4, 4)),
        ((N, O), 2**64 - 1, 2000, None), ((N, O), -1, 2000, None),
    ):
        with pytest.raises(ValueError):
            LAW.evaluate(sp, {}, seed=seed, temperature=temp, ids=ids)
    with pytest.raises(ValueError, match="neighbourhood"):
        mixed.Frame(28 * Q, (N,), (b.ZERO,), (b.ZERO,))
