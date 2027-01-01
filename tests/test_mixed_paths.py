"""Synthetic, phase-resolved RM-36 graph changes. No accelerator or trajectory required."""

import json
from math import ceil
from pathlib import Path

import pytest

from simtheory import mixed_paths as paths

SP = (3, 1, 1, 0, 1, 2, 0, 1)  # C0 O1 O2 H3 O4 N5 H6 O7
Edges = tuple[tuple[int, int], ...]
CO: Edges = ((0, 1),)
DIOXIDE: Edges = ((0, 1), (0, 2))
NO: Edges = ((1, 5),)
O2: Edges = ((1, 2),)
FIVE = ceil(5 / paths.DT)


def trace(*changes: tuple[int, Edges]) -> paths.Trace:
    return paths.Trace(SP, [t for t, _ in changes], [paths.adjacency(len(SP), e) for _, e in changes])


@pytest.mark.parametrize(
    ("before", "source", "previous"),
    [
        (CO, ("CO+O", 1, 2, -1), "-"),
        (((0, 2), (1, 3)), ("CO+OH", 2, 1, 3), "C0"),
        (CO + ((2, 4),), ("CO+O2", 1, 2, 4), "O4"),
        (CO + ((2, 3), (3, 4)), ("multi-body", -1, -1, -1), "H3"),
        (CO + ((2, 5),), ("multi-body", -1, -1, -1), "N5"),
        (CO + ((2, 3), (2, 4)), ("multi-body", -1, -1, -1), "H3,O4"),
    ],
)
def test_incoming_oxygen_and_prior_partners(before: Edges, source: paths.Source, previous: str) -> None:
    (row,) = trace((0, before), (FIVE, DIOXIDE)).entries()
    assert (row["C"], row["O1"], row["O2"]) == (0, 1, 2)
    assert (row["route"], row["CO_O"], row["incoming_O"], row["partner"]) == source
    assert row["O2_before"] == previous
    assert row["tick"] == FIVE and row["fs"] == FIVE * paths.DT
    assert row["via_HOCO"] == 0


def test_hoco_is_an_intermediate_and_keeps_its_entrance() -> None:
    start = FIVE + 8
    tr = trace((0, CO + ((2, 3),)), (FIVE, DIOXIDE + ((2, 3),)), (start, DIOXIDE))
    (row,) = tr.entries()
    assert row["route"] == row["first_route"] == "HOCO"
    assert row["precursor"] == "CO+OH" and row["via_HOCO"] == 1
    assert row["separated_until_excl"] == FIVE and row["C_before"] == "O1,O2"
    assert row["O1_previous_nonC"] == "-" and row["O2_previous_nonC"] == f"H3@{start - 1}"
    for extra in (((2, 4),), ((2, 3), (3, 4)), ((1, 3), (2, 6))):
        graph = paths.adjacency(len(SP), DIOXIDE + extra)
        assert not paths.hoco(SP, graph, (0, 1, 2))
        assert paths.product(SP, graph, 0) is None
    # As in mixed_box.census, a closed triangle still has two C–O links.
    assert paths.product(SP, paths.adjacency(len(SP), DIOXIDE + O2), 0) == (0, 1, 2)


def test_sensitive_to_residence_threshold_but_not_unrelated_changes() -> None:
    a = ceil(10 / paths.DT)
    b = a + FIVE
    t = b + ceil(1 / paths.DT)
    tr = trace(
        (0, CO + ((2, 4),)),
        (a, CO + ((2, 3),)),
        (a + 1, CO + ((2, 3), (4, 7))),
        (b, CO),
        (t, DIOXIDE),
    )
    (row,) = tr.entries()
    assert (row["src_1fs"], row["precursor"], row["src_10fs"]) == ("CO+O", "CO+OH", "CO+O2")
    assert row["separated_until_excl"] == b and row["O2_previous_nonC"] == f"H3@{b - 1}"
    assert trace((0, CO), (FIVE - 1, DIOXIDE)).entries()[0]["route"] == "multi-body"
    # Two shorter spells separated by an interruption cannot be pooled.
    split = trace((0, CO), (FIVE - 1, ()), (FIVE, CO), (2 * FIVE - 1, DIOXIDE))
    assert split.entries()[0]["route"] == "multi-body"


def test_left_clipped_history_and_half_open_timestamps(tmp_path: Path) -> None:
    t = paths.LOOK + FIVE
    changes = [(0, CO), (FIVE, ()), (t, DIOXIDE)]
    path = tmp_path / "changes.jsonl"
    path.write_text("".join(json.dumps(change) + "\n" for change in changes))
    tr = paths.read(path, SP)
    assert [tr.at(k) for k in (0, FIVE - 1, FIVE, t - 1, t, paths.END)] == [0, 0, 1, 1, 2, 2]
    assert list(tr.history(2)) == [(FIVE, t, tr.g[1])]
    assert tr.entries()[0]["route"] == "multi-body"
    clipped = trace((0, CO), (FIVE * 2 - 1, ()), (t, DIOXIDE))
    assert clipped.entries()[0]["route"] == "multi-body"
    assert trace((0, CO), (FIVE * 2, ()), (t, DIOXIDE)).entries()[0]["route"] == "CO+O"


