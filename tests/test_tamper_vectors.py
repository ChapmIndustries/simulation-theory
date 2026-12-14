"""The file of tampered chains (tests/golden/tampered_chains_v0_1.json; spec section 10).

The file gives, for 510 command lines of the verify tool, the exit status and verdict every validator
must produce. Its expectations are written down by the generator from how each case was made, not by
running a validator. Here:
  1. the committed file is exactly what experiments/tamper_vectors.py builds, and it is well formed;
  2. the Python verify tool (reference ledger), the C tool and the Go tool each pass every case;
  3. the stand-alone checker (impl/check_validator.py, no project imports) reports the same, and
     fails tools that are wrong in simple ways (always ok, always reject, right verdict but wrong
     exit status, forgiving about carriage returns);
  4. the two faults the file found on its first run stay fixed;
  5. single faults planted in the source of each tool (C, Go, Python) are each caught by the file.
"""

import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from simtheory import verify_tool as V

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "tests" / "golden" / "tampered_chains_v0_1.json"
CC = shutil.which(os.environ.get("CC", "cc")) or shutil.which("gcc") or shutil.which("clang")
GO = shutil.which("go") or shutil.which("go", path="/usr/local/go/bin")
DOC = json.loads(FILE.read_text())
CASES = DOC["cases"]


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


checker = _load(ROOT / "impl" / "check_validator.py", "check_validator")


def _stdin(case):
    return bytes.fromhex(case["stdin_hex"]) if "stdin_hex" in case else case["stdin"].encode()


def test_committed_file_is_what_the_generator_builds():
    gen = _load(ROOT / "experiments" / "tamper_vectors.py", "tamper_vectors")
    assert gen.render(gen.build()) == FILE.read_text()


def test_file_is_well_formed_and_covers_every_kind_of_damage():
    assert DOC["format"] == "tampered-chains v0.1"
    assert len({c["id"] for c in CASES}) == len(CASES) == sum(DOC["counts"].values()) == 510
    assert set(DOC["counts"]) == {"honest", "field", "rehashed", "fork", "structure", "parameters", "producer",
                                  "malformed", "boundary", "usage"}
    for c in CASES:
        assert set(c) == {"id", "group", "what", "args", "exit", "stdout"} | ({"stdin_hex"} if "stdin_hex" in c else {"stdin"})
        assert (c["args"][0] == "--verify" or c["group"] == "usage") and all(type(a) is str for a in c["args"])
        if c["exit"] == 0:
            assert c["stdout"].startswith("ok ")
        elif c["exit"] == 4:
            assert c["stdout"].startswith("reject ")
        else:
            assert c["exit"] == 2 and c["stdout"] is None and c["group"] == "usage"
    by = {}
    for c in CASES:
        by.setdefault(c["id"].split("/")[0], set()).add(c["group"])
    full = {name: g for name, g in by.items() if "boundary" not in g and name not in ("usage", "r3-long")}
    assert len(full) == 4 and all(len(g) == 8 for g in full.values())  # four short chains, every group
    assert sum(g == {"boundary"} for g in by.values()) == 4  # the chains added for single rules in version 0.2
    assert by["r3-long"] == {"honest", "field", "rehashed", "fork"}
    # every one of the 8 (ruleset 1) and 11 (ruleset 3) fields is damaged with and without re-hashing
    assert sum(c["group"] == "field" for c in CASES) == 2 * 9 + 2 * 12 + 1
    assert sum(c["group"] == "rehashed" for c in CASES) == 2 * 8 + 2 * 12 + 2
    # the long chain is damaged late: a validator that stops recomputing after a few blocks fails
    assert sorted(int(c["stdout"].split()[1]) for c in CASES if c["id"].startswith("r3-long/")) == [39, 43, 46, 48, 48]


@pytest.mark.parametrize("group", sorted(DOC["counts"]))
def test_python_verify_tool_passes_every_case(group):
    for c in (c for c in CASES if c["group"] == group):
        try:
            got = V.verdict(c["args"], _stdin(c))
        except V.Unusable:
            got = (2, None)
        assert got == (c["exit"], c["stdout"]), c["id"]


def test_python_tool_command_line(monkeypatch, capsys):
    for c in (CASES[0], next(c for c in CASES if c["group"] == "rehashed"), CASES[-1]):
        monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(_stdin(c))))
        assert V.main(c["args"]) == c["exit"]
        out = capsys.readouterr()
        assert out.out.strip() == (c["stdout"] or "") and bool(out.err) == (c["exit"] == 2)
    for args in ([], ["--forced", "0", "1", "ab" * 32, "8", "8", "1", "2"], ["--verify", "--forced", "0"],
                 ["--verify", "--verify", "ab" * 32, "8", "8", "1", "2"]):
        with pytest.raises(V.Unusable):
            V.parse_args(args)
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    c = CASES[0]
    p = subprocess.run([sys.executable, "-m", "simtheory.verify_tool", *c["args"]], input=_stdin(c), capture_output=True,
                       env=env)
    assert (p.returncode, p.stdout.decode().strip()) == (0, c["stdout"])


