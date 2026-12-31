"""Offline round trips for RM-10/14. Short fixtures exercise plumbing, not registered outcomes."""

from __future__ import annotations

import json
from dataclasses import replace
from hashlib import sha256
from itertools import product
from pathlib import Path

import pytest

from simtheory import ignited as ig
from simtheory import rm10_core as rm10
from simtheory import rm14_analysis as analysis
from simtheory import rm14_core as run
from simtheory import rm14_mechanism as mechanism
from simtheory import water_census as wc
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import blocks
from simtheory.contracts.reactive_subcycle import Subcycle

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def _project(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)


def test_coasting_atom_checkpoint_and_refresh(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # The free atom has a zero hot reference and no impulse. Redraws
    # can change the kinetic term only by the heat charged to the bath.
    atom = b.State(96 * b.Q, (b.H,), (b.ZERO,), (b.ZERO,))
    path = tmp_path / "atom.json"
    monkeypatch.setattr(rm10, "source", lambda: atom)
    monkeypatch.setattr(rm10, "census", lambda gas: wc.census(gas.species, ())[0])
    rm10.prepare(path)
    rows = [json.loads(r) for r in capsys.readouterr().out.splitlines()]
    assert [r["prepared"] for r in rows[:-1]] == list(range(512, 3073, 512))
    assert rows[-1]["file_sha256"] == sha256(path.read_bytes()).hexdigest()
    end = replace(atom, tick=3072 * 8)
    expected = blocks.Boundary(Subcycle(8, end), 0, ig.BAND)
    assert json.loads(path.read_bytes())["root"] == rows[-1]["preparation_root"] == expected.root()

    monkeypatch.setattr(rm10, "initial", lambda case, path: atom)
    monkeypatch.setattr(rm10, "LENGTH", 256)
    monkeypatch.setattr(rm10, "STRIDE", 2)
    rm10.run("fresh", 6, path)
    first, progress, last = map(json.loads, capsys.readouterr().out.splitlines())
    assert last["complete"] and last["coasts"] == 256 and last["peak_num"] == 0
    assert progress["block"] == 256 and progress["trace"] == last["trace"]
    assert last["quarter_sums"] == [[32] + [0] * 9] * 4
    assert last["heat_num"] != 0 and last["heat_num"] + last["last_num"] == first["a0"]
    final_p = ig.redraw(atom, (b.ZERO,), 291230, 192).momentum()
    assert [p + r for p, r in zip(final_p, last["recoil"], strict=True)] == first["initial_p"]


def test_score_uses_matched_starts_and_last_half(tmp_path: Path) -> None:
    # Per observation, H + HO2 is replaced by H2O + O. Both sides
    # retain exactly 256 H and 128 O, including the 63 O2 spectators.
    before = [255, 0, 0, 63, 0, 0, 1, 0, 0, 0]
    after = [254, 1, 0, 63, 0, 1, 0, 0, 0, 0]
    kin = round(1500 * 128 / ig.temp(1))
    paths: list[Path] = []
    for case, version in product(("fresh", "ignited"), (6, 7)):
        quarters = [before, before, after, after] if (case, version) == ("ignited", 7) else [before] * 4
        initial = dict(reg=ig.REG, centered=case)
        final = dict(case=case, version=version, reg=ig.REG, complete=True, peak_num=0, kin_sum=kin,
                     quarter_sums=[[32 * n for n in row] for row in quarters])
        p = tmp_path / f"{case}-{version}.jsonl"
        p.write_text(json.dumps(initial) + "\n" + json.dumps(final) + "\n")
        paths.append(p)
    result = rm10.score(paths)
    assert result["P"] and result["B"]
    assert result["pairs"]["ignited"]["delta64"][5:7] == [64, -64]
    assert result["pairs"]["fresh"]["delta64"] == [0] * 10
    paths[-1].write_text(paths[-1].read_text().replace('"centered": "ignited"', '"centered": "other"'))
    with pytest.raises(ValueError, match="unmatched starts"):
        rm10.score(paths)


def _fixture(path: Path, monkeypatch: pytest.MonkeyPatch) -> b.State:
    # Six isolated HOO molecules and free spectators. Keep the original
    # 384 permanent IDs and box, with spacing of 3 Å between free atoms.
    gas = ig.source()
    monkeypatch.setattr(ig, "source", lambda: gas)
    q = b.Q
    x = [(a * q, c * q, d * q) for a, c, d in product(range(0, 24, 3), repeat=3)]
    h = [i for i, e in enumerate(gas.species) if e == b.H]
    o = [i for i, e in enumerate(gas.species) if e == b.O]
    points = x[:384]
    for i in range(6):
        center = (21 * q, (2 + i * 3) * q, 4 * q)
        points[o[2 * i]] = center
        points[h[i]] = (center[0] - q, center[1], center[2])
        points[o[2 * i + 1]] = (center[0] + q // 3, center[1], center[2] + 13 * q // 10)
    hot = replace(gas, x=tuple(points), tick=3072 * 8)
    boundary = blocks.Boundary(Subcycle(8, hot), 0, ig.BAND)
    path.write_text(json.dumps(dict(x=hot.x, p=hot.p, reg=ig.REG, ref=0, root=boundary.root())))
    monkeypatch.setattr(run, "CHECKPOINT", sha256(path.read_bytes()).hexdigest())
    monkeypatch.setattr(run, "ORIGIN", boundary.root())
    return replace(gas, x=hot.x, p=analysis.ZERO)


def test_movie_and_analysis(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    checkpoint = tmp_path / "hot.json"
    gas = _fixture(checkpoint, monkeypatch)
    period, seed, end = 64, run.SEEDS[0], 128

    # One real PEROXIDE block. Its expanded packets should match eight
    # uncompressed steps, including the synchronized momenta of free IDs.
    short = tmp_path / "capture"
    run.run(256, seed, short, checkpoint, target=8)
    f = run.law.forces(gas)
    initial = ig.redraw(gas, f.kick, seed, 0)
    assert set(run.law.schedule(initial)) == {1, 8}
    cycle = Subcycle(8, initial)
    frames = sha256((short / "frames").read_bytes()).hexdigest()
    for tick, (frame, after) in enumerate(analysis.packets(short, 8, 256, gas, frames)):
        now = cycle.frame
        forces = run.law.forces(now)
        assert frame == replace(now, p=b.plus(now.p, forces.kick)) and after is None
        if tick < 8:
            cycle, _ = cycle._advance(forces)
    assert cycle.frame.tick == 8

    # Script a geometry-only tape, not a dynamical trajectory. Each H
    # leaves its O2, crosses 2.5 Å inward, then returns to the same O.
    folder = analysis.cell(tmp_path, period, seed)
    folder.mkdir()
    monkeypatch.setattr(analysis, "common", lambda work: end)
    ids = [i for i, e in enumerate(gas.species) if e == b.H][:6]

    def shift(d: int) -> b.State:
        points = list(gas.x)
        for i in ids:
            x, y, z = points[i]
            points[i] = (x - d * b.Q, y, z)
        return replace(gas, x=tuple(points))

    positions = [gas, shift(1), shift(2)]
    bonds = [run.law.forces(frame).bonds for frame in positions]
    with (folder / "frames").open("wb") as binary, (folder / "graphs").open("wb") as graphs:
        movie = run.Movie(binary, graphs)
        for t in range(end + 1):
            slot = 0 if t in (0, 1, 63, 64, 127, 128) else 1 if t in (62, 126) else 2
            movie.put(t, positions[slot].x, gas.p, bonds[slot])
            if t == period:
                movie.put(-t, gas.x, b.plus(initial.p, f.kick), bonds[slot])
    row = dict(
        t=end, counts=ig.census(gas), kin=0, reg=run.REG, period=period, seed=seed,
        frames=movie.fhash.hexdigest(), graphs=movie.ghash.hexdigest(), a0=0, last=0, heat=0, peak=0,
    )
    (folder / "audit").write_text(json.dumps(row) + "\n")
    analysis.analyse(tmp_path, period, seed, detail=True, checkpoint=checkpoint)
    report = json.loads((folder / "summary.json").read_bytes())
    assert report["exposure"] == 36 and report["hits"] == 6
    assert report["n"] == 18 and report["returns"] == [0, 12, 12]
    assert report["stats"]["direct"] == report["stats"]["spatial_hit_side"] == 12
    (tmp_path / (analysis.PREFIX + "results.json")).write_text(json.dumps(dict(cells=[report])))
    exits, ancestry = mechanism.follow_exits(tmp_path, tmp_path)
    assert len(exits.splitlines()) == 13 and len(ancestry.splitlines()) == 19
    assert ancestry.count("\tinward\tinitial_HO2\t") == 12
    assert exits.count("\tHO2->H+O2\t61\t61\t0\t3.0\t1\t.") == 6
    assert exits.count("\tHO2->H+O2\t62\t62\t0\t3.0\t.\t.") == 6
    header, body = (folder / "phase.tsv").read_bytes().split(b"\n", 1)
    assert header + b"\n" == analysis.DETAIL.encode()
    assert sha256(body).hexdigest() == report["observations"]
    assert len(body.splitlines()) == report["exposure"] + report["hits"]
    assert run.start(checkpoint) == gas
    checkpoint.write_bytes(checkpoint.read_bytes() + b" ")
    with pytest.raises(ValueError, match="checkpoint digest"):
        run.start(checkpoint)


def test_rescore_shipped_summaries(tmp_path: Path) -> None:
    runs = ROOT / "runs"
    prefix = analysis.PREFIX
    cells = json.loads((runs / (prefix + "results.json")).read_bytes())["cells"]
    tables = {k: (runs / (prefix + k + ".tsv")).read_text().splitlines(keepends=True) for k in analysis.HEADERS}
    for row in cells:
        p, s = row["P"], row["seed"]
        folder = analysis.cell(tmp_path, p, s)
        folder.mkdir()
        (folder / "summary.json").write_text(json.dumps(row))
        (folder / "audit").write_text(json.dumps(dict(t=row["ran"])))
        for name, lines in tables.items():
            (folder / name).write_text("".join(r for r in lines if r.startswith(f"{p}\t{s}\t")))
    out = tmp_path / "scored"
    analysis.score(tmp_path, out)
    for name in ("results.json", "cells.tsv", "hist.tsv", "spells.tsv", "bath.tsv"):
        assert (out / (prefix + name)).read_bytes() == (runs / (prefix + name)).read_bytes()
    # Python 3.12 changed sum() for floats. Permit last-place differences
    # only in descriptive statistics, keeping exact registered files above.
    expected = (runs / (prefix + "diagnostics.tsv")).read_text().splitlines()
    for actual, reference in zip(mechanism.describe(out).splitlines(), expected, strict=True):
        if actual != reference:
            key, value = actual.rsplit("\t", 1)
            label, target = reference.rsplit("\t", 1)
            assert key == label and "." in target and float(value) == pytest.approx(float(target), rel=1e-14)
