"""Recompute MC sampling and accounting from JSONL. Only the standard library is used."""

import hashlib
import json
import struct
import sys
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import cache
from math import prod
from pathlib import Path
from statistics import median

SIDES = (64, 128, 256, 512, 1024)
FORECAST_NS = {
    256: (16_000_000, 140_000, 165_000_000),
    512: (65_000_000, 155_000, 740_000_000),
    1024: (260_000_000, 170_000, 3_300_000_000),
}
T = 2048
HEADER = struct.Struct("<4sIIQ32s32s")


def digest(tag, message):
    return hashlib.blake2b(message, person=tag, digest_size=32).digest()


@cache
def anchor(s):
    """Independently rebuild the parent from the fixed EM recipe in row-major order."""
    levels = {}
    for i in range(s * s):
        bz = 128 if i == (s + 1) * (s // 2) else 0
        value = digest(b"jc-em-leaf", struct.pack("<I5q", i, 4, 0, bz, 8, 8))
        depth = 0
        while depth in levels:
            value = digest(b"jc-em-pair", levels.pop(depth) + value)
            depth += 1
        levels[depth] = value
    assert len(levels) == 1
    root = digest(b"jc-em-root", struct.pack("<IIQ", 2, s, 0) + value)
    tag = b"JC01" if s <= 256 else b"JC02"
    return digest(b"jc-em-block", HEADER.pack(tag, 2, s, 0, bytes(32), root))


def tails(p):
    """Find the two inclusive endpoints by summing small tails from opposite ends."""
    with localcontext() as ctx:
        ctx.prec = 90
        out = []
        for high in (False, True):
            r = 1 - p if high else p
            a = Decimal(r.numerator)
            b = Decimal(r.denominator - r.numerator)
            mass = (b / (a + b)) ** T
            total = Decimal(0)
            for i in range(T + 1):
                total += mass
                gap = 840 * total - 1
                assert abs(gap) > Decimal("1e-65"), "tail too close for this precision"
                if gap > 0:
                    out.append(T - i if high else i)
                    break
                mass = mass * (T - i) * a / ((i + 1) * b)
        return tuple(out)


def reconstruct(row):
    kind, s, d = row["kind"], row["s"], row["d"]
    hiding = kind == "hide"
    wire = bytes.fromhex(row["wire"])
    if hiding:
        assert len(wire) == 120 and wire[:4] == b"MC01"
    head = wire[4:-32] if hiding else wire
    tag, law, side, height, link, _ = HEADER.unpack(head)
    assert tag == (b"JC01" if s <= 256 else b"JC02")
    assert (law, side, height, link) == (2, s, 1, anchor(s))
    if hiding:
        n, k, stride, start = s * s // 64, 8, 37, 13
        prefix = b"MCQ1" + digest(b"mc-offer", wire) + struct.pack("<I", k)
        domain, word = b"mc-pick", 4
    else:
        n, k, stride, start = s * s, 16, 66027, 97
        prefix = digest(b"jc-em-block", head) + struct.pack("<I", k)
        domain, word = (b"jc-em-pick", 2) if s <= 256 else (b"lc-em-pick32", 4)
    m = n // d
    p = 1 - prod(Fraction(n - m - i, n - i) for i in range(k))
    assert row["p"] == str(p) and (row["lo"], row["hi"]) == tails(p)
    # Membership via inverse stride is independent of how the runner constructs the fault set.
    inverse = pow(stride, -1, n)
    transcript = hashlib.sha256()
    hits, largest = 0, -1
    for j in range(T):
        nonce = hashlib.sha256(f"MC1/{kind}/{s}/{d}/{j}".encode("ascii")).digest()
        picks = []
        counter = 0
        while len(picks) < k:
            block = digest(domain, prefix + nonce + counter.to_bytes(8, "little"))
            counter += 1
            for i in range(0, 32, word):
                x = int.from_bytes(block[i:i + word], "little") % n
                if x not in picks:
                    picks.append(x)
                if len(picks) == k:
                    break
        hit = any((x - start) * inverse % n < m for x in picks)
        hits += hit
        largest = max(largest, max(picks))
        transcript.update(nonce + struct.pack(f"<{k}IB", *sorted(picks), hit))
    assert hits == row["hits"] and transcript.hexdigest() == row["sha"]
    assert hiding or s <= 256 or largest > 65535
    return row["lo"] <= hits <= row["hi"]


def costs(row):
    s = row["s"]
    slab, chunks = 40 * s**2, s**2 // 64
    depth = chunks.bit_length()
    expected = [36 + 8 * (2561 + 32 * depth), 72, slab, 36, 2 * slab, 32 * (4 * chunks - 1), slab + 32]
    assert row["sizes"] == [expected] * 25
    for field, length in (("publish", 5), ("light", 25), ("pin", 5), ("base", 25)):
        assert len(row[field]) == length and all(type(t) is int and t > 0 for t in row[field])
    measured = [median(row[name]) for name in ("publish", "light", "pin")]
    ok = all(2 * f <= 5 * t and 2 * t <= 5 * f for t, f in zip(measured, FORECAST_NS[s], strict=True))
    assert ok == row["passed"]
    print("side", s, "publish/light/pin median ns", measured, "timing gate", ok)
    return ok


def main(paths):
    if not __debug__:
        raise RuntimeError("audit needs assertions enabled")
    wanted = {("owner", s, d) for s in SIDES for d in (256, 64, 16)}
    wanted.update(("hide", s, d) for s in FORECAST_NS for d in (64, 8))
    wanted.update(("cost", s, None) for s in FORECAST_NS)
    failures = []
    for path in paths:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row.get("kind") not in {"owner", "hide", "cost"}:
                continue
            key = row["kind"], row["s"], row.get("d")
            assert key in wanted, ("duplicate or unexpected", key)
            wanted.remove(key)
            ok = costs(row) if key[0] == "cost" else reconstruct(row)
            if not ok:
                failures.append(key)
    assert not wanted, ("missing", sorted(wanted))
    print("Matched 5 genesis links, 21 forecasts, intervals and draw transcripts,", 21 * T, "draws, 75 size rows.")
    print("Rows outside registered bands", failures)


if __name__ == "__main__":
    main(sys.argv[1:])
