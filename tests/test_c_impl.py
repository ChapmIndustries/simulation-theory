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


# --- Added after the Gemini review of v0.3 (REVIEW_CoreLedger_v0.3_Gemini_2026-12-12) -------------

def _lines(rows):
    return "".join(" ".join(r) + "\n" for r in rows)


def test_verify_mode_accepts_the_reference_chain(binary):
    seed = bytes(range(32))
    obst = ((2, 2), (5, 1))
    chain = _lines(python_rows(seed, 7, 6, 1, 3, 12, frozenset(obst)))
    out = subprocess.run([str(binary), "--verify", seed.hex(), "7", "6", "1", "3", "2,2;5,1"],
                         input=chain, capture_output=True, text=True)
    assert out.returncode == 0 and out.stdout.strip() == "ok 12"


@pytest.mark.parametrize("field", range(8))
def test_verify_mode_rejects_any_tampered_field(binary, field):
    """Spec 7: recompute, don't trust. Change one field of block 6 by one unit: rejected at 6."""
    seed = bytes(range(32))
    rows = python_rows(seed, 7, 6, 1, 3, 12, frozenset({(2, 2)}))
    v = rows[6][field]
    rows[6][field] = (v[:-1] + ("0" if v[-1] != "0" else "1")) if field in (1, 2) else str(int(v) + 1)
    out = subprocess.run([str(binary), "--verify", seed.hex(), "7", "6", "1", "3", "2,2"],
                         input=_lines(rows), capture_output=True, text=True)
    assert out.returncode == 4 and out.stdout.strip() == "reject 6"


def test_verify_mode_rejects_a_chain_built_from_another_seed(binary):
    rows = python_rows(bytes(32), 6, 6, 1, 2, 3)
    out = subprocess.run([str(binary), "--verify", bytes([1] * 32).hex(), "6", "6", "1", "2"],
                         input=_lines(rows), capture_output=True, text=True)
    assert out.returncode == 4 and out.stdout.strip() == "reject 0"


def test_exhaustive_collision_table(binary):
    """All 64 fluid and 64 obstacle bytes, both tie bits, against the reference contract."""
    from simtheory.contracts import lattice_gas as lg
    out = subprocess.run([str(binary), "--collide-table"], capture_output=True, text=True).stdout.split("\n")
    got = {(int(a), int(b)): int(c) for a, b, c in (line.split() for line in out if line)}
    assert len(got) == 256
    assert got == {(s, b): lg.collide(s, b) for s in range(128) for b in range(2)}


@pytest.mark.parametrize("person", ["", "st-leaf", "st-genesis-par", "sixteen-bytes-xx"])
def test_hash_every_length_across_block_boundaries(binary, person):
    """Lengths 0..300 cover the 128- and 256-byte BLAKE2b block boundaries exactly."""
    rng = random.Random(len(person))
    for n in list(range(0, 20)) + [127, 128, 129, 147, 148, 149, 255, 256, 257, 300]:
        data = rng.randbytes(n)
        out = subprocess.run([str(binary), "--hash", person, data.hex()], capture_output=True, text=True)
        assert out.stdout.strip() == L.H(person.encode(), data).hex(), (person, n)


@pytest.mark.parametrize("k", [8, 16])
def test_obstacle_lists_of_exactly_one_and_two_hash_blocks(binary, k):
    """8 and 16 obstacles make the st-obstacles input exactly 128 and 256 bytes."""
    obst = tuple((q, 0) for q in range(k))
    seed = bytes(range(1, 33))
    assert run_c(binary, seed, 17, 5, 1, 3, 4, obst) == python_rows(seed, 17, 5, 1, 3, 4, frozenset(obst))


def test_transposed_box_has_a_different_root(binary):
    seed = bytes(range(32))
    a = run_c(binary, seed, 4, 6, 0, 1, 0)
    b = run_c(binary, seed, 6, 4, 0, 1, 0)
    assert a[0][2] != b[0][2]  # same 24 empty cells, different W x Hgt: roots must differ


@pytest.mark.parametrize("args", [
    ["00" * 32, "8", "3", "1", "2", "1"],            # Hgt below 4
    ["00" * 32, "8", "8", "0", "0", "1"],            # d = 0
    ["00" * 32, "65537", "8", "1", "2", "0"],        # side above 65536
    ["00" * 32, "8", "8", "1", "2", "1", "-1,0"],    # negative coordinate
    ["00" * 32, "8", "8", "1", "2", "1", "1,2foo"],  # trailing junk in an obstacle
    ["00" * 32, "8", "8", "1", "2", "1", "1,2;;3,4"],  # empty entry
    ["-1" + "00" * 31, "8", "8", "1", "2", "1"],     # sign in the seed
    [" 0" + "00" * 31, "8", "8", "1", "2", "1"],     # space in the seed
    ["00" * 32, " 8", "8", "1", "2", "1"],           # leading space in a number
    ["00" * 32, "08", "8", "1", "2", "1"],           # leading zero (non-canonical)
    ["00" * 32, "8", "8", "1", "2", "1", "-0,0"],    # "-0" (non-canonical)
])
def test_rejects_more_bad_input(binary, args):
    assert subprocess.run([str(binary), *args], capture_output=True).returncode == 2


def test_reference_rejects_oversized_box_and_wide_density():
    with pytest.raises(ValueError):
        L.genesis_params_hash(bytes(32), 65537, 8, 1, 2)
    with pytest.raises((ValueError, OverflowError)):
        L.genesis_world(bytes(32), 8, 8, 1, 1 << 32)


@pytest.mark.parametrize("person", ["seventeen-bytes-x", "caf\u00e9"])
def test_rejects_long_or_non_ascii_personalisation(binary, person):
    assert subprocess.run([str(binary), "--hash", person, "00"], capture_output=True).returncode == 2
