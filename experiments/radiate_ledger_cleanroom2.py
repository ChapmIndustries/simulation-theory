"""JB. From repo root, run with PYTHONPATH=src:. and one BLAS thread."""
from __future__ import annotations

import argparse
import random
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "runs/2026-12-27_radiate_ledger_cleanroom2_REGISTRATION.md":
        "b0bb67cea56bcbdc48645fa644d8920b8aecf805c7949f58d0ca1a88940cd4e5",
    "impl/radiate_ledger_ref2.py":
        "d9edc7c60f376c14bbdfba87d4cb204e4ab4e8b524da41f1c8c0c11c58782359",
}
ANCHOR = bytes.fromhex("eefd8be4df8103f716deb63c3def4cbb44afbb5ce1f7d64b6bffb1d2dbed397e")
SEED = 202612271206
FIELDS = ("genesis", "root", "header", "hash", "root+hash")
MUTATIONS = (("parent_hash", 0), ("height", 32), ("ruleset", 40),
             ("mass", 76), ("producer", 116), ("state_root", 44))


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def verify_pins():
    for name, expected in PINS.items():
        require(sha256((ROOT/name).read_bytes()).hexdigest() == expected, "drift " + name)


def population():
    from simtheory import walk_radiate9 as xb

    xb.freeze()
    for q in (16, 32):
        launch = xb.launch(q)
        require(launch.shape == (4, 96, 96, q//2), "launch shape")
        view = launch.reshape(-1, q//2)
        require(not any(view[:, j].any() for j in range(q//2) if j not in (0, q//4)),
                "launch basis")
        yield (f"xb9-q{q}", q, 96, 0, 1, 32, [(int(p[0]), int(p[q//4])) for p in view])

    pairs = [(0, 0)]*1024
    for port, u in enumerate((-5, 5, 5, 5)):
        pairs[256*port+255] = (u, 0)
    pairs[2*256+15*16+1] = (0, 2)
    pairs[14] = (-1, 0)
    yield ("seam", 16, 16, 1, 1, 32, pairs)

    rng = random.Random(SEED)
    for i in range(200):
        pairs = [(0, 0)]*1024
        count = (1, 2, 7, 31, 128, 256, 512, 1024)[(i//4)%8]
        for index in rng.sample(range(1024), count):
            pair = (rng.randint(-4096, 4096), rng.randint(-4096, 4096))
            pairs[index] = pair if any(pair) else (1, 0)
        yield (f"r{i:03}", 16, 16, i % 2, (i//2) % 2, 8+i % 25, pairs)


def original(case):
    import numpy as np
    from simtheory import radiate_ledger as repo

    _, q, n, g, f, _, pairs = case
    launch = np.zeros((4, n, n, q//2), dtype=object)
    for row, (u, v) in zip(launch.reshape(-1, q//2), pairs, strict=True):
        row[0], row[q//4] = u, v
    return repo.State.start(q, n, g, bool(f), launch)


def difference(label, tick, field, a, b):
    offset = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return (f"{label} t={tick} {field} offset={offset} lengths={len(a)},{len(b)} "
            f"ref={a[offset:offset+32].hex()} repo={b[offset:offset+32].hex()}")


def locate(a, b, s):
    """On mismatch, localize the first unequal Z, even across length changes."""
    if a == b:
        return "snapshot equal"
    at = 0
    h = s.box.q//4

    def parts():
        yield "settings/tick", 22
        yield "D", None
        for key in ("k", "re", "field", "support", "total"):
            for j in range(h):
                yield f"{key}[{j}]", None
        for i in range(s.box.n**2):
            yield f"site[{i}].xy", 8
            for key, count in (("psi", 8*h), ("rho", h), ("beta", h), ("e", 2*h),
                               ("b", h), ("a", 2*h), ("j", 2*h)):
                for j in range(count):
                    yield f"site[{i}].{key}[{j}]", None
            yield f"site[{i}].links", 2

    for key, width in parts():
        width = width or 5+int.from_bytes(a[at+1:at+5], "little")
        if a[at:at+width] != b[at:at+width]:
            return f"{key} starts at {at}"
        at += width
    return "trailing bytes"


def compare(case):
    verify_pins()
    from impl import radiate_ledger_ref2 as ref
    from simtheory import radiate_ledger as repo

    name, q, n, g, f, steps, pairs = case
    a = ref.token(ref.Box(q, n, g, f), pairs)
    initial = original(case)
    b = repo.genesis_bytes(initial)
    streams = [[a, b]]
    counts = [int(a != b), 0, 0, 0]
    first = difference(name, 0, "genesis", a, b) if a != b else None
    s = ref.prepare(a)
    ra = ref.root(s)
    ha = ref.header(ref.digest(b"st-rad-genesis", a), 0, ra)
    chain = repo.Chain.start(initial)
    block = chain.blocks[0]
    for t in range(steps+1):
        if t:
            s, ha = ref.produce(s, ref.block_hash(ha))
            block = chain.advance()
            ra = ref.HEADER.unpack(ha)[3]
        rb, hb = block.state_root, block.encode()
        da, db = ref.block_hash(ha), block.hash()
        row = [(ra, rb), (ha, hb), (da, db)]
        for j, (x, y) in enumerate(row, 1):
            if x != y:
                counts[j] += 1
                if first is None:
                    first = difference(name, t, FIELDS[j], x, y)
                    left, right = ref.snapshot(s), repo.snapshot_bytes(chain.world)
                    first += " " + locate(left, right, s)
                    if left != right:
                        first += " " + difference(name, t, "snapshot", left, right)
        if name == "seam" and not t and (ra != ANCHOR or rb != ANCHOR):
            first = first or f"seam anchor failed {ra.hex()} {rb.hex()}"
        streams.append(row)
    return name, streams, counts, first


def flip(data, offset=0):
    return data[:offset] + bytes([data[offset] ^ 1]) + data[offset+1:]


def rejected(error, fn, *args):
    try:
        fn(*args)
    except error:
        return True
    return False


def attacks(case, verbose=True):
    """Require explicit refusal, unchanged prefix and subsequent honest admission."""
    verify_pins()
    from impl import radiate_ledger_ref2 as ref
    from simtheory import ledger, radiate_ledger as repo

    data = ref.token(ref.Box(16, 16, 1, 1), case[-1])
    raw = repo.genesis_bytes(original(case))
    require(data == raw, "different seam tokens")
    base = ref.Chain.start(data, ANCHOR)
    good, head = ref.produce(base.state, ref.block_hash(base.history[0]))
    claim = ref.snapshot(good)
    source = repo.Chain.start(repo.read_genesis(raw, ANCHOR))
    block = source.advance()
    world = source.world
    require(head == block.encode() and claim == repo.snapshot_bytes(world), "honest bytes")
    require(base.accept(head, claim).state == good, "honest reference")
    clean = repo.Chain.start(repo.read_genesis(raw, ANCHOR))
    clean.accept(block, world)
    require(repo.snapshot_bytes(clean.world) == claim, "honest repository")
    results = {}
    for label, buf, anchor in (("trust", data, flip(ANCHOR)), ("trailing", data+b"\0", ANCHOR)):
        results[label] = (rejected(ref.Invalid, ref.Chain.start, buf, anchor),
                          rejected(ledger.InvalidBlock, repo.read_genesis, buf, anchor))

    for label, pos in (*MUTATIONS, ("claim", None)):
        left = ref.Chain.start(data, ANCHOR)
        right = repo.Chain.start(repo.read_genesis(raw, ANCHOR))
        prefix = left.history
        image = ref.snapshot(left.state)
        original_state = right.world
        require(prefix == tuple(b.encode() for b in right.blocks)
                and image == repo.snapshot_bytes(right.world), "prefix")
        if pos is not None:
            value = getattr(block, label)
            bad = replace(block, **{label: flip(value) if isinstance(value, bytes) else value ^ 1})
            changed = flip(head, pos)
            require(changed == bad.encode(), "edit " + label)
            a = rejected(ref.Invalid, left.accept, changed)
            b = rejected(ledger.InvalidBlock, right.accept, bad)
        else:
            re = world.slice.re.copy()
            re.flat[0] += 1
            bad_claim = replace(world, slice=replace(world.slice, re=re))
            changed = ref.snapshot(replace(good, re=(good.re[0]+1,)+good.re[1:]))
            require(changed != claim, "claim edit")
            a = rejected(ref.Invalid, left.accept, head, changed)
            b = rejected(ledger.InvalidBlock, right.accept, block, bad_claim)
        results[label] = (a, b)
        if a and b:
            require(left.history == prefix and ref.snapshot(left.state) == image
                    and right.world is original_state and repo.snapshot_bytes(right.world) == image
                    and tuple(b.encode() for b in right.blocks) == prefix, "non-atomic " + label)
            accepted = left.accept(head, claim)
            right.accept(block, world)
            require(accepted.history == tuple(b.encode() for b in right.blocks)
                    and ref.snapshot(accepted.state) == repo.snapshot_bytes(right.world) == claim,
                    "retry " + label)
    if verbose:
        for label, (a, b) in results.items():
            print(f"reject {label} ref={a} repo={b}")
    return results


def traces():
    return [[sha256(), sha256()] for _ in FIELDS]


def record(group, rows):
    for side, data in enumerate(rows[0]):
        group[0][side].update(data)
    for pairs in rows[1:]:
        for index, pair in enumerate(pairs, 1):
            for side, data in enumerate(pair):
                group[index][side].update(data)
                if index != 2:
                    group[4][side].update(data)


def show(name, group):
    for key, (left, right) in zip(FIELDS, group):
        print(name, key, left.hexdigest(), right.hexdigest(), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    verify_pins()
    print("pins ok", *PINS.values(), "seed", SEED, "jobs", args.jobs, flush=True)
    cases = list(population())
    all_cases, random_cases = traces(), traces()
    counts = [0]*4
    distinct, first, heights, chains = set(), None, 0, 0
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for name, streams, errors, problem in pool.map(compare, cases, chunksize=1):
            chains += 1
            heights += len(streams)-1
            counts = [a+b for a, b in zip(counts, errors)]
            if problem and not first:
                first = problem
                print("FIRST", first, flush=True)
            record(all_cases, streams)
            if name.startswith("r"):
                distinct.add(streams[0][0])
                record(random_cases, streams)
                if len(distinct) % 50 == 0:
                    print("distinct random", len(distinct), "heights so far", heights, flush=True)
            else:
                fixed = traces()
                record(fixed, streams)
                print(name, "heights", len(streams)-1, "genesis root", streams[1][0][0].hex(),
                      "tip hash", streams[-1][2][0].hex())
                show(name, fixed)
    show("random", random_cases)
    show("all", all_cases)
    print("chains", chains, "heights", heights, "distinct", len(distinct),
          "differences genesis/root/header/hash", *counts, flush=True)
    controls = attacks(cases[2])
    passed = (not first and not any(counts) and chains == 203 and heights == 4299
              and len(distinct) == 200 and len(controls) == 9
              and all(a and b for a, b in controls.values()))
    print("PASS" if passed else "FAIL", "JB")
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(main())
