"""Synthetic RM-16 census fixtures independent of the production movies."""

from itertools import combinations, product
from pathlib import Path

import numpy as np
import pytest

from simtheory import encounter_census as c
from simtheory.contracts.reactive_bend import H, O, Q


@pytest.mark.parametrize(("species", "on", "off"), [((H, H), 110, 135), ((O, H), 130, 160), ((O, O), 160, 200)])
def test_periodic_thresholds(species: tuple[int, int], on: int, off: int) -> None:
    cut = on * Q // 100
    stop = off * Q // 100
    radii = [cut, cut + 1, stop, stop + 1]
    x = np.array([[(0, 0, 0), (0, c.BOX - r, 0)] for r in radii], dtype=np.int64)
    pair = {(0, 1)}
    assert list(c.zones(x, species)) == [(pair, pair), (set(), pair), (set(), pair), (set(), set())]


def test_chunk_sweep_matches_unbounded_integers() -> None:
    species = (H, O) * 12
    x = np.random.default_rng(142).integers(0, c.BOX, size=(20, len(species), 3), dtype=np.int64)
    # Both move by more than the maximum bond radius within the chunk.
    x[0, 1, :] = Q
    x[0, 3, :] = 12 * Q
    x[1, 1, :] = 7 * Q
    x[1, 3, :] = 7 * Q + Q // 2
    for frame, (enter, keep) in zip(x.tolist(), c.zones(x, species), strict=True):
        for i, j in combinations(range(len(species)), 2):
            ds = [abs(a - b) for a, b in zip(frame[i], frame[j], strict=True)]
            r2 = sum(min(a, c.BOX - a) ** 2 for a in ds) * 10000
            k = species[i] + species[j]
            assert ((i, j) in enter) == (r2 < ((110, 130, 160)[k] * Q) ** 2)
            assert ((i, j) in keep) == (r2 <= ((135, 160, 200)[k] * Q) ** 2)
    with pytest.raises(ValueError, match="coordinates"):
        next(c.zones(x - c.BOX, species))


def test_dwell_cancellation_and_hysteresis() -> None:
    near = {(0, 1)}
    inside: c.Zones = near, near
    middle: c.Zones = set(), near
    outside: c.Zones = set(), set()
    stream = [inside] * 32 + [middle] + [inside] * 33 + [middle, outside, inside]
    assert list(c.filter_edges((), iter(stream))) == [(0, ()), (65, ((0, 1),)), (67, ())]
    assert list(c.filter_edges(((0, 1),), iter(stream))) == [(0, ((0, 1),)), (67, ())]
    with pytest.raises(ValueError, match="strict seed"):
        list(c.filter_edges(((0, 1),), iter([middle])))


def test_redraw_and_chunk_boundary(tmp_path: Path) -> None:
    grid = np.array(list(product(range(8), repeat=3))[:384], dtype=np.int64) * (3 * Q)
    times = [*range(49), -48, *range(49, 68)]
    packets = np.zeros(len(times), dtype=c.PACKET)
    packets["t"] = times
    packets["x"] = grid
    packets["x"][33:, 1, 2] = Q
    packets["x"][-1, 1, 2] = 3 * Q
    packets["u"][49] += 99
    packets.tofile(tmp_path / "frames")
    assert c.buffered(tmp_path, (H, O) * 192, (), 67, 48) == [(0, ()), (65, ((0, 1),)), (67, ())]
    packets["x"][49, 0, 1] += 1
    packets.tofile(tmp_path / "frames")
    with pytest.raises(ValueError, match="redraw"):
        c.buffered(tmp_path, (H, O) * 192, (), 67, 48)


@pytest.mark.parametrize(("stride", "n", "occupied"), [(128, 1, 0), (1, 128, 2)])
def test_late_window_identities_and_splits(stride: int, n: int, occupied: int) -> None:
    sp = (H, H, O, O, H)
    start = ((0, 1), (2, 3), (2, 4))
    split = ((0, 1), (2, 3))
    water = ((0, 2), (2, 4))
    rows = [(0, start), (130, split), (255, start), (256, water)]
    text, sample = c.summarize("test", "buffered", sp, rows, 256, stride)
    summary = dict(zip(c.SUMMARY_HEADER.split(), text.split(), strict=True))
    assert [int(summary[k]) for k in ("nLate", "late_HO2", "late_H2O", "late_WinitialH2")] == [n, occupied, 1, 1]
    assert [int(summary[k]) for k in ("HO2_initial", "HO2_entries", "HO2_losses", "HO2_returns")] == [1, 1, 2, 1]
    assert summary["HO2_splitsH_O2"] == summary["HO2_splitReturns"] == "1"
    assert [line.split()[2] for line in sample.splitlines()] == ["0", "128", "256"]


def test_overcoordinated_component_not_counted_as_water() -> None:
    sp = (H, H, O, O)
    rows = [(0, ((0, 2), (1, 2), (2, 3)))]
    text, _ = c.summarize("test", "buffered", sp, rows, 256, 128)
    summary = dict(zip(c.SUMMARY_HEADER.split(), text.split(), strict=True))
    assert summary["final_other_H"] == summary["final_other_O"] == "2"
    assert summary["late_HO2"] == summary["late_H2O"] == "0"
