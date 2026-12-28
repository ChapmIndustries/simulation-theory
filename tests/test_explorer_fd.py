"""Quick cross-language checks with fresh Python inputs, plus the complete chart readout."""

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from experiments import walk_crossed8 as xb8
from experiments import walk_light6 as xb6
from simtheory.contracts.rational_phase_walk import rotate
from simtheory.contracts.walk_crossed import Crossed, shape

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests/fixtures"
NODE = shutil.which("node")
HTML = ROOT / "viewer/explorer.html"


def run_node(script, data):
    if not NODE:
        pytest.skip("needs Node")
    result = subprocess.run(
        [NODE, "-e", script],
        input=json.dumps(data),
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=180,
        check=True,
    )
    assert result.stderr == ""
    return json.loads(result.stdout)


def test_early_turning_light_against_full_mesh():
    # Independent off-checkpoint points, including the wrap in both directions.
    js = """
const lab = require('./viewer/walk_light_turn.js');
const cases = JSON.parse(require('fs').readFileSync(0,'utf8'));
const answer = cases.map(([tag,mode]) => {
  let a = lab.start(tag,mode);
  for (let i=0;i<3;i++) a = lab.step(a);
  return [lab.sample(a), ...[0,7,15].map(r =>
    [...a.e[r],...a.v[r],...a.j[r],a.b[r],...a.psi[r].flat()].map(x=>x.toString(16)))];
});
console.log(JSON.stringify(answer));
"""
    expected = []
    jobs = []
    for case in xb6.PLANES[2:]:
        for mode, label in zip(xb6.MODES, xb6.LABELS, strict=True):
            jobs.append([case.tag, label])
            grid = xb6.start(case, mode)
            initial = xb6.project(case, grid)[0]
            for _ in range(3):
                grid = grid.step()
            sample = round((xb6.project(case, grid)[0] / initial).real * (1 << 24))
            sites = []
            for r in (0, 7, 15):
                y = r if case.tag == "NE" else -r % 16
                i = 8 * y
                spin = [v for z in grid.psi[i].psi for v in rotate(z, y)]
                sites.append([format(v, "x") for v in (*grid.e[i], *grid.v[i], *grid.j[i], grid.b[i], *spin)])
            expected.append([sample, *sites])
    assert len(jobs) == 6
    assert run_node(js, jobs) == expected


@pytest.mark.parametrize("gauge", [0, 1])
def test_fresh_crossed_coefficients_and_clock(gauge):
    # This setting, clock and dense launch do not occur in the lesson fixture.
    n, e, b = 4, 127, -64
    w = Crossed(n, e, b, gauge)
    a = np.empty(shape(n), dtype=object)
    for j in range(a.size):
        a.flat[j] = (j % 7 - 3) * (2**99 + 5 * j * j)
    jobs = [n, e, b, gauge, list(map(str, a.flat))]
    expected = []
    for t in (255, 256, 257):
        a = w.step(a, t)
        expected.append(list(map(str, a.flat)))
    js = """
const {Crossed}=require('./viewer/walk_crossed_lab.js');
const [n,e,b,gauge,input] = JSON.parse(require('fs').readFileSync(0,'utf8'));
const w = new Crossed(n,e,b,gauge);
let a = input.map(BigInt);
console.log(JSON.stringify([255,256,257].map(t => {a=w.step(a,t); return a.map(String);})));
"""
    assert run_node(js, jobs) == expected


