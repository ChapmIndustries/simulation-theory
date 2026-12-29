"""Executable boundary, locality, admission and replay checks for RM-8."""

from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
from fractions import Fraction
from hashlib import blake2b
from pathlib import Path
from random import Random
from typing import Any

import pytest

from experiments import reactive_md_rm8 as run
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import ADAPTIVE as rb
from simtheory.contracts.reactive_md import BOND_ORDER, PEROXIDE
from simtheory.contracts.reactive_md import SYNCHRONIZED as law
from simtheory.contracts.reactive_md.blocks import AdaptiveReceipt, Boundary

Q = b.Q
S = Q // 8
H, O = b.H, b.O


def _start(
    species: tuple[int, ...],
    positions: sub.Vecs,
    momenta: sub.Vecs | None = None,
    box: int = 16 * Q,
    band: Fraction = law.MAX_BAND,
) -> Boundary:
    p = (b.ZERO,) * len(species) if momenta is None else momenta
    return law.State.start(b.State(box, species, positions, p), band)


def _direct(
    species: tuple[int, ...], positions: sub.Vecs, drifts: sub.Vecs, box: int = 16 * Q
) -> Boundary:
    """Supply staggered R directly so each free substep moves an exact integer vector."""
    r = tuple(
        sub.vector(*(128 * b.MASS[e] * a for a in d))
        for e, d in zip(species, drifts, strict=True)
    )
    return law.State.genesis(sub.Subcycle(8, b.State(box, species, positions, r)), law.MAX_BAND)


def _compare(state: Boundary, counts: tuple[int, ...]) -> AdaptiveReceipt:
    receipt = rb.audit_block(state)
    fixed = law.audit_block(state, fast=False)
    assert receipt.parent == state.root()
    assert receipt.counts == counts == rb.schedule(state.cycle.frame)
    assert receipt.state == fixed.state
    assert receipt.state.root() == fixed.state.root()
    assert receipt.energies == fixed.energies and len(receipt.energies) == 9
    assert receipt.bounds == fixed.bounds and len(receipt.bounds) == 8
    assert receipt == rb.audit_block(state, fast=False)
    assert rb.apply_block(state) == fixed.state == rb.verify(state, receipt)
    assert rb.undo(receipt) == state
    return receipt


@pytest.mark.parametrize(
    ("species", "off"),
    [((H, H), 170), ((H, O), 180), ((O, H), 180), ((O, O), 200)],
)
def test_pair_threshold_includes_stencil_and_both_skins(species: tuple[int, int], off: int) -> None:
    limit = off * Q // 100 + 1 + 2 * S
    box = 49 * Q
    for delta, expected in ((-1, 8), (0, 8), (1, 1)):
        for x in (limit + delta, box - limit - delta):
            f = b.State(box, species, (b.ZERO, (x, 0, 0)), (b.ZERO,) * 2)
            assert rb.schedule(f) == (expected, expected)
    # A diagonal outside the sphere is still inside its coordinatewise bounding box.
    f = b.State(box, species, (b.ZERO, (limit, Q, 0)), (b.ZERO,) * 2)
    assert rb.schedule(f) == (1, 1)