@pytest.fixture(scope="module")
def c_binary(tmp_path_factory):
    if CC is None:
        pytest.skip("no C compiler")
    out = tmp_path_factory.mktemp("c_tamper") / "stledger"
    flags = ["-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic"]
    if os.environ.get("ST_SANITIZE"):
        flags += ["-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"]
    subprocess.run([CC, *flags, "-o", str(out), str(ROOT / "impl" / "c" / "stledger.c")], check=True)
    return out


@pytest.fixture(scope="module")
def go_binary(tmp_path_factory):
    if GO is None:
        pytest.skip("Go toolchain not installed")
    tmp = tmp_path_factory.mktemp("go_tamper")
    env = dict(os.environ, GOCACHE=str(tmp / "cache"), GOFLAGS="-mod=mod", GO111MODULE="off")
    subprocess.run([GO, "build", "-o", str(tmp / "ledger"), str(ROOT / "impl" / "go" / "main.go")], check=True, env=env)
    return tmp / "ledger"


def test_c_validator_passes_every_case(c_binary):
    total, failures = checker.check(FILE, [str(c_binary)])
    assert total == 510 and failures == []


def test_go_validator_passes_every_case(go_binary):
    total, failures = checker.check(FILE, [str(go_binary)])
    assert total == 510 and failures == []


def _fake(tmp_path, name, body):
    """A stand-in verify tool: a Python script that sees (args, stdin bytes) and returns (status, line)."""
    script = tmp_path / f"{name}.py"
    script.write_text(
        "import sys\n"
        f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
        "from simtheory import verify_tool as V\n"
        "args, data = sys.argv[1:], sys.stdin.buffer.read()\n"
        "def honest(data=data):\n"
        "    try:\n"
        "        return V.verdict(args, data)\n"
        "    except V.Unusable:\n"
        "        return 2, ''\n"
        f"{body}\n"
        "print(line)\n"
        "sys.exit(status)\n")
    return [sys.executable, str(script)]


@pytest.mark.parametrize("name, body, at_least", [
    ("always_ok", "status, line = 0, 'ok 0'", 50),
    ("always_reject", "status, line = 4, 'reject 0'", 5),
    ("exit_zero", "status, line = honest()\nstatus = 0", 50),          # right words, wrong exit status
    ("usage_as_reject", "status, line = honest()\nif status == 2: status, line = 4, 'reject 0'", 30),
    ("no_space_before_note", "status, line = honest()\nline += '(note)'", 50),
    ("verdict_on_second_line", "status, line = honest()\nline = 'checking\\n' + line", 50),
    ("forgives_cr", "status, line = honest(data.replace(b'\\r', b''))", 8),
    ("upper_hex", "status, line = honest(data.lower())", 12),
    ("strips_lines", "status, line = honest(b'\\n'.join(x.strip(b' ') for x in data.split(b'\\n')))", 8),
])
def test_checker_fails_wrong_tools(tmp_path, name, body, at_least):
    sample = [c for i, c in enumerate(CASES) if i % 9 == 0 or c["group"] == "usage"
              or "carriage" in c["id"] or "upper" in c["id"] or "-space" in c["id"]]
    failed = [c["id"] for c in sample if not checker.run_case(_fake(tmp_path, name, body), c)[0]]
    assert len(failed) >= at_least, (name, failed)
    if name == "forgives_cr":
        assert all("carriage-return" in f for f in failed) and len(failed) == 8
    if name == "usage_as_reject":
        assert all(f.startswith("usage/") for f in failed)


def test_checker_command_line(tmp_path, c_binary):
    cmd = [sys.executable, str(ROOT / "impl" / "check_validator.py")]
    small = dict(DOC, cases=CASES[:6] + CASES[-2:])
    f = tmp_path / "small.json"
    f.write_text(json.dumps(small))
    good = subprocess.run([*cmd, str(f), str(c_binary)], capture_output=True, text=True)
    assert good.returncode == 0 and good.stdout.strip() == "8 of 8 cases pass"
    bad = subprocess.run([*cmd, str(f), *_fake(tmp_path, "ok", "status, line = 0, 'ok 0'")], capture_output=True, text=True)
    assert bad.returncode == 1 and "FAIL" in bad.stdout and "of 8 cases pass" in bad.stdout
    assert subprocess.run(cmd, capture_output=True).returncode == 2


