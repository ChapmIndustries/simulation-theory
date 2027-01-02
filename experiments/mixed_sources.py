"""RM-36d. Read the four authenticated law-25 streams, never call a force routine.

    python -m experiments.mixed_sources ../boxes runs

See runs/2027-01-01_rm36d.md. All route annotations are off-ledger.
"""

from __future__ import annotations

import argparse
import csv
import math
from collections import Counter
from pathlib import Path

from simtheory import mixed_paths as mp, mixed_reference as ref
from simtheory.mixed_box_core import INITIAL, POINTS
from simtheory.mixed_sources_core import (
    OUT,
    ROOT,
    SP,
    Key as Key,
    Pair as Pair,
    Row,
    Spell,
    atom_names,
    authenticate,
    before,
    check,
    digest,
    keys,
    populations,
    reactants,
    read,
    search as search,
    spells,
)

SRC = "2027-01-01_rm36c_"
PIN = "524e39a80336967fa57e6fad704b94a5879b360e6a693ba57bf49415543c9d5c"
RECEIPTS = "eb8f026e7b741c804e56952147e7065499d24c0da1d39ec3107294cba52dedf8"
QCT = "2f39c32870f792e25018bc704b0b6cd5d34ad8c5bc73235a9b95952414925e51"
GATES = "814f10bea908d8a1524719e98c318d52a5698acf4bb263d91ef3f67b48a87dfc"
ROUTES = {"CO2": ("CO+OH", "CO+O2", "CO+HO2", "CO+O(+M)", "other"), "NO": ("N+O2", "N+OH", "O+N2", "other")}


def save(out: Path, name: str, rows: list[Row]) -> None:
    target = out / f"{OUT}{name}.tsv"
    with target.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(target.name, len(rows), target.stat().st_size, digest(target))


def replay(source: Path) -> tuple[list[Spell], list[Row]]:
    receipt = [r for r in read(ROOT / (SRC + "receipts.tsv"), RECEIPTS) if r["law"] == "25"]
    check(sorted(int(r["draw"]) for r in receipt) == list(range(4)), "draws")
    verified = [authenticate(source, r, int(r["draw"])) for r in sorted(receipt, key=lambda r: r["draw"])]
    all_spells: list[Spell] = []
    audit: list[Row] = []
    for d, (folder, fields) in enumerate(verified):
        trace = mp.read(folder / "links.jsonl", SP)
        events = spells(trace, d)
        series = read(folder / "census.tsv")
        check([int(r["tick"]) for r in series] == list(range(0, mp.END + 1, 4096)), "checkpoints")
        for r in series:
            t = int(r["tick"])
            live = [s for s in events if s.active(t)]
            check({s.key for s in live} == keys(trace, trace.at(t)), "reconstruction")
            for p in ROUTES:
                check(sum(s.product == p for s in live) == int(r[p]), f"census {t} {p}")
        fields.update(snapshots=len(series), graphs=len(trace.g), entries=len(events))
        audit.append(fields)
        all_spells.extend(events)
        del trace
    return all_spells, audit


def chemistry() -> dict[str, float]:
    entries = read(ROOT / (SRC + "qct.tsv"), QCT)
    return {r["channel"]: float(r["ode_k"]) for r in entries}


