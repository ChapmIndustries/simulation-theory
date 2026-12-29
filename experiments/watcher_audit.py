"""Recompute NC arithmetic from publication, watcher and crossover JSONL in that order."""

from __future__ import annotations

import json
import random
import sys
from fractions import Fraction as F
from math import prod
from pathlib import Path
from statistics import median


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def table(path, kind, *keys):
    result = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("kind") == kind:
            key = tuple(row[k] for k in keys)
            check(key not in result, ("duplicate", kind, key))
            result[key] = row
    return result


def positive(values, n=9):
    return len(values) == n and all(type(x) is int and x > 0 for x in values)


def timing(path):
    records = table(path, "score", "s")
    verified = table(path, "checked", "s")
    check(set(records) == set(verified) == {(256,), (512,), (1024,)}, "publication coverage")
    decisions, pooled = [], []
    for (s,), row in records.items():
        size = 40*s*s
        proof = verified[s,]
        check(proof["coded"] == 2*size and proof["comparisons"] == 36
              and proof["backup_pin"] is True, ("publication checks", s))
        old, new = row["stages"]
        for series, writes in ((old, 5*size + 32), (new, 2*size)):
            check(len(series) == 9 and all(positive(x, 5) and x[3] == sum(x[:3])
                                         and x[4] == writes for x in series), ("components", s))
        base, direct = row["totals"]
        check(positive(base) and positive(direct), ("whole times", s))
        meds = [[median(x[j] for x in arm) for j in range(5)] for arm in (old, new)]
        check(row["medians"] == meds and row["whole_medians"] == [median(base), median(direct)], s)
        copies = sorted(F(new[i][1], old[i][1]) for i in range(9))[4]
        ratios = sorted(F(direct[i], base[i]) for i in range(9))
        pooled.extend(ratios)
        gates = [meds[0][2] > meds[0][0], copies <= F(3, 4),
                 ratios[4] <= (F(19, 20) if s == 1024 else F(11, 10))]
        check(row["gates"] == gates and F(row["copy_ratio"]) == copies
              and F(row["ratio"]) == ratios[4], ("timing gate", s))
        decisions.extend(gates)
    summary = table(path, "timing")[()]
    ratio = sorted(pooled)[13]
    passed = all(decisions) and ratio < 1
    check(F(summary["pooled"]) == ratio and summary["passed"] is passed, "pooled timing")
    return passed


def draws(s, d, n):
    rng = random.Random(f"NC/attack/{s}/{d}")
    count = [0]*4
    for _ in range(n):
        hit = min(rng.sample(range(s*s), 16)) < s*s//d
        a, b, order = rng.getrandbits(5), rng.getrandbits(5), rng.getrandbits(1)
        first, second = (a & -a) or 32, (b & -b) or 32
        winner = order if first == second else int(second < first)
        count[0 if hit else 3 if a == b == 0 else winner + 1] += 1
    return count


def watchers(path):
    rows = table(path, "trial", "s", "d")
    check(set(rows) == {(s, d) for s in (64, 256, 1024) for d in (256, 64, 16)}, "trial coverage")
    n = 32768
    decisions = []
    for (s, d), row in rows.items():
        key = s, d
        count = draws(s, d, n)
        check(row["n"] == row["clean"] == row["false_losses"] == n and row["counts"] == count, key)
        u = prod(F(s*s - s*s//d - i, s*s - i) for i in range(16))
        probabilities = [1-u, u*1023/2048, u*1023/2048, u/1024]
        check(list(map(F, row["exact"])) == probabilities, ("probabilities", key))
        signs = []
        for name, odds in (("payoff", 15), ("stress", 4095)):
            values = [u*reward/(odds+u) - 2 for reward in (372, F(384*1023, 2048))]
            check(list(map(F, row[name])) == values, (name, key))
            signs.append(min(values) > 0 if odds == 15 else max(values) < 0)
        gain = [F(384*x, 16*n-count[0]) - 2 for x in count[1:3]]
        check(list(map(F, row["net"])) == gain, ("weighted payoff", key))
        bands = [max(0, 3*abs(x-n*p)-16)**2 <= 144*n*p*(1-p)
                 for x, p in zip(count, probabilities, strict=True)]
        passed = (all(signs + bands) and min(gain) > 0 and min(count[1:3]) > 0
                  and probabilities[3] < F(1, 1000))
        check(row["passed"] is passed, ("watcher gate", key))
        decisions.append(passed)
    return all(decisions)


def crossover(path):
    rows, summary = table(path, "density", "a", "s"), table(path, "crossover", "a")
    sides, densities = (32, 64, 128, 256, 512), (0, 1, 4, 16, 64, 256, 1024)
    check(set(rows) == {(a, s) for s in sides for a in densities}
          and set(summary) == {(a,) for a in densities}, "density coverage")
    for a in densities:
        smaller, faster = [], []
        for s in sides:
            r = rows[a, s]
            check(positive(r["sample_ns"]) and positive(r["sample_B"])
                  and positive([r["full_ns"], r["full_B"]], 2) and 0 <= r["changed"] <= s*s, (a, s))
            if sum(b < r["full_B"] for b in r["sample_B"]) >= 5:
                smaller.append(s)
            if sum(10*t <= r["full_ns"] for t in r["sample_ns"]) >= 5:
                faster.append(s)
        check(summary[a,]["first_fewer_bytes"] == min(smaller, default=None)
              and summary[a,]["first_10x_cpu"] == min(faster, default=None), ("crossover", a))


if __name__ == "__main__":
    timing_file, trial_file, density_file = sys.argv[1:]
    costs = timing(timing_file)
    model = watchers(trial_file)
    crossover(density_file)
    print("Agreed on 27 publication pairs, 294912 attack draws and 35 density rows.")
    print("Timing", "PASS" if costs else "FAIL", "Watcher rows", "PASS" if model else "FAIL")