@pytest.mark.parametrize("element", [H, O])
def test_free_flight_threshold_uses_rounded_vector_norm(element: int) -> None:
    scale = 128 * b.MASS[element]
    edge = scale * (S // 8) + scale // 2  # exact half tie rounds down to even
    for sign in (-1, 1):
        for extra, n in ((0, 1), (1, 8)):
            f = b.State(16 * Q, (element,), (b.ZERO,), ((0, 0, sign * (edge + extra)),))
            assert rb.schedule(f) == (n,)
    diagonal = (3 * Q // 256, -3 * Q // 256, 0)
    assert rb.schedule(_direct((element,), (b.ZERO,), (diagonal,)).cycle.frame) == (8,)


def test_no_propagation_along_occupied_cells() -> None:
    # Sixty-three 2-A gaps span many wallets but exceed the HH scheduling threshold.
    x = tuple((2 * i * Q, 0, 0) for i in range(64))
    f = b.State(144 * Q, (H,) * len(x), x, (b.ZERO,) * len(x))
    assert rb.schedule(f) == (1,) * 64
    close = replace(f, x=(*x[:-1], (124 * Q + Q // 2, 0, 0)))
    assert rb.schedule(close) == (1,) * 62 + (8, 8)
    # Even a connected chain of active atoms cannot promote its isolated neighbour.
    chain = (b.ZERO,) + tuple((2 * Q + i * (3 * Q // 2), 0, 0) for i in range(63))
    assert rb.schedule(replace(f, x=chain)) == (1,) + (8,) * 63


def test_far_collision_leaves_near_trajectory_unchanged() -> None:
    near = ((7 * Q - Q // 3, 0, 0), (7 * Q + Q // 2, 0, 0), (14 * Q, 0, 0))
    partial = _start((H, H, O), near, box=70 * Q)
    bare = _compare(partial, (8, 8, 1))
    for gap, demand in ((4 * Q, 1), (3 * Q // 5, 8)):
        state = _start((H, H, O, H, H), (*near, (40 * Q, 0, 0), (40 * Q + gap, 0, 0)), box=70 * Q)
        both = _compare(state, (8, 8, 1, demand, demand))
        assert both.state.cycle.frame.x[:3] == bare.state.cycle.frame.x
        assert both.state.cycle.frame.p[:3] == bare.state.cycle.frame.p


def test_batched_drift_rounds_before_scaling_and_wraps() -> None:
    m = b.MASS[H]
    state = _start((H,), ((16 * Q - 1, 0, 0),), ((12 * m, -20 * m, 4 * m),), band=Fraction(0))
    receipt = _compare(state, (1,))
    assert receipt.state.cycle.frame.x == ((15, 16 * Q - 16, 0),)
    assert receipt.state.cycle.frame.tick == 8
    assert receipt.energies == (140 * m * law.FACTOR,) * 9
    assert receipt.bounds == (0,) * 8


def test_schedule_changes_and_inverse_recovers_parent() -> None:
    state = _direct((H, H, O), (b.ZERO, (2 * Q, 0, 0), (8 * Q, 0, 0)), ((Q // 128, 0, 0), b.ZERO, b.ZERO))
    first = _compare(state, (1, 1, 1))
    second = _compare(first.state, (8, 8, 1))
    assert rb.undo(second) == first.state
    assert rb.undo(first) == state


def test_all_eight_large_drift_has_no_additional_skin_cap() -> None:
    d = (3 * Q // 4, 0, 0)
    state = _direct((H, O), ((14 * Q, 0, 0), (6 * Q, 0, 0)), (d, d))
    assert _compare(state, (8, 8)).state.cycle.frame.x == ((4 * Q, 0, 0), (12 * Q, 0, 0))


@pytest.mark.parametrize("when", [4, 8])
@pytest.mark.parametrize("reverse", [False, True])
def test_escape_checks_actual_stencil_even_with_zero_force(when: int, reverse: bool) -> None:
    # The tangent path meets the last lattice unit of the OO stencil only at 'when'.
    # At that point the radial value and actual impulse vanish. Checking energy or
    # endpoint motion alone cannot detect the invalid one-step certificate.
    for extra in (1, 2):
        x = ((16 * Q - when * (Q // 2), 2 * Q + extra, 0), b.ZERO)
        d = ((Q // 2, 0, 0), b.ZERO)
        state = _direct((O, O), x[::-1] if reverse else x, d[::-1] if reverse else d)
        counts = (1, 8) if reverse else (8, 1)
        assert rb.schedule(state.cycle.frame) == counts
        assert law.audit_block(state).bounds == (0,) * 8
        if extra == 1:
            for fast in (True, False):
                with pytest.raises(ValueError):
                    rb.audit_block(state, fast=fast)
        else:
            _compare(state, counts)


def test_genesis_and_interior_band_are_checked_atomically() -> None:
    gap = b.nearest(65 * Q, 100)
    state = _start((H, H, O), (b.ZERO, (gap, 0, 0), (9 * Q, 0, 0)))
    receipt = _compare(state, (8, 8, 1))
    tight = replace(state, band=Fraction(1, 10**9))
    before = tight.root()
    assert abs(receipt.energies[-1] - tight.reference) * 10**9 <= law.DEN
    assert max(abs(v - tight.reference) for v in receipt.energies) * 10**9 > law.DEN
    with pytest.raises(ValueError):
        rb.apply_block(tight)
    assert tight.root() == before
    with pytest.raises(ValueError):
        rb.audit_block(replace(state, reference=state.reference + 1))
    with pytest.raises(ValueError):
        rb.audit_block(replace(receipt.state, reference=state.reference + law.DEN))


def test_tick_overflow_and_excess_single_drift_reject() -> None:
    state = _start((H,), (b.ZERO,))
    final = replace(state.cycle.frame, tick=2**64 - 8)
    with pytest.raises(ValueError):
        rb.audit_block(replace(state, cycle=sub.Subcycle(8, final)))
    fast = _direct((H,), (b.ZERO,), ((Q + 1, 0, 0),))
    with pytest.raises(ValueError):
        rb.apply_block(fast)


def test_receipt_commitment_replay_and_type_confusion() -> None:
    start = _start((H, H, O), (b.ZERO, (3 * Q // 4, 0, 0), (8 * Q, 0, 0)))
    good = _compare(start, (8, 8, 1))
    assert len(bytes.fromhex(good.root())) == 32
    assert good.root() == rb.audit_block(start).root()
    assert good.root() != good.state.root()
    field = "parent"
    with pytest.raises(FrozenInstanceError):
        setattr(good, field, "00" * 32)
    edits: list[dict[str, Any]] = [
        {"parent": "00" * 32},
        {"state": replace(good.state, reference=good.state.reference + 1)},
        {"counts": (8, 1, 8)},
        {"counts": (8, 8, 8)},
        {"energies": (*good.energies[:4], good.energies[4] + 1, *good.energies[5:])},
        {"bounds": (*good.bounds[:-1], good.bounds[-1] + 1)},
    ]
    for edit in edits:
        altered = replace(good, **edit)
        assert altered.root() != good.root()
        with pytest.raises(ValueError):
            rb.verify(start, altered)
    malformed: list[dict[str, Any]] = [
        {"counts": (8, 8, True)},
        {"counts": (8.0, 8, 1)},
        {"counts": [8, 8, 1]},
        {"counts": (8, 8)},
        {"counts": (8, 8, 2)},
        {"energies": good.energies[:-1]},
        {"bounds": (*good.bounds, 0)},
        {"bounds": (Fraction(good.bounds[0]), *good.bounds[1:])},
    ]
    for edit in malformed:
        with pytest.raises((TypeError, ValueError)):
            rb.verify(start, replace(good, **edit))
    with pytest.raises(ValueError):
        rb.verify(good.state, good)
    bogus: Any = 1
    with pytest.raises((TypeError, ValueError)):
        rb.audit_block(start, fast=bogus)
    with pytest.raises((TypeError, ValueError)):
        rb.audit_block(bogus)
    with pytest.raises((TypeError, ValueError)):
        rb.verify(start, bogus)


@pytest.mark.parametrize("index", range(8))
def test_dense_all_eight_and_mixed_sparse_parity(index: int) -> None:
    rng = Random(63400 + index)
    box = (16, 35, 56, 77)[index % 4] * Q
    centre = (box - Q // 4, 7 * Q - Q // 5, 3 * Q)
    # Two OH arms and a screened HH edge straddle a seam and a wallet face.
    rows = [
        (O, b.ZERO),
        (H, (2549675538, 3292951572, 0)),
        (H, (2549675538, -3292951572, 0)),
        (O, (5 * Q, 0, 0)),
        (O, (7 * Q + index - 4, 0, 0)),
    ]
    if index % 2:
        rows.extend([(H, (0, 0, 5 * Q)), (O, (5 * Q, 0, 5 * Q))])
    rng.shuffle(rows)
    species = tuple(e for e, _ in rows)
    positions = tuple(sub.vector(*((a + u) % box for a, u in zip(centre, r))) for _, r in rows)
    p = tuple(sub.vector(*(rng.randrange(-10**8, 10**8) for _ in range(3))) for _ in rows)
    expected = tuple(1 if r[2] else 8 for _, r in rows)
    state = _start(species, positions, p, box)
    for _ in range(3):
        state = _compare(state, expected).state


def test_independent_post_encoding_and_forced_control() -> None:
    s = _start((H, H, O), (b.ZERO, (3 * Q // 4, 0, 0), (9 * Q, 0, 0)))
    r = rb.audit_block(s)
    body = bytearray((0x434D0006).to_bytes(8, "little"))
    body.extend(bytes.fromhex(s.root() + r.state.root()))
    body.extend((3).to_bytes(8, "little"))
    body.extend(bytes((8, 8, 1)))
    for n in (*r.energies, *r.bounds):
        raw = abs(n).to_bytes((abs(n).bit_length() + 7) // 8, "little")
        body.append(int(n < 0))
        body.extend(len(raw).to_bytes(8, "little"))
        body.extend(raw)
    assert r.root() == blake2b(body, person=b"st-chem-v06", digest_size=32).hexdigest()
    control = rb.forced_fine(s)
    assert control.counts == (8, 8, 8)
    assert run.same(r, control)
    with pytest.raises(ValueError):
        rb.verify(s, control)


def test_registration_and_both_exact_window_edges(tmp_path: Path) -> None:
    run.check()
    changed = tmp_path / "changed.md"
    changed.write_bytes(run.PLAN.read_bytes() + b" ")
    with pytest.raises(ValueError):
        run.check(changed)
    grid = run.Grid(16)
    with pytest.raises(ValueError):
        grid.finish()
    for v in [5, 7, -20, 50, *([8] * 10), 11, 13]:
        grid.push(v)
    row = grid.finish()
    assert (row["min_num"], row["max_num"], row["first_sum"], row["last_sum"]) == (-20, 50, 12, 24)
    for water, factor in [(False, 100), (True, 1000000)]:
        top = 10 * law.DEN // factor
        diff = 2 * law.DEN // factor
        base = dict(row, min_num=0, max_num=top, first_sum=0, last_sum=-diff)
        assert run.within(base, 16, water)
        assert not run.within(dict(base, max_num=top + 1), 16, water)
        assert not run.within(dict(base, last_sum=-diff - 1), 16, water)
        assert not run.within(dict(base, last_sum=diff + 1), 16, water)


def test_two_shields_changing_weights_and_coordination() -> None:
    # Both O vertices screen the same HH edge, one H has a third neighbour.
    # Keep all four OH switches in their taper. Reorder global atom IDs.
    layout = [(H, (-60, 0, 0)), (H, (60, 0, 0)), (O, (2, -128, 29)),
              (O, (-4, 135, -42)), (H, (207, 8, 13)), (O, (800, 800, 800))]
    rng = Random(218)
    for _ in range(6):
        rng.shuffle(layout)
        species = tuple(el for el, _ in layout)
        x = tuple(sub.vector(*((k * Q // 100) % (42 * Q) for k in row)) for _, row in layout)
        counts = tuple(1 if z == 800 else 8 for _, (_, _, z) in layout)
        _compare(_start(species, x, box=42 * Q), counts)


def test_no_native_library_required(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("simtheory.contracts.reactive_md.blocks._rm8", None)
    assert not rb.native_available()
    _compare(_start((H, O, O), (b.ZERO, (Q, 0, 0), (6 * Q, 0, 0))), (8, 8, 1))


def test_named_laws_keep_receipt_domains_separate() -> None:
    """An isolated atom gives identical audits but two distinct postings."""
    assert (BOND_ORDER.RULESET, law.RULESET, rb.RULESET, PEROXIDE.RULESET) == (
        0x434D0001, 0x434D0004, 0x434D0006, 0x434D0007,
    )
    state = _start((H,), (b.ZERO,))
    a = rb.audit_block(state)
    p = PEROXIDE.audit_block(state)
    assert a.state == p.state == law.apply_block(state)
    assert (a.counts, a.energies, a.bounds) == (p.counts, p.energies, p.bounds)
    assert a.root() != p.root()
    assert rb.verify(state, a) == a.state
    assert PEROXIDE.verify(state, p) == p.state
    for other, receipt in ((PEROXIDE, a), (rb, p)):
        wrong: Any = receipt
        with pytest.raises(ValueError):
            other.verify(state, wrong)
        with pytest.raises(ValueError):
            other.undo(wrong)
        for field, value in (("domain", b"forged"), ("ruleset", 0)):
            with pytest.raises(FrozenInstanceError):
                setattr(receipt, field, value)
