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


def test_obstacle_list_on_a_hash_block_boundary(binary):
    """Obstacle lists of 8, 16, 24 cells encode to whole 128-byte BLAKE2b blocks; the last block must be
    the final one (RFC 7693). The Go implementation got this wrong as first written; pinned for all."""
    g = json.loads((ROOT / "tests/golden/obstacle_block_boundary.json").read_text())
    for case in g["cases"]:
        rows = run_c(binary, bytes.fromhex(g["seed"]), g["width"], g["height"], g["a"], g["d"], 3,
                     [tuple(o) for o in case["obstacles"]])
        assert rows[0][1] == case["genesis_block_hash"], case["obstacle_bytes"]
        assert rows[3][1] == case["block_hash_3"], case["obstacle_bytes"]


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


# --- Ruleset 3 (forced ledger, SPEC_CoreLedger section 11) in the C implementation -----------------
# The C side has its own force PRF (8-byte BLAKE2b key, SplitMix64 mixing), header layout and book.
# All 11 printed fields of every block must equal the Python reference; the fields that are not printed (parent hash,
# ruleset, producer, force direction and threshold) are compared byte for byte through --headers below.

def run_c_forced(binary, k, threshold, seed: bytes, w, h, a, d, ticks, obstacles=()):
    args = [str(binary), "--forced", str(k), str(threshold), seed.hex(), str(w), str(h), str(a), str(d), str(ticks)]
    if obstacles:
        args.append(";".join(f"{q},{r}" for q, r in obstacles))
    out = subprocess.run(args, check=True, capture_output=True, text=True).stdout
    return [line.split() for line in out.strip().splitlines()]


def _forced_row(b):
    return [str(b.height), b.hash().hex(), b.state_root.hex(), str(b.mass), str(b.momentum[0]), str(b.momentum[1]),
            str(b.obstacle_impulse[0]), str(b.obstacle_impulse[1]),
            str(b.force_firings), str(b.force_impulse[0]), str(b.force_impulse[1])]


def python_forced_rows(k, threshold, seed: bytes, w, h, a, d, ticks, obstacles=frozenset(), fast=False):
    from simtheory import forced_ledger as F
    c = F.ForcedChain.start(seed, w, h, a, d, k, threshold, frozenset(obstacles))
    for _ in range(ticks):
        c.advance_fast() if fast else c.advance()
    return [_forced_row(b) for b in c.blocks]


def _verify_forced(binary, k, threshold, seed, w, h, a, d, rows, obstacles=()):
    args = [str(binary), "--verify", "--forced", str(k), str(threshold), seed.hex(), str(w), str(h), str(a), str(d)]
    if obstacles:
        args.append(";".join(f"{q},{r}" for q, r in obstacles))
    return subprocess.run(args, input=_lines(rows), capture_output=True, text=True)


def test_forced_golden_vectors(binary):
    g = json.loads((ROOT / "tests/golden/forced_v0_1.json").read_text())
    walls = [(q, r) for r in (0, g["height"] - 1) for q in range(g["width"])]
    rows = run_c_forced(binary, g["k"], g["threshold"], bytes.fromhex(g["seed"]), g["width"], g["height"],
                        g["a"], g["d"], 12, walls)
    assert rows[0][1] == g["genesis_block_hash"]
    assert rows[12][1] == g["block_hash_12"]
    assert int(rows[12][8]) == g["force_firings_12"]


