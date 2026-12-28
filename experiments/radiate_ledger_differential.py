"""IC registered clean-room differential. Exit 1 preserves a failed primary.

Run from repository root with PYTHONPATH=src:. and single-thread BLAS.
Launch fixtures are inputs. No repository account or hash steers the
reference or its separate, post-inspection convention check.
"""

import argparse
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from struct import pack

import numpy as np

from experiments import radiate_ledger_check as example
from experiments import walk_radiate9 as xb
from impl import radiate_ledger_ref as ref
from simtheory import ledger as core
from simtheory import radiate_ledger as repo

BASE = Path(__file__).resolve().parents[1]
PINS = {
    "runs/2026-12-27_radiate_ledger_cleanroom_REGISTRATION.md":
        "e73acf4f9e4f7e16a862281de8ef31dddd3760e2bc35e1b24fe503cbe0ec902e",
    "impl/radiate_ledger_ref.py":
        "1c1987551abddf5e991edffe0450dca9bd071850c347490179c147d05b45b0b1",
    "runs/2026-12-27_radiate_ledger_cleanroom_DIAGNOSTIC.md":
        "bd5b2d114c48c6d3ba6c0ac2e2ea0cdd1441fe504f86b451decca4ce3f0fcb0f",
}
SEAM = bytes.fromhex("eefd8be4df8103f716deb63c3def4cbb44afbb5ce1f7d64b6bffb1d2dbed397e")
SEED = 2026122708