def extent(net: tuple[ref.Rate, ...], step: int = 32, points: tuple[int, ...] = POINTS) -> dict[int, dict[str, float]]:
    """Passive extent integrals, including zero-rate channels. No observed inputs."""
    check(step > 0 and list(points) == sorted(set(points)) and min(points) > 0, "time")
    names = ref.SPECIES
    start = [float(INITIAL.get(s, 0)) for s in names]
    n = len(start)
    y = start + [0.0] * len(net)
    scale = 1e9 / 18**3
    rx = [
        (names.index(a), names.index(b), [names.index(p) for p in r.products], scale * r.k)
        for r in net
        for a, b in [r.reactants]
    ]

    def slope(state: list[float]) -> list[float]:
        check(all(math.isfinite(z) and z >= 0 for z in state), "stage")
        out = [0.0] * len(state)
        for j, (a, b, products, k) in enumerate(rx, n):
            rate = k * state[a] * state[b]
            out[a] -= rate
            out[b] -= rate
            for p in products:
                out[p] += rate
            out[j] = rate
        return out

    def advance(change: list[float], dt: float) -> list[float]:
        return [v + dt * z for v, z in zip(y, change, strict=True)]

    result: dict[int, dict[str, float]] = {}
    t = 0
    for point in points:
        while t < point:
            width = min(step, point - t)
            dt = width * mp.DT
            a = slope(y)
            b = slope(advance(a, dt / 2))
            c = slope(advance(b, dt / 2))
            d = slope(advance(c, dt))
            y = advance([i + 2 * (j + k) + l for i, j, k, l in zip(a, b, c, d, strict=True)], dt / 6)
            t += width
        totals = dict(zip(names, y[:n], strict=True))
        for r, z in zip(net, y[n:], strict=True):
            if any(p in ROUTES for p in r.products):
                name = "+".join(r.reactants)
                name = "CO+O(+M)" if name == "CO+O" else name
                check(name not in totals, "duplicate product source")
                totals[name] = z
        for product, routes in ROUTES.items():
            check(
                math.isclose(sum(totals.get(k, 0) for k in routes), totals[product], rel_tol=1e-10, abs_tol=1e-12),
                "flux closure",
            )
        result[point] = {name: 4 * z for name, z in totals.items()}
    return result


def reference() -> tuple[dict[int, dict[str, float]], list[Row]]:
    rates = chemistry()
    net = ref.rates(oxidation=rates)
    check(len(net) == 13, "reference")
    truth = ref.integrate(INITIAL, 18, [0, *POINTS], oxidation=rates)
    primary = extent(net)
    extra = ref.Rate("Baulch2005", "N+OH", ("N", "OH"), ("NO", "H"), 1.8e-10 * 2000 ** (-0.2))
    rows: list[Row] = []
    for tag, network, counts in [("RM36c", net, primary), ("plus_N+OH", net + (extra,), extent(net + (extra,)))]:
        fine = extent(network, 16)
        for t in POINTS:
            largest = max(abs(v - fine[t][name]) for name, v in counts[t].items())
            check(largest < 1e-6, "half-step error")
            if tag == "RM36c":
                check(max(abs(counts[t][s] - 4 * v) for s, v in truth[t].items()) < 1e-6, "reference mismatch")
            rows.append(
                dict(
                    model=tag,
                    tick=t,
                    halfstep_max=largest,
                    **{k: counts[t].get(k, "NA") for k in (*ref.SPECIES, *ROUTES["CO2"][:-1], *ROUTES["NO"][:-1])},
                )
            )
    return primary, rows