def test_every_displayed_speed_and_centre():
    rows = json.loads((FIX / "walk_crossed_lab.json").read_text())["cases"]
    assert len(rows) == 15
    expected, jobs = [], []
    for row in rows:
        b = row["b"]
        path = [tuple(map(int, pair)) for pair in row["path"]]
        assert len(path) == 121
        m = xb8.centres(path, 20)
        v = xb8.velocity(m, 20)
        turns = xb8.orbit(path, 20)[1] if b else None
        result = dict(m=[list(map(str, a)) for a in m], v=list(map(str, v)), turns=turns)
        assert result == {k: row[k] for k in result}
        expected.append(result)
        jobs.append([b, row["path"]])
    js = """
const lab=require('./viewer/walk_crossed_lab.js');
const cases=JSON.parse(require('fs').readFileSync(0,'utf8'));
const results=cases.map(([b,path])=>lab.analyse(path.map(p=>p.map(BigInt)),b));
console.log(JSON.stringify(results,(_,v)=>typeof v==="bigint"?String(v):v));
"""
    assert run_node(js, jobs) == expected


def test_prior_lesson_bytes():
    # Pins from 2688319, excluding only the changing navigation and quiz wiring.
    page = HTML.read_text(encoding="utf-8")
    blocks = re.findall(r'<script (?:type="application/json" )?id="([^"]+)">(.*?)</script>', page, re.S)
    names = (
        "stledger lattice_em walk_lab light_lab recoil_lab walk_plasma_lab walk_waves_lab "
        "xb4waves wavesquiz xb3periods plasmaquiz recoilquiz walk_light_lab xb5light lightquiz quizdata"
    ).split()
    old = [(k, v) for k, v in blocks if k in names]
    assert [k for k, _ in old] == names
    assert (
        hashlib.sha256("".join(v for _, v in old).encode()).hexdigest()
        == "13149150a9df8dadc0f21d51dd182f2a837c8e41c5d1ad1a3f732e88b08aeea0"
    )
    anchors = [
        (
            '  <section class="card" id="cutLab"',
            "</main>",
            "7768a878346b98940d7955efc746c16d4076b527c996b0e3bab1d6f9b81830cd",
        ),
        (
            "const LESSONS = [",
            '  ["14. Turning light"',
            "cdfc3171c9f66d1c37b2ea35f71f29a53305c31ad78ddbaa367aa875055cfe6f",
        ),
        (
            "function renderLesson()",
            "// Lesson 14.",
            "11ec9c47453031dc59a49498048202fb5da1f994eda02221bbf3ed5662e8d131",
        ),
    ]
    for start, end, expected in anchors:
        part = page[page.index(start) : page.index(end)].rstrip()
        assert hashlib.sha256(part.encode()).hexdigest() == expected


def test_stale_or_malformed_embedded_tracks(tmp_path, monkeypatch):
    from viewer import embed_explorer as embed

    page = HTML.read_text(encoding="utf-8")
    assert embed.render(page) == page
    stale = page.replace('id="xb8paths">[', 'id="xb8paths">[false,')
    assert stale != page and embed.render(stale) == page
    with pytest.raises(ValueError, match="Bad marker"):
        embed.render(page.replace('id="xb8paths"', 'id="missing"'))
    for name in ("walk_plasma_lab", "walk_waves_lab", "walk_light_lab", "walk_light_turn", "walk_crossed_lab"):
        shutil.copyfile(FIX / (name + ".json"), tmp_path / (name + ".json"))
    monkeypatch.setattr(embed, "PLASMA", tmp_path / "walk_plasma_lab.json")
    track = tmp_path / "walk_crossed_lab.json"
    pristine = track.read_text()
    for mutate in (
        lambda rows: rows.pop(),
        lambda rows: rows.reverse(),
        lambda rows: rows[0].update(published=True),
        lambda rows: rows[3].update(e=True),
        lambda rows: rows[0]["path"].pop(),
        lambda rows: rows[0]["path"][0].__setitem__(0, "1"),
        lambda rows: rows[0]["path"][1].__setitem__(0, "01"),
        lambda rows: rows[0]["path"][1].__setitem__(0, "9" * 40),
        lambda rows: rows[0]["path"][1].__setitem__(1, 1),
    ):
        records = json.loads(pristine)
        mutate(records["cases"])
        track.write_text(json.dumps(records))
        with pytest.raises(ValueError):
            embed.render(page)
