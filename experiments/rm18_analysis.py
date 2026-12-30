"""Score the registered RM-18 common prefix from RM-14 recorder output."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from collections.abc import Sequence
from fractions import Fraction as F
from functools import partial
from itertools import combinations
from pathlib import Path
from typing import Any

from simtheory import ignited, rm9_trace, water_census
from simtheory import rm14_core as core
from simtheory.contracts import reactive_bend as bend
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.heat_bath import SpeciesRadialLaw
from simtheory.experiment_workers import worker_pool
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


def flow(folder: Path, species: tuple[int, ...], end: int, period: int) -> Row:
    """Read a full movie prefix. All energies are [H,O] numerators at law.DEN.

    Use every positive pre-draw packet once. Each interval starts at zero
    or the corresponding negative packet. 'gain' sums fine-step changes
    without bath jumps. 'age_excess' integrates the difference from the
    latest synchronized draw, not from an assumed target temperature.
    """
    check(len(species) == 384 and species.count(bend.H) == 256 and species.count(bend.O) == 128, "flow inventory")
    check(end > 0 and period > 0 and end % 1024 == end % period == 0, "flow clock")
    offsets = [[1153 + 3*i for i, e in enumerate(species) if e == a] for a in (bend.H, bend.O)]
    weights = [sub.BASE // m for m in bend.MASS]
    bins = [[0, 0] for _ in range(end // 1024)]
    early: dict[str, list[int]] = {}
    heat, draws, gain, excess = [0, 0], [0, 0], [0, 0], [0, 0]
    recoil = [[0, 0, 0], [0, 0, 0]]
    digest = hashlib.sha256()

    with (folder / "frames").open("rb") as src, (folder / "audit").open("rb") as audit:
        def read(tick: int) -> tuple[tuple[int, ...], list[int]]:
            raw = src.read(core.PACKET.size)
            check(len(raw) == core.PACKET.size, "truncated flow movie")
            digest.update(raw)
            row = core.PACKET.unpack(raw)
            check(row[0] == tick, "flow order")
            # Python ints: even one squared component can exceed int64.
            kinetic = [
                weights[a] * sum(row[i]*row[i] + row[i+1]*row[i+1] + row[i+2]*row[i+2] for i in ids)
                for a, ids in enumerate(offsets)
            ]
            return row, kinetic

        _, initial = read(0)
        last = initial
        for start in range(0, end, period):
            drawn = last
            for a in range(2):
                draws[a] += drawn[a]
            for t in range(start + 1, start + period + 1):
                before, kin = read(t)
                if t % 128 == 0:
                    sample = json.loads(audit.readline())
                    check(sample["t"] == t and type(sample["kin"]) is int and sample["kin"] == sum(kin), "flow sample")
                if t in (16, 128, 256, 1024, 4096):
                    early[str(t)] = kin
                for a in range(2):
                    bins[(t-1)//1024][a] += kin[a]
                    excess[a] += kin[a] - drawn[a]
                    gain[a] += kin[a] - last[a]
                last = kin
            if start + period < end:
                after, last = read(-start-period)
                check(before[1:1153] == after[1:1153], "flow redraw moved atoms")
                for a in range(2):
                    heat[a] += kin[a] - last[a]
                    for axis in range(3):
                        recoil[a][axis] += sum(before[i+axis] - after[i+axis] for i in offsets[a])

    for a in range(2):
        check(initial[a] + gain[a] == last[a] + heat[a], "flow telescope")
        check(sum(pair[a] for pair in bins) == period*draws[a] + excess[a], "temperature integral")
    return dict(bins=bins, heat=heat, initial=initial, final=last, draws=draws, gain=gain, age_excess=excess,
                early=early, recoil=recoil, frames=digest.hexdigest())



def species_temp(pair: Sequence[int], n: int) -> tuple[F, F]:
    """Temperature in K from an H,O pair of summed kinetic numerators."""
    check(n > 0 and len(pair) == 2, "temperature shape")
    def value(e: int, atoms: int) -> F:
        return F(2 * pair[e], 3 * atoms * n * core.law.DEN) / ignited.KB
    return value(0, 256), value(1, 128)


def window(bins: list[list[int]], late: bool) -> tuple[F, F]:
    check(len(bins) == 8 and all(len(pair) == 2 for pair in bins), "temperature bins")
    rows = bins[4:] if late else bins
    return species_temp([sum(row[e] for row in rows) for e in (0, 1)], len(rows)*1024)


def _spread(ts: Sequence[F]) -> F:
    check(min(ts) > 0, "temperature range")
    return max(ts)/min(ts)


def equivalence(values: dict[tuple[int, int], Row]) -> Row:
    check(set(values) == {(p, s) for p in PERIODS for s in core.EQUIP_SEEDS}, "incomplete RM-22")
    result: Row = {}
    worst = F(1)
    for late in (False, True):
        ratios: dict[str, F] = {}
        arms: dict[int, list[F]] = {}
        for p in PERIODS:
            ts = [window(values[p, s]["bins"], late) for s in core.EQUIP_SEEDS]
            arms[p] = [mean([t[e] for t in ts]) for e in (0, 1)]
            ratios[str(p)] = _spread([*arms[p], F(1500)])
        for e, element in enumerate(("H", "O")):
            ratios[element] = _spread([arms[p][e] for p in PERIODS])
        worst = max(worst, *ratios.values())
        result["late" if late else "full"] = dict(
            mean_K={p: list(map(float, v)) for p, v in arms.items()},
            ratios={k: str(v) for k, v in ratios.items()})
    return dict(**result, worst=str(worst), worst_decimal=float(worst), passed=worst <= F(103, 100))


def contrast(values: dict[tuple[int, int], Row], seeds: tuple[int, ...], passed: bool | None) -> Row:
    """None denotes the descriptive historical comparison."""
    check(set(values) == {(p, s) for p in PERIODS for s in seeds}, "missing chemistry cell")
    def total(p: int, key: str) -> int:
        return sum(values[p, s][key] for s in seeds)

    arms: dict[int, Row] = {}
    buf: dict[int, F] = {}
    for p in PERIODS:
        buf[p] = F(total(p, "buffered_late"), 4096*len(seeds))
        outcomes = Counter(x["verdict"] for s in seeds for x in values[p, s]["events"])
        eligible, confirmed = total(p, "eligible"), total(p, "escapes")
        check(eligible + total(p, "censored") == total(p, "buffered_splits") == sum(outcomes.values())
              and confirmed == outcomes["escape"] and total(p, "censored") == outcomes["censored"], "escape counts")
        arms[p] = dict(buffered=float(buf[p]), strict=total(p, "strict_late")/(4096*len(seeds)),
                       initial=total(p, "initial_late")/(4096*len(seeds)), strict_splits=total(p,"strict_splits"),
                       buffered_splits=total(p, "buffered_splits"), eligible=eligible, censored=outcomes["censored"],
                       interrupted=outcomes["interrupted"], near=outcomes["near"], escapes=confirmed,
                       escapes_per_box=confirmed/len(seeds), escape_share=confirmed/eligible if eligible else None)
    a, b, c = (buf[p] for p in PERIODS)
    delta = a - c
    paired = [(values[256, s]["buffered_late"] - values[4096, s]["buffered_late"])/4096 for s in seeds]
    x, y = arms[256], arms[4096]
    status = "PASS" if 0 < delta < F(4558, 1000) else "FAIL"
    secondary = "PASS" if x["escapes"] < y["escapes"] else "FAIL"
    if not min(x["eligible"], y["eligible"]) or not (x["escapes"] + y["escapes"]):
        secondary = "UNRESOLVED"
    if not passed:
        status = secondary = "DESCRIPTIVE" if passed is None else "INCONCLUSIVE"
    return dict(primary=status, escape=secondary, difference=str(delta), delta=float(delta), positive=delta > 0,
                paired=paired, middle_between=min(a, c) <= b <= max(a, c), arms=arms)


def check_contacts(work: Path, gas: bend.State, seed: int) -> None:
    """One independent RA02 tape per seed, verify all post-contact vectors.

    Use the original ignited sampler. Check paired movies up to the first
    full-redraw contrast by comparing their complete pre-divergence bytes.
    """
    from contextlib import ExitStack
    from math import isqrt

    step = SpeciesRadialLaw.stride
    end = core.EQUIP_END
    with ExitStack() as stack:
        files = {p: stack.enter_context((cell(work, p, seed)/"frames").open("rb")) for p in PERIODS}
        size = core.PACKET.size
        for p, src in files.items():
            check(src.seek(0, 2) == size*(end+1+(end-1)//step), "RM-22 movie length")
            src.seek(0)
            pre = src.read(size*(p+1+(p-1)//step))
            if p != 4096:
                anchor = files[4096]
                anchor.seek(0)
                check(pre == anchor.read(len(pre)), "paired movies")
        for t in range(0, end, step):
            d = ignited.redraw(gas, (bend.ZERO,)*384, seed, t//8).p
            for p, src in files.items():
                src.seek(size*(t+max(0, (t-1)//step)))
                before = core.PACKET.unpack(src.read(size))
                after = core.PACKET.unpack(src.read(size)) if t else before
                check(before[0] == t and after[0] == -t and before[1:1153] == after[1:1153], "bath packets")
                if not t:
                    check(before[1:1153] == tuple(v for pos in gas.x for v in pos), "RM-22 geometry")
                for i, target in enumerate(d):
                    j = 1153 + 3*i
                    u = before[j:j+3]
                    expected: tuple[int, ...] = target
                    if t % p and any(u):
                        scale = isqrt((sum(a*a for a in target) << 128) // sum(z*z for z in u))
                        expected = tuple(bend.nearest(z*scale, 1 << 64) for z in u)
                    check(after[j:j+3] == expected, "species contact")


def _flow_job(args: tuple[Path, tuple[int, ...], int]) -> Row:
    folder, species, step = args
    return flow(folder, species, core.EQUIP_END, step)


def _outcome(args: tuple[Path, tuple[int, ...], Row, int]) -> Row:
    from simtheory import encounter_census as census

    folder, species, mark, step = args
    graphs = core.history(folder, core.EQUIP_END, mark["graphs"])
    return dict(census.persistence(folder, species, graphs, core.EQUIP_END, step))


def verified_start(work: Path, checkpoint: Path) -> bend.State:
    """Check every paired contact before reading the kinetic histories."""
    core.check_equip()
    gas = core.start(checkpoint)
    with worker_pool(3) as pool:
        list(pool.map(partial(check_contacts, work, gas), core.EQUIP_SEEDS))
    return gas


def equipartition(work: Path, gas: bend.State, dest: Path, historical: Path | None = None) -> Row:
    """Score audited movies from verified_start, first resolving temperature equivalence."""
    core.check_equip()
    result: Row = dict(registration=core.EQUIP_REG, end=core.EQUIP_END)
    columns = ("bath P seed H_K O_K late_H_K late_O_K draw_H_K draw_O_K age_H_K age_O_K "
               "heat_H_eV heat_O_eV strict buffered initial strict_splits buffered_splits eligible censored escapes").split()
    table = [line(*columns)]
    for old in (False, True):
        if old and historical is None:
            break
        label = "RM18" if old else "RM22"
        base = historical if old and historical is not None else work
        seeds: tuple[int, ...] = MATCH_SEEDS[:1] if old else core.EQUIP_SEEDS
        energy: dict[tuple[int, int], Row] = {}
        chemistry: dict[tuple[int, int], Row] = {}
        manifest: list[Row] = []
        pins = {}
        if old:
            published = json.loads(Path("runs", PREFIX+"results.json").read_bytes())
            pins = {(v["prefix"]["period"], v["prefix"]["seed"]): v for v in published["runs"]}
            # Resource-limited diagnostic: both pilots, all three reference
            # runs and the first historical seed at both shorter periods.
            # The common historical contrast is strictly descriptive.
        keys = ([*TRAIN, (256, seeds[0]), (1024, seeds[0])] if old else
                [(p, seed) for p in PERIODS for seed in seeds])
        folders = [cell(base, p, seed) for p, seed in keys]
        strides = [p if old else SpeciesRadialLaw.stride for p, _ in keys]
        with worker_pool(3) as pool:
            flows = pool.map(_flow_job, [(f, gas.species, s) for f, s in zip(folders, strides, strict=True)])
            for (p, seed), folder, step, v in zip(keys, folders, strides, flows, strict=True):
                raw = (folder/"audit").read_bytes()
                rows = [json.loads(row) for row in raw.splitlines()]
                mark = rows[-1]
                reg = core.MATCH_REG if old else core.EQUIP_REG
                check(len(rows) == 64 and mark["t"] == 8192 and (mark["reg"],mark["period"],mark["seed"])
                      == (reg, p, seed) and 10*mark["peak"] <= core.law.DEN, "RM-22 audit")
                digest = hashlib.sha256(raw).hexdigest()
                if old:
                    check(digest == pins[p,seed]["audit_sha256"] and mark == pins[p,seed]["prefix"],
                          "historical audit")
                    if seed == PILOT:
                        # Reproduce calibration bytes, never score pilot chemistry.
                        check(v["frames"] == mark["frames"], "pilot digest")
                        core.history(folder, 8192, mark["graphs"])
                        result.setdefault("pilots", []).append(dict(mark=mark, audit_sha256=digest))
                        continue
                else:
                    check(mark["spacing"] == step, "radial cadence")
                check(v["frames"] == mark["frames"] and sum(v["heat"]) == mark["heat"], "flow digest or heat")
                check([a+b for a,b in zip(*v["recoil"], strict=True)] == mark["recoil"], "flow recoil")
                if not old:
                    check(v["heat"] == mark["species_heat"] and v["recoil"] == mark["species_recoil"],
                          "species ledger")
                energy[p, seed] = v
                manifest.append(dict(mark=mark, audit_sha256=digest, flow=v))
        if not old:
            result["thermal"] = equivalence(energy)
        with worker_pool(3) as pool:
            jobs = [(cell(base, m["period"], m["seed"]), gas.species, m,
                     m["period"] if old else SpeciesRadialLaw.stride) for m in (i["mark"] for i in manifest)]
            outcomes = list(pool.map(_outcome, jobs))
        for info, obs in zip(manifest, outcomes, strict=True):
            mark = info["mark"]
            p, seed = mark["period"], mark["seed"]
            step = p if old else SpeciesRadialLaw.stride
            info["chemistry"] = obs
            chemistry[p,seed] = dict(obs)
            v = energy[p,seed]
            temps = (*window(v["bins"], False), *window(v["bins"], True),
                     *species_temp(v["draws"], 8192//step), *species_temp(v["age_excess"], 8192))
            table.append(line(label, p, seed, *map(float, temps), *(a/core.law.DEN for a in v["heat"]),
                              obs["strict_late"]/4096, obs["buffered_late"]/4096, obs["initial_late"]/4096,
                              obs["strict_splits"], obs["buffered_splits"], obs["eligible"], obs["censored"],
                              obs["escapes"]))
        summary = contrast({key: v for key, v in chemistry.items() if key[1] in seeds}, seeds,
                           None if old else result["thermal"]["passed"])
        summary["paired_seeds"] = seeds
        result[label] = dict(summary=summary, cells=manifest)
    (dest/"2026-12-30_rm22_cells.tsv").write_text("".join(table))
    (dest/"2026-12-30_rm22_results.json").write_text(json.dumps(result, sort_keys=True, indent=2)+"\n")
    return dict(thermal=result["thermal"], **{k: result[k]["summary"] for k in ("RM22","RM18") if k in result})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("--checkpoint", type=Path, default=Path("common.json"))
    parser.add_argument("--dest", type=Path, default=Path("runs"))
    parser.add_argument("--rm22", action="store_true", help="score the species-matched experiment")
    parser.add_argument("--historical", type=Path, help="also analyze pinned RM-18 movies under --rm22")
    args = parser.parse_args()
    if args.historical and not args.rm22:
        parser.error("--historical requires --rm22")
    report = (equipartition(args.work, verified_start(args.work, args.checkpoint), args.dest, args.historical) if args.rm22
              else analyse(args.work, args.checkpoint, args.dest))
    print(json.dumps({k: v for k, v in report.items() if k != "runs"}, indent=2))