def _forced_cases(n=30, rng_seed=20261212_3):
    rng = random.Random(rng_seed)
    cases = [  # edges: never fires, always fires (2^32 does not fit 32 bits), each direction on the smallest box
        (0, 0, bytes(32), 4, 4, 1, 2, 6, ()),
        (3, 1 << 32, bytes([255]) * 32, 5, 4, 1, 2, 6, ((0, 0),)),
        *[(k, 1 << 31, bytes(range(32)), 4, 5, 1, 3, 5, ()) for k in range(6)],
    ]
    for _ in range(n):
        w, h = rng.randint(4, 13), rng.randint(4, 13)
        d = rng.randint(1, 12)
        a = rng.randint(0, d)
        cells = [(q, r) for q in range(w) for r in range(h)]
        obstacles = tuple(rng.sample(cells, rng.randint(0, len(cells) // 4)))
        thr = rng.choice([1, rng.randrange(1 << 32), rng.randrange(1 << 32), (1 << 32) - 1, 1 << 32])
        cases.append((rng.randrange(6), thr, rng.randbytes(32), w, h, a, d, rng.randint(1, 25), obstacles))
    return cases


@pytest.mark.parametrize("case", _forced_cases(),
                         ids=lambda c: f"k{c[0]}-thr{c[1]}-{c[3]}x{c[4]}-{c[5]}/{c[6]}-t{c[7]}-o{len(c[8])}")
def test_forced_differential_all_11_printed_fields(binary, case):
    k, thr, seed, w, h, a, d, ticks, obstacles = case
    assert run_c_forced(binary, k, thr, seed, w, h, a, d, ticks, obstacles) == \
        python_forced_rows(k, thr, seed, w, h, a, d, ticks, obstacles)


def test_forced_threshold_zero_has_ruleset_1_states_but_its_own_hashes(binary):
    """With threshold 0 nothing fires: state roots and totals equal ruleset 1; block hashes do not (ruleset 3)."""
    seed = bytes(range(32))
    plain = run_c(binary, seed, 7, 6, 1, 3, 8, ((2, 2),))
    forced = run_c_forced(binary, 2, 0, seed, 7, 6, 1, 3, 8, ((2, 2),))
    assert [r[2:8] for r in plain] == [r[2:8] for r in forced]
    assert all(p[1] != f[1] for p, f in zip(plain, forced))
    assert all(f[8:] == ["0", "0", "0"] for f in forced)


def test_forced_draw_matches_the_reference_prf(binary):
    """Key and 32-bit draw over the whole contract domain: ticks are u64 (0 .. 2^64 - 1), coordinates i64
    (two's complement for negatives)."""
    from simtheory.contracts import forcing
    rng = random.Random(7)
    lo, hi = -(1 << 63), (1 << 63) - 1
    pts = [(0, 0, 0), (1, -1, -1), ((1 << 63) - 1, lo, hi), (1 << 63, hi, lo), ((1 << 64) - 2, -1, lo),
           ((1 << 64) - 1, lo, lo), ((1 << 64) - 1, hi, hi)]
    pts += [(rng.randrange(1 << 64), rng.randrange(lo, hi + 1), rng.randrange(lo, hi + 1)) for _ in range(40)]
    for i, (t, q, r) in enumerate(pts):
        seed = rng.randbytes(32) if i else bytes(32)
        out = subprocess.run([str(binary), "--force-draw", seed.hex(), str(t), str(q), str(r)],
                             capture_output=True, text=True, check=True).stdout.split()
        key = forcing.key_from_seed(seed)
        assert [int(x) for x in out] == [key, forcing.draw(key, t, q, r)], (t, q, r)


@pytest.mark.parametrize("args", [
    [str(1 << 64), "0", "0"], ["-1", "0", "0"], ["01", "0", "0"], ["+1", "0", "0"], ["1", str(1 << 63), "0"],
    ["1", "0", str(-(1 << 63) - 1)],
])
def test_forced_draw_rejects_out_of_domain_inputs(binary, args):
    assert subprocess.run([str(binary), "--force-draw", "00" * 32, *args], capture_output=True).returncode == 2


FORCED_VERIFY = (4, 1 << 30, bytes(range(32)), 7, 6, 1, 3)


def test_forced_verify_accepts_the_reference_chain(binary):
    k, thr, seed, w, h, a, d = FORCED_VERIFY
    rows = python_forced_rows(k, thr, seed, w, h, a, d, 12, {(2, 2), (5, 1)})
    assert int(rows[-1][8]) > 0  # the force really fired in this chain
    out = _verify_forced(binary, k, thr, seed, w, h, a, d, rows, ((2, 2), (5, 1)))
    assert out.returncode == 0 and out.stdout.strip() == "ok 12"


@pytest.mark.parametrize("field", range(11))
def test_forced_verify_rejects_any_tampered_field(binary, field):
    """Change one field of block 6 by one unit, the force book included: rejected at 6."""
    k, thr, seed, w, h, a, d = FORCED_VERIFY
    rows = python_forced_rows(k, thr, seed, w, h, a, d, 12, {(2, 2)})
    v = rows[6][field]
    rows[6][field] = (v[:-1] + ("0" if v[-1] != "0" else "1")) if field in (1, 2) else str(int(v) + 1)
    out = _verify_forced(binary, k, thr, seed, w, h, a, d, rows, ((2, 2),))
    assert out.returncode == 4 and out.stdout.strip() == "reject 6"


@pytest.mark.parametrize("claim", [(3, 1 << 30), (4, (1 << 30) + 1)])
def test_forced_verify_rejects_a_chain_built_with_other_force_parameters(binary, claim):
    """The validator brings its own (k, threshold); the genesis commitment binds them, so block 0 fails."""
    k, thr, seed, w, h, a, d = FORCED_VERIFY
    rows = python_forced_rows(k, thr, seed, w, h, a, d, 4)
    out = _verify_forced(binary, claim[0], claim[1], seed, w, h, a, d, rows)
    assert out.returncode == 4 and out.stdout.strip() == "reject 0"


def test_forced_and_plain_chains_do_not_verify_as_each_other(binary):
    seed = bytes(range(32))
    plain = python_rows(seed, 6, 6, 1, 2, 3)
    forced = python_forced_rows(0, 0, seed, 6, 6, 1, 2, 3)
    assert _verify_forced(binary, 0, 0, seed, 6, 6, 1, 2, plain).returncode == 4
    out = subprocess.run([str(binary), "--verify", seed.hex(), "6", "6", "1", "2"], input=_lines(forced),
                         capture_output=True, text=True)
    assert out.returncode == 4 and out.stdout.strip() == "reject 0"


def test_forced_channel_from_the_numpy_engine_verifies_in_c(binary):
    """A Poiseuille-style channel (walls on rows 0 and H-1) produced by the fast NumPy engines, 150 blocks,
    replayed and accepted block by block by the C validator: three code paths (NumPy producer, Python
    header code, C validator) and one chain."""
    seed = L.H(b"st-xmachine", b"forced-channel")
    w, h, k, thr = 48, 18, 0, 128849019  # p = 0.03
    walls = [(q, r) for r in (0, h - 1) for q in range(w)]
    rows = python_forced_rows(k, thr, seed, w, h, 1, 4, 150, walls, fast=True)
    assert int(rows[-1][8]) > 100
    out = _verify_forced(binary, k, thr, seed, w, h, 1, 4, rows, walls)
    assert out.returncode == 0 and out.stdout.strip() == "ok 150", out.stdout


@pytest.mark.parametrize("args", [
    ["--forced", "6", "1", "00" * 32, "8", "8", "1", "2", "1"],              # direction above 5
    ["--forced", "-1", "1", "00" * 32, "8", "8", "1", "2", "1"],             # negative direction
    ["--forced", "0", str((1 << 32) + 1), "00" * 32, "8", "8", "1", "2", "1"],  # threshold above 2^32
    ["--forced", "0", "-1", "00" * 32, "8", "8", "1", "2", "1"],             # negative threshold
    ["--forced", "0", "01", "00" * 32, "8", "8", "1", "2", "1"],             # non-canonical threshold
    ["--forced", "0", "1.5", "00" * 32, "8", "8", "1", "2", "1"],            # not an integer
    ["--forced", "0"],                                                       # missing threshold
    ["--forced", "0", "1", "00" * 32, "8", "8", "1", "2"],                   # missing TICKS
    ["--forced", "0", "1", "--forced", "0", "1", "00" * 32, "8", "8", "1", "2", "1"],  # option given twice
    ["--bogus", "00" * 32, "8", "8", "1", "2", "1"],                         # unknown option
    ["--verify", "--headers", "00" * 32, "8", "8", "1", "2"],                # --headers is generate-only
])
def test_forced_rejects_bad_input(binary, args):
    assert subprocess.run([str(binary), *args], capture_output=True).returncode == 2


# --- Added after the reviews of PR #29 (ChatGPT P1-01, P1-02, P2-01..07; Grok P2s) ------------------

I64_MAX, I64_MIN = (1 << 63) - 1, -(1 << 63)
OFFSETS = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


def _book(binary, k, parent_firings, fired, parent_impulse, delta):
    p = subprocess.run([str(binary), "--book", str(k), str(parent_firings), str(fired), str(parent_impulse),
                        str(delta)], capture_output=True, text=True)
    assert (p.returncode, p.stdout.strip() == "invalid") in ((0, False), (3, True)), (p.returncode, p.stdout, p.stderr)
    return None if p.returncode else [int(x) for x in p.stdout.split()]


def _py_book(k, parent_firings, fired, parent_impulse, delta):
    """What the Python reference decides: the new header must encode (u64 firings, i64 impulses) or is invalid."""
    f = parent_firings + fired
    a, b = OFFSETS[k]
    vals = [f, 2 * f * a, 2 * f * b, parent_impulse + delta]
    ok = 0 <= f < 1 << 64 and all(I64_MIN <= v <= I64_MAX for v in vals[1:])
    parent_ok = all(I64_MIN <= 2 * parent_firings * c <= I64_MAX for c in (a, b))
    return vals if ok and parent_ok else None


@pytest.mark.parametrize("k", range(6))
def test_cumulative_books_at_the_wire_boundaries(binary, k):
    """Consensus arithmetic at the edges of u64 / i64, under UBSan: accepted exactly when the reference's header
    would still encode, never wrapped. Positive direction: firings <= 2^62 - 1; negative-only (k = 3, 4): <= 2^62;
    mixed sign (k = 2, 5): the positive component binds."""
    top = 1 << 62
    cases = [(top - 1, 0, 0, 0), (top - 2, 1, 0, 0), (top - 1, 1, 0, 0), (top, 0, 0, 0), (top, 1, 0, 0),
             (0, top - 1, 0, 0), (0, top, 0, 0), (0, top + 1, 0, 0), (top + 1, 0, 0, 0), ((1 << 64) - 1, 1, 0, 0),
             (5, 7, I64_MAX - 1, 1), (5, 7, I64_MAX, 1), (5, 7, I64_MAX, 0), (5, 7, I64_MIN + 1, -1),
             (5, 7, I64_MIN, -1), (5, 7, I64_MIN, 0), (5, 7, I64_MAX, I64_MIN), (5, 7, I64_MIN, I64_MAX),
             (5, 7, I64_MAX, I64_MAX), (5, 7, I64_MIN, I64_MIN), (0, 0, 0, 0)]
    for case in cases:
        assert _book(binary, k, *case) == _py_book(k, *case), (k, case)
    positive = any(c > 0 for c in OFFSETS[k])
    assert (_book(binary, k, top, 0, 0, 0) is None) == positive  # the asymmetric bound, stated outright


def test_cumulative_book_rule_agrees_with_the_python_header_check():
    """_py_book above is the reference's rule: ForcedBlock.check() refuses exactly the headers it calls invalid."""
    from simtheory import forced_ledger as F
    for k in range(6):
        for firings in ((1 << 62) - 1, 1 << 62):
            a, b = OFFSETS[k]
            blk = F.ForcedBlock(bytes(32), 1, 3, bytes(32), 0, (0, 0), (0, 0), k, 1, firings,
                                (2 * firings * a, 2 * firings * b))
            try:
                blk.check()
                ok = True
            except L.InvalidBlock:
                ok = False
            assert ok == (_py_book(k, firings, 0, 0, 0) is not None), (k, firings)


def _producer_chain(k, thr, seed, w, h, a, d, ticks, obstacles, producers):
    """A valid reference chain whose non-genesis blocks carry producers; rows gain a producer=<hex> token."""
    from dataclasses import replace

    from simtheory import forced_ledger as F
    c = F.ForcedChain.start(seed, w, h, a, d, k, thr, frozenset(obstacles))
    for t in range(ticks):
        c.advance()
        c.blocks[-1] = replace(c.blocks[-1], producer=producers(t + 1))
    assert F.replay(c, w, h, a, d, k, thr, frozenset(obstacles))  # the reference accepts it
    return [_forced_row(b) + ([] if b.producer == bytes(32) else [f"producer={b.producer.hex()}"]) for b in c.blocks]


def test_forced_verify_accepts_valid_chains_with_any_producers(binary):
    """The producer is opaque metadata (spec section 5): the Python validator accepts any 32 bytes there, so the
    C validator must too (ChatGPT review of PR #29, P1-02). Different producers on successive blocks, some zero."""
    k, thr, seed, w, h, a, d = FORCED_VERIFY
    rows = _producer_chain(k, thr, seed, w, h, a, d, 10, {(2, 2)},
                           lambda n: bytes(32) if n % 4 == 0 else L.H(b"st-xmachine", bytes([n])))
    assert sum(len(r) == 12 for r in rows) == 8
    out = _verify_forced(binary, k, thr, seed, w, h, a, d, rows, ((2, 2),))
    assert out.returncode == 0 and out.stdout.strip() == "ok 10", out.stdout
    zero_written_out = [r + ["producer=" + "00" * 32] if len(r) == 11 and r[0] != "0" else r for r in rows]
    assert _verify_forced(binary, k, thr, seed, w, h, a, d, zero_written_out, ((2, 2),)).stdout.strip() == "ok 10"


@pytest.mark.parametrize("mutation", ["other producer", "dropped producer", "short hex", "upper junk", "at genesis"])
def test_forced_verify_binds_the_producer(binary, mutation):
    """A producer changed without recomputing the block hash and every later link is rejected at that block."""
    k, thr, seed, w, h, a, d = FORCED_VERIFY
    rows = _producer_chain(k, thr, seed, w, h, a, d, 8, (), lambda n: bytes([n]) * 32)
    at = 5
    if mutation == "other producer":
        rows[at][11] = "producer=" + "ab" * 32
    elif mutation == "dropped producer":
        rows[at] = rows[at][:11]
    elif mutation == "short hex":
        rows[at][11] = rows[at][11][:-2]
    elif mutation == "upper junk":
        rows[at][11] = rows[at][11][:-1] + "g"
    else:
        at = 0
        rows[0] = rows[0] + ["producer=" + "01" * 32]
    out = _verify_forced(binary, k, thr, seed, w, h, a, d, rows)
    assert out.returncode == 4 and out.stdout.strip() == f"reject {at}"


def test_plain_verify_accepts_producers_too(binary):
    from dataclasses import replace
    seed = bytes(range(32))
    c = L.Chain.start(seed, 6, 6, 1, 2, frozenset())
    for t in range(5):
        c.advance()
        c.blocks[-1] = replace(c.blocks[-1], producer=bytes([t + 1]) * 32)
    assert L.replay(c, 6, 6, 1, 2)
    rows = [[str(b.height), b.hash().hex(), b.state_root.hex(), str(b.mass), str(b.momentum[0]), str(b.momentum[1]),
             str(b.obstacle_impulse[0]), str(b.obstacle_impulse[1])]
            + ([] if b.height == 0 else [f"producer={b.producer.hex()}"]) for b in c.blocks]
    out = subprocess.run([str(binary), "--verify", seed.hex(), "6", "6", "1", "2"], input=_lines(rows),
                         capture_output=True, text=True)
    assert out.returncode == 0 and out.stdout.strip() == "ok 5"


@pytest.mark.parametrize("forced", [False, True])
def test_every_encoded_header_byte_matches_python(binary, forced):
    """--headers prints the encoded header itself (148 bytes for ruleset 1, 181 for ruleset 3): parent hash,
    ruleset, producer, force direction and threshold are compared directly, not only through the block hash."""
    from simtheory import forced_ledger as F
    seed = bytes(range(32))
    obst = ((2, 2), (5, 1))
    if forced:
        c = F.ForcedChain.start(seed, 7, 6, 1, 3, 4, 1 << 30, frozenset(obst))
        args = ["--headers", "--forced", "4", str(1 << 30)]
    else:
        c = L.Chain.start(seed, 7, 6, 1, 3, frozenset(obst))
        args = ["--headers"]
    for _ in range(9):
        c.advance()
    out = subprocess.run([str(binary), *args, seed.hex(), "7", "6", "1", "3", "9", "2,2;5,1"],
                         capture_output=True, text=True, check=True).stdout.split("\n")
    got = [line.split() for line in out if line]
    assert got == [[str(b.height), b.encode().hex()] for b in c.blocks]
    assert len(got[0][1]) == 2 * (181 if forced else 148)


def test_options_have_one_order(binary):
    """--verify, then --forced. Until 2026-12-13 this tool took either order and the Go tool only this one;
    the file of tampered chains fixes it (spec section 10), so the other order is a usage error."""
    k, thr, seed, w, h, a, d = FORCED_VERIFY
    rows = python_forced_rows(k, thr, seed, w, h, a, d, 3)
    for opts, want in ((["--verify", "--forced", str(k), str(thr)], (0, "ok 3")),
                       (["--forced", str(k), str(thr), "--verify"], (2, ""))):
        out = subprocess.run([str(binary), *opts, seed.hex(), "7", "6", "1", "3"],
                             input=_lines(rows), capture_output=True, text=True)
        assert (out.returncode, out.stdout.strip()) == want


@pytest.mark.parametrize("corrupt", ["nul byte", "nul then junk", "over-long line", "binary"])
def test_verify_rejects_unusable_input(binary, corrupt):
    """A NUL byte must not hide trailing bytes from the comparison, and an over-long line is not silently split."""
    seed = bytes(range(32))
    rows = python_rows(seed, 6, 6, 1, 2, 4)
    lines = [" ".join(r).encode() for r in rows]
    if corrupt == "nul byte":
        lines[2] += b"\x00"
    elif corrupt == "nul then junk":
        lines[2] += b"\x00 99"
    elif corrupt == "over-long line":
        lines[2] += b" " * 2000
    else:
        lines[2] = bytes(range(1, 256)).replace(b"\n", b"")
    out = subprocess.run([str(binary), "--verify", seed.hex(), "6", "6", "1", "2"], input=b"\n".join(lines) + b"\n",
                         capture_output=True)
    assert out.returncode == 4 and out.stdout.strip() == b"reject 2"


def test_verify_accepts_a_last_line_without_newline_but_not_carriage_returns(binary):
    """Until 2026-12-13 this tool dropped a carriage return before a newline, and this test expected it.
    Spec section 10 allows no white space but single spaces and the newline, and the file of tampered chains
    (tests/test_tamper_vectors.py) holds every validator to that: one chain, one text."""
    seed = bytes(range(32))
    rows = python_rows(seed, 6, 6, 1, 2, 4)
    for sep, want in (("\n", (0, "ok 4")), ("\r\n", (4, "reject 0"))):
        out = subprocess.run([str(binary), "--verify", seed.hex(), "6", "6", "1", "2"],
                             input=sep.join(" ".join(r) for r in rows).encode(), capture_output=True)
        assert (out.returncode, out.stdout.decode().strip()) == want


def test_published_forced_runs_declare_their_full_inputs():
    """The replication script reads only declared inputs: a full 32-byte seed, density, direction, threshold."""
    pub = json.loads((ROOT / "runs/2026-12-12_forced_channel_chain.json").read_text())
    for r in pub["runs"]:
        assert len(bytes.fromhex(r["seed_hex"])) == 32 and r["seed_hex"].startswith(r["seed"])
        assert {"a", "d", "k", "threshold", "W", "H", "terminal_height", "tip_hash"} <= r.keys()


# --- Mutation testing of ruleset 3 (ChatGPT review of PR #29, section 5) ----------------------------
# Each mutant is the C source with one deliberate fault in the forcing path. The differential checks
# below must notice every one of them; a fault no check notices would mean the tests are not looking there.

def _threshold_on_a_draw():
    """A chain whose threshold equals the draw of a cell that is eligible at tick 0, so `draw < threshold`
    and `draw <= threshold` give different chains (the comparator boundary; chance alone would need 2^32 cells)."""
    from simtheory.contracts import forcing
    seed, w, h, a, d, k = bytes(range(32)), 9, 8, 1, 2, 1
    _, streamed, _ = L.step(L.genesis_world(seed, w, h, a, d), seed, 0)
    key = forcing.key_from_seed(seed)
    src = (k + 3) % 6
    q, r = next((q, r) for r in range(h) for q in range(w)
                if (streamed.cells[r * w + q] >> src) & 1 and not (streamed.cells[r * w + q] >> k) & 1)
    return k, forcing.draw(key, 0, q, r), seed, w, h, a, d, 3, ()


def _kill_suite():
    return [_threshold_on_a_draw(),
            (0, 1 << 31, bytes(range(32)), 7, 6, 1, 2, 6, ((2, 2),)),
            (2, 1 << 32, bytes([5]) * 32, 6, 5, 1, 3, 5, ()),
            (4, 3 << 30, bytes([9]) * 32, 5, 7, 2, 3, 6, ((0, 0), (3, 4)))]


def _agrees_with_python(binary) -> bool:
    for k, thr, seed, w, h, a, d, ticks, obst in _kill_suite():
        args = [str(binary), "--forced", str(k), str(thr), seed.hex(), str(w), str(h), str(a), str(d), str(ticks)]
        if obst:
            args.append(";".join(f"{q},{r}" for q, r in obst))
        p = subprocess.run(args, capture_output=True, text=True)
        rows = [line.split() for line in p.stdout.strip().splitlines()]
        if p.returncode != 0 or rows != python_forced_rows(k, thr, seed, w, h, a, d, ticks, obst):
            return False
    return True


def test_threshold_equal_to_a_draw_does_not_fire(binary):
    """Boundary of the comparator: the cell whose draw equals the threshold must not fire (draw < threshold)."""
    k, thr, seed, w, h, a, d, ticks, _ = _threshold_on_a_draw()
    assert run_c_forced(binary, k, thr, seed, w, h, a, d, ticks) == python_forced_rows(k, thr, seed, w, h, a, d, ticks)
    assert run_c_forced(binary, k, thr, seed, w, h, a, d, 1)[1] != run_c_forced(binary, k, thr + 1, seed, w, h, a, d, 1)[1]


MUTANTS = {
    "force key is a truncated 32-byte digest, not an 8-byte digest":
        ('uint8_t d[8];\n    b2b_init(&c, 8, "st-forcekey");', 'uint8_t d[32];\n    b2b_init(&c, 32, "st-forcekey");'),
    "force key personalisation": ('b2b_init(&c, 8, "st-forcekey");', 'b2b_init(&c, 8, "st-forcekeY");'),
    "force uses the next tick index": ("fkey, (uint64_t)t, q, r, (unsigned)FK", "fkey, (uint64_t)t + 1, q, r, (unsigned)FK"),
    "force coordinates swapped": ("fkey, (uint64_t)t, q, r, (unsigned)FK", "fkey, (uint64_t)t, r, q, (unsigned)FK"),
    "comparator <= instead of <": (">= threshold) return s;", "> threshold) return s;"),
    "source channel k+2 instead of k+3": ("unsigned src = (k + 3) % 6;", "unsigned src = (k + 2) % 6;"),
    "force also acts on obstacle cells": ("if ((s & OBST) || !((s >> src) & 1u) || ((s >> k) & 1u)) return s;",
                                          "if (!((s >> src) & 1u) || ((s >> k) & 1u)) return s;"),
    "draw keeps the low 32 bits": ("    return z >> 32;", "    return z & 0xFFFFFFFFULL;"),
    "force impulse sign": ("c.f1 = force_impulse(c.ffired, DQ[FK]);", "c.f1 = force_impulse(c.ffired, -DQ[FK]);"),
    "firings not cumulative": ("    *out = parent + fired;", "    *out = fired;"),
    "book adds the force impulse": ("(c.p1 - h.p1) + di1 - df1 != 0", "(c.p1 - h.p1) + di1 + df1 != 0"),
    "genesis commitment omits the threshold": ("put_u8(&f, (unsigned)FK); put_u64(&f, (uint64_t)FT);",
                                               "put_u8(&f, (unsigned)FK); put_u64(&f, 0);"),
    "genesis commitment omits the direction": ("put_u8(&f, (unsigned)FK); put_u64(&f, (uint64_t)FT);",
                                               "put_u8(&f, 0); put_u64(&f, (uint64_t)FT);"),
    "genesis domain tag": ('H("st-genesis-frc", f.p', 'H("st-genesis-par", f.p'),
    "header omits the firing count": ("put_u64(b, h->fthr); put_u64(b, h->ffired);", "put_u64(b, h->fthr); put_u64(b, 0);"),
    "force skipped on odd ticks":
        ("        if (forced)\n            for (long long r = 0; r < Hh; r++)",
         "        if (forced && t % 2 == 0)\n            for (long long r = 0; r < Hh; r++)"),
    # Order collide -> force -> stream instead of collide -> stream -> force: the force acts on the
    # post-collision buffer before streaming, and the pass after streaming is switched off.
    "force applied before streaming": [
        ("        for (long long r = 0; r < Hh; r++)\n            for (long long q = 0; q < W; q++) {\n"
         "                unsigned s = cur[(size_t)r * W + q] & OBST;",
         "        uint64_t early = 0;\n"
         "        if (forced)\n            for (long long r = 0; r < Hh; r++)\n                for (long long q = 0; q < W; q++) {\n"
         "                    size_t k = (size_t)r * W + q;\n"
         "                    post[k] = (uint8_t)force_cell(post[k], fkey, (uint64_t)t, q, r, (unsigned)FK, (uint64_t)FT, &early);\n"
         "                }\n"
         "        for (long long r = 0; r < Hh; r++)\n            for (long long q = 0; q < W; q++) {\n"
         "                unsigned s = cur[(size_t)r * W + q] & OBST;"),
        ("        uint64_t fired = 0;\n        if (forced)", "        uint64_t fired = early;\n        if (0)"),
    ],
}


def test_the_kill_suite_accepts_the_real_program(binary):
    assert _agrees_with_python(binary)


@pytest.mark.parametrize("name", MUTANTS)
def test_ruleset3_mutant_is_caught(name, tmp_path):
    edits = MUTANTS[name] if isinstance(MUTANTS[name], list) else [MUTANTS[name]]
    src = SRC.read_text()
    for old, new in edits:
        assert src.count(old) == 1, f"mutation site for '{name}' not found exactly once"
        src = src.replace(old, new)
    mutant = tmp_path / "mutant.c"
    mutant.write_text(src)
    out = tmp_path / "mutant"
    subprocess.run([CC, "-std=c99", "-O1", "-w", "-o", str(out), str(mutant)], check=True)
    assert not _agrees_with_python(out), f"mutant survived: {name}"


@pytest.mark.parametrize("damage", ["empty", "one run removed", "tip edited", "seed edited"])
def test_replication_script_refuses_a_damaged_manifest(damage, tmp_path):
    """The full-size CI replication must not pass on an empty, shortened or edited list of published runs."""
    import importlib.util
    import sys
    spec = importlib.util.spec_from_file_location("repl", ROOT / "experiments" / "forced_chain_c_replication.py")
    repl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(repl)
    pub = json.loads((ROOT / "runs/2026-12-12_forced_channel_chain.json").read_text())
    assert {r["seed_hex"]: r["tip_hash"] for r in pub["runs"]} == repl.PUBLISHED  # the real manifest is the pinned one
    if damage == "empty":
        pub["runs"] = []
    elif damage == "one run removed":
        pub["runs"].pop()
    elif damage == "tip edited":
        pub["runs"][0]["tip_hash"] = "00" * 32
    else:
        pub["runs"][0]["seed_hex"] = "65" * 32
    (tmp_path / "runs").mkdir()
    (tmp_path / "runs" / "2026-12-12_forced_channel_chain.json").write_text(json.dumps(pub))
    old_root, old_argv, old_build = repl.ROOT, sys.argv, repl.build
    repl.ROOT, sys.argv, repl.build = str(tmp_path), ["x", "--tips"], lambda: "unused"
    try:
        with pytest.raises(SystemExit) as e:
            repl.main()
        assert "four published chain identities" in str(e.value.code)
    finally:
        repl.ROOT, sys.argv, repl.build = old_root, old_argv, old_build


def test_golden_prf_check_values_in_python_and_c(binary):
    """The spec's self-contained PRF text points at these values; every implementation must reproduce them."""
    from simtheory.contracts import forcing
    prf = json.loads((ROOT / "tests/golden/forced_v0_1.json").read_text())["prf"]
    seed = bytes.fromhex(prf["seed"])
    assert str(forcing.key_from_seed(seed)) == prf["key"]
    for d in prf["draws"]:
        assert forcing.draw(int(prf["key"]), int(d["t"]), int(d["q"]), int(d["r"])) == d["draw"]
        out = subprocess.run([str(binary), "--force-draw", prf["seed"], d["t"], d["q"], d["r"]],
                             capture_output=True, text=True, check=True).stdout.split()
        assert out == [prf["key"], str(d["draw"])]
