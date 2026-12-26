"""Check the original quiz, the recoil extension and all 132 choices on tab 11."""
from collections import Counter
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "viewer" / "explorer.html"
DATA = ROOT / "viewer" / "quiz_v0.2.json"
RECOIL = ROOT / "viewer" / "quiz_recoil.json"


def embedded(element: str) -> dict:
    src = HTML.read_text(encoding="utf-8")
    m = re.search(rf'<script type="application/json" id="{element}">(.*?)</script>', src, re.S)
    assert m
    return json.loads(m.group(1).replace("<\\/", "</"))


def test_embedded_quiz_matches_the_data_file():
    # Keep all of quiz v0.2 from cc75598, including its metadata. Normalize checkout line endings.
    original = DATA.read_text(encoding="utf-8")
    expected = "19246ddb7b929a9cf45914a77d53ddbb17285b52d9b24b302bb40e2fc8dc525c"
    assert hashlib.sha256(original.encode()).hexdigest() == expected
    assert embedded("quizdata") == json.loads(original)
    assert embedded("recoilquiz") == json.loads(RECOIL.read_text(encoding="utf-8"))


def test_quiz_is_well_formed_and_balanced():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    qs = d["questions"]
    assert set(d) == {"source", "groups", "questions", "note"}
    assert [q["n"] for q in qs] == list(range(1, 31))
    assert len(set(d["groups"])) == len(d["groups"]) == 6
    assert Counter(q["group"] for q in qs) == {g: 5 for g in d["groups"]}
    extra = json.loads(RECOIL.read_text(encoding="utf-8"))
    assert set(extra) == {"group", "questions"}
    assert extra["group"] and extra["group"] not in d["groups"]
    assert [q["n"] for q in extra["questions"]] == [31, 32, 33]
    assert all(q["group"] == extra["group"] for q in extra["questions"])
    assert any(q["limit"] for q in extra["questions"])
    combined = qs + extra["questions"]
    for q in combined:
        assert set(q) == {"n", "group", "q", "opts", "limit", "correct", "why", "section", "miscon"}
        assert len(q["opts"]) == len(set(q["opts"])) == 4
        assert type(q["correct"]) is int and q["correct"] in range(4)
        assert isinstance(q["limit"], bool)
        for text in [q["q"], *q["opts"], q["why"], q["section"], q["miscon"]]:
            assert isinstance(text, str) and text.strip(), q["n"]
    assert sum(q["limit"] for q in qs) >= 6
    # Thirty answers cannot split evenly four ways.
    assert sorted(Counter(q["correct"] for q in qs).values()) == [7, 7, 8, 8]
    assert sorted(Counter(q["correct"] for q in combined).values()) == [8, 8, 8, 9]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_quiz_in_a_browser():
    r = subprocess.run(["node", str(ROOT / "viewer" / "check_quiz_browser.js")], capture_output=True, text=True,
                       timeout=120, cwd=ROOT)
    if r.stdout.strip() == "SKIP":
        pytest.skip("playwright not installed for node")
    res = json.loads(r.stdout.strip().splitlines()[-1])
    assert res["ok"] and r.returncode == 0, res
    assert res["questions"] == 33
    assert res["choicesChecked"] == 132
    assert res["score"] == "Score 16 of 33 answered (33 questions)"
    assert res["after"] == "Score 0 of 0 answered (33 questions)"


# Checked against the white paper v1.0.23 and roadmap v1.9.9 on 2026-12-24. Changing an answer, even in both the data file
# and the page, must be a deliberate edit here too (Grok's review of PR 84 found a key change went unnoticed).
CHECKED_KEY = "BDBBCCDADDCCABDABABCDACAADBDAC"
RECOIL_KEY = "BDC"  # CoupledBlock v0.4, sections 1 and 3–5.


def test_answer_key_is_the_checked_one():
    key = "".join("ABCD"[q["correct"]] for q in json.loads(DATA.read_text(encoding="utf-8"))["questions"])
    assert key == CHECKED_KEY
    extension = json.loads(RECOIL.read_text(encoding="utf-8"))["questions"]
    assert "".join("ABCD"[q["correct"]] for q in extension) == RECOIL_KEY


def test_teacher_key_matches_quiz():
    guide = (ROOT / "docs" / "TEACHER_GUIDE_Explorer_v0.1.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\d+) \| ([A-D]) \|", guide, re.M)
    assert rows == [(str(n), letter) for n, letter in enumerate(CHECKED_KEY + RECOIL_KEY, start=1)]


def test_quiz_text_is_always_escaped():
    """Every quiz field the lesson prints goes through esc(), so text with < or & cannot become markup."""
    src = HTML.read_text(encoding="utf-8")
    lesson = src[src.index('["11. Quiz"'):src.index("function renderLesson")]
    assert "const esc = (s) =>" in src
    for field in ("q.group", "q.q", "q.why", "q.miscon", "q.section"):
        uses = re.findall(r"(\w*)\(?\$\{([^}]*\b" + re.escape(field) + r"\b[^}]*)\}", lesson)
        assert uses, field
        for _, expr in uses:
            assert expr.strip() == f"esc({field})", (field, expr)
    assert "${esc(n)}" in lesson and "${n}" not in lesson
    assert "${esc(o)}" in lesson and "${o}" not in lesson
    # The embedded JSON must not be able to close its own script element.
    for element in ("quizdata", "recoilquiz"):
        marker = f'id="{element}">'
        data = src[src.index(marker) + len(marker):]
        data = data[:data.index("</script>")]
        assert "<" not in data.replace("<\\/", "")
