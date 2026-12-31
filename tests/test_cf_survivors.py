"""Exact regression witnesses for CF. All run with no native extension or service."""

import pytest

from scripts import hw4_preflight as pf
from simtheory import qct, zeldovich_core
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen, spin


def test_m1_hermite_clips_to_zero() -> None:
    # Final in-support Q32 coordinate of the NO taper, before the hard cutoff.
    assert nitrogen.radial(4, 2 * b.Q - 1)[:2] == (0, 0)
    # The cubic with these end slopes is 1 - 8t + 8t². Its midpoint is -1.
    assert nitrogen._cubic(1, -8, 1, 8, b.Q // 2) == (0, 0)
    assert nitrogen._cubic(0, 0, 0, 0, 0) == (0, 0)


def test_m4_zeldovich_latest_start() -> None:
    # The next tick is the first one past 300 fs.
    last = zeldovich_core.LIMIT
    assert last * qct.DT <= 300 < (last + 1) * qct.DT


def test_m6_no_inner_radius_is_strict() -> None:
    # NO has a representable 1.50 Å inner boundary. An isolated pair
    # satisfies the attraction test on both sides of it.
    def bonds(r: int) -> tuple[b.Edge, ...]:
        x = (b.ZERO, (r, 0, 0))
        frame = nitrogen.Frame(16 * b.Q, (nitrogen.N, b.O), x, (b.ZERO,) * 2)
        return frame.forces().bonds

    edge = 3 * b.Q // 2
    assert bonds(edge - 1) == ((0, 1),)
    assert bonds(edge) == ()
    assert bonds(edge + 1) == ()


def test_m7_single_probe_halo_across_seam() -> None:
    box = 28 * b.Q

    def displacement(extra: int) -> b.Vector | None:
        x = (b.ZERO, (10 * b.Q, 0, 0), (box - 5 * b.Q - extra, 0, 0), (12 * b.Q, 0, 0))
        st = b.State(box, spin.PREPARED, x, (b.ZERO,) * 4)
        return spin.capture_edges(st).get((0, 2))

    assert displacement(1) == (5 * b.Q + 1, 0, 0)
    assert displacement(2) is None


def test_m8_ceiling_drift_fails_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    # This last guard constrains the planning constant itself. Changing
    # shot times cannot reach equality with the current 19-second cap.
    estimate = pf.estimate([250_000_000] * 12)
    assert estimate.passes
    monkeypatch.setattr(pf.hw, "LIMIT", 20)
    assert not estimate.passes


def test_m11_draw_known_answers() -> None:
    # Independent st-chem-v13 byte-zero vectors cover all four residues.
    # Counter 0 gives 184, 217, 162, 251. Counter 1 gives 76, 5, 146, 119.
    assert [spin.draw(seed) for seed in (4, 1, 0, 3)] == [1, 3, 3, 3]
    assert [spin.draw(seed, 1) for seed in (0, 2, 3, 5)] == [1, 3, 3, 3]
