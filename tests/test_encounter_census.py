"""Synthetic RM-16 census fixtures independent of the production movies."""

from itertools import combinations, product
from pathlib import Path

import numpy as np
import pytest

from simtheory import encounter_census as c
from simtheory import rm9_trace as tr
from simtheory.bond_events import Graph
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


TRIPLE = ((0, 1), (1, 2))
SPLIT = ((1, 2),)
OPEN = tr.Timeline([(0, TRIPLE), (1, SPLIT)])


def _separated() -> c.Chunk:
    # One duplicate every 16 phases. The H nearest to the terminal O
    # is across the periodic seam, beyond 2.5 angstrom by one lattice tick.
    x = np.zeros((2049 + 127, 3, 3), dtype=np.int64)
    x[:, 1, 0] = Q
    x[:, 0, 0] = c.BOX - 5 * Q // 2 - 1
    return x


def test_fixed_followup_censoring() -> None:
    x = _separated()
    assert c._escape((0, 1, 2), 1, 2047, OPEN, OPEN, x, 16)["verdict"] == "censored"
    event = c._escape((0, 1, 2), 1, 2048, OPEN, OPEN, x, 16)
    assert event == dict(ids=(0, 1, 2), t=1, verdict="escape", interrupted_at=None, min_tail_r2=(5 * Q // 2 + 1)**2)


@pytest.mark.parametrize(("tick", "verdict"), [(1920, "escape"), (1921, "near"), (2001, "near"), (2048, "near")])
def test_strict_geometric_tail(tick: int, verdict: str) -> None:
    x = _separated()
    k = tick + (tick - 1) // 16
    x[k, 0, 0] += 1
    if tick % 16 == 0 and tick < 2048:
        x[k + 1] = x[k]
    assert c._escape((0, 1, 2), 1, 2048, OPEN, OPEN, x, 16)["verdict"] == verdict


@pytest.mark.parametrize("graph", [TRIPLE, (), ((0, 3), (1, 2)), ((1, 2), (2, 3)), ((0, 2), (1, 2))])
@pytest.mark.parametrize("which", ["strict", "buffered"])
def test_one_bad_frame_invalidates_escape(graph: Graph, which: str) -> None:
    # Final-frame changes count even if terminal geometry alone looks separated.
    changed = tr.Timeline([(0, TRIPLE), (1, SPLIT), (2048, graph)])
    a, b = (changed, OPEN) if which == "strict" else (OPEN, changed)
    event = c._escape((0, 1, 2), 1, 2048, a, b, _separated(), 16)
    assert event["verdict"] == "interrupted" and event["interrupted_at"] == 2048


def test_first_disruption_uses_both_timelines_and_carry_in() -> None:
    strict = tr.Timeline([(0, TRIPLE), (2, SPLIT)])
    later = tr.Timeline([(0, TRIPLE), (1, SPLIT), (300, TRIPLE), (301, SPLIT)])
    assert c._escape((0, 1, 2), 1, 2048, strict, later, _separated(), 16)["interrupted_at"] == 1
    unaffected = tr.Timeline([(0, TRIPLE), (1, SPLIT), (20, ((1, 2), (3, 4))), (2049, TRIPLE)])
    assert c._escape((0, 1, 2), 1, 2049, unaffected, OPEN, _separated(), 16)["verdict"] == "escape"
    assert c._escape((0, 1, 2), 1, 2049, unaffected, later, _separated(), 16)["interrupted_at"] == 300


@pytest.mark.parametrize("switch", [False, True])
def test_buffered_late_sums_track_initial_ordered_ids_and_returns(tmp_path: Path, switch: bool) -> None:
    grid = np.array(list(product(range(8), repeat=3))[:384], dtype=np.int64) * (3 * Q)
    grid[:3] = [(22 * Q, 0, 0), (23 * Q, 0, 0), (0, 0, 0)]
    times = [v for t in range(129) for v in ((t, -t) if 0 < t < 128 and t % 16 == 0 else (t,))]
    packets = np.zeros(len(times), dtype=c.PACKET)
    packets["t"] = times
    packets["x"] = grid
    packets["x"][np.isin(times, [1, 65]), 0, 0] = 18 * Q
    if switch:
        packets["x"][np.abs(times) >= 66, 0, 0] = Q
    packets.tofile(tmp_path / "frames")
    final = ((0, 2), (1, 2)) if switch else TRIPLE
    rows = [(0, TRIPLE), (1, SPLIT), (2, TRIPLE), (65, SPLIT), (66, final)]
    score = c.persistence(tmp_path, (H, O, O) + (H,) * 381, rows, 128, 16)
    assert (score["strict_late"], score["buffered_late"], score["initial_late"]) == (63, 31, 0 if switch else 31)
    assert (score["strict_splits"], score["buffered_splits"], score["censored"]) == (2, 2, 2)
    assert score["eligible"] == score["escapes"] == 0
    assert [e["t"] for e in score["events"]] == [1, 65]
