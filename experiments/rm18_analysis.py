"""Score the registered RM-18 common prefix from RM-14 recorder output."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from collections.abc import Sequence
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from typing import Any

from simtheory import ignited, rm9_trace, water_census
from simtheory import rm14_core as core
from simtheory.contracts import reactive_bend as bend
from simtheory.contracts import reactive_subcycle as sub
from simtheory.ho2_episodes import Spell, Triple, spells
from simtheory.rm14_core import MATCH_SEEDS, PERIODS, PILOT, SCORED, TRAIN, cell, check, line

Row = dict[str, Any]
CAP = 2048
ALL = TRAIN[:2] + SCORED
PREFIX = "2026-12-30_rm18_"


def mean(x: Sequence[F]) -> F:
    return sum(x, F()) / len(x)


def compare(a: Sequence[F], b: Sequence[F]) -> Row:
    """No rounded quantities in the gate. Eight samples per bin."""
    check(len(a) == len(b) and len(a) > 0 and len(a) % 8 == 0, "bin boundaries")
    half = len(a) // 2
    x, y = mean(a), mean(b)
    u, v = mean(a[half:]), mean(b[half:])
    check(min(x, y, u, v) > 0, "nonpositive mean")
    whole, late = max(x, y) / min(x, y), max(u, v) / min(u, v)
    fine = [h - k for h, k in zip(a, b, strict=True)]
    bins = [mean(fine[i:i+8]) for i in range(0, len(a), 8)]
    mse = mean([d*d for d in bins])
    ref = (x + y) / 2
    ok = whole <= F(43, 40) and late <= F(11, 10) and 100*mse <= ref*ref
    return dict(ok=ok, full_ratio=float(whole), late_ratio=float(late), rms_K=math.sqrt(mse),
                rms_fraction=math.sqrt(mse / (ref*ref)), worst_K=float(max(map(abs, bins))),
                signed_bins_K=list(map(float, bins)), rms128_K=math.sqrt(mean([d*d for d in fine])))


def endpoints(items: list[Spell], end: int) -> Row:
    """Incident spells with full cap opportunity. Initial persistence is separate."""
    eligible = [sp for sp in items if 1 <= sp.start <= end - CAP + 1]
    first: dict[Triple, int] = {}
    lengths: list[int] = []
    for sp in sorted(eligible, key=lambda x: x.start):
        duration = min(CAP, sp.stop - sp.start)
        lengths.append(duration)
        first.setdefault(sp.ids, duration)
    initial = [sp for sp in items if sp.start == 0]
    late = sum(max(0, sp.stop - max(sp.start, end//2 + 1)) for sp in items)
    losses = Counter(sp.loss.reaction for sp in items if sp.loss)
    return dict(eligible=len(lengths), capped=sum(lengths), reached=lengths.count(CAP),
                first_n=len(first), first_sum=sum(first.values()), late_sum=late,
                late_HO2=late / (end//2), initial=len(initial),
                initial_persistent=sum(sp.stop == end + 1 for sp in initial),
                initial_occupied=sum(sp.stop for sp in initial),
                incident=len(items) - len(initial), losses=sum(losses.values()),
                right=sum(sp.stop == end + 1 for sp in items), channels=dict(losses))


def verdict(scores: dict[tuple[int, int], Row], matched: bool) -> Row:
    check(set(scores) == set(SCORED), "missing paired cell")
    if any(not row["eligible"] for row in scores.values()):
        return {"verdict": "INCONCLUSIVE", "empty": True}
    individual = {key: F(row["capped"], row["eligible"]) for key, row in scores.items()}
    grouped = {p: mean([individual[p, s] for s in MATCH_SEEDS]) for p in PERIODS}
    delta = [individual[256, s] - individual[4096, s] for s in MATCH_SEEDS]
    ratio = grouped[256] / grouped[4096]
    status = ("PASS" if ratio >= F(11, 10) else "FAIL") if matched else "INCONCLUSIVE"
    a, b, c = (grouped[p] for p in PERIODS)
    return dict(verdict=status, ratio=float(ratio), exact=str(ratio),
                RM2048={p: float(grouped[p]) for p in PERIODS},
                paired_difference=list(map(float, delta)), all_positive=min(delta) > 0,
                middle_between=min(a, c) <= b <= max(a, c))


def verify_frames(folder: Path, audit: list[Row], gas: bend.State, p: int, seed: int) -> None:
    """Bind every record to the prefix hash. Recheck 3N samples and actual draws."""
    end = audit[-1]["t"]
    digest = hashlib.sha256()
    factors = [sub.BASE // bend.MASS[e] for e in gas.species]
    count = 0
    with (folder / "frames").open("rb") as src:
        def read(tick: int) -> bytes:
            data = src.read(core.PACKET.size)
            check(len(data) == core.PACKET.size and int.from_bytes(data[:4], "little", signed=True) == tick,
                  "packet order")
            digest.update(data)
            return data

        for t in range(end+1):
            packet = read(t)
            if t % 128:
                continue
            values = iter(core.PACKET.unpack(packet)[1:])
            vec = tuple(zip(values, values, values, strict=True))
            x, synced = vec[:384], vec[384:]
            if t == 0:
                check(x == gas.x, "positions")
            else:
                energy = sum(w*bend.dot(v, v) for w, v in zip(factors, synced, strict=True))
                check(energy == audit[t//128-1]["kin"], "kinetic sample")
            if t < end and t % p == 0:
                if t:
                    after = core.PACKET.unpack(read(-t))
                    check(after[1:1153] == core.PACKET.unpack(packet)[1:1153], "redraw positions")
                    values = iter(after[1153:])
                    synced = tuple(zip(values, values, values, strict=True))
                expected = ignited.redraw(gas, (bend.ZERO,)*384, seed, t//8, kelvin=audit[t//128]["target"])
                check(expected.p == synced, "synchronized draw")
                count += 1
    check(count == (end-1)//p + 1 and digest.hexdigest() == audit[-1]["frames"], "movie digest")


def analyse(work: Path, checkpoint: Path, dest: Path) -> Row:
    core.check_match()
    gas = core.start(checkpoint)
    samples = {k: core.temperatures(cell(work, *k), *k) for k in ALL}
    end = core.horizon([len(xs)*128 for xs in samples.values()])
    n = end // 128
    series = {p: [mean([samples[p, s][i] for s in MATCH_SEEDS]) for i in range(n)] for p in PERIODS}
    checks = {f"{a}-{b}": compare(series[a], series[b]) for a, b in combinations(PERIODS, 2)}
    matched = all(pair["ok"] for pair in checks.values())
    scores: dict[tuple[int, int], Row] = {}
    manifest: list[Row] = []
    temps = [line("P", "seed", "t", "target_K", "kin_numerator", "gas_K")]
    episodes = [line("P", "seed", "H", "O_central", "O_tip", "start", "stop", "loss")]
    columns = ("P seed ran T_K late_T_K eligible capped reached RM2048 first_n first_sum first_RM2048 "
               "initial initial_persistent initial_occupied incident losses right late_sum late_HO2 peak_eV").split()
    cells = [line(*columns)]
    for p, seed in ALL:
        folder = cell(work, p, seed)
        raw = (folder / "audit").read_bytes()
        audit = [json.loads(row) for row in raw.splitlines()[:n]]
        total, tape = core.schedule(work, p, seed)
        ts = samples[p, seed][:n]
        mark = audit[-1]
        ran = len(samples[p, seed])*128
        check(end <= ran <= total and mark["t"] == end, "common prefix")
        check(10*mark["peak"] <= core.law.DEN, "heat-corrected band")
        for row, temp in zip(audit, ts, strict=True):
            t = row["t"]
            check(row["target"] == tape[(t-1)//p*p], "wrong temperature tape")
            temps.append(line(p, seed, t, row["target"], row["kin"], float(temp)))
        verify_frames(folder, audit, gas, p, seed)
        graphs = core.history(folder, end, mark["graphs"])
        timeline = rm9_trace.Timeline(graphs)
        info: Row = dict(ran=ran, excluded=ran-end, audit_sha256=hashlib.sha256(raw).hexdigest(),
                         prefix=mark, pilot=seed == PILOT)
        manifest.append(info)
        if seed == PILOT:
            continue
        items = spells(gas.species, graphs, end)
        result = endpoints(items, end)
        check(result["initial"] == 6 and len(items) == result["losses"] + result["right"], "spells")
        for sp in items:
            episodes.append(line(p, seed, *sp.ids, sp.start, sp.stop, sp.loss.reaction if sp.loss else "."))
        for row in audit:
            t = row["t"]
            counts = water_census.census(gas.species, timeline.at(t))[0]
            check(list(counts) == row["counts"], "census")
            check(counts[6] == sum(sp.start <= t < sp.stop for sp in items), "spell occupancy")
        info["loss_channels"] = result.pop("channels")
        result.update(P=p, seed=seed, ran=ran, T_K=float(mean(ts)), late_T_K=float(mean(ts[n//2:])),
                      peak_eV=mark["peak"]/core.law.DEN,
                      RM2048=result["capped"]/result["eligible"] if result["eligible"] else ".",
                      first_RM2048=result["first_sum"]/result["first_n"] if result["first_n"] else ".")
        scores[p, seed] = result
        cells.append(line(*(result[key] for key in columns)))
    for s in MATCH_SEEDS:
        check(all(samples[p, s][:p//128] == samples[4096, s][:p//128] for p in PERIODS), "paired prefixes")
    summary = verdict(scores, matched)
    summary.update(end=end, registration=core.MATCH_REG, matched=matched, checks=checks, runs=manifest)
    for stem, table in (("temperatures", temps), ("spells", episodes), ("cells", cells)):
        (dest / (PREFIX + stem + ".tsv")).write_text("".join(table))
    (dest / (PREFIX + "results.json")).write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("--checkpoint", type=Path, default=Path("common.json"))
    parser.add_argument("--dest", type=Path, default=Path("runs"))
    args = parser.parse_args()
    report = analyse(args.work, args.checkpoint, args.dest)
    print(json.dumps({k: v for k, v in report.items() if k != "runs"}, indent=2))
