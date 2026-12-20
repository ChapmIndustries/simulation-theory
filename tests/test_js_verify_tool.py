"""Exercise the browser ledger through its Node verification CLI."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ["node", "viewer/stledger_verify.js"]
VECTORS = "tests/golden/tampered_chains_v0_1.json"
pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node is missing")

# Two-block prefix of the first honest vector, independent of the checker at runtime.
ARGS = ["--verify", "6d106584167a088315319f5ce5840accbef8b760f8ca9875493487cb81535afd", "6", "5", "1", "3", "2,2;4,1"]
CHAIN = (
    b"0 3239091fb9a5d1d83afe6132b16ac211633901688367994cfa0d20ca5232373f "
    b"17c87d5281faa1429eb553dcd1d55c57dfc585e386bdf24a0d8f9d3116981700 63 3 -4 0 0\n"
    b"1 856da0e14c419ded395412851c9e5c222df33235b07493ab1934eef78009e9e3 "
    b"7c5442864004d1c708d6d9693d822c9c44a419d2fe54afa6a74e11fefd12fe5f 63 3 -4 0 0"
)


def test_checker():
    result = subprocess.run(
        [sys.executable, "impl/check_validator.py", VECTORS, *TOOL],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "510 of 510 cases pass" in result.stdout


@pytest.mark.parametrize(
    ("args", "data", "status", "stdout"),
    [
        (ARGS, CHAIN, 0, b"ok 1\n"),
        (ARGS, CHAIN[:-1] + b"1\n", 4, b"reject 1\n"),
        (ARGS, CHAIN.replace(b"\n", b"\r\n"), 4, b"reject 0\n"),
        (ARGS, CHAIN + b"\n\n", 4, b"reject 2\n"),
        (ARGS, b"", 4, b"reject 0\n"),
        (ARGS[1:], CHAIN, 2, b""),
    ],
)
def test_direct(args, data, status, stdout):
    result = subprocess.run([*TOOL, *args], cwd=ROOT, input=data, capture_output=True, timeout=60, check=False)
    assert (result.returncode, result.stdout) == (status, stdout), result.stderr
    if status == 2:
        assert result.stderr.startswith(b"unusable arguments:")
