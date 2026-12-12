"""A fourth implementation, written by an outside model from the specification alone.

impl/go/main.go was written by Grok (xAI) from docs/SPEC_CORE_LEDGER.md, the lattice-gas contract
and the golden vector files, without reading any project code. It has its own BLAKE2b. These tests
compile it and check:
  1. the committed golden vectors for rulesets 1 and 3;
  2. the block-boundary vectors (obstacle lists of exactly 128, 256, 384 bytes), which are the
     case the as-received version got wrong;
  3. a randomised differential run against the Python reference, every header field of every block;
  4. with ST_GO_FULL=1 (set in CI): all four published 5,136-block forced channel chains, whose tip
     hashes must equal the published identities.
  5. its validator (--verify), also written from the specification alone: it must give the same
     verdict line as the C validator on honest chains, on every single-field change, on chains
     checked against the wrong seed or parameters, and on malformed input (spec section 10,
     "The verify tool"); and it must refuse the same unusable arguments with exit status 2.
Skipped only if Go is not installed; CI installs it.
"""

import json
import os
import random
import shutil
import subprocess
from pathlib import Path

import pytest
from test_c_impl import CC
from test_c_impl import SRC as C_SRC

from simtheory import forced_ledger as F
from simtheory import ledger as L

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "impl" / "go" / "main.go"
GO = shutil.which("go") or (shutil.which("go", path="/usr/local/go/bin"))

pytestmark = pytest.mark.skipif(GO is None, reason="Go toolchain not installed")