def test_flicker_preserves_first_route_and_distinguishes_occupancy() -> None:
    t = paths.PERIOD
    lag = t + paths.WAIT
    assert (paths.WAIT - 1) * paths.DT < 200 <= paths.WAIT * paths.DT
    tr = trace(
        (0, CO),
        (t, DIOXIDE),
        (t + 1, CO + ((2, 3),)),
        (t + 1 + FIVE, DIOXIDE),
        (lag + 1, CO + ((0, 4),)),
        (lag + 2, DIOXIDE),
    )
    first, back, different, last = tr.entries()
    assert [r["first"] for r in (first, back, different, last)] == [1, 0, 1, 0]
    assert first["exit_excl"] == t + 1 and first["continuous_200fs"] == "0" and first["at_200fs"] == 1
    assert first["draws_to_200fs"] == len(range(t, lag, paths.PERIOD))
    assert back["first_tick"] == t and back["first_route"] == "CO+O" and back["route"] == "CO+OH"
    assert different["O2"] == 4 and different["final_triple"] == 0
    assert different["final_C"] == 1 and different["first_C"] == 0 and different["delta_CO2"] == 0
    assert first["first_C"] == 1 and first["delta_CO2"] == 1 and different["C_first_route"] == "CO+O"
    assert first["connected_20fs_before"] == "C0=O1|O1=C0|O2=-"
    assert first["final_triple"] == 1 and first["final_spell"] == 0
    assert last["final_spell"] == 1 and last["exit_excl"] == paths.END + 1
    assert last["continuous_200fs"] == "1" and last["at_200fs"] == 1


def test_exact_lag_and_right_censoring() -> None:
    t = paths.END - paths.WAIT
    (row,) = trace((0, CO), (t, DIOXIDE), (paths.END, CO)).entries()
    assert row["continuous_200fs"] == "0" and row["at_200fs"] == 0
    (row,) = trace((0, CO), (t, DIOXIDE)).entries()
    assert row["continuous_200fs"] == "1" and row["at_200fs"] == 1
    (row,) = trace((0, CO), (t + 1, DIOXIDE)).entries()
    assert row["continuous_200fs"] == row["at_200fs"] == "NA"
    (row,) = trace((0, CO), (t + 1, DIOXIDE), (paths.END, CO)).entries()
    assert row["continuous_200fs"] == "0" and row["at_200fs"] == "NA"


def test_nitrogen_same_atoms_no_double_count_and_new_entrance() -> None:
    tr = trace(
        (0, O2),
        (FIVE, O2 + NO),
        (FIVE + 1, NO),
        (FIVE + 2, NO + ((4, 7),)),
        (FIVE + 3, NO),
        (FIVE + 4, ()),
        (FIVE + 5, NO),
        (FIVE + 6, O2),
        (2 * FIVE + 6, ((2, 5),)),
    )
    assert tr.nitrogen_events() == [
        dict(tick=FIVE + 1, N=5, NO_O=1, free_O=2, separated_until_excl=FIVE),
        dict(tick=2 * FIVE + 6, N=5, NO_O=2, free_O=1, separated_until_excl=2 * FIVE + 6),
    ]


def test_nitrogen_rejects_wrong_oxygen_short_precursors_and_outside_partners() -> None:
    for tr in (
        trace((0, ((2, 4),)), (FIVE, NO)),
        trace((0, O2), (FIVE - 1, NO)),
        trace((0, O2 + ((3, 5),)), (FIVE, NO)),
        trace((0, O2), (FIVE, ((2, 3),)), (FIVE + 1, NO)),
        trace((0, O2), (FIVE, NO + ((2, 3),)), (FIVE + 1, NO)),
        trace((0, O2), (FIVE, NO + ((2, 4),))),
        trace((0, O2), (FIVE, NO + ((1, 3),))),
        trace((0, O2), (FIVE, ((3, 5),))),
    ):
        assert tr.nitrogen_events() == []


def test_invalid_timestamps_and_atom_ids() -> None:
    for ticks in ([], [1], [0, paths.END + 1], [0, 1, 1], [0, 2, 1]):
        with pytest.raises(ValueError, match="time"):
            paths.Trace(SP, ticks, [paths.adjacency(len(SP), ())] * len(ticks))
    for edge in ((-1, 1), (2, 1), (0, 0), (1, len(SP))):
        with pytest.raises(ValueError, match="edge ids"):
            paths.adjacency(len(SP), (edge,))
