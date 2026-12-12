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
The Go program only generates chains. It has no validator and does not reject bad input (spec
section 10), so nothing here claims that. Skipped only if Go is not installed; CI installs it.
"""

import json
import os
import random
import shutil
import subprocess
from pathlib import Path

import pytest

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