@pytest.fixture(scope="module")
def binary(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("go")
    out = tmp / "ledger"
    env = dict(os.environ, GOCACHE=str(tmp / "cache"), GOFLAGS="-mod=mod", GO111MODULE="off")
    assert subprocess.run([GO, "vet", str(SRC)], env=env, capture_output=True, text=True).returncode == 0
    subprocess.run([GO, "build", "-o", str(out), str(SRC)], check=True, env=env)
    return out


def run_go(binary, seed: bytes, w, h, a, d, ticks, obstacles=(), forced=None):
    args = [str(binary)]
    if forced is not None:
        args += ["--forced", str(forced[0]), str(forced[1])]
    args += [seed.hex(), str(w), str(h), str(a), str(d), str(ticks)]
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


def python_forced_rows(k, thr, seed: bytes, w, h, a, d, ticks, obstacles=frozenset()):
    c = F.ForcedChain.start(seed, w, h, a, d, k, thr, frozenset(obstacles))
    for _ in range(ticks):
        c.advance()
    return [[str(b.height), b.hash().hex(), b.state_root.hex(), str(b.mass),
             str(b.momentum[0]), str(b.momentum[1]),
             str(b.obstacle_impulse[0]), str(b.obstacle_impulse[1]),
             str(b.force_firings), str(b.force_impulse[0]), str(b.force_impulse[1])] for b in c.blocks]


def test_golden_8x8(binary):
    g = json.loads((ROOT / "tests/golden/ledger_v0_2.json").read_text())
    rows = run_go(binary, bytes.fromhex(g["seed"]), g["width"], g["height"], g["a"], g["d"], 10,
                  [tuple(o) for o in g["obstacles"]])
    assert rows[0][2] == g["genesis_root"]
    assert rows[10][2] == g["root_after_10"]
    assert rows[10][1] == g["block_hash_10"]


def test_cross_machine_1000_blocks(binary):
    g = json.loads((ROOT / "tests/golden/xmachine_1000.json").read_text())
    seed = L.H(g["seed_person"].encode(), g["seed_data"].encode())
    w, h = g["box"]
    rows = run_go(binary, seed, w, h, g["a"], g["d"], 1000, [tuple(o) for o in g["obstacles"]])
    assert len(rows) == 1001
    for height, want in g["block_hashes"].items():
        assert rows[int(height)][1] == want, f"block {height}"


def test_forced_golden_vectors(binary):
    g = json.loads((ROOT / "tests/golden/forced_v0_1.json").read_text())
    walls = [(q, r) for r in (0, g["height"] - 1) for q in range(g["width"])]
    rows = run_go(binary, bytes.fromhex(g["seed"]), g["width"], g["height"], g["a"], g["d"], 12, walls,
                  forced=(g["k"], g["threshold"]))
    assert rows[0][1] == g["genesis_block_hash"]
    assert rows[12][1] == g["block_hash_12"]
    assert int(rows[12][8]) == g["force_firings_12"]


def test_obstacle_list_on_a_hash_block_boundary(binary):
    """The fault the differential run found: an obstacle list of 8, 16 or 24 cells encodes to a whole
    number of 128-byte BLAKE2b blocks, and the last of them must carry the final flag."""
    g = json.loads((ROOT / "tests/golden/obstacle_block_boundary.json").read_text())
    seed = bytes.fromhex(g["seed"])
    assert {c["obstacle_bytes"] % 128 for c in g["cases"]} == {0, 112, 16}
    for case in g["cases"]:
        obstacles = [tuple(o) for o in case["obstacles"]]
        assert L.genesis_params_hash(seed, g["width"], g["height"], g["a"], g["d"],
                                     frozenset(obstacles)).hex() == case["genesis_params"]
        rows = run_go(binary, seed, g["width"], g["height"], g["a"], g["d"], 3, obstacles)
        assert rows[0][1] == case["genesis_block_hash"], case["obstacle_bytes"]
        assert rows[3][1] == case["block_hash_3"], case["obstacle_bytes"]


def _cases(n, rng_seed):
    rng = random.Random(rng_seed)
    cases = []
    for i in range(n):
        w, h = rng.randint(4, 13), rng.randint(4, 13)
        d = rng.randint(1, 12)
        a = rng.randint(0, d)
        cells = [(q, r) for q in range(w) for r in range(h)]
        count = rng.choice([0, 8, 16, rng.randint(0, len(cells) // 4)])  # block-boundary counts on purpose
        obstacles = rng.sample(cells, count)
        if obstacles and i % 3 == 0:
            obstacles.append(obstacles[0])  # a duplicate, which the spec says is ignored
        cases.append((rng.randbytes(32), w, h, a, d, rng.randint(0, 25), tuple(obstacles)))
    return cases


def test_differential_against_python_ruleset_1(binary):
    for seed, w, h, a, d, ticks, obstacles in _cases(40, 20261212_41):
        assert run_go(binary, seed, w, h, a, d, ticks, obstacles) == python_rows(seed, w, h, a, d, ticks, obstacles)


def test_differential_against_python_ruleset_3(binary):
    rng = random.Random(20261212_43)
    edge = [0, 1, 1 << 31, 1 << 32]
    for i, (seed, w, h, a, d, ticks, obstacles) in enumerate(_cases(40, 20261212_42)):
        k = i % 6
        thr = edge[i % 4] if i % 2 else rng.randrange(1 << 32)
        got = run_go(binary, seed, w, h, a, d, ticks, obstacles, forced=(k, thr))
        assert got == python_forced_rows(k, thr, seed, w, h, a, d, ticks, obstacles), (i, k, thr)


@pytest.mark.skipif(not os.environ.get("ST_GO_FULL"), reason="full-size replication runs with ST_GO_FULL=1 (about a minute per chain)")
def test_four_published_chains_tip_hashes(binary):
    pub = json.loads((ROOT / "runs/2026-12-12_forced_channel_chain.json").read_text())
    assert len(pub["runs"]) == 4
    for r in pub["runs"]:
        w, h = r["W"], r["H"]
        walls = [(q, row) for row in (0, h + 1) for q in range(w)]
        rows = run_go(binary, bytes.fromhex(r["seed_hex"]), w, h + 2, r["a"], r["d"], r["terminal_height"], walls,
                      forced=(r["k"], r["threshold"]))
        assert len(rows) == r["terminal_height"] + 1
        assert rows[-1][1] == r["tip_hash"]
        assert int(rows[-1][8]) == r["firings"]


# ---------------------------------------------------------------- validator, against the C validator


@pytest.fixture(scope="module")
def c_binary(tmp_path_factory):
    if CC is None:
        pytest.skip("no C compiler")
    out = tmp_path_factory.mktemp("c_for_go") / "stledger"
    subprocess.run([CC, "-std=c99", "-O2", "-o", str(out), str(C_SRC)], check=True)
    return out


def _verdict(binary, args, text):
    """(exit status, first two words of standard output). The spec fixes 'ok N' / 'reject N'; anything
    after that on the line is a note for people."""
    p = subprocess.run([str(binary), *map(str, args)], input=text, capture_output=True, text=True)
    return p.returncode, " ".join(p.stdout.split()[:2])


def _chain_cases(n=24, rng_seed=20261212_51):
    rng = random.Random(rng_seed)
    for i in range(n):
        w, h = rng.randint(4, 10), rng.randint(4, 10)
        d = rng.randint(1, 9)
        a = rng.randint(0, d)
        cells = [(q, r) for q in range(w) for r in range(h)]
        obstacles = rng.sample(cells, rng.choice([0, 3, 8, len(cells) // 4]))
        pre = ["--forced", rng.randrange(6), rng.choice([1, 1 << 31, 1 << 32, rng.randrange(1 << 32)])] if i % 2 else []
        yield rng, pre, [rng.randbytes(32).hex(), w, h, a, d], rng.randint(2, 12), ";".join(f"{q},{r}" for q, r in obstacles)


def test_validator_agrees_with_c_on_honest_and_tampered_chains(binary, c_binary):
    checked = 0
    for rng, pre, base, ticks, obs in _chain_cases():
        tail = [obs] if obs else []
        lines = subprocess.run([str(binary), *map(str, pre + base + [ticks] + tail)], check=True,
                               capture_output=True, text=True).stdout.splitlines()
        vargs = ["--verify", *pre, *base, *tail]
        chain = "\n".join(lines) + "\n"
        assert _verdict(binary, vargs, chain) == (0, f"ok {ticks}")
        variants = [chain]
        nfields = 11 if pre else 8
        for field in range(nfields):  # every header field, one unit, at a random block
            n = rng.randrange(len(lines))
            rows = [ln.split() for ln in lines]
            if field in (1, 2):
                rows[n][field] = rows[n][field][:-1] + ("0" if rows[n][field][-1] != "0" else "1")
            else:
                rows[n][field] = str(int(rows[n][field]) + rng.choice([1, -1]))
            variants.append("\n".join(" ".join(r) for r in rows) + "\n")
            rc, out = _verdict(binary, vargs, variants[-1])
            assert (rc, out) == (4, f"reject {n}"), (field, n)
        variants += [
            "\n".join(lines[:1] + lines[2:]) + "\n",                              # a block missing
            "\n".join(lines[: len(lines) // 2]) + "\n",                           # a shorter chain is still valid
            "\n".join([lines[0] + " producer=" + "ab" * 32] + lines[1:]) + "\n",  # genesis producer must be zero
            "\n".join(ln + " producer=" + "00" * 32 for ln in lines) + "\n",      # explicit zero producer
            "\n".join(lines[:-1] + [lines[-1] + " producer=" + "cd" * 32]) + "\n",  # producer not bound by the hash given
            "", lines[0] + "\nhello\n", lines[0] + " 7\n", chain + "\n", chain[:-1],
            "0" + chain,
        ]
        for text in variants:
            assert _verdict(binary, vargs, text) == _verdict(c_binary, vargs, text), text[:80]
            checked += 1
        other_seed = ["--verify", *pre, rng.randbytes(32).hex(), *base[1:], *tail]
        wrong_box = ["--verify", *pre, base[0], base[1] + 1, *base[2:], *tail]
        for args in (other_seed, wrong_box):
            assert _verdict(binary, args, chain) == _verdict(c_binary, args, chain) == (4, "reject 0")
            checked += 1
        if pre:
            for args in (["--verify", "--forced", (pre[1] + 1) % 6, pre[2], *base, *tail],
                         ["--verify", "--forced", pre[1], (pre[2] + 1) % (1 << 32), *base, *tail]):
                assert _verdict(binary, args, chain) == _verdict(c_binary, args, chain) == (4, "reject 0")
                checked += 1
    assert checked > 500


def test_unusable_arguments_exit_2_like_c(binary, c_binary):
    s = "11" * 32
    bad = [
        [s[:-2], 8, 8, 1, 2, 3], ["+" + s[1:], 8, 8, 1, 2, 3], [" " + s[1:], 8, 8, 1, 2, 3], [s, "08", 8, 1, 2, 3],
        [s, 8, 8, "-0", 2, 3], [s, 3, 8, 1, 2, 3], [s, 8, 65537, 1, 2, 3], [s, 8, 8, 3, 2, 3], [s, 8, 8, 0, 0, 3],
        [s, 8, 8, 1, 1 << 32, 3], [s, 8, 8, 1 << 32, 1 << 32, 3], [s, 8, 8, 1, 2, 3, "8,0"], [s, 8, 8, 1, 2, 3, "-1,0"],
        [s, 8, 8, 1, 2, 3, "1,0x"], [s, 8, 8, 1, 2, 3, "1,0;;2,2"], [s, 8, 8, 1, 2, 3, "1,0;"], [s, 8, 8, 1, 2, "3x"],
        [s, 8, 8, 1, 2, -1], ["--forced", 6, 5, s, 8, 8, 1, 2, 3], ["--forced", 0, (1 << 32) + 1, s, 8, 8, 1, 2, 3],
        ["--forced", 0, -1, s, 8, 8, 1, 2, 3], [s, 8, 8, 1, 2], [s, 8, 8, 1, 2, 3, "1,1", "x"],
        ["--verify", s, 8, 8, 1, 2, "1,1", "x"], ["--verify", s, 3, 8, 1, 2],
    ]
    for args in bad:
        assert _verdict(binary, args, "")[0] == 2, args
        assert _verdict(c_binary, args, "")[0] == 2, args


def test_validator_line_format_is_strict(binary, c_binary):
    """The verify tool's input format is exact: one space between fields, none at the ends, lower-case
    hex, nothing after the producer field, and an over-long line is a rejection. The second Go file
    accepted the first five and exited 2 on the last; Grok replaced its line parser, and the over-long
    line (found by the Codex review) is the one place Claude changed."""
    seed = "22" * 32
    lines = subprocess.run([str(binary), seed, "6", "6", "1", "2", "4"], check=True, capture_output=True,
                           text=True).stdout.splitlines()
    vargs = ["--verify", seed, 6, 6, 1, 2]
    chain = "\n".join(lines) + "\n"
    for text in (chain.replace(" ", "  ", 1), " " + chain, chain.replace(" ", "\t", 1), chain.replace("\n", " \n", 1),
                 chain.replace(lines[0].split()[1], lines[0].split()[1].upper(), 1),
                 chain.replace("\n", " producer=" + "00" * 32 + " garbage\n", 1),
                 chain.replace("\n", " producer=" + "00" * 31 + "0A\n", 1)):
        assert _verdict(c_binary, vargs, text) == (4, "reject 0")
        assert _verdict(binary, vargs, text) == (4, "reject 0")
    long_line = lines[0] + "\n" + "x" * 70000 + "\n"
    assert _verdict(c_binary, vargs, long_line) == (4, "reject 1")
    assert _verdict(binary, vargs, long_line) == (4, "reject 1")
