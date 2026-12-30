"""Descriptive summaries from shipped tables, plus optional trajectory checks."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean, median

from experiments.rm14_analysis import LABEL, PREFIX, THRESHOLD, check, line
from experiments.reactive_md_rm14 import PERIODS


def load(root: Path, name: str) -> list[dict[str, str]]:
    with (root / (PREFIX + name + ".tsv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def origin(desc: str) -> str:
    if desc == ".":
        return "initial"
    return "+".join(t.split("[")[0] for t in desc.split("->")[0].split("+"))


def describe(root: Path) -> str:
    """Exploratory summaries. Pool counts only, use cell means for paired contrasts."""
    rows = json.loads((root / (PREFIX + "results.json")).read_bytes())["cells"]
    spells = load(root, "spells")
    hits = load(root, "bath")
    hist = load(root, "hist")
    end = rows[0]["T"]
    result = line("P", "stat", "value")
    for p in (*PERIODS, 0):
        cells = [d for d in rows if not p or d["P"] == p]
        episodes = [z for z in spells if not p or int(z["P"]) == p]
        bath = [h for h in hits if not p or int(h["P"]) == p]
        bins = [r for r in hist if not p or int(r["P"]) == p]
        check(len(episodes) == sum(d["n"] for d in cells), "spell count")
        stats: dict[str, int | float | str] = {}
        for k in (
            "late",
            "long",
            "initial",
            "exposure",
            "hits",
            "unique",
            "unique_capture",
            "censored",
            "elig",
            "reached",
            "switches",
        ):
            stats[k] = sum(d[k] for d in cells)
        for k in ("stats", "losses", "confirmed", "sources", "fresh"):
            counter: Counter[str] = Counter()
            for d in cells:
                counter.update(d[k])
            for name, n in counter.items():
                stats[k + "." + name] = n
        for k in LABEL:
            available = sum(d["stats"].get("available_" + k, 0) for d in cells)
            if available:
                stats["mean_nearest_" + k] = sum(d["distances"].get(k, 0.0) for d in cells) / available
        for k in ("total", "rot", "vib"):
            late = sum(d["late"] for d in cells)
            if late:
                stats["late_" + k] = sum(d["meter"].get(k, 0.0) for d in cells) / late
        for i, q in enumerate((16, 64, 256)):
            stats[f"return{q}"] = sum(d["returns"][i] for d in cells)
        stats["mean_HO2"] = fmean(2 * d["late"] / end for d in cells)
        stats["mean_water"] = fmean(d["late_water"] for d in cells)
        stats["mean_T"] = fmean(d["meanT"] for d in cells)
        stats["mean_lateT"] = fmean(d["lateT"] for d in cells)
        if all(d["elig"] for d in cells):
            stats["mean_clipped"] = fmean(d["clipped"] / d["elig"] for d in cells)
        # Closure after a completely observed quiet interval and histogram balance.
        check(
            sum(
                int(r[k])
                for r in bins
                for k in ("incident_closed", "initial_closed", "incident_right", "initial_right")
            )
            == len(episodes),
            "histogram total",
        )
        check(sum(int(z["n"]) for z in episodes) == stats["exposure"], "exposure")
        check(sum(int(z["redraws"]) for z in episodes) == len(bath) == stats["hits"], "hits")
        check(
            abs(sum(float(z["sumDelta"]) for z in episodes) - sum(float(h["postE"]) - float(h["preE"]) for h in bath))
            < 1e-7,
            "energy sums",
        )
        first = [z for z in episodes if z["prevGap"] == "." and z["start"] != "0"]
        inc = [z for z in episodes if z["start"] != "0"]
        check(sum(1 for z in episodes if z["loss"] == ".") == stats["censored"], "right")
        check(len(first) + 6 * len(cells) == stats["unique"], "ordered triple count")
        check(
            sum(1 for z in episodes if z["nextGap"] != "." and int(z["nextGap"]) <= 64) == stats["return64"], "returns"
        )
        stats["N"] = len(episodes)
        stats["loss"] = sum(z["loss"] != "." for z in episodes)
        stats["quiet64"] = sum(
            int(z["stop"]) + 64 <= end and (z["nextGap"] == "." or int(z["nextGap"]) > 64) for z in episodes
        )
        check(stats["quiet64"] == sum(sum(d["confirmed"].values()) for d in cells), "quiet")
        for name, subset in (("first", first), ("raw", inc)):
            stats[name + "_N"] = len(subset)
            stats[name + "_hot"] = sum(float(z["firstE"]) >= THRESHOLD for z in subset)
            stats[name + "_touched"] = sum(int(z["redraws"]) > 0 for z in subset)
            stats[name + "_early"] = sum(int(z["n"]) <= 64 and z["loss"] != "." for z in subset)
            if subset:
                stats[name + "_mean_entry"] = fmean(float(z["firstE"]) for z in subset)
                stats[name + "_median_entry"] = median(float(z["firstE"]) for z in subset)
            # Partition raw spell durations even though right censoring remains.
            for q in (65, 257, 2048):
                elig = [z for z in subset if int(z["start"]) <= end - q + 1]
                stats[name + "_eligible" + str(q)] = len(elig)
                stats[name + "_reaches" + str(q)] = sum(int(z["n"]) >= q for z in elig)
        # Stitch short interruptions only as a sensitivity, never for endpoint B.
        merged: dict[tuple[str, str, str], list[list[int]]] = defaultdict(list)
        for z in episodes:
            key = z["P"], z["seed"], z["H,C,T"]
            if z["prevGap"] == "." or int(z["prevGap"]) > 64:
                merged[key].append([int(z["start"]), int(z["stop"])])
            else:
                merged[key][-1][1] = int(z["stop"])
        per: dict[tuple[str, str], list[int]] = defaultdict(list)
        for (period, seed, _ids), spans in merged.items():
            for left, right in spans:
                if 1 <= left <= end - 2047:
                    per[period, seed].append(min(2048, right - left))
        if len(per) == len(cells):
            stats["bridged_clipped"] = fmean(fmean(v) for v in per.values())
        # Match the first term before any short returns by ordered molecule.
        for label, n in Counter(origin(z["formation"]) for z in inc).items():
            stats["formed." + label] = n
        for name, group in (
            ("all", bath),
            ("young", [h for h in bath if int(h["age"]) <= 64]),
            ("hot", [h for h in bath if float(h["preE"]) >= THRESHOLD]),
        ):
            stats["bath_" + name] = len(group)
            if group:
                stats[name + "_mean_delta"] = fmean(float(h["postE"]) - float(h["preE"]) for h in group)
                stats[name + "_mean_dKv"] = fmean(float(h["postKv"]) - float(h["preKv"]) for h in group)
                stats[name + "_mean_dKr"] = fmean(float(h["postKr"]) - float(h["preKr"]) for h in group)
                stats[name + "_cooled_below"] = sum(float(h["postE"]) < THRESHOLD <= float(h["preE"]) for h in group)
                stats[name + "_heated_above"] = sum(float(h["preE"]) < THRESHOLD <= float(h["postE"]) for h in group)
                stats[name + "_remain65"] = sum(int(h["framesLeft"]) >= 65 for h in group)
        check(
            sum(
                int(z["n"])
                for z in episodes
                if z["start"] != "0" and int(z["n"]) < 2048 and int(z["start"]) <= end - 2047
            )
            + 2048 * sum(d["reached"] for d in cells)
            == sum(d["clipped"] for d in cells),
            "clipped",
        )
        check(
            sum(max(0, int(z["stop"]) - max(int(z["start"]), end // 2 + 1)) for z in episodes) == stats["late"],
            "observations",
        )
        result += "".join(line(p, k, stats[k]) for k in sorted(stats))
    return result


def follow_exits(root: Path, work: Path) -> tuple[str, str]:
    """Exploratory. Trace precursor contacts and the separation of departing fragments."""
    from math import sqrt
    from mmap import ACCESS_READ, mmap
    from struct import Struct

    from experiments import reactive_md_rm10 as base
    from experiments import reactive_md_rm14 as run
    from experiments.rm14_analysis import cell, history
    from simtheory import ho2_contacts as near
    from simtheory import rm9_trace as tr
    from simtheory.contracts import reactive_bend as b
    from simtheory.ho2_episodes import components, spells

    rows = json.loads((root / (PREFIX + "results.json")).read_bytes())["cells"]
    gas = base.source()
    coord = Struct("<qqq")
    clock = Struct("<i")
    ancestry = line("P", "seed", "H,C,T", "start", "priorShell", "firstOrigin", "lateFrames")
    text = line(
        "P",
        "seed",
        "H,C,T",
        "stop",
        "event",
        "nextGap",
        "observed",
        "firstBeyond2.5",
        "maxMin_A",
        "sameProducts64",
        "sameProducts256",
    )
    for r in rows:
        p, s, end = r["P"], r["seed"], r["T"]
        folder = cell(work, p, s)
        edits = history(folder, end, r["audit"]["graphs"])
        timeline = tr.Timeline(edits)
        initial: dict[tuple[int, int, int], str] = {}
        counts: Counter[str] = Counter()
        with (folder / "frames").open("rb") as src, mmap(src.fileno(), 0, access=ACCESS_READ) as tape:
            for z in spells(gas.species, edits, end):
                cause = "initial_HO2" if not z.formation else z.formation.reaction
                if cause == "H+O2->HO2":
                    h, i, j = z.ids
                    for t in range(z.start - 1, -1, -1):
                        off = (t + max(0, (t - 1) // p)) * run.PACKET.size
                        check(clock.unpack_from(tape, off)[0] == t, "contact offset")
                        x = coord.unpack_from(tape, off + 4 + 24 * h)
                        if (
                            min(near._distance2(x, coord.unpack_from(tape, off + 4 + 24 * k), gas.box) for k in (i, j))
                            > near.CUTOFF2
                        ):
                            cause = "inward"
                            break
                        before = [(u, v) for u, v in timeline.at(t) if u in z.ids or v in z.ids]
                        if before != [(min(i, j), max(i, j))]:
                            cause = "relabel"
                            break
                        if t == 0:
                            cause = "initial_contact"
                first_seen = initial.setdefault(z.ids, cause)
                counts[cause] += 1
                ancestry += line(
                    p,
                    s,
                    ",".join(map(str, z.ids)),
                    z.start,
                    cause,
                    first_seen,
                    max(0, z.stop - max(z.start, end // 2 + 1)),
                )
                if z.loss is None:
                    continue
                direct = z.loss.reaction
                match: list[int | str] = []
                for lag in (64, 256):
                    if z.stop + lag > end:
                        match.append(".")
                    else:
                        comp = components(gas.species, timeline.at(z.stop + lag))
                        match.append(int(all(ids in comp[name] for name, ids in z.loss.after)))
                first: int | str = "."
                peak: float | str = "."
                length = z.gap or end + 1 - z.stop
                if direct in ("HO2->H+O2", "HO2->OH+O"):
                    center, other = sorted((ids for _, ids in z.loss.after), key=len)
                    high = 0
                    for t in range(z.stop, z.stop + length):
                        offset = run.PACKET.size * (t + (t - 1) // p)
                        check(clock.unpack_from(tape, offset)[0] == t, "offset")
                        x = coord.unpack_from(tape, offset + 4 + 24 * center[0])
                        d2 = min(
                            near._distance2(x, coord.unpack_from(tape, offset + 4 + 24 * i), gas.box) for i in other
                        )
                        high = max(high, d2)
                        if d2 > near.CUTOFF2 and first == ".":
                            first = t - z.stop
                    peak = sqrt(high) / b.Q
                text += line(p, s, ",".join(map(str, z.ids)), z.stop, direct, z.gap or ".", length, first, peak, *match)
        check(
            counts["inward"] == sum(r["stats"].get("spatial_hit_" + k, 0) for k in ("end", "side")), "inward contacts"
        )
        check(
            counts["initial_contact"] + counts["relabel"] + counts["inward"] == r["stats"].get("direct", 0), "captures"
        )
    return text, ancestry


if __name__ == "__main__":
    import sys

    dest = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("runs")
    (dest / (PREFIX + "diagnostics.tsv")).write_text(describe(dest), encoding="utf8")
    if len(sys.argv) > 2:
        exits, ancestry = follow_exits(dest, Path(sys.argv[2]))
        (dest / (PREFIX + "exits.tsv")).write_text(exits, encoding="utf8")
        (dest / (PREFIX + "origins.tsv")).write_text(ancestry, encoding="utf8")
    print("Reconciled histograms, occupancy, incident lifetimes, redraws and quiet losses.")
