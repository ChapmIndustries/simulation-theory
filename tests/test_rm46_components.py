"""NF M9. Run wherever PR 151's RM-46 experiment is present."""

import csv
import math
from importlib import import_module
from pathlib import Path

import pytest


@pytest.mark.skipif(
    not (Path(__file__).resolve().parents[1] / "experiments/rm46_methane_path.py").is_file(),
    reason="RM-46 is on PR 151 until integration",
)
def test_peak_components_match_isolated_fragments() -> None:
    m = import_module("experiments.rm46_methane_path")

    def table(label: str) -> list[dict[str, str]]:
        with (m.RUNS / f"{m.PREFIX}_{label}.tsv").open(encoding="ascii") as stream:
            return list(csv.DictReader(stream, delimiter="\t"))

    peaks = {row["X"]: row for row in table("barriers")}
    images = {(row["X"], row["i"]): row for row in table("paths")}
    assert set(peaks) == {"H", "O", "OH"}
    for channel in m.CHANNELS:
        saved = peaks[channel.name]
        row = images[channel.name, saved["peak_i"]]
        image = m.Image(*(int(row[k]) for k in ("r_Q", "s_Q", "w_Q")))
        sites = m.points(channel, image)
        species = m.CH4 + channel.reagent
        reagent = tuple(range(5, len(sites)))

        def isolated(ids: tuple[int, ...], xyz=sites, sp=species) -> int:
            graph = m.mixed.neighbours(m.BOX, tuple(xyz[i] for i in ids))
            return m.valence.evaluate(tuple(sp[i] for i in ids), graph).potential

        methane = isolated((0, 1, 2, 3, 4))
        x, hx = isolated(reagent), isolated((1, *reagent))
        zero, peak = int(saved["zero_U"]), int(row["energy_U"])
        actual = m.components(channel, image, zero)
        assert actual == (methane + x - zero, hx - x, peak - methane - hx)
        for value, key in zip(actual, ("distortion_eV", "association_eV", "residual_eV"), strict=True):
            assert math.isclose(value / m.U, float(saved[key]), rel_tol=0, abs_tol=5.1e-11)
