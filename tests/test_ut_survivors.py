"""RM-19 control reuse, paired dispatch and signed strain without experiments._qct."""

import pytest

from simtheory import rm15_core as rm
from simtheory.contracts.reactive_bend import H, O, Q, ZERO, neighbours
from simtheory.contracts.reactive_md import COUPLED, TRANSFER


def _row(law: int, case: int, t: int, index: int, contact: int = -1) -> rm.Row:
    # Synthetic terminal observation. A contact can yield different endpoint
    # defects on the two surfaces. No input certifies a common path.
    defect = 1 if law == 11 and contact >= 0 else 0
    return (law, case, t, index, 0, 1, rm.LIMIT, 2, contact, -1, 0, 0, 0, 0, 0, 0, 0, 0, defect)


@pytest.mark.parametrize("contact", [-1, 0])
def test_contact_requires_coupled_trial(monkeypatch: pytest.MonkeyPatch, contact: int) -> None:
    # A negative contact tick certifies a miss. Even a tick-zero contact
    # invalidates that shortcut for H + HO2.
    key = (3, 1500, 7)
    base = _row(9, *key, contact=contact)
    trial = _row(11, *key, contact=contact)
    monkeypatch.setattr(rm, "_cache9", {key: base})
    monkeypatch.setattr(rm, "one", lambda law, c, t, i: _row(law, c, t, i, contact=contact))
    if contact < 0:
        shared = (*base[1:-2], 1, base[-1])
        assert rm.paired19(*key) == ((9, *shared), (11, *shared))
    else:
        assert rm.paired19(*key) == (base, trial)


def test_batch_911_emits_matched_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    # Case 0 cannot supply the four sites, so its control and trial must
    # share a certificate and be interleaved in launch order.
    monkeypatch.setattr(rm, "_cache9", {})
    monkeypatch.setattr(rm, "one", _row)
    _, rows, _ = rm.batch((911, 0, 1500, 7, 2))
    assert [(r[0], r[3], r[rm.COMMON]) for r in rows] == [
        (9, 7, 1), (11, 7, 1), (9, 8, 1), (11, 8, 1)
    ]


def test_coupled_sign_at_adjacent_oo_distances() -> None:
    # Positive strain and occupancy. The signed quintic crosses zero at
    # (1.20 + 1.70) / 2 = 29/20 Å, between adjacent Q32 coordinates.
    def correction(oo: int) -> int:
        arm = 9 * Q // 8
        graph = neighbours(32 * Q, (ZERO, (oo, 0, 0), (0, arm, 0), (oo, 0, arm)))
        species = (O, O, H, H)
        return COUPLED.potential(species, graph) - TRANSFER.potential(species, graph)

    below = 29 * Q // 20
    assert correction(below) > 0 > correction(below + 1)