def test_checker_allows_a_note_after_the_verdict(tmp_path):
    tool = _fake(tmp_path, "note", "status, line = honest()\nline += ' (a note for people)' if status != 2 else ''")
    assert all(checker.run_case(tool, c)[0] for c in CASES[::40])


C_MUTANTS = [
    ("drops a carriage return before the newline", "    buf[n] = '\\0';\n    return 1;",
     "    if (n && buf[n - 1] == '\\r') n--;\n    buf[n] = '\\0';\n    return 1;"),
    ("takes an upper-case producer", "if (*c >= 'A' && *c <= 'F') bad = 1;", "if (*c >= 'A' && *c <= 'F') bad = 0;"),
    ("does not compare the line", "if (bad || strcmp(mine, claim)) {", "if (bad) {"),
    ("compares only the first 70 characters", "if (bad || strcmp(mine, claim)) {", "if (bad || strncmp(mine, claim, 70)) {"),
    ("genesis may name a producer", "else if (h->height == 0 && memcmp(h->producer, zero, 32)) bad = 1;", ""),
    ("--forced may come before --verify", "&& !verify && !forced) verify = 1;", "&& !verify) verify = 1;"),
]
GO_MUTANTS = [
    ("default line reader (drops carriage returns)", "\tscanner.Split(func(", "\t_ = (func("),
    ("upper-case hex accepted", "(c >= 'a' && c <= 'f')", "(c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F')"),
    ("block hash not compared", "if !bytesEqual(cl.hash, newBH) || ", "if "),
]


def _failed_ids(command):
    return [fid for fid, *_ in checker.check(FILE, command)[1]]


@pytest.mark.parametrize("what, old, new", C_MUTANTS, ids=[m[0] for m in C_MUTANTS])
def test_file_catches_a_fault_planted_in_the_c_tool(tmp_path, what, old, new):
    if CC is None:
        pytest.skip("no C compiler")
    src = (ROOT / "impl" / "c" / "stledger.c").read_text()
    assert src.count(old) == 1, what
    (tmp_path / "m.c").write_text(src.replace(old, new))
    subprocess.run([CC, "-std=c99", "-O1", "-o", str(tmp_path / "m"), str(tmp_path / "m.c")], check=True)
    assert _failed_ids([str(tmp_path / "m")]), what


@pytest.mark.parametrize("what, old, new", GO_MUTANTS, ids=[m[0] for m in GO_MUTANTS])
def test_file_catches_a_fault_planted_in_the_go_tool(tmp_path, what, old, new):
    if GO is None:
        pytest.skip("Go toolchain not installed")
    src = (ROOT / "impl" / "go" / "main.go").read_text()
    assert src.count(old) >= 1, what
    (tmp_path / "main.go").write_text(src.replace(old, new))
    env = dict(os.environ, GOCACHE=str(tmp_path / "cache"), GOFLAGS="-mod=mod", GO111MODULE="off")
    subprocess.run([GO, "build", "-o", str(tmp_path / "m"), str(tmp_path / "main.go")], check=True, env=env)
    assert _failed_ids([str(tmp_path / "m")]), what


@pytest.mark.parametrize("what, name, value", [
    ("upper-case hex accepted", "_HEX64", __import__("re").compile(r"[0-9a-fA-F]{64}\Z")),
    ("carriage return dropped", "_parse_line", lambda line, forced, f=V._parse_line: f(line.rstrip(b"\r"), forced)),
    ("spaces at the ends dropped", "_parse_line", lambda line, forced, f=V._parse_line: f(line.strip(b" "), forced)),
])
def test_file_catches_a_fault_planted_in_the_python_tool(monkeypatch, what, name, value):
    """Laxer number parsing is not in this list: the Python and C tools compare the text of the line with
    the text they would have written, so a non-canonical number can never match (checked by hand)."""
    monkeypatch.setattr(V, name, value)
    wrong = 0
    for c in CASES:
        if c["group"] in ("malformed", "producer"):
            wrong += V.verdict(c["args"], _stdin(c)) != (c["exit"], c["stdout"])
    assert wrong, what


def test_faults_the_file_found_stay_fixed(c_binary):
    """First run of the file, 2026-12-13: the C tool accepted an upper-case producer and both C and Go
    accepted carriage returns at line ends (12 and 8 failed cases of the first 412)."""
    found = [c for c in CASES if c["id"].endswith("producer/upper-case") or "/carriage-return@" in c["id"]
             or "one-carriage-return" in c["id"]]
    assert len(found) == 12
    for c in found:
        assert checker.run_case([str(c_binary)], c) == (True, f"exit 4, '{c['stdout']}'")
