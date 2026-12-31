"""Native-free checks for the AC replay and the RM-14/15 campaign helpers."""

from pathlib import Path

import pytest

from impl import spin_ref
from simtheory import ac_paths, qct, rm14_analysis, rm14_core, rm15_core
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import ho2oh
from simtheory.ho2_episodes import spells


def test_rm21_replay_seed() -> None:
    # RM-21 registration, case 3. Both the label and the launch use this seed.
    index = 17
    seed = 2120261230000000 + 3 * 1000000 + index
    seen: list[int] = []

    def draw(value: int) -> int:
        seen.append(value)
        return spin_ref.draw(value)

    state, label = ac_paths.start(14, index, draw)
    assert seen == [seed]
    assert label == spin_ref.draw(seed)
    assert state == qct.sample(9, 3, 1500, seed, qct.RADIUS[3])[0]


def test_rm20_first_32_per_contact_stratum(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    archive = tmp_path / "case4.tsv"
    monkeypatch.setattr(ac_paths, "ARCHIVE", archive)
    # Exclude a different law and an escape before contact. Interleave strata
    # in reverse numeric order and include an unrelated outcome bit.
    header = "law\tcontact\tindex\tvalid\n9\t0\t0\t64\n12\t-1\t1\t0\n"
    for count in (31, 32, 33):
        rows = [f"12\t0\t{i}\t{65 if i % 2 == 0 else 1}\n" for i in range(2 * count + 1, 1, -1)]
        archive.write_text(header + "".join(rows), encoding="ascii")
        try:
            indices = list(ac_paths.selected20())
        except ValueError as error:
            assert str(error) == "missing RM-20 stratum"
            assert count == 31
        else:
            assert count >= 32, "a short stratum must be rejected"
            assert indices == [*range(2, 66, 2), *range(3, 67, 2)]


def test_rm14_full_horizon(tmp_path: Path) -> None:
    # The full RM-14 horizon is 2,048 blocks of 8 fine phases.
    full = 2048 * 8
    assert rm14_core.TARGET == full
    for period, seed in rm14_analysis.CELLS:
        folder = rm14_core.cell(tmp_path, period, seed)
        folder.mkdir()
        (folder / "audit").write_text('{"t":16384}\n', encoding="ascii")
    assert rm14_analysis.common(tmp_path) == full


def test_well_only_force_dispatch() -> None:
    # A bent OH + HOO complex near the reactant well. The isolated
    # fragments at a normal launch would give the same force under TRANSFER.
    unit = b.Q // 4
    points = ((7, 0), (8, -4), (0, 0), (-4, 0), (-5, 5))
    xyz = tuple(((64 + x) * unit, (64 + y) * unit, 64 * unit) for x, y in points)
    state = b.State(32 * b.Q, qct.SP[4], xyz, (b.ZERO,) * 5)
    well = ho2oh.forces(state, well_only=True)
    assert well.potential != md.TRANSFER.forces(state).potential
    assert rm15_core.force(13, state) == well
    assert rm15_core.force(12, state) == ho2oh.forces(state)


def test_rm14_hot_boundary(monkeypatch: pytest.MonkeyPatch) -> None:
    # RM-14 classifies the off-ledger HOO diagnostic relative to O2 + H.
    # Probe a half meV below the boundary and the inclusive boundary itself.
    species = (b.H, b.O, b.O)
    graph = ((0, 1), (1, 2))
    points = ((b.Q, 0, 0), b.ZERO, (0, 13 * b.Q // 10, 0))
    items = spells(species, enumerate((graph, graph)), 1)
    tracker = rm14_analysis.Tracker(items, 1, 256, 291401)

    def energy(frame: b.State, *_: object) -> tuple[float, float, float]:
        return (-5.2135, -5.213)[frame.tick], 0.0, 0.0

    monkeypatch.setattr(rm14_analysis, "energy", energy)
    for tick in (0, 1):
        frame = b.State(24 * b.Q, species, points, (b.ZERO,) * 3, tick)
        tracker.take(frame, None, graph, None)
        assert tracker.records[0].hot == tick
    assert tracker.stats["late_hot"] == 1
    assert rm14_core.THRESHOLD == -5.213
