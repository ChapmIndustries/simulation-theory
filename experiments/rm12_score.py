"""Audit all registered arm records and score on integer counts and sums."""

from __future__ import annotations

import json
import sys
from hashlib import sha256
from pathlib import Path
from typing import Any

from simtheory.rm9_kernel import encode, temperature
from simtheory.rm12_schedule import B, END, KEYS, LADDER, PLAN, SEAL, SPAN, history, law_at
from simtheory import water_census as wc
from simtheory.contracts import heat_bath as h
from simtheory.rm9_trace import Timeline, changes, check, data

Record = dict[str, Any]
LATE = 4 * B


def verdict(end: int, total: int) -> Record:
    if type(end) is not int or type(total) is not int:
        raise TypeError("noninteger comparison")
    return dict(P_minus_R=end, P_minus_R_sum=total, n=LATE, endpoint=abs(end) <= 8, late=abs(total) <= 8 * LATE)


def identity(row: Record, base: int) -> None:
    check(all(type(row[k]) is int for k in ("initial", "final", "heat", "defect", "peak", "hits", "tick", "target")))
    check(row["initial"] == base == row["final"] + row["heat"] + row["defect"])
    check(row["peak"] >= abs(row["defect"]))
    a, b = row["recoil"], row["momentum"]
    check(len(a) == len(b) == 3 and all(type(x) is int for x in a + b))
    check(all(x + y == 0 for x, y in zip(a, b, strict=True)))
    c, sums = row["counts"], row["sums"]
    check(wc.balanced(tuple(c), 256, 128) and len(sums) == 12 and all(type(x) is int for x in sums))
    check(wc.balanced(tuple(sums[:10]), 256 * B, 128 * B) and sums[10] >= 0)
    check(all(a >= b for a, b in zip(sums[:10], c, strict=True)))
    m, w = sums[11] - int(c[5] >= 65), sums[5] - c[5]
    check(0 <= m < B and 65 * m <= w <= 128 * m + 64 * (B - 1 - m))


def segments(rows: list[Record], n: int) -> Record:
    check(len(rows) * B == n)
    sums = list(map(sum, zip(*(r["sums"] for r in rows), strict=True)))
    return dict(n=n, sums=sums, mean_water=sums[5] / n, mean_K=round(float(temperature(sums[10], n)), 6))


def arm(root: Path, key: int, side: str) -> tuple[Record, list[int]]:
    base = root / f"{key}-{side}"
    source = (base / "blocks").read_bytes()
    rows = [json.loads(raw) for raw in source.splitlines()]
    check(len(rows) == END // B)
    ref = history(side)
    sp, film = data(side)
    check(rows[0]["gas_root"] == ref["checkpoints"][1]["gas_root"])
    tl = Timeline(changes(base / "graphs"))
    check(tl.at(0) == film[0] and tl.at(B) == film[B] and tl.ticks[-1] <= END)
    result: Record = dict(
        side=side,
        seed=key,
        initial=ref["initial"],
        blocks_sha256=sha256(source).hexdigest(),
        graphs_sha256=sha256((base / "graphs").read_bytes()).hexdigest(),
        segments=[],
    )
    prev = None
    start = 0
    for i, r in enumerate(rows):
        t = i * B
        check(
            (r["side"], r["seed"], r["plan"], r["tick"], r["target"])
            == (side, key, SEAL, t + B, law_at(key, t).target(t))
        )
        identity(r, ref["initial"])
        check(list(wc.census(sp, tl.at(t + B))[0]) == r["counts"])
        if prev is None:
            check(r["hits"] == r["heat"] == 0 and r["entry"] == r["incoming"])
        else:
            check(r["incoming"] == prev["ledger_root"] and r["peak"] >= prev["peak"])
            check(0 <= r["hits"] - prev["hits"] <= 384 * B)
            check((r["incoming"] != r["entry"]) == (t in {B + k * SPAN for k in (1, 2, 3)}))
        prev = r
        if not i or i % 8 == 0:
            n = B if not i else SPAN
            first = rows[start // B]
            g0, g1 = tl.at(start), tl.at(t + B)
            retained = {e for e in g0 if sp[e[0]] == sp[e[1]] == 0}
            retained &= {e for e in g1 if sp[e[0]] == sp[e[1]] == 0}
            for g in (g0, g1):
                degrees = [0] * 384
                for u, v in g:
                    degrees[u] += 1
                    degrees[v] += 1
                retained = {e for e in retained if degrees[e[0]] == degrees[e[1]] == 1}
            fields = (
                "tick",
                "target",
                "gas_root",
                "ledger_root",
                "final",
                "heat",
                "defect",
                "peak",
                "recoil",
                "momentum",
                "hits",
                "counts",
            )
            result["segments"].append(
                dict(
                    start=start,
                    incoming=first["incoming"],
                    entry=first["entry"],
                    retained_H2=len(retained),
                    **{k: r[k] for k in fields},
                    **segments(rows[start // B : i + 1], n),
                )
            )
            start = t + B
    check(tuple(s["target"] for s in result["segments"]) == (0, *LADDER))
    late = segments(rows[-4:], LATE)
    late["T_ok"] = 1350 <= temperature(late["sums"][10], LATE) <= 1650
    result["late"] = late
    return result, [r["hits"] for r in rows]


def main(root: Path) -> None:
    check(sha256(PLAN.read_bytes()).hexdigest() == SEAL)
    doc: Record = dict(plan=SEAL, denominator=h.DEN, labels=wc.LABELS, primary=KEYS[0], pairs=[])
    for key in KEYS:
        r, ir = arm(root, key, "R")
        p, ip = arm(root, key, "P")
        check(ir == ip)
        end = p["segments"][-1]["counts"][5] - r["segments"][-1]["counts"][5]
        diff = p["late"]["sums"][5] - r["late"]["sums"][5]
        score = verdict(end, diff)
        doc["pairs"].append(dict(key=key, R=r, P=p, score=score))
        print(key, score)
        for a in (r, p):
            for seg in a["segments"]:
                print(
                    a["side"],
                    seg["tick"],
                    seg["target"],
                    seg["counts"],
                    seg["retained_H2"],
                    seg["mean_water"],
                    seg["mean_K"],
                    seg["hits"],
                    seg["peak"] / h.DEN,
                )
            print("late", a["late"]["mean_water"], a["late"]["mean_K"], a["late"]["T_ok"])
    payload = encode(doc)
    path = Path("runs/2026-12-29_rm12_receipts.json")
    path.write_bytes(payload)
    print(path, sha256(payload).hexdigest())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
