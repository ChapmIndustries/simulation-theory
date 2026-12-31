"""Check quiz v0.2, six extensions and all 192 choices on tab 17."""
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
PLASMA = ROOT / "viewer" / "quiz_walk_plasma.json"
WAVES = ROOT / "viewer" / "quiz_walk_waves.json"
LIGHT = ROOT / "viewer" / "quiz_walk_light.json"
CROSS = ROOT / "viewer" / "quiz_walk_crossed.json"
TURN = ROOT / "viewer" / "quiz_walk_light_turn.json"


def embedded(element: str) -> str:
    src = HTML.read_text(encoding="utf-8")
    m = re.search(rf'<script type="application/json" id="{element}">(.*?)</script>', src, re.S)
    assert m
    return m.group(1)


def test_embedded_quiz_matches_the_data_file():
    # Pin the five existing sources AND their exact JSON in the base page at 2688319.
    # Normalize local checkout line endings before hashing.
    pins = [
        (DATA, "quizdata", "19246ddb7b929a9cf45914a77d53ddbb17285b52d9b24b302bb40e2fc8dc525c",
         "a2a74e432587348458014f2c65fcefffbdedc0914c6e1d0eeca6d66b0bd494da"),
        (RECOIL, "recoilquiz", "904bb79eae6676aeea23be81a5cdf6009d27268a2dbdc09edc049ef4537a9539",
         "a7f5d57425aa1a3b87b5c805449aa849f7904bf0bc127edbb466d0dc1a17d874"),
        (PLASMA, "plasmaquiz", "65a4ce0705f375b591c72c72c4f58a99764225df37708f1577387f59a5f1ac3f",
         "29d2d670a4d0ba307d5cd0617c818bac0983a1e56d2d0ecac386bcca7e3a90f2"),
        (WAVES, "wavesquiz", "21c244b040fc4e4d3fb9d1f1db169fe9a756cb5717d51ae6a31273d4e1ba6462",
         "da45c4b7221ea1031c84dafde44b6c6b5f93495084e62708f7932c76ab9a32d8"),
        (LIGHT, "lightquiz", "1eda5b5979a44c1b7bc088dcc058cf13081eeb961be959090f42e659145b70c1",
         "9f73ef02852569b3f49ed14ba5dcbdeaa81361b22f67b94bba2b9279585587f0"),
    ]
    for path, element, source_hash, payload_hash in pins:
        original = path.read_text(encoding="utf-8")
        payload = embedded(element)
        assert hashlib.sha256(original.encode()).hexdigest() == source_hash
        assert hashlib.sha256(payload.encode()).hexdigest() == payload_hash
        assert json.loads(payload) == json.loads(original)
    assert json.loads(embedded("crossquiz")) == json.loads(CROSS.read_text(encoding="utf-8"))
    assert json.loads(embedded("turnquiz")) == json.loads(TURN.read_text(encoding="utf-8"))


def test_quiz_is_well_formed_and_balanced():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    qs = d["questions"]
    assert set(d) == {"source", "groups", "questions", "note"}
    assert [q["n"] for q in qs] == list(range(1, 31))
    assert len(set(d["groups"])) == len(d["groups"]) == 6
    assert Counter(q["group"] for q in qs) == {g: 5 for g in d["groups"]}
    groups = set(d["groups"])
    combined = list(qs)
    for path, first in [(RECOIL, 31), (PLASMA, 34), (WAVES, 37), (LIGHT, 40), (TURN, 43), (CROSS, 46)]:
        extra = json.loads(path.read_text(encoding="utf-8"))
        assert set(extra) == {"group", "questions"}
        assert extra["group"] and extra["group"] not in groups
        groups.add(extra["group"])
        assert [q["n"] for q in extra["questions"]] == list(range(first, first + 3))
        assert all(q["group"] == extra["group"] for q in extra["questions"])
        assert any(q["limit"] for q in extra["questions"])
        combined.extend(extra["questions"])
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
    assert sorted(Counter(q["correct"] for q in combined[:33]).values()) == [8, 8, 8, 9]
    assert Counter(q["correct"] for q in combined[:36]) == {i: 9 for i in range(4)}
    assert sorted(Counter(q["correct"] for q in combined[:39]).values()) == [9, 10, 10, 10]
    assert sorted(Counter(q["correct"] for q in combined[:42]).values()) == [10, 10, 11, 11]
    assert sorted(Counter(q["correct"] for q in combined[:45]).values()) == [11, 11, 11, 12]
    assert Counter(q["correct"] for q in combined) == {i: 12 for i in range(4)}


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_quiz_in_a_browser():
    r = subprocess.run(["node", str(ROOT / "viewer" / "check_quiz_browser.js")], capture_output=True, text=True,
                       timeout=900, cwd=ROOT)
    if r.stdout.strip() == "SKIP":
        pytest.skip("playwright not installed for node")
    assert r.stdout.strip(), r.stderr
    res = json.loads(r.stdout.strip().splitlines()[-1])
    assert res["ok"] and r.returncode == 0, res
    assert res["questions"] == 48
    assert res["choicesChecked"] == 192
    assert res["score"] == "Score 24 of 48 answered (48 questions)"
    assert res["after"] == "Score 0 of 0 answered (48 questions)"


