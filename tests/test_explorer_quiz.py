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
def test_quiz_in_a_browser():
    r = subprocess.run(["node", str(ROOT / "viewer" / "check_quiz_browser.js")], capture_output=True, text=True,
                       timeout=120, cwd=ROOT)
    if r.stdout.strip() == "SKIP":
        pytest.skip("playwright not installed for node")
    res = json.loads(r.stdout.strip().splitlines()[-1])
    assert res["ok"] and r.returncode == 0, res


# Answer key as checked against the white paper (run 2026-12-19). Changing an answer, even in both the data file
# and the page, must be a deliberate edit here too (Grok's review of PR 84 found a key change went unnoticed).
CHECKED_KEY = "BDBBCCDADDCCABDABABCDACA"


def test_answer_key_is_the_checked_one():
    key = "".join("ABCD"[q["correct"]] for q in json.loads(DATA.read_text())["questions"])
    assert key == CHECKED_KEY


def test_quiz_text_is_always_escaped():
    """Every quiz field the lesson prints goes through esc(), so text with < or & cannot become markup."""
    src = HTML.read_text()
    lesson = src[src.index('["9. Quiz"'):src.index("function renderLesson")]
    assert "const esc = (s) =>" in src
    for field in ("q.group", "q.q", "q.why", "q.miscon", "q.section"):
        uses = re.findall(r"(\w*)\(?\$\{([^}]*\b" + re.escape(field) + r"\b[^}]*)\}", lesson)
        assert uses, field
        for _, expr in uses:
            assert expr.strip() == f"esc({field})", (field, expr)
    assert "${esc(o)}" in lesson and "${o}" not in lesson
    # The embedded JSON must not be able to close its own script element.
    data = src[src.index('id="quizdata">') + len('id="quizdata">'):]
    data = data[:data.index("</script>")]
    assert "<" not in data.replace("<\\/", "")
