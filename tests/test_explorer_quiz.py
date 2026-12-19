"""The explorer's quiz (lesson 9): embedded data equals viewer/quiz_v0.1.json, is well formed, and the page
scores, explains, locks answers and restarts correctly in a real browser when Playwright is available."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "viewer" / "explorer.html"
DATA = ROOT / "viewer" / "quiz_v0.1.json"


def embedded() -> dict:
    m = re.search(r'<script type="application/json" id="quizdata">(.*?)</script>', HTML.read_text(), re.S)
    assert m
    return json.loads(m.group(1).replace("<\\/", "</"))


def test_embedded_quiz_matches_the_data_file():
    assert embedded() == json.loads(DATA.read_text())


def test_quiz_is_well_formed_and_balanced():
    d = json.loads(DATA.read_text())
    qs = d["questions"]
    assert [q["n"] for q in qs] == list(range(1, 25)) and len(d["groups"]) == 6
    for g in d["groups"]:
        assert sum(q["group"] == g for q in qs) == 4
    for q in qs:
        assert len(q["opts"]) == 4 and len(set(q["opts"])) == 4 and q["correct"] in range(4)
        assert q["why"] and q["section"] and q["miscon"]
    assert sum(q["limit"] for q in qs) >= 6
    counts = [sum(q["correct"] == k for q in qs) for k in range(4)]
    assert max(counts) <= 8, counts  # no letter a guesser can lean on


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_quiz_in_a_browser(tmp_path):
    script = tmp_path / "quiz.js"
    script.write_text(r"""
let pw; try { pw = require('playwright'); } catch (e) { console.log('SKIP'); process.exit(0); }
(async () => {
  const b = await pw.chromium.launch(); const p = await b.newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto('file://' + process.argv[2]);
  await p.click('#tabs button[data-l="8"]');
  const Q = await p.evaluate(() => QUIZ.questions);
  const out = [];
  for (let i = 0; i < Q.length; i++) {
    const pick = i % 2 ? Q[i].correct : (Q[i].correct + 1) % 4;
    await p.click(`button[data-qa="${pick}"]`);
    const t = await p.textContent('#lesson');
    out.push([t.includes(i % 2 ? 'Right.' : 'Not quite'), t.includes(Q[i].why.slice(0, 40))]);
    if (await p.isDisabled(`button[data-qa="${(pick + 1) % 4}"]`) !== true) out.push([false, 'not locked']);
    if (i < Q.length - 1) await p.click('button[data-qnav="1"]');
  }
  const score = await p.textContent('#qscore');
  await p.click('button[data-qrestart]');
  const after = await p.textContent('#qscore');
  console.log(JSON.stringify({ out, score, after, errs }));
  await b.close();
})();
""")
    r = subprocess.run(["node", str(script), str(HTML)], capture_output=True, text=True, timeout=120, cwd=ROOT)
    if r.stdout.strip() == "SKIP":
        pytest.skip("playwright not installed for node")
    res = json.loads(r.stdout.strip().splitlines()[-1])
    assert res["errs"] == []
    assert all(a is True and b is True for a, b in res["out"]), res["out"]
    assert res["score"].startswith("Score 12 of 24")
    assert res["after"].startswith("Score 0 of 0")
