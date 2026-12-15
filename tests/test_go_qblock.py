"""Second-language check of the quantum block: impl/go/qblock/main.go.

The Go program was written by ChatGPT (OpenAI) on 2026-12-14 from qblock.py, schwinger.py and the
golden file alone, with its own BLAKE2b and exact rational arithmetic; it had never been compiled
when it was delivered. These tests were written by Claude. They build it and check that it
reproduces every block hash in the golden file, that it does not lean on the reference weights
stored there, and that a changed byte in an accepted record is refused.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "impl" / "go" / "qblock" / "main.go"
GOLDEN = ROOT / "tests" / "golden" / "quantum_block_v0_1.json"
GO = shutil.which("go") or shutil.which("go", path="/usr/local/go/bin")

pytestmark = pytest.mark.skipif(GO is None, reason="Go toolchain not installed")


@pytest.fixture(scope="module")
def binary(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("qblock") / "qblock"
    assert GO is not None
    env = dict(os.environ, CGO_ENABLED="0", GOFLAGS="", GO111MODULE="off")
    subprocess.run([GO, "build", "-o", str(out), str(SRC)], check=True, env=env)
    return out


def _run(binary: Path, golden: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(binary), "verify", str(golden)], capture_output=True, text=True)


def test_go_reproduces_every_golden_hash(binary: Path) -> None:
    golden = json.loads(GOLDEN.read_text())
    done = _run(binary, GOLDEN)
    assert done.returncode == 0, done.stdout + done.stderr
    lines = done.stdout.splitlines()
    accepted = [line.split() for line in lines if "REJECTED" not in line]
    assert [(int(h), int(i), int(s), digest) for h, i, s, digest in accepted] == [
        (b["height"], b["input_basis"], b["successor_basis"], b["hash"]) for b in golden["blocks"]]
    assert accepted[-1][3] == golden["tip"]
    rejected = [line.split()[0] for line in lines if "REJECTED" in line]
    assert rejected == [r["id"] for r in golden["rejected_as_block_1"]]


def test_go_does_not_use_the_stored_reference_weights(binary: Path, tmp_path: Path) -> None:
    golden = json.loads(GOLDEN.read_text())
    del golden["reference_weights"]
    path = tmp_path / "no_weights.json"
    path.write_text(json.dumps(golden))
    assert _run(binary, path).returncode == 0
    source = SRC.read_bytes()
    assert source.count(b"reference_weights") == 1  # the comment that says the field is left out
    assert b"os/exec" not in source


@pytest.mark.parametrize("block", range(6))
def test_go_refuses_a_changed_byte_in_an_accepted_record(binary: Path, tmp_path: Path, block: int) -> None:
    golden = json.loads(GOLDEN.read_text())
    record = bytes.fromhex(golden["blocks"][block]["record"])
    # every 13th byte position, a different starting offset per block: 42 positions per record
    for pos in range(block, len(record), 13):
        changed = bytearray(record)
        changed[pos] ^= 0x01
        mutated = json.loads(GOLDEN.read_text())
        mutated["blocks"][block]["record"] = changed.hex()
        path = tmp_path / "mutated.json"
        path.write_text(json.dumps(mutated))
        done = _run(binary, path)
        assert done.returncode == 1, f"block {block} byte {pos} accepted"


def test_go_refuses_a_rejected_record_moved_into_the_chain(binary: Path, tmp_path: Path) -> None:
    golden = json.loads(GOLDEN.read_text())
    for bad in golden["rejected_as_block_1"]:
        mutated = json.loads(GOLDEN.read_text())
        mutated["blocks"][0]["record"] = bad["record"]
        path = tmp_path / "swapped.json"
        path.write_text(json.dumps(mutated))
        assert _run(binary, path).returncode == 1, bad["id"]