def check(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def freeze():
    for path, expected in PINS.items():
        check(sha256((BASE / path).read_bytes()).hexdigest() == expected, path)
        print(expected, path, flush=True)
    xb.freeze()
    check(sha256(example.PLAN.read_bytes()).hexdigest() == example.PIN, "HD registration")


def jobs():
    # Keep the PRNG in the parent. No worker scheduling affects a draw.
    yield "XB9-16", 32, None
    yield "XB9-32", 32, None
    yield "seam", 32, None
    rng = random.Random(SEED)
    for i in range(200):
        count = (1, 2, 7, 31, 128, 256, 512, 1024)[i//4 % 8]
        ports = [(0, 0)] * 1024
        for pos in rng.sample(range(1024), count):
            pair = (rng.randint(-4096, 4096), rng.randint(-4096, 4096))
            ports[pos] = pair if pair != (0, 0) else (1, 0)
        cfg = ref.Settings(16, 16, i % 2, i//2 % 2)
        yield f"random-{i:03}", 8 + i % 25, (cfg, ports)


def inputs(name, draw):
    if name == "seam":
        # Express the published seam independently, then verify its token.
        cfg = ref.Settings(16, 16, 1, 1)
        pairs = [(0, 0)] * 1024
        for port, v in enumerate((-5, 5, 5, 5)):
            pairs[port*256+255] = (v, 0)
        pairs[2*256+15*16+1] = (0, 2)
        pairs[14] = (-1, 0)
        initial = example.seam()
    elif name.startswith("XB9-"):
        q = int(name.split("-")[1])
        cfg = ref.Settings(q, 96, 0, 1)
        launch = xb.launch(q)
        pairs = [tuple(p) for p in launch[..., ::q//4].reshape(-1, 2)]
        initial = repo.State.start(q, 96, 0, True, launch)
    else:
        cfg, pairs = draw
        launch = np.zeros((4, 16, 16, 8), dtype=object)
        launch[..., ::4] = np.asarray(pairs, dtype=object).reshape(4, 16, 16, 2)
        initial = repo.State.start(16, 16, cfg.gauge, bool(cfg.feedback), launch)
    raw = ref.genesis_bytes(cfg, pairs)
    check(repo.genesis_bytes(initial) == raw, f"{name} token bytes")
    return raw, initial


def first_field(a, b):
    """Only called after the independent commitments have been compared."""
    s = b.slice
    for name, x, y in [("settings", a.cfg, (b.q, b.n, b.gauge, int(b.on))),
                       ("tick", a.tick, s.t), ("D", a.D, s.d)]:
        if x != y:
            return f"{name} ref={x} repo={y}"
    for name in ("k", "re", "field", "support", "total"):
        for j, (x, y) in enumerate(zip(getattr(a, name), getattr(s, name), strict=True)):
            if x != y:
                return f"{name}[{j}] ref={x} repo={y} support={a.support[j]}"
    for i, cell in enumerate(a.cells):
        y, x = divmod(i, a.cfg.n)
        for key in cell._fields:
            arr = getattr(s, key)
            left = np.asarray(getattr(cell, key), dtype=object)
            right = arr[:, y, x] if key in ("psi", "e", "a", "j", "links") else arr[y, x]
            for idx in np.ndindex(left.shape):
                if left[idx] != right[idx]:
                    return f"x={x} y={y} {key}{idx} ref={left[idx]} repo={right[idx]}"
    if ref.snapshot(a) != repo.snapshot_bytes(b):
        return "canonical bytes"
    return "Merkle reduction or header"


def with_support(s):
    """Secondary test only. The frozen state is never modified or replaced in dynamics."""
    return s._replace(total=ref.add(s.total, s.support))


def stream(h, s):
    for v in (s.k, s.field, s.support, s.total):
        h.update((" ".join(map(str, v)) + "\n").encode("ascii"))


def compare(task):
    name, ticks, draw = task
    raw, initial = inputs(name, draw)
    a = ref.prepare(raw)
    b = repo.Chain.start(initial)
    parents = [ref.commitment(raw)] * 2
    traces = [sha256() for _ in range(3)]
    accounts = [sha256() for _ in range(3)]
    # Per side, count state-root, block-hash and wire-header differences.
    counts = [[0, 0, 0], [0, 0, 0]]
    first = [None, None]
    exceptional = 0
    for t in range(ticks+1):
        if t:
            a = ref.advance(a)
            b.advance()
        secondary = with_support(a)
        observed = b.blocks[-1]
        expected = observed.encode()
        digest = observed.hash()
        traces[2].update(observed.state_root + digest)
        if name.startswith("XB9-"):
            for h, s in zip(accounts, (a, secondary, b.world.slice)):
                stream(h, s)
        for mode, candidate in enumerate((a, secondary)):
            sr = ref.root(candidate)
            header = ref.make_header(parents[mode], candidate.tick, sr)
            bh = ref.block_hash(header)
            parents[mode] = bh
            traces[mode].update(sr + bh)
            flags = (sr != observed.state_root, bh != digest, header != expected)
            if t == 0 and name == "seam":
                check(sr == observed.state_root == SEAM, "published seam anchor")
            if mode == 0 and flags[0] != any(a.support):
                exceptional += 1
            for j, flag in enumerate(flags):
                counts[mode][j] += int(flag)
            if any(flags) and first[mode] is None:
                field = first_field(candidate, b.world)
                first[mode] = (t, field, sr.hex(), observed.state_root.hex(), bh.hex(), digest.hex())
    result = dict(name=name, ticks=ticks, token=sha256(raw).hexdigest(),
                  counts=counts, first=first, exceptional=exceptional,
                  traces=[h.hexdigest() for h in traces],
                  tips=[v.hex() for v in (*parents, digest)])
    if name.startswith("XB9-"):
        result["accounts"] = [h.hexdigest() for h in accounts]
        result["target"] = example.ACCOUNTS[a.cfg.q]
    return result

def flip(raw, i=0):
    return raw[:i] + bytes([raw[i] ^ 1]) + raw[i+1:]


def rejection(function, error, reason):
    try:
        function()
    except error as exc:
        check(str(exc) == reason, f"wrong rejection {exc!r}, expected {reason!r}")
        return str(exc)
    raise RuntimeError(f"accepted attack, expected {reason!r}")


def refuse(label, a, b, one, two):
    left = rejection(a, ValueError, one)
    right = rejection(b, core.InvalidBlock, two)
    print(label, "REJECT ref=", left, "repo=", right)


def attacks():
    token, initial = inputs("seam", None)
    a = ref.Chain.start(token, SEAM)
    b = repo.Chain.start(repo.read_genesis(token, SEAM))
    p = ref.advance(a.state)
    child = ref.make_header(ref.block_hash(a.headers[0]), 1, ref.root(p))
    source = repo.Chain.start(initial)
    block = source.advance()
    # Positive controls use each implementation's own correct child.
    aa = a.accept(child, ref.snapshot(p))
    bb = repo.Chain.start(initial)
    bb.accept(block, source.world)
    check(aa.state == p and bb.blocks[-1] == block, "honest controls")
    print("positive controls accepted both headers and canonical claims")
    old = (ref.snapshot(a.state), a.headers, repo.snapshot_bytes(b.world),
           tuple(h.encode() for h in b.blocks))

    def unchanged():
        now = (ref.snapshot(a.state), a.headers, repo.snapshot_bytes(b.world),
               tuple(h.encode() for h in b.blocks))
        check(old == now, "non-atomic rejection")

    refuse("T1 anchor", lambda: ref.Chain.start(token, flip(SEAM)),
           lambda: repo.read_genesis(token, flip(SEAM)), "genesis root", "untrusted genesis")
    refuse("T2 trailing", lambda: ref.Chain.start(token+b"\x00", SEAM),
           lambda: repo.read_genesis(token+b"\x00", SEAM), "trailing bytes", "trailing bytes")
    wrong_link = "wrong height or parent link"
    reserved = "nonzero reserved field"
    for name, offset, edit, expected in [
        ("T3 parent", 0, dict(parent_hash=flip(block.parent_hash)), wrong_link),
        ("T4 height", 32, dict(height=0), wrong_link),
        ("T5 law", 40, dict(ruleset=block.ruleset ^ 1), "wrong radiating ruleset"),
        ("T6 mass", 76, dict(mass=1), reserved),
        ("T7 producer", 116, dict(producer=flip(block.producer)), reserved),
        ("T8 state-root", 44, dict(state_root=flip(block.state_root)), "radiating replay mismatch"),
    ]:
        forged = replace(block, **edit)
        check(flip(block.encode(), offset) == forged.encode(), "different edits")
        refuse(name, lambda offset=offset: a.accept(flip(child, offset)),
               lambda forged=forged: b.accept(forged),
               "child root" if offset == 44 else "child metadata", expected)
        unchanged()
    # Additional attacks change a compact link under a correct header.
    def bad_link(state):
        links = state.slice.links.copy()
        links[1, -1, -1] ^= 1
        return replace(state, slice=replace(state.slice, links=links))

    corrupted = bad_link(source.world)
    check(repo.snapshot_bytes(corrupted) == flip(repo.snapshot_bytes(source.world),
          len(repo.snapshot_bytes(source.world))-1), "claim edit")
    claim = ref.snapshot(p)
    refuse("extra claim", lambda: a.accept(child, flip(claim, len(claim)-1)),
           lambda: b.accept(block, corrupted), "claim", "false claimed slice")
    unchanged()
    other = ref.advance(p)
    nxt = ref.make_header(ref.block_hash(child), 2, ref.root(other))
    block2 = source.advance()
    check(aa.accept(nxt).state == other, "bound control")
    repo.validate(bb.world, block, block2)
    last = p.cells[-1]
    wrong = last._replace(links=(last.links[0], last.links[1] ^ 1))
    bad = aa._replace(state=p._replace(cells=p.cells[:-1] + (wrong,)))
    refuse("extra detached parent", lambda: bad.accept(nxt),
           lambda: repo.validate(corrupted, block, block2), "predecessor", "checkpoint mismatch")
    print("registered tamper rejection=8/8 both, additional=2/2 both, atomicity checked")


def mesh_controls():
    count = 0
    for q in (16, 32):
        for n in range(8, 25):
            if n % q == 0:
                continue
            raw = (pack("<IIIBB", ref.RULE, q, n, 0, 1) + ref.encode(1)
                   + ref.encode(0)*(8*n*n-1))
            rejection(lambda raw=raw: ref.Chain.start(raw, SEAM), ValueError, "mesh")
            rejection(lambda raw=raw: repo.read_genesis(raw, SEAM), core.InvalidBlock,
                      "bad flux bundle or gauge")
            count += 1
    check(count == 33, "invalid mesh count")
    print("mesh negative controls rejected at settings", count, "both")


def run(workers):
    freeze()
    print("python", sys.version.split()[0], "numpy", np.__version__, "seed", SEED, flush=True)
    attacks()
    mesh_controls()
    cases = list(jobs())
    check(len(cases) == 203, "case count")
    print("trace=sha256(state||block for heights 0..T), order=frozen,diagnostic,repository")
    print("mismatch counts per mode = state,block,wire. First = tick,field,sr_ref,sr_repo,bh_ref,bh_repo")
    results = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        pending = [pool.submit(compare, task) for task in cases]
        # Wait for short cases first, emit progress without changing order of scoring.
        for i in [2, *range(3, len(cases)), 0, 1]:
            row = pending[i].result()
            if i in (0, 1, 2) or (i-2) % 25 == 0:
                print("completed", row["name"], flush=True)
        results = [f.result() for f in pending]
    check(len({r["token"] for r in results[3:]}) == 200, "duplicate token")
    total = sum(r["ticks"] + 1 for r in results)
    check(total == 4299, "lost height")
    account_ok = True
    for row in results:
        print(row["name"], row["ticks"], row["token"], row["counts"], *row["traces"])
        if row["first"][0]:
            print("first-field", row["name"], *row["first"][0][:2])
        if row["name"] in ("XB9-16", "XB9-32", "seam", "random-000") or row["first"][1]:
            print("first", row["name"], row["first"])
            print("tip", row["name"], *row["tips"])
        if "accounts" in row:
            matches = [value == row["target"] for value in row["accounts"]]
            print("KHST", row["name"], *row["accounts"], "published", row["target"], "matches", matches)
            account_ok &= all(matches[1:])
    verdicts = []
    print("cases", len(results), "transitions", total-len(results), "heights", total)
    for mode, label in enumerate(("FROZEN", "SECONDARY")):
        counts = [sum(r["counts"][mode][k] for r in results) for k in range(3)]
        wrong = [r for r in results if r["first"][mode]]
        verdicts.append(not any(counts))
        print(label, "mismatches", counts, "affected chains", len(wrong))
        if wrong:
            case = min(wrong, key=lambda r: r["first"][mode][0])
            print("first by height then case order", case["name"], *case["first"][mode])
    exceptions = sum(r["exceptional"] for r in results)
    print("exceptions to state-root mismatch iff nonzero support", exceptions)
    diagnostic = verdicts[1] and not exceptions and account_ok
    print("PRIMARY", "PASS" if verdicts[0] else "FAIL",
          "DIAGNOSTIC", "PASS" if diagnostic else "FAIL")
    return int(not (verdicts[0] and diagnostic))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=2)
    raise SystemExit(run(parser.parse_args().workers))