# Checked against the white paper v1.0.23 and roadmap v1.9.9 on 2026-12-24. Changing an answer, even in both the data file
# and the page, must be a deliberate edit here too (Grok's review of PR 84 found a key change went unnoticed).
CHECKED_KEY = "BDBBCCDADDCCABDABABCDACAADBDAC"
RECOIL_KEY = "BDC"  # CoupledBlock v0.4, sections 1 and 3–5.
PLASMA_KEY = "CAB"  # RationalPhaseWalk v0.1, sections 2 and 4, and XB-3 measured periods.
WAVES_KEY = "DBA"  # RationalPhaseWalk v0.2, local continuity, and XB-4 period table and scope.
LIGHT_KEY = "CAD"  # XB-5, Driving the medium from rest and What the fit can establish.
CROSS_KEY = "ACB"  # XB-8 reversal, moving centres, and point launch.
TURN_KEY = "BDC"  # XB-6, measured SE-NE split, controls and distinct packet experiment.


def test_answer_key_is_the_checked_one():
    key = "".join("ABCD"[q["correct"]] for q in json.loads(DATA.read_text(encoding="utf-8"))["questions"])
    assert key == CHECKED_KEY
    extension = json.loads(RECOIL.read_text(encoding="utf-8"))["questions"]
    assert "".join("ABCD"[q["correct"]] for q in extension) == RECOIL_KEY
    plasma = json.loads(PLASMA.read_text(encoding="utf-8"))["questions"]
    assert "".join("ABCD"[q["correct"]] for q in plasma) == PLASMA_KEY
    waves = json.loads(WAVES.read_text(encoding="utf-8"))["questions"]
    assert "".join("ABCD"[q["correct"]] for q in waves) == WAVES_KEY
    light = json.loads(LIGHT.read_text(encoding="utf-8"))["questions"]
    assert "".join("ABCD"[q["correct"]] for q in light) == LIGHT_KEY
    turn = json.loads(TURN.read_text(encoding="utf-8"))["questions"]
    assert "".join("ABCD"[q["correct"]] for q in turn) == TURN_KEY
    crossed = json.loads(CROSS.read_text(encoding="utf-8"))["questions"]
    assert "".join("ABCD"[q["correct"]] for q in crossed) == CROSS_KEY


def test_teacher_key_matches_quiz():
    guide = (ROOT / "docs" / "TEACHER_GUIDE_Explorer_v0.1.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\d+) \| ([A-D]) \|", guide, re.M)
    key = CHECKED_KEY + RECOIL_KEY + PLASMA_KEY + WAVES_KEY + LIGHT_KEY + TURN_KEY + CROSS_KEY
    assert rows == [(str(n), letter) for n, letter in enumerate(key, start=1)]


def test_quiz_text_is_always_escaped():
    """Every quiz field the lesson prints goes through esc(), so text with < or & cannot become markup."""
    src = HTML.read_text(encoding="utf-8")
    lesson = src[src.index('["17. Quiz"'):src.index("function renderLesson")]
    assert "const esc = (s) =>" in src
    for field in ("q.group", "q.q", "q.why", "q.miscon", "q.section"):
        uses = re.findall(r"(\w*)\(?\$\{([^}]*\b" + re.escape(field) + r"\b[^}]*)\}", lesson)
        assert uses, field
        for _, expr in uses:
            assert expr.strip() == f"esc({field})", (field, expr)
    assert "${esc(n)}" in lesson and "${n}" not in lesson
    assert "${esc(o)}" in lesson and "${o}" not in lesson
    # The embedded JSON must not be able to close its own script element.
    for element in ("quizdata", "recoilquiz", "plasmaquiz", "wavesquiz", "lightquiz", "turnquiz", "crossquiz"):
        marker = f'id="{element}">'
        data = src[src.index(marker) + len(marker):]
        data = data[:data.index("</script>")]
        assert "<" not in data.replace("<\\/", "")
