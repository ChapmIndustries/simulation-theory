#!/usr/bin/env python3
"""Check any verify tool against the file of tampered chains. Standard library only; imports no project code.

    python impl/check_validator.py tests/golden/tampered_chains_v0_1.json ./stledger
    python impl/check_validator.py tests/golden/tampered_chains_v0_1.json python -m simtheory.verify_tool

Everything after the file name is the command of the tool under test; each case's arguments are added
to it and the case's bytes are given on standard input. A case passes if the exit status is the one in
the file and, unless the file says null, the first line of standard output is the verdict in the
file, alone or followed by a space and a note (SPEC_CORE_LEDGER section 10). Exit status 0 if every case passes, 1 otherwise. The loop is a dozen
lines so that it can be rewritten in any language in a few minutes.
"""

import json
import subprocess
import sys


def run_case(command, case, timeout=60):
    """(passed, what the tool did) for one case."""
    data = bytes.fromhex(case["stdin_hex"]) if "stdin_hex" in case else case["stdin"].encode("utf-8")
    try:
        p = subprocess.run(list(command) + case["args"], input=data, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, "no answer within the time limit"
    line = p.stdout.decode("utf-8", "replace").split("\n")[0].rstrip("\r")
    got = f"exit {p.returncode}" + (f", '{line[:40]}'" if line else "")
    want = case["stdout"]
    ok = p.returncode == case["exit"] and (want is None or line == want or line.startswith(want + " "))
    return ok, got


def check(path, command):
    """List of (case id, expected, got) for every failed case."""
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    if doc.get("format") != "tampered-chains v0.1":
        raise SystemExit("not a tampered-chains v0.1 file")
    failures = []
    for case in doc["cases"]:
        ok, got = run_case(command, case)
        if not ok:
            want = f"exit {case['exit']}" + (f", '{case['stdout']}'" if case["stdout"] else "")
            failures.append((case["id"], case["what"], want, got))
    return len(doc["cases"]), failures


def main(argv):
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    total, failures = check(argv[1], argv[2:])
    for cid, what, want, got in failures:
        print(f"FAIL {cid}: {what}: expected {want}, got {got}")
    print(f"{total - len(failures)} of {total} cases pass")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