def compare(events: list[Spell], means: dict[int, dict[str, float]]) -> tuple[list[Row], list[Row]]:
    gates = {(int(r["tick"]), r["species"]): r for r in read(ROOT / (SRC + "gates.tsv"), GATES) if r["law"] == "25"}
    table: list[Row] = []
    live: list[Row] = []
    for t in POINTS:
        for product, routes in ROUTES.items():
            pool = [s for s in events if s.product == product and s.tick <= t]
            occupants = [s for s in pool if s.active(t)]
            gate = gates[t, product]
            counts = Counter(s.draw for s in occupants)
            check(all(counts[d] == int(gate[f"d{d}"]) for d in range(4)), "draw census")
            check(math.isclose(means[t][product], float(gate["expected"]), abs_tol=1e-9), "gate mean")
            origins = {(s.draw, s.key, s.tick): s for s in pool if s.tick == s.episode}
            for s in occupants:
                root = origins[s.draw, s.key, s.episode]
                live.append(
                    dict(
                        tick=t,
                        draw=s.draw,
                        product=product,
                        ids=atom_names(SP, s.key),
                        route=s.route,
                        source_tick=s.episode,
                        strict_origin=int(root.evidence.direct),
                        source_H=root.evidence.h,
                        source_prior=root.prior,
                        spell_tick=s.tick,
                        age_fs=f"{s.age(t) * mp.DT:.6f}",
                        held200=int(s.age(t) >= mp.WAIT),
                        first_route=s.first_route,
                        route1=s.one,
                        route10=s.ten,
                        route200look=s.long,
                    )
                )
            for route in (*routes, "total"):

                def select(field: str, route: str = route, occupants: list[Spell] = occupants) -> int:
                    return sum(route == "total" or getattr(s, field) == route for s in occupants)

                part = [s for s in pool if route == "total" or s.route == route]
                starts = [s for s in part if s.tick == s.episode]
                expected = means[t].get(product if route == "total" else route, 0.0)
                obs = select("route")
                lost = sum(s.exit <= t for s in part)
                check(len(part) - lost == obs and len(starts) >= obs, "spell balance")
                table.append(
                    dict(
                        tick=t,
                        product=product,
                        route=route,
                        modeled=int(route == "total" or route in means[t]),
                        extent=expected,
                        entries=len(part),
                        exits=lost,
                        first=sum(s.first == s.tick for s in part),
                        episodes=len(starts),
                        strict=sum(s.evidence.direct for s in starts),
                        HOCO=sum(s.evidence.h >= 0 for s in starts),
                        proxy_only=sum(s.evidence.h >= 0 and s.evidence.pair is None for s in starts),
                        held_spells=sum(s.age(t) >= mp.WAIT for s in part),
                        episodes_minus_extent=len(starts) - expected,
                        lost_episodes=len(starts) - obs,
                        live=obs,
                        live_minus_extent=obs - expected,
                        live200=sum(s.active(t) and s.age(t) >= mp.WAIT for s in part),
                        live_first=select("first_route"),
                        live1=select("one"),
                        live10=select("ten"),
                        live200look=select("long"),
                    )
                )
    return table, live


EXPOSURE_PIN = "4e2f25d186323c849aa02a648e3ef128ec1c226637329135ef00fd574371e133"


def exposure(source: Path) -> list[Row]:
    check(digest(ROOT / (OUT + "exposure_REGISTRATION.md")) == EXPOSURE_PIN, "exposure plan")
    net = ref.rates(oxidation=chemistry())
    pairs: dict[tuple[str, str], float | None] = {r.reactants: r.k for r in net if any(p in ROUTES for p in r.products)}
    pairs["N", "OH"] = 1.8e-10 * 2000 ** (-0.2)
    pairs["N", "O"] = None
    cols = {s for k in pairs for s in k}
    total: dict[int, Counter[tuple[str, str]]] = {p: Counter() for p in POINTS}
    for d in range(4):
        folder = source / f"law25_{d}"
        trace = mp.read(folder / "links.jsonl", SP)
        series = read(folder / "census.tsv")
        index = 0
        for i, t in enumerate(trace.t):
            next_t = trace.t[i + 1] if i + 1 < len(trace.t) else mp.END + 1
            y = populations(SP, trace.g[i])
            while index < len(series) and int(series[index]["tick"]) < next_t:
                r = series[index]
                check(int(r["tick"]) >= t and all(y[s] == int(r[s]) for s in cols), "exposure census")
                index += 1
            for p in POINTS:
                width = min(p, next_t) - t
                if width > 0:
                    for a, b in pairs:
                        total[p][a, b] += width * y[a] * y[b]
        check(index == 193, "exposure coverage")
        del trace
    rows: list[Row] = []
    for p, data in total.items():
        for pair, k in pairs.items():
            e = data[pair] * mp.DT * 1e9 / 18**3
            name = "+".join(pair)
            rows.append(
                dict(
                    tick=p,
                    route="CO+O(+M)" if name == "CO+O" else name,
                    pair_phases=data[pair],
                    exposure_s_cm3=e,
                    k=k if k is not None else "NA",
                    k_exposure=k * e if k is not None else "NA",
                )
            )
    return rows


