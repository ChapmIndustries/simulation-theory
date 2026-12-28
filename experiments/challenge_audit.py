"""Supplementary independent accounting from LC JSON lines, no timing reruns.

Pass the raw stdout files together, in command order. Ignores non-JSON
status lines. Uses only the standard library and no simulation imports.
"""

from __future__ import annotations

import json
import struct
import sys
from fractions import Fraction
from functools import cache
from hashlib import blake2b, sha256
from math import comb
from pathlib import Path
from statistics import median


def H(tag, message):
    return blake2b(message, person=tag, digest_size=32).digest()


@cache
def genesis(side):
    values = [struct.pack("<5q", 4, 0, b, 8, 8) for b in (0, 128)]
    middle = side // 2 * (side + 1)
    level = [H(b"jc-em-leaf", struct.pack("<I", i) + values[i == middle]) for i in range(side**2)]
    while len(level) > 1:
        level = [H(b"jc-em-pair", left + right) for left, right in zip(level[::2], level[1::2], strict=True)]
    return H(b"jc-em-root", struct.pack("<IIQ", 2, side, 0) + level[0])


def header(side, tick, parent, root):
    magic = b"JC02" if side > 256 else b"JC01"
    return H(b"jc-em-block", struct.pack("<4sIIQ", magic, 2, side, tick) + parent + root)


def sample(side, block, k, nonce):
    found = set()
    tag = b"lc-em-pick32" if side > 256 else b"jc-em-pick"
    step = 4 if side > 256 else 2
    counter = 0
    while len(found) < k:
        raw = H(tag, block + struct.pack("<I", k) + nonce + struct.pack("<Q", counter))
        for pos in range(0, 32, step):
            found.add(int.from_bytes(raw[pos:pos+step], "little") % (side**2))
            if len(found) == k:
                break
        counter += 1
    return found


def size(side, indices):
    sizes = [len({i >> level for i in indices}) for level in range((side**2).bit_length())]
    return 40 * sizes[0] + 32 * sum(2*b - a for a, b in zip(sizes, sizes[1:]))


def witness(side, indices):
    inputs = {((i // side + y) % side)*side + (i + x) % side for i in indices
              for x in range(-2, 3) for y in range(-2, 3) if abs(x)+abs(y) <= 2}
    return size(side, inputs) + size(side, indices)


def cost(side, rows, scores):
    assert [r["height"] for r in rows] == list(range(1, 6))
    link = header(side, 0, bytes(32), genesis(side))
    seen = set()
    for row in rows:
        link = header(side, row["height"], link, bytes.fromhex(row["root"]))
        assert row["full_fwd"] - row["watcher_fwd"] == 65 and row["full_rev"] == 45
        assert list(map(int, sorted(row["draws"], key=int))) == [8, 16, 32, 64]
        for k, draws in row["draws"].items():
            assert len(draws) == 5
            for cpu, service, fwd, rev, maximum, nonce in draws:
                assert nonce not in seen and cpu > 0 and service > 0
                seen.add(nonce)
                ids = sample(side, link, int(k), bytes.fromhex(nonce))
                assert max(ids) == maximum and rev == 81 and fwd == 92 + witness(side, ids)
    assert len(scores) == 4
    for result in scores:
        k = str(result["k"])
        ratios = sorted(Fraction(sorted(d[0] for d in r["draws"][k])[2], r["full"]) for r in rows)
        point = Fraction(result["forecast"])
        assert float(ratios[2]) == result["ratio"]
        assert result["band"] == (point/2 <= ratios[2] <= 2*point)
        assert result["gain_ok"] == (20 * ratios[2] <= 1)
        assert result["forward"] == sum(d[2] for r in rows for d in r["draws"][k]) / 25
        assert result["sample"] == median(d[0] for r in rows for d in r["draws"][k])
    print("independent cost draws, frames and paired medians", side, len(seen))


def quantiles(p):
    # Traverse the mass function from the opposite end using reflected X.
    if not p:
        return [0, 0]
    a, b = p.numerator, p.denominator - p.numerator
    denom = (a+b)**512
    term = a**512
    above = 0
    crossings = {}
    for x in range(512, -1, -1):
        for q in (1, 719):
            if 720 * (denom-above-term) < q * denom <= 720 * (denom-above):
                crossings[q] = x
        above += term
        term = term * x * b // ((513-x) * a)
    assert above == denom
    return [crossings[1], crossings[719]]


def detect(row):
    side, m = row["side"], row["m"]
    n = side**2
    r = (1, 16, n//16).index(m)
    errors = set(range(97*r, 97*r + m))
    assert row["owner"] == min(errors)
    assert row["proof_frame"] == 4 + 88 + witness(side, {min(errors)})
    parent = header(side, 0, bytes(32), genesis(side))
    block = header(side, 1, parent, bytes.fromhex(row["root"]))
    counts = [[0]*5 for _ in range(4)]
    first = None
    for j in range(512):
        prefix = f"LC-b/{side}/{r}/{j}/".encode()
        indices = sample(side, block, 16, sha256(prefix+b"sample").digest())
        hit = bool(indices & errors)
        if not hit and first is None:
            first = j
        arrivals = []
        for kind in (b"w0", b"w1"):
            bits = sha256(prefix+kind).digest()[0]
            arrivals.append(next((i+1 for i in range(3) if bits >> i & 1), 4))
        for arm, t in enumerate([4, arrivals[0], min(arrivals), 3]):
            counts[arm][0 if hit else t] += 1
    assert first == row["control"] and row["canonical_bad"] == 0
    for arm, hist, factor in zip(row["arms"], counts, (1, 8, 64, 0), strict=True):
        p = Fraction(comb(n-16, m), comb(n, m) * factor) if factor else Fraction(0)
        assert arm["hist"] == hist and float(p) == arm["probability"]
        assert quantiles(p) == [arm["low"], arm["high"]]
        assert arm["ok"] == (arm["low"] <= hist[-1] <= arm["high"])
    print("independent detection, proof size and exact intervals", side, m, [c[-1] for c in counts])


def main(paths):
    if not __debug__:
        raise RuntimeError("enable assertions")
    docs = [json.loads(line) for path in paths for line in Path(path).read_text().splitlines()
            if line.startswith("{")]
    for n in (256, 512, 1024):
        rows = [d["observation"] for d in docs if "observation" in d and d["observation"]["side"] == n]
        scores, = [d["scores"] for d in docs if "scores" in d and d["side"] == n]
        cost(n, rows, scores)
    detection = [d for d in docs if "arms" in d]
    assert [(d["side"], d["m"]) for d in detection] == [
        (n, m) for n in (64, 256) for m in (1, 16, n**2//16)]
    for row in detection:
        detect(row)


if __name__ == "__main__":
    main(sys.argv[1:])
