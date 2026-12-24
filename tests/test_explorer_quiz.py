"""The explorer's quiz (lesson 9): embedded data equals viewer/quiz_v0.2.json, is well formed, and the page
scores, explains, locks answers and restarts correctly in a real browser when Playwright is available."""
from collections import Counter
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "viewer" / "explorer.html"
DATA = ROOT / "viewer" / "quiz_v0.2.json"


def embedded() -> dict:
    m = re.search(r'<script type="application/json" id="quizdata">(.*?)</script>', HTML.read_text(encoding="utf-8"), re.S)
    assert m
    return json.loads(m.group(1).replace("<\\/", "</"))


def test_embedded_quiz_matches_the_data_file():
    assert embedded() == json.loads(DATA.read_text(encoding="utf-8"))


def test_quiz_is_well_formed_and_balanced():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    qs = d["questions"]
    assert set(d) == {"source", "groups", "questions", "note"}
    assert [q["n"] for q in qs] == list(range(1, 31))
    assert len(set(d["groups"])) == len(d["groups"]) == 6
    assert Counter(q["group"] for q in qs) == {g: 5 for g in d["groups"]}
    for q in qs:
        assert set(q) == {"n", "group", "q", "opts", "limit", "correct", "why", "section", "miscon"}
        assert len(q["opts"]) == len(set(q["opts"])) == 4
        assert type(q["correct"]) is int and q["correct"] in range(4)
        assert isinstance(q["limit"], bool)
        for text in [q["q"], *q["opts"], q["why"], q["section"], q["miscon"]]:
            assert isinstance(text, str) and text.strip(), q["n"]
    assert sum(q["limit"] for q in qs) >= 6
    # Thirty answers cannot split evenly four ways.
    assert sorted(Counter(q["correct"] for q in qs).values()) == [7, 7, 8, 8]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_quiz_in_a_browser():
    r = subprocess.run(["node", str(ROOT / "viewer" / "check_quiz_browser.js")], capture_output=True, text=True,
                       timeout=120, cwd=ROOT)
    if r.stdout.strip() == "SKIP":
        pytest.skip("playwright not installed for node")
    res = json.loads(r.stdout.strip().splitlines()[-1])
    assert res["ok"] and r.returncode == 0, res
    assert res["choicesChecked"] == 120
    assert res["score"] == "Score 15 of 30 answered (30 questions)"
    assert res["after"] == "Score 0 of 0 answered (30 questions)"


# Checked against the white paper v1.0.23 and roadmap v1.9.9 on 2026-12-24. Changing an answer, even in both the data file
# and the page, must be a deliberate edit here too (Grok's review of PR 84 found a key change went unnoticed).
CHECKED_KEY = "BDBBCCDADDCCABDABABCDACAADBDAC"


def test_answer_key_is_the_checked_one():
    key = "".join("ABCD"[q["correct"]] for q in json.loads(DATA.read_text(encoding="utf-8"))["questions"])
    assert key == CHECKED_KEY


def test_teacher_key_matches_quiz():
    guide = (ROOT / "docs" / "TEACHER_GUIDE_Explorer_v0.1.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\d+) \| ([A-D]) \|", guide, re.M)
    assert rows == [(str(n), letter) for n, letter in enumerate(CHECKED_KEY, start=1)]


def test_quiz_text_is_always_escaped():
    """Every quiz field the lesson prints goes through esc(), so text with < or & cannot become markup."""
    src = HTML.read_text(encoding="utf-8")
    lesson = src[src.index('["9. Quiz"'):src.index("function renderLesson")]
    assert "const esc = (s) =>" in src
    for field in ("q.group", "q.q", "q.why", "q.miscon", "q.section"):
        uses = re.findall(r"(\w*)\(?\$\{([^}]*\b" + re.escape(field) + r"\b[^}]*)\}", lesson)
        assert uses, field
        for _, expr in uses:
            assert expr.strip() == f"esc({field})", (field, expr)
    assert "${esc(n)}" in lesson and "${n}" not in lesson
    assert "${esc(o)}" in lesson and "${o}" not in lesson
    # The embedded JSON must not be able to close its own script element.
    data = src[src.index('id="quizdata">') + len('id="quizdata">'):]
    data = data[:data.index("</script>")]
    assert "<" not in data.replace("<\\/", "")
