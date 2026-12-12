"""Two independent implementations must agree byte for byte.

impl/c/stledger.c is a second implementation of SPEC_CoreLedger v0.3 in C99. It has its own
BLAKE2b (RFC 7693), writes the collision rule from the spec text, and shares no code with the
Python reference. These tests compile it, then check:
  1. its BLAKE2b against the RFC 7693 test vector;
  2. the committed golden vectors (tests/golden/ledger_v0_2.json, tests/golden/xmachine_1000.json);
  3. a randomised differential run: many boxes (odd and even sizes, empty and full densities,
     random obstacles) where every block header field must match the Python reference.
Skipped only if no C compiler is installed; CI installs one, so it always runs there.
"""

import json
import os
import random
import shutil
import subprocess
from pathlib import Path

import pytest

from simtheory import ledger as L

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "impl" / "c" / "stledger.c"
CC = shutil.which(os.environ.get("CC", "cc")) or shutil.which("gcc") or shutil.which("clang")

pytestmark = pytest.mark.skipif(CC is None, reason="no C compiler")


@pytest.fixture(scope="module")
def binary(tmp_path_factory):
    out = tmp_path_factory.mktemp("c") / "stledger"
    flags = ["-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic"]
    if os.environ.get("ST_SANITIZE"):
        flags += ["-fsanitize=undefined,address", "-fno-sanitize-recover=all"]
    subprocess.run([CC, *flags, "-o", str(out), str(SRC)], check=True)
    return out


def run_c(binary, seed: bytes, w, h, a, d, ticks, obstacles=()):
    args = [str(binary), seed.hex(), str(w), str(h), str(a), str(d), str(ticks)]
    if obstacles:
        args.append(";".join(f"{q},{r}" for q, r in obstacles))
    out = subprocess.run(args, check=True, capture_output=True, text=True).stdout
    return [line.split() for line in out.strip().splitlines()]


def python_rows(seed: bytes, w, h, a, d, ticks, obstacles=frozenset()):
    c = L.Chain.start(seed, w, h, a, d, frozenset(obstacles))
    for _ in range(ticks):
        c.advance()
    return [[str(b.height), b.hash().hex(), b.state_root.hex(), str(b.mass),
             str(b.momentum[0]), str(b.momentum[1]),
             str(b.obstacle_impulse[0]), str(b.obstacle_impulse[1])] for b in c.blocks]


def test_blake2b_rfc7693_vector(binary):
    assert subprocess.run([str(binary), "--selftest"], capture_output=True, text=True).stdout.strip() == "ok"


def test_personalised_hash_matches_python(binary):
    out = subprocess.run([str(binary), "--seed-from", "st-xmachine", "v1"], capture_output=True, text=True)
    assert out.stdout.strip() == L.H(b"st-xmachine", b"v1").hex()


def test_golden_8x8(binary):
    g = json.loads((ROOT / "tests/golden/ledger_v0_2.json").read_text())
    rows = run_c(binary, bytes.fromhex(g["seed"]), g["width"], g["height"], g["a"], g["d"], 10,
                 [tuple(o) for o in g["obstacles"]])
    assert rows[0][2] == g["genesis_root"]
    assert rows[10][2] == g["root_after_10"]
    assert rows[10][1] == g["block_hash_10"]


def test_cross_machine_1000_blocks(binary):
    g = json.loads((ROOT / "tests/golden/xmachine_1000.json").read_text())
    seed = L.H(g["seed_person"].encode(), g["seed_data"].encode())
    w, h = g["box"]
    rows = run_c(binary, seed, w, h, g["a"], g["d"], 1000, [tuple(o) for o in g["obstacles"]])
    assert len(rows) == 1001
    for height, want in g["block_hashes"].items():
        assert rows[int(height)][1] == want, f"block {height}"


def _cases(n=40, rng_seed=20261212):
    rng = random.Random(rng_seed)
    cases = [  # edge cases first: empty, full, smallest box, one obstacle row
        (bytes(32), 4, 4, 0, 1, 5, ()),
        (bytes([255]) * 32, 4, 5, 1, 1, 5, ((0, 0),)),
        (bytes(range(32)), 5, 7, 1, 2, 12, tuple((q, 3) for q in range(5))),
    ]
    for _ in range(n):
        w, h = rng.randint(4, 13), rng.randint(4, 13)
        d = rng.randint(1, 12)
        a = rng.randint(0, d)
        cells = [(q, r) for q in range(w) for r in range(h)]
        obstacles = tuple(rng.sample(cells, rng.randint(0, len(cells) // 4)))
        cases.append((rng.randbytes(32), w, h, a, d, rng.randint(1, 25), obstacles))
    return cases


@pytest.mark.parametrize("case", _cases(), ids=lambda c: f"{c[1]}x{c[2]}-{c[3]}/{c[4]}-t{c[5]}-o{len(c[6])}")
def test_differential_every_header_field(binary, case):
    seed, w, h, a, d, ticks, obstacles = case
    assert run_c(binary, seed, w, h, a, d, ticks, obstacles) == python_rows(seed, w, h, a, d, ticks, obstacles)


def test_obstacle_order_and_duplicates_do_not_matter(binary):
    seed = bytes(range(32))
    a = run_c(binary, seed, 6, 6, 1, 3, 3, [(1, 2), (4, 4), (0, 5)])
    b = run_c(binary, seed, 6, 6, 1, 3, 3, [(4, 4), (0, 5), (1, 2), (4, 4)])
    assert a == b


@pytest.mark.parametrize("args", [
    ["00" * 31, "8", "8", "1", "2", "1"],            # seed too short
    ["00" * 32, "3", "8", "1", "2", "1"],            # box below 4
    ["00" * 32, "8", "8", "3", "2", "1"],            # a > d
    ["00" * 32, "8", "8", "1", "2", "1", "9,0"],     # obstacle outside the box
    ["00" * 32, "4", "4", str(2**32), str(2**32 + 1), "0"],  # a, d wider than u32 (Codex, PR #23)
    ["00" * 32, "8x", "8", "1", "2", "1"],           # junk after a number
])
def test_rejects_bad_input(binary, args):
    assert subprocess.run([str(binary), *args], capture_output=True).returncode == 2
