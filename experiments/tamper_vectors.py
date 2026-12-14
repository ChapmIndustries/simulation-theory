"""Build tests/golden/tampered_chains_v0_1.json: chains with the verdict every validator must give.

    PYTHONPATH=src python experiments/tamper_vectors.py           # rewrite the file
    PYTHONPATH=src python experiments/tamper_vectors.py --check   # exit 1 if the committed file differs

Each case is a command line for the verify tool (SPEC_CORE_LEDGER section 10), the bytes to give it on
standard input, and the exit status and verdict it must produce. The expected verdict is written down
here from how the case was made (the position of the first line that was damaged), not by running any
validator. tests/test_tamper_vectors.py then requires the Python, C and Go tools to agree with it.

No random numbers: every choice is fixed below, so the file is the same on every machine.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

from simtheory import forced_ledger as F
from simtheory import ledger as L
from simtheory.contracts import forcing
from simtheory.contracts import lattice_gas as lg
from simtheory.verify_tool import format_block

OUT = Path(__file__).resolve().parents[1] / "tests" / "golden" / "tampered_chains_v0_1.json"
FORMAT = "tampered-chains v0.1"


class Base:
    """One honest chain and everything needed to rebuild or forge it."""

    def __init__(self, name, tag, w, h, a, d, ticks, obstacles=(), force=None):
        self.name, self.w, self.h, self.a, self.d, self.ticks = name, w, h, a, d, ticks
        self.seed = L.H(b"st-tamper", tag.encode())
        self.obstacles = frozenset(obstacles)
        self.force = force
        self.worlds = [L.genesis_world(self.seed, w, h, a, d, self.obstacles)]
        self.blocks = [self.genesis_block()]
        self.extend(self.blocks, self.worlds, ticks)

    def genesis_block(self):
        s, w, h, a, d, o = self.seed, self.w, self.h, self.a, self.d, self.obstacles
        if self.force is None:
            return L.block_for(self.worlds[0], None, (0, 0), L.genesis_params_hash(s, w, h, a, d, o))
        return F.block_for(self.worlds[0], None, (0, 0), 0, *self.force,
                           F.genesis_params_hash(s, w, h, a, d, *self.force, o))

    def step(self, world, tick, threshold=None):
        """(next world, obstacle impulse, firings) of one honest tick."""
        if self.force is None:
            _, nxt, imp = L.step(world, self.seed, tick)
            return nxt, imp, 0
        k, thr = self.force
        _, nxt, imp, fired = F.step(world, self.seed, tick, k, thr if threshold is None else threshold)
        return nxt, imp, fired

    def block(self, world, parent, imp, fired):
        if self.force is None:
            return L.block_for(world, parent, imp)
        return F.block_for(world, parent, imp, fired, *self.force)

    def extend(self, blocks, worlds, upto):
        """Continue honestly from the last block and world until the chain has blocks 0..upto."""
        while len(blocks) <= upto:
            nxt, imp, fired = self.step(worlds[-1], blocks[-1].height)
            blocks.append(self.block(nxt, blocks[-1], imp, fired))
            worlds.append(nxt)

    def args(self, **change):
        v = dict(seed=self.seed.hex(), w=self.w, h=self.h, a=self.a, d=self.d, force=self.force,
                 obstacles=";".join(f"{q},{r}" for q, r in sorted(self.obstacles)))
        v.update(change)
        out = ["--verify"]
        if v["force"] is not None:
            out += ["--forced", str(v["force"][0]), str(v["force"][1])]
        out += [v["seed"], str(v["w"]), str(v["h"]), str(v["a"]), str(v["d"])]
        if v["obstacles"]:
            out.append(v["obstacles"])
        return out


def text(blocks, producers=()):
    """Chain text. `producers` lists the heights whose producer field is written out."""
    rows = []
    for b in blocks:
        rows.append(format_block(b) + (f" producer={b.producer.hex()}" if b.height in producers else ""))
    return "".join(r + "\n" for r in rows)


def rechain(blocks, start):
    """Recompute every parent hash from `start` on, so the headers are consistent with each other."""
    out = list(blocks)
    for n in range(max(start, 1), len(out)):
        out[n] = replace(out[n], parent_hash=out[n - 1].hash())
    return out


FIELDS1 = ["height", "block hash", "state root", "mass", "momentum e1", "momentum e2",
           "obstacle impulse e1", "obstacle impulse e2"]
FIELDS3 = FIELDS1 + ["force firings", "force impulse e1", "force impulse e2"]


def bump(value, hexfield):
    if hexfield:
        return value[:-1] + ("0" if value[-1] != "0" else "1")
    return str(int(value) + 1)


def with_field(block, index, delta=1):
    """The header with one committed field changed by `delta` (index as in the chain text; not 1, the hash)."""
    if index == 0:
        return replace(block, height=block.height + delta)
    if index == 2:
        root = bytearray(block.state_root)
        root[-1] ^= 1
        return replace(block, state_root=bytes(root))
    if index == 3:
        return replace(block, mass=block.mass + delta)
    if index in (4, 5):
        p = list(block.momentum)
        p[index - 4] += delta
        return replace(block, momentum=tuple(p))
    if index in (6, 7):
        p = list(block.obstacle_impulse)
        p[index - 6] += delta
        return replace(block, obstacle_impulse=tuple(p))
    if index == 8:
        return replace(block, force_firings=block.force_firings + delta)
    p = list(block.force_impulse)
    p[index - 9] += delta
    return replace(block, force_impulse=tuple(p))


def cases_for(base, cases):
    n_fields = 8 if base.force is None else 11
    names = FIELDS1 if base.force is None else FIELDS3
    honest = text(base.blocks)
    lines = honest.splitlines()
    last = base.ticks
    mid = last // 2 + 1  # the block most cases damage

    def add(group, slug, what, stdin, verdict, args=None, raw=None):
        case = {"id": f"{base.name}/{group}/{slug}", "group": group, "what": what,
                "args": base.args() if args is None else args}
        if raw is None:
            case["stdin"] = stdin
        else:
            case["stdin_hex"] = raw.hex()
        case["exit"] = 0 if verdict.startswith("ok") else 4
        case["stdout"] = verdict
        cases.append(case)

    def join(rows):
        return "".join(r + "\n" for r in rows)

    # --- honest chains must be accepted ---------------------------------------------------------
    add("honest", "whole", "the honest chain", honest, f"ok {last}")
    add("honest", "prefix", "a prefix of the honest chain is valid", join(lines[:mid]), f"ok {mid - 1}")
    add("honest", "genesis-only", "the genesis block alone", join(lines[:1]), "ok 0")
    add("honest", "no-final-newline", "the last line has no newline", honest[:-1], f"ok {last}")
    if base.obstacles:
        shuffled = sorted(base.obstacles, reverse=True)
        shuffled.append(shuffled[0])
        add("honest", "obstacle-order", "obstacles listed in another order, one of them twice: only the set counts",
            honest, f"ok {last}", base.args(obstacles=";".join(f"{q},{r}" for q, r in shuffled)))

    # --- one field of one line changed; the hash on the line left as it was ---------------------
    for i in range(n_fields):
        n = (i * 3 + 1) % (last + 1)
        rows = [ln.split(" ") for ln in lines]
        rows[n][i] = bump(rows[n][i], i in (1, 2))
        add("field", f"{names[i].replace(' ', '-')}@{n}", f"{names[i]} of block {n} changed by one unit, hash not updated",
            join(" ".join(r) for r in rows), f"reject {n}")
    rows = [ln.split(" ") for ln in lines]
    rows[mid][4] = str(int(rows[mid][4]) - 1)
    add("field", f"momentum-e1-minus@{mid}", f"momentum e1 of block {mid} lowered by one", join(" ".join(r) for r in rows),
        f"reject {mid}")

    # --- one field changed and every hash recomputed: only recomputing the physics catches it ----
    for i in [0] + list(range(2, n_fields)):
        n = (i * 2 + 1) % last + 1
        forged = list(base.blocks)
        forged[n] = with_field(forged[n], i)
        add("rehashed", f"{names[i].replace(' ', '-')}@{n}",
            f"{names[i]} of block {n} changed by one unit, then this and every later block hash recomputed",
            text(rechain(forged, n)), f"reject {n}")
    forged = list(base.blocks)
    forged[mid] = with_field(with_field(forged[mid], 4, 1), 6, -1)
    add("rehashed", f"balanced-book@{mid}",
        f"block {mid}: one unit moved from the obstacle impulse to the momentum, so the conservation book still balances; "
        "hashes recomputed", text(rechain(forged, mid)), f"reject {mid}")
    if base.force is not None:
        c1, c2 = lg.OFFSETS[base.force[0]]
        forged = list(base.blocks)
        b = with_field(forged[mid], 8, 1)
        for idx, c in ((9, c1), (10, c2), (4, c1), (5, c2)):
            b = with_field(b, idx, 2 * c)
        forged[mid] = b
        add("rehashed", f"one-extra-firing@{mid}",
            f"block {mid}: one more force firing claimed, with force impulse and momentum raised to match, so every book "
            "balances; hashes recomputed", text(rechain(forged, mid)), f"reject {mid}")

    # --- a different history from block n on, continued by the correct rules, all headers consistent ----
    def fork(slug, what, n, world, imp=None, fired=None):
        honest_imp = tuple(x - y for x, y in zip(base.blocks[n].obstacle_impulse, base.blocks[n - 1].obstacle_impulse))
        honest_fired = 0 if base.force is None else base.blocks[n].force_firings - base.blocks[n - 1].force_firings
        blocks = base.blocks[:n]
        blocks.append(base.block(world, blocks[-1], honest_imp if imp is None else imp,
                                 honest_fired if fired is None else fired))
        assert blocks[n] != base.blocks[n], slug
        worlds = base.worlds[:n] + [world]
        base.extend(blocks, worlds, last)
        add("fork", f"{slug}@{n}", what + "; the chain then continues by the correct rules with consistent hashes",
            text(blocks), f"reject {n}")

    def find(pred):
        for n in range(1, last + 1):
            for idx, s in enumerate(base.worlds[n].cells):
                if not s & lg.OBSTACLE and pred(s):
                    return n, idx
        raise AssertionError(f"{base.name}: no cell for a fork case")

    def edited(n, edits):
        w = base.worlds[n].copy()
        for idx, value in edits:
            w.cells[idx] = value
        return w

    pairs = [(1 << i) | (1 << (i + 3)) for i in range(3)]
    n, idx = find(lambda s: s in pairs)
    turned = pairs[(pairs.index(base.worlds[n].cells[idx]) + 1) % 3]
    fork("pair-turned", f"in block {n} a head-on pair leaves along another axis (mass and momentum unchanged, as a wrong "
         "tie bit or a wrong collision rule would give)", n, edited(n, [(idx, turned)]))

    n, src = find(lambda s: s & 1)
    dst = next(j for j, s in enumerate(base.worlds[n].cells) if not s & lg.OBSTACLE and not s & 1 and j != src)
    cells = base.worlds[n].cells
    fork("particle-teleported", f"in block {n} one particle is in another cell with the same velocity (mass and momentum "
         "unchanged)", n, edited(n, [(src, cells[src] & ~1), (dst, cells[dst] | 1)]))

    n, idx = find(lambda s: not s & 2)
    fork("particle-created", f"in block {n} a particle appears from nothing; the header totals are those of the forged state",
         n, edited(n, [(idx, base.worlds[n].cells[idx] | 2)]))

    n, idx = find(lambda s: s & 9 == 9)
    fork("pair-destroyed", f"in block {n} two opposite particles vanish (momentum unchanged, mass down by two)",
         n, edited(n, [(idx, base.worlds[n].cells[idx] & ~9)]))

    n = mid
    two, imp_b, fired_b = base.step(base.worlds[n], n)
    imp_a = tuple(x - y for x, y in zip(base.blocks[n].obstacle_impulse, base.blocks[n - 1].obstacle_impulse))
    fired_a = 0 if base.force is None else base.blocks[n].force_firings - base.blocks[n - 1].force_firings
    fork("tick-skipped", f"block {n} holds the state two ticks after block {n - 1}", n, two,
         (imp_a[0] + imp_b[0], imp_a[1] + imp_b[1]), fired_a + fired_b)
    fork("time-frozen", f"block {n} repeats the state of block {n - 1}", n, base.worlds[n - 1].copy(), (0, 0), 0)
    for n in range(1, last + 1):  # the first block where other bits change anything (a small box may have none)
        other, imp, fired = base.step(base.worlds[n - 1], n - 1 + 1000)
        if other.cells != base.worlds[n].cells:
            fork("other-tick-bits", f"block {n} was computed with the random bits of tick {n - 1 + 1000} instead of "
                 f"tick {n - 1}", n, other, imp, fired)
            break
    n = mid
    if base.force is not None:
        for slug, thr, words in (("force-off", 0, "switched off"), ("force-full", F.THRESHOLD_MAX, "at full strength")):
            if thr == base.force[1]:
                continue
            for n in range(1, last + 1):  # the first tick on which that changes anything
                nxt, imp, fired = base.step(base.worlds[n - 1], n - 1, threshold=thr)
                if nxt.cells != base.worlds[n].cells:
                    break
            fork(slug, f"block {n} was computed with the force {words} for that one tick; firings and impulse are those of "
                 "the forged tick", n, nxt, imp, fired)

    # --- lines missing, repeated or out of order --------------------------------------------------
    add("structure", "empty", "no input at all", "", "reject 0")
    add("structure", "block-missing", "block 1 left out", join(lines[:1] + lines[2:]), "reject 1")
    add("structure", "starts-at-1", "the genesis block left out", join(lines[1:]), "reject 0")
    add("structure", "block-twice", f"block {mid} given twice", join(lines[:mid + 1] + lines[mid:]), f"reject {mid + 1}")
    add("structure", "two-swapped", f"blocks {mid - 1} and {mid} swapped",
        join(lines[:mid - 1] + [lines[mid], lines[mid - 1]] + lines[mid + 1:]), f"reject {mid - 1}")
    add("structure", "reversed", "the chain backwards", join(lines[::-1]), "reject 0")
    add("structure", "genesis-twice", "the genesis block again after the end", honest + lines[0] + "\n", f"reject {last + 1}")

    # --- an honest chain of other parameters ------------------------------------------------------
    def mismatch(slug, what, **change):
        add("parameters", slug, f"the honest chain checked against {what}", honest, "reject 0", base.args(**change))

    mismatch("other-seed", "another seed", seed=L.H(b"st-tamper", b"another seed").hex())
    mismatch("wider-box", "a box one cell wider", w=base.w + 1)
    mismatch("taller-box", "a box one cell taller", h=base.h + 1)
    if base.w != base.h and not any(q >= base.h or r >= base.w for q, r in base.obstacles):
        mismatch("transposed-box", "the box with width and height exchanged", w=base.h, h=base.w)
    mismatch("same-density-other-numbers", f"density {2 * base.a}/{2 * base.d} in place of {base.a}/{base.d} "
             "(the same number, a different commitment)", a=2 * base.a, d=2 * base.d)
    mismatch("other-density", "a higher density", a=base.a + 1, d=base.d + 1)
    free = next((q, r) for r in range(base.h) for q in range(base.w) if (q, r) not in base.obstacles)
    plus = ";".join(f"{q},{r}" for q, r in sorted(base.obstacles | {free}))
    mismatch("obstacle-added", f"one more obstacle, at {free[0]},{free[1]}", obstacles=plus)
    if base.obstacles:
        less = sorted(base.obstacles)[1:]
        mismatch("obstacle-removed", "one obstacle fewer", obstacles=";".join(f"{q},{r}" for q, r in less))
    if base.force is None:
        mismatch("as-forced", "ruleset 3 with a force that never fires", force=(0, 0))
        zero = Base(base.name, base.name, base.w, base.h, base.a, base.d, base.ticks, base.obstacles, (0, 0))
        rows = [" ".join(ln.split(" ")[:8]) for ln in text(zero.blocks).splitlines()]
        assert [r.split(" ")[2:] for r in rows] == [ln.split(" ")[2:] for ln in lines]
        add("parameters", "forced-chain-as-ruleset-1", "a ruleset 3 chain whose force never fires, its three force fields "
            "cut off, offered as a ruleset 1 chain: same states, different hashes", join(rows), "reject 0")
    else:
        k, thr = base.force
        mismatch("other-direction", "another force direction", force=((k + 1) % 6, thr))
        mismatch("other-threshold", "a force threshold one unit away", force=(k, thr - 1))
        mismatch("as-ruleset-1", "ruleset 1 (no --forced option)", force=None)

    # --- the producer field -----------------------------------------------------------------------
    marked = bytes(range(1, 33))
    add("producer", "zero-written-out", "every line carries the zero producer explicitly",
        join(ln + " producer=" + "00" * 32 for ln in lines), f"ok {last}")
    with_p = list(base.blocks)
    with_p[mid] = replace(with_p[mid], producer=marked)
    with_p = rechain(with_p, mid)
    good = text(with_p, producers={mid})
    add("producer", "set-and-bound", f"block {mid} names a producer and every hash from there on includes it", good,
        f"ok {last}")
    add("producer", "set-not-bound", f"block {mid} names a producer but the hashes are those of the zero producer",
        join(lines[:mid] + [lines[mid] + " producer=" + marked.hex()] + lines[mid + 1:]), f"reject {mid}")
    add("producer", "bound-not-stated", f"the hashes include a producer at block {mid} but the line does not state it",
        text(with_p), f"reject {mid}")
    gen = rechain([replace(base.blocks[0], producer=marked)] + base.blocks[1:], 1)
    add("producer", "genesis-nonzero", "the genesis block names a producer (it must be zero), hashes consistent",
        text(gen, producers={0}), "reject 0")
    pl = good.splitlines()
    head, hexpart = pl[mid].split(" producer=")
    assert "a" in hexpart
    for slug, what, field in (
        ("upper-case", "in upper-case hex", " producer=" + hexpart.upper()),
        ("mixed-case", "with one upper-case digit", " producer=" + hexpart.replace("a", "A", 1)),
        ("short", "62 digits long", " producer=" + hexpart[:-2]),
        ("63-digits", "63 digits long", " producer=" + hexpart[:-1]),
        ("65-digits", "65 digits long", " producer=" + hexpart + "0"),
        ("then-junk", "followed by a letter g", " producer=" + hexpart + "g"),
        ("no-equals", "without the equals sign", " producer" + hexpart),
        ("space-after-equals", "with a space after the equals sign", " producer= " + hexpart),
        ("space-inside", "with a space inside the digits", " producer=" + hexpart[:32] + " " + hexpart[32:]),
        ("twice", "given twice", f" producer={hexpart} producer={hexpart}"),
        ("wrong-key", "spelled Producer=", " Producer=" + hexpart),
        ("then-more", "followed by another field", f" producer={hexpart} 0"),
    ):
        add("producer", slug, f"the bound producer of block {mid} {what}", join(pl[:mid] + [head + field] + pl[mid + 1:]),
            f"reject {mid}")

    # --- lines that are not well formed -----------------------------------------------------------
    def malformed(slug, what, n, new_line=None, raw=None, stdin=None):
        if stdin is None and raw is None:
            stdin = join(lines[:n] + [new_line] + lines[n + 1:])
        add("malformed", f"{slug}@{n}", what, stdin, f"reject {n}", raw=raw)

    f = lines[mid].split(" ")

    def sub(i, value):
        return " ".join(f[:i] + [value] + f[i + 1:])

    malformed("two-spaces", "two spaces between two fields", mid, lines[mid].replace(" ", "  ", 1))
    malformed("leading-space", "a space before the height", mid, " " + lines[mid])
    malformed("trailing-space", "a space at the end of the line", mid, lines[mid] + " ")
    malformed("tab", "a tab in place of a space", mid, lines[mid].replace(" ", "\t", 1))
    malformed("carriage-return", "every line ends with carriage return and newline", 0, stdin=honest.replace("\n", "\r\n"))
    malformed("one-carriage-return", "one line ends with a carriage return", mid, lines[mid] + "\r")
    malformed("carriage-return-only", "lines end with a carriage return and no newline (old Mac text)", 0,
              stdin=honest.replace("\n", "\r"))
    malformed("byte-order-mark", "a UTF-8 byte-order mark before the chain", 0, raw=b"\xef\xbb\xbf" + honest.encode())
    malformed("blank-line", "an empty line inside the chain", mid, stdin=join(lines[:mid] + [""] + lines[mid:]))
    malformed("blank-line-at-end", "an empty line after the last block", last + 1, stdin=honest + "\n")
    malformed("upper-case-hash", "the block hash in upper-case hex", mid, sub(1, f[1].upper()))
    malformed("upper-case-root", "the state root in upper-case hex", mid, sub(2, f[2].upper()))
    for i, name in ((1, "hash"), (2, "root")):
        j = next(j for j, ch in enumerate(f[i]) if ch in "abcdef")
        malformed(f"one-upper-case-digit-{name}", f"one digit of the {'block hash' if i == 1 else 'state root'} in upper case",
                  mid, sub(i, f[i][:j] + f[i][j].upper() + f[i][j + 1:]))
    malformed("hash-0x", "the block hash with a 0x prefix", mid, sub(1, "0x" + f[1]))
    malformed("hash-63", "the block hash one digit short", mid, sub(1, f[1][:-1]))
    malformed("hash-65", "the block hash one digit long", mid, sub(1, f[1] + "0"))
    malformed("hash-not-hex", "a letter g in the block hash", mid, sub(1, "g" + f[1][1:]))
    malformed("height-leading-zero", "the height with a leading zero", mid, sub(0, "0" + f[0]))
    malformed("height-plus", "the height with a plus sign", mid, sub(0, "+" + f[0]))
    malformed("height-decimal-point", "the height written with a decimal point", mid, sub(0, f[0] + ".0"))
    malformed("height-hex", "the height in hexadecimal", mid, sub(0, "0x" + f[0]))
    malformed("height-wraps", f"the height plus 2^64 (equal to {mid} if 64 bits wrap)", mid, sub(0, str(mid + (1 << 64))))
    malformed("mass-leading-zero", "the mass with a leading zero", mid, sub(3, "0" + f[3]))
    malformed("mass-negative", "the mass with a minus sign", mid, sub(3, "-" + f[3]))
    malformed("mass-wraps", "the mass plus 2^64", mid, sub(3, str(int(f[3]) + (1 << 64))))
    malformed("mass-2^64", "the mass given as 2^64, one above the largest value of its type", mid, sub(3, str(1 << 64)))
    malformed("momentum-2^63", "a momentum component given as 2^63", mid, sub(4, str(1 << 63)))
    malformed("momentum-below-range", "a momentum component given as -2^63 - 1", mid, sub(4, str(-(1 << 63) - 1)))
    malformed("momentum-plus", "a momentum component with a plus sign", mid, sub(4, "+" + f[4].lstrip("-")))
    malformed("momentum-wraps", "a momentum component plus 2^64", mid, sub(4, str(int(f[4]) + (1 << 64))))
    # Added in file version 0.2 (Grok, review of pull request 63): the remaining signed and unsigned fields
    # just outside their type, so a tool that wraps or saturates one of them is caught.
    signed = [(6, "obstacle-impulse-e1"), (7, "obstacle-impulse-e2")]
    if base.force is not None:
        signed += [(9, "force-impulse-e1"), (10, "force-impulse-e2")]
        malformed("firings-2^64", "cumulative force firings given as 2^64", mid, sub(8, str(1 << 64)))
        malformed("firings-wraps", "cumulative force firings plus 2^64", mid, sub(8, str(int(f[8]) + (1 << 64))))
    for i, slug in signed:
        malformed(f"{slug}-2^63", f"{names[i]} given as 2^63", mid, sub(i, str(1 << 63)))
        malformed(f"{slug}-below-range", f"{names[i]} given as -2^63 - 1", mid, sub(i, str(-(1 << 63) - 1)))
    zero_at = next(((n, i) for n in range(last, -1, -1) for i in range(4, n_fields)
                    if lines[n].split(" ")[i] == "0"), None)
    assert zero_at is not None
    zn, zi = zero_at
    zf = lines[zn].split(" ")
    malformed("minus-zero", f"{names[zi]} written -0", zn, " ".join(zf[:zi] + ["-0"] + zf[zi + 1:]))
    malformed("double-zero", f"{names[zi]} written 00", zn, " ".join(zf[:zi] + ["00"] + zf[zi + 1:]))
    malformed("field-missing", "the last field left out", mid, " ".join(f[:-1]))
    malformed("field-extra", "one field too many", mid, lines[mid] + " 0")
    malformed("words", "a line of text in place of a block", 1, stdin=lines[0] + "\nhello\n")
    malformed("comment", "a comment line before the chain", 0, stdin="# chain\n" + honest)
    malformed("long-line", "a line of 5,000 characters", 1, stdin=lines[0] + "\n" + "x" * 5000 + "\n")
    malformed("long-digits", "the mass with 5,000 leading zeros", mid, sub(3, "0" * 5000 + f[3]))
    malformed("nul-byte", "a zero byte inside a line", mid,
              raw=join(lines[:mid] + [lines[mid][:3] + "\0" + lines[mid][3:]] + lines[mid + 1:]).encode())
    malformed("nul-then-valid", "a zero byte and junk after an otherwise valid line", mid,
              raw=join(lines[:mid] + [lines[mid] + "\0junk"] + lines[mid + 1:]).encode())
    malformed("byte-ff", "a byte 0xff at the end of a line", mid,
              raw=join(lines[:mid]).encode() + lines[mid].encode() + b"\xff\n" + join(lines[mid + 1:]).encode())
    wide = f[3].translate({ord(c): 0xFF10 + int(c) for c in "0123456789"})
    malformed("full-width-digits", "the mass in full-width Unicode digits (UTF-8)", mid, raw=join(
        lines[:mid] + [sub(3, wide)] + lines[mid + 1:]).encode("utf-8"))
    malformed("no-break-space", "a no-break space (UTF-8) in place of a space", mid, raw=join(
        lines[:mid] + [lines[mid].replace(" ", " ", 1)] + lines[mid + 1:]).encode("utf-8"))


def long_cases(base, cases):
    """A longer chain (48 blocks), damaged late: a validator that checks only the first blocks fails here."""
    last = base.ticks
    honest = text(base.blocks)
    lines = honest.splitlines()

    def add(group, slug, what, stdin, verdict):
        cases.append({"id": f"{base.name}/{group}/{slug}", "group": group, "what": what, "args": base.args(),
                      "stdin": stdin, "exit": 0 if verdict.startswith("ok") else 4, "stdout": verdict})

    add("honest", "whole", f"the honest chain of {last} blocks after genesis", honest, f"ok {last}")
    n = last - 5
    rows = [ln.split(" ") for ln in lines]
    rows[n][3] = bump(rows[n][3], False)
    add("field", f"mass@{n}", f"mass of block {n} changed by one unit, hash not updated",
        "".join(" ".join(r) + "\n" for r in rows), f"reject {n}")
    n = last - 2
    forged = list(base.blocks)
    forged[n] = with_field(forged[n], 8)
    add("rehashed", f"force-firings@{n}", f"force firings of block {n} raised by one, then this and every later block hash "
        "recomputed", text(rechain(forged, n)), f"reject {n}")
    n = last
    forged = list(base.blocks)
    forged[n] = with_field(forged[n], 2)
    add("rehashed", f"state-root@{n}", f"state root of the last block ({n}) changed and its hash recomputed",
        text(rechain(forged, n)), f"reject {n}")
    n = last - 9
    w = base.worlds[n].copy()
    src = next(j for j, c in enumerate(w.cells) if not c & lg.OBSTACLE and c & 4)
    dst = next(j for j, c in enumerate(w.cells) if not c & lg.OBSTACLE and not c & 4)
    w.cells[src] &= ~4
    w.cells[dst] |= 4
    blocks = base.blocks[:n]
    imp = tuple(x - y for x, y in zip(base.blocks[n].obstacle_impulse, base.blocks[n - 1].obstacle_impulse))
    blocks.append(base.block(w, blocks[-1], imp, base.blocks[n].force_firings - base.blocks[n - 1].force_firings))
    worlds = base.worlds[:n] + [w]
    base.extend(blocks, worlds, last)
    add("fork", f"particle-teleported@{n}", f"in block {n} one particle is in another cell with the same velocity; the "
        "chain then continues by the correct rules with consistent hashes", text(blocks), f"reject {n}")


def threshold_equal_to_a_draw(tag, w, h, a, d, k):
    """(threshold, cell) where threshold is the 32-bit force draw of a cell that is eligible at tick 0.

    The rule is "fire when draw < threshold" (FORCING v0.1). With the threshold set to that cell's own
    draw, the honest chain does not fire there and a tool that fires on equality builds another block 1.
    """
    seed = L.H(b"st-tamper", tag.encode())
    _, streamed, _ = L.step(L.genesis_world(seed, w, h, a, d, frozenset()), seed, 0)
    key, src = forcing.key_from_seed(seed), (k + 3) % 6
    for r in range(h):
        for q in range(w):
            c = streamed.cells[r * w + q]
            if not c & lg.OBSTACLE and (c >> src) & 1 and not (c >> k) & 1:
                return forcing.draw(key, 0, q, r), (q, r)
    raise AssertionError("no eligible cell at tick 0")


def boundary_cases(cases):
    """Honest chains at the edges of the force rule, and two inputs at the edges of the text rules (0.2)."""

    def add(base, slug, what, stdin=None, verdict=None, args=None):
        cases.append({"id": f"{base.name}/boundary/{slug}", "group": "boundary", "what": what,
                      "args": base.args() if args is None else args,
                      "stdin": text(base.blocks) if stdin is None else stdin,
                      "exit": 0 if (verdict or "ok").startswith("ok") else 4,
                      "stdout": verdict or f"ok {base.ticks}"})

    tag, k = "r3-threshold-edge", 0
    thr, (q, r) = threshold_equal_to_a_draw(tag, 6, 5, 1, 3, k)
    assert 0 < thr < (1 << 32) - 1
    at = Base("r3-draw-equals-threshold", tag, 6, 5, 1, 3, 4, (), (k, thr))
    above = Base("r3-draw-below-threshold", tag, 6, 5, 1, 3, 4, (), (k, thr + 1))
    # The two chains share seed and genesis cells; they must already differ at block 1, in that one cell.
    idx, bits = r * 6 + q, (1 << k) | (1 << ((k + 3) % 6))
    assert above.worlds[1].cells[idx] == at.worlds[1].cells[idx] ^ bits
    assert above.blocks[1].force_firings == at.blocks[1].force_firings + 1
    add(at, "draw-equals-threshold", f"the threshold equals the force draw of cell ({q},{r}), eligible at tick 0: "
        "that cell must not fire (the rule is draw < threshold)")
    add(above, "draw-one-below-threshold", f"the threshold is one above the force draw of cell ({q},{r}): it must fire")
    add(at, "equality-fired", "block 1 as a tool firing on draw = threshold would build it, hashes consistent",
        text(rechain([at.blocks[0], F.block_for(above.worlds[1], at.blocks[0], (0, 0), above.blocks[1].force_firings, k, thr)], 1)),
        "reject 1")

    # Obstacle cells are never forced: with every draw below the threshold, each obstacle cell holding a
    # particle against the force direction would fire in a tool that forgets the rule.
    obst = Base("r3-obstacles-full-force", "r3-obstacles-full-force", 6, 5, 2, 3, 6, [(1, 1), (3, 2), (4, 4)], (0, 1 << 32))
    key = forcing.key_from_seed(obst.seed)
    would_fire = 0
    for t in range(obst.ticks):
        _, streamed, _ = L.step(obst.worlds[t], obst.seed, t)
        would_fire += sum(1 for c in streamed.cells if c & lg.OBSTACLE and (c >> 3) & 1 and not c & 1)
    assert would_fire > 0 and key is not None
    add(obst, "obstacles-not-forced", f"threshold 2^32 with three obstacle cells: {would_fire} times an obstacle cell "
        "holds a particle the force would turn, and it must be left alone")

    # The seed argument is 64 hex digits in either case (only the chain text is lower case only).
    plain = Base("r1-upper-case-seed", "r1-upper-case-seed", 4, 4, 1, 2, 2)
    assert plain.seed.hex() != plain.seed.hex().upper()
    add(plain, "upper-case-seed", "the seed argument written in upper-case hex is the same seed",
        args=plain.args(seed=plain.seed.hex().upper()))
    first = text(plain.blocks).splitlines()[0]
    add(plain, "line-of-2^20-characters", "a line of 1,048,576 characters after genesis",
        first + "\n" + "x" * (1 << 20) + "\n", "reject 1")


def usage_cases(cases):
    """Arguments the tool must refuse with exit status 2, whatever is on standard input."""
    s = "11" * 32
    bad = [
        ("seed-short", "a seed of 62 digits", [s[:-2], "8", "8", "1", "2"]),
        ("seed-long", "a seed of 66 digits", [s + "11", "8", "8", "1", "2"]),
        ("seed-plus", "a plus sign in the seed", ["+" + s[1:], "8", "8", "1", "2"]),
        ("seed-space", "a space in the seed", [" " + s[1:], "8", "8", "1", "2"]),
        ("seed-not-hex", "a letter g in the seed", ["g" + s[1:], "8", "8", "1", "2"]),
        ("width-leading-zero", "the width written 08", [s, "08", "8", "1", "2"]),
        ("a-minus-zero", "a written -0", [s, "8", "8", "-0", "2"]),
        ("box-too-small", "a box side of 3", [s, "3", "8", "1", "2"]),
        ("box-too-large", "a box side of 65537", [s, "8", "65537", "1", "2"]),
        ("a-above-d", "a above d", [s, "8", "8", "3", "2"]),
        ("d-zero", "d = 0", [s, "8", "8", "0", "0"]),
        ("d-too-large", "d = 2^32", [s, "8", "8", "1", str(1 << 32)]),
        ("a-and-d-too-large", "a = d = 2^32", [s, "8", "8", str(1 << 32), str(1 << 32)]),
        ("d-junk", "junk after d", [s, "8", "8", "1", "2x"]),
        ("obstacle-outside", "an obstacle outside the box", [s, "8", "8", "1", "2", "8,0"]),
        ("obstacle-negative", "an obstacle with a negative coordinate", [s, "8", "8", "1", "2", "-1,0"]),
        ("obstacle-junk", "junk after an obstacle", [s, "8", "8", "1", "2", "1,0x"]),
        ("obstacle-empty-entry", "an empty obstacle entry", [s, "8", "8", "1", "2", "1,0;;2,2"]),
        ("obstacle-trailing-semicolon", "a semicolon after the last obstacle", [s, "8", "8", "1", "2", "1,0;"]),
        ("obstacle-three-numbers", "an obstacle with three coordinates", [s, "8", "8", "1", "2", "1,0,0"]),
        ("too-few", "d missing", [s, "8", "8", "1"]),
        ("too-many", "an argument after the obstacles", [s, "8", "8", "1", "2", "1,1", "x"]),
        ("force-direction-6", "force direction 6", ["--forced", "6", "5", s, "8", "8", "1", "2"]),
        ("force-threshold-too-large", "force threshold 2^32 + 1", ["--forced", "0", str((1 << 32) + 1), s, "8", "8", "1", "2"]),
        ("force-threshold-negative", "force threshold -1", ["--forced", "0", "-1", s, "8", "8", "1", "2"]),
        ("force-twice", "the --forced option twice", ["--forced", "0", "1", "--forced", "0", "1", s, "8", "8", "1", "2"]),
        ("unknown-option", "an unknown option", ["--fast", s, "8", "8", "1", "2"]),
    ]
    for slug, what, args in bad:
        cases.append({"id": f"usage/{slug}", "group": "usage", "what": what, "args": ["--verify"] + args,
                      "stdin": "", "exit": 2, "stdout": None})
    for slug, what, args in (
        ("forced-before-verify", "--forced before --verify (the order is fixed)",
         ["--forced", "0", "1", "--verify", s, "8", "8", "1", "2"]),
        ("verify-twice", "the --verify option twice", ["--verify", "--verify", s, "8", "8", "1", "2"]),
        ("verify-last", "--verify after the parameters", [s, "8", "8", "1", "2", "--verify"]),
    ):
        cases.append({"id": f"usage/{slug}", "group": "usage", "what": what, "args": args, "stdin": "", "exit": 2,
                      "stdout": None})


def build():
    walls = [(q, r) for q in range(7) for r in (0, 5)]
    bases = [
        Base("r1-obstacles", "r1-obstacles", 6, 5, 1, 3, 6, [(2, 2), (4, 1)]),
        Base("r1-smallest", "r1-smallest", 4, 4, 1, 2, 4),
        Base("r3-channel", "r3-channel", 7, 6, 2, 5, 6, walls, (0, 1 << 31)),
        Base("r3-full-force", "r3-full-force", 5, 4, 1, 2, 4, (), (4, 1 << 32)),
    ]
    cases = []
    for base in bases:
        if base.force is not None:
            assert base.blocks[-1].force_firings > 0
        cases_for(base, cases)
    long_cases(Base("r3-long", "r3-long", 8, 8, 1, 3, 48, [(3, 3), (3, 4), (6, 1)], (1, 3 << 30)), cases)
    boundary_cases(cases)
    usage_cases(cases)
    assert len({c["id"] for c in cases}) == len(cases)
    return {
        "format": FORMAT,
        "spec": "docs/SPEC_CORE_LEDGER.md section 10, 'The verify tool' and 'The file of tampered chains'",
        "how_to_use": "For each case run your verify tool with the strings in args as its arguments and the bytes of "
                      "stdin (UTF-8) or stdin_hex (hex) on standard input. The exit status must equal exit. Unless stdout "
                      "is null, the first line of standard output must be stdout, or stdout followed by a space and a note.",
        "counts": {g: sum(c["group"] == g for c in cases) for g in dict.fromkeys(c["group"] for c in cases)},
        "cases": cases,
    }


def render(doc):
    return json.dumps(doc, indent=1, ensure_ascii=True) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the committed file instead of writing it")
    opts = ap.parse_args()
    out = render(build())
    if opts.check:
        if OUT.read_text() != out:
            print("tests/golden/tampered_chains_v0_1.json differs from what this script builds")
            return 1
        print("file matches")
        return 0
    OUT.write_text(out)
    doc = json.loads(out)
    print(f"{len(doc['cases'])} cases: {doc['counts']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