def lineage(source: Path, out: Path) -> list[Row]:
    """Lossless join on draw, full site key and phase. No reassignment of routes."""
    geo = [r for d in range(4) for r in read(out / f"{OUT}geometry{d}.tsv")]
    states = {(r["draw"], r["ids"], r["stage"], r["episode"], r["tick"]): r for r in geo}
    check(len(states) == len(geo), "duplicate observation")
    events = read(out / f"{OUT}events.tsv")
    components: dict[tuple[str, str, str], str] = {}
    approach: dict[tuple[str, str, str], str] = {}
    for draw_id in range(4):
        folder = source / f"law25_{draw_id}"
        receipts = read(ROOT / (SRC + "receipts.tsv"), RECEIPTS)
        (receipt,) = (r for r in receipts if r["law"] == "25" and int(r["draw"]) == draw_id)
        authenticate(source, receipt, draw_id)
        tr = mp.read(folder / "links.jsonl", SP)
        for obs in geo:
            if int(obs["draw"]) == draw_id and obs["stage"] == "cross":
                ids = tuple(int(a[1:]) for a in obs["ids"].split(","))
                g = tr.g[tr.at(int(obs["cross_tick"]))]
                loc = obs["draw"], obs["ids"], obs["episode"]
                components[loc] = before(SP, g, ids)
                pair = reactants(SP, g, ids)
                approach[loc] = pair.route if pair and pair.oxygen == int(obs["incident"]) else "other"
        del tr
    counts = Counter((r["draw"], r["ids"]) for r in events)
    rows: list[Row] = []
    for event in events:
        if event["tick"] != event["first"]:
            continue
        d, key, first = event["draw"], event["ids"], event["tick"]
        entry = states[d, key, "entry", first, first]
        tick = entry["cross_tick"]
        cross = states[d, key, "cross", first, tick] if tick != "-1" else {}
        check(event["route"] == entry["route"], "origin mismatch")
        history = [e for e in events if (e["draw"], e["ids"]) == (d, key)]
        votes: Row = {}
        for p in POINTS:
            live = [e for e in history if int(e["tick"]) <= p < int(e["exit_excl"])]
            check(len(live) <= 1, "overlapping spells")
            if live:
                obs = states[d, key, "vote", live[0]["episode"], str(p)]
                check(live[0]["route"] == obs["route"], "vote mismatch")
            votes[f"at_{p}"] = live[0]["route"] if live else "-"
        rows.append(
            dict(
                draw=d,
                product=event["product"],
                ids=key,
                first=first,
                fs=event["fs"],
                route=entry["route"],
                local=event["local"],
                prior=event["prior"],
                mark=entry["mark"],
                cross_tick=tick,
                incident=entry["incident"],
                approach_components=components.get((d, key, first), "NA"),
                approach_route=approach.get((d, key, first), "NA"),
                donor_bonds=cross.get("donor_bonds", "NA"),
                cross_H=cross.get("H", "NA"),
                cross_OH_A=cross.get("to_H_A", "NA"),
                cross_inner=cross.get("intact", "NA"),
                entry_H=entry["H"],
                entry_OH_A=entry["to_H_A"],
                entries=counts[d, key],
                episodes=sum(e["episode"] == e["tick"] for e in history),
                **votes,
            )
        )
    check(len(rows) == len(counts), "missing first identity")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("boxes", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--join", action="store_true", help="join completed geometry observations by identity")
    args = parser.parse_args()
    check(digest(ROOT / (OUT + "REGISTRATION.md")) == PIN, "registration")
    if args.join:
        save(args.out, "lineage", lineage(args.boxes, args.out))
        return
    events, audit = replay(args.boxes)
    means, refs = reference()
    counts, live = compare(events, means)
    args.out.mkdir(exist_ok=True, parents=True)
    save(args.out, "exposure", exposure(args.boxes))
    save(args.out, "replay", audit)
    save(args.out, "reference", refs)
    save(args.out, "routes", counts)
    save(args.out, "occupants", live)
    save(args.out, "episodes", [s.row(SP) for s in events if s.tick == s.episode])
    save(args.out, "events", [s.row(SP) for s in events])


if __name__ == "__main__":
    main()
