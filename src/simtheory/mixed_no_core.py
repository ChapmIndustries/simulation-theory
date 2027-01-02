"""Shared RM-36f/g NO launch sampling, spell attribution and accounting."""

from __future__ import annotations

import math
import random
from collections import Counter
from dataclasses import replace
from typing import Any

from simtheory import mixed_box_core as box, mixed_sources_core as src
from simtheory import mixed_paths as mp, qct
from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import DT_FS, activated_oxidation as ao, mixed, nitrogen as air

PIN = "ba3c07363e2696b8f31e54a4c7f00c9bec5327ba242f35b9305038da89eb5869"
STEM = "2027-01-01_rm36f_"
RADIUS = 3.6
INCIDENT = (2, 0, 1, 0, 1, 2)
LIMITS = (0.0, 0.0, 0.0, 2.18, 1.47, 0.0)
SIZES = (8192, 2048, 2048, 32768, 81920, 8192)
SUPPLEMENT = "cc9c1de7c399ed501ff1eba1bbe2741d87bdf35cbac7e54de6071bdf9ffb9a66"
NO_DEPTH = float(air.PARAM[4][0])
Q, MASS, KT = b.Q, box.MASS, box.KT
Row = dict[str, Any]
Key = tuple[int, ...]
check = src.check


def freeze() -> None:
    path = src.ROOT / (STEM + "REGISTRATION.md")
    from hashlib import sha256

    check(sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == PIN, "RM-36f registration")
    path = src.ROOT / (STEM + "address_REGISTRATION.md")
    check(sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == SUPPLEMENT, "address supplement")


def survival(x: float) -> float:
    """Gamma(7/2,1) upper tail via recurrence from the Gaussian."""
    if x <= 0:
        return 1.0
    return math.erfc(math.sqrt(x)) + 2 * math.sqrt(x / math.pi) * math.exp(-x) * (1 + 2 * x / 3 + 4 * x * x / 15)


def radial_gap(radius: int) -> float:
    rep, att, _, _ = air.radial(4, radius)
    return (rep - att) / air.F + NO_DEPTH


def mass(limit: float, m: int) -> float:
    """Midpoint quadrature over physical radius on the inner NO branch."""
    base, tail = 0.0, 0.0
    for i in range(m):
        r = 1.5 * (i + 0.5) / m
        gap = radial_gap(round(Q * r))
        w = r * r * math.exp(-gap / KT)
        base += w
        tail += w * survival((limit - gap) / KT)
    return tail / base


def direction(rng: random.Random, r: float) -> tuple[float, float, float]:
    z, phi = rng.uniform(-1, 1), math.tau * rng.random()
    rho = r * math.sqrt(1 - z * z)
    return rho * math.cos(phi), rho * math.sin(phi), r * z


def draw_energy(rng: random.Random, limit: float) -> tuple[b.Vector, float, float, float]:
    # For V>=0, exp(-V/kT) S((L-V)/kT) is maximal at 0 (hazard <= 1).
    # Allow 1 micro-eV for interpolation below the analytic minimum.
    envelope = math.exp(1e-6 / KT) * survival(limit / KT)
    while True:
        u = sub.vector(*(round(c) for c in direction(rng, 1.5 * Q * rng.random() ** (1 / 3))))
        sq = b.dot(u, u)
        if not 0 < 4 * sq < 9 * Q * Q:
            continue
        gap = radial_gap(math.isqrt(sq))
        minimum = max(0.0, (limit - gap) / KT)
        prob = math.exp(-gap / KT) * survival(minimum) / envelope
        check(0 <= prob <= 1, "tail envelope")
        if rng.random() < prob:
            break
    target = (1 - rng.random()) * survival(minimum)
    lo, hi = minimum, 128.0
    check(survival(hi) < target, "quantile range")
    for _ in range(55):
        mid = (lo + hi) / 2
        if survival(mid) > target:
            lo = mid
        else:
            hi = mid
    total = KT * hi
    beam = total * rng.betavariate(2, 1.5)
    return u, gap, beam, total - beam


def mu(s: int) -> float:
    a, z = MASS[s], MASS[1] + MASS[2]
    return a * z / (1024 * (a + z))


def launch(j: int, i: int) -> tuple[ao.FluxFrame, Row]:
    address = 360600000000000000 + j * 100000000 + i
    rng = random.Random(address)
    s = INCIDENT[j]
    sp = (s, 2, 1)
    for a in range(256):
        seed = 512 * (address % 2**54) + 2 * a if j == 5 else 256 * (address % 2**55) + a
        marks = ao.flux_marks(sp, seed, 2000)
        if marks[1] in (2, 4):
            break
    else:
        raise ValueError("mark address")
    impact = RADIUS * math.sqrt(rng.random())
    phi = math.tau * rng.random()
    mid = box.VAC // 2
    atom = (
        mid - round(Q * math.sqrt(RADIUS**2 - impact**2)),
        mid + round(Q * impact * math.cos(phi)),
        mid + round(Q * impact * math.sin(phi)),
    )
    u, gap, ev, internal = draw_energy(rng, LIMITS[j])
    n, o = MASS[2], MASS[1]
    oxygen = sub.vector(*(mid - b.nearest(n * v, n + o) for v in u))
    nitrogen = box.add(oxygen, u)
    unit = 16 * Q * DT_FS
    p = math.sqrt(2 * ev * mu(s) / qct.AMU)
    p0 = (round(1024 * unit * p), 0, 0)
    relative = direction(rng, math.sqrt(2 * internal * (n * o / (1024 * (n + o))) / qct.AMU))
    p1 = sub.vector(*(round(unit * 1024 * (v - (p * n / (n + o) if k == 0 else 0))) for k, v in enumerate(relative)))
    p2 = sub.vector(*(-v - w for v, w in zip(p0, p1, strict=True)))
    f = ao.FluxFrame(box.VAC, sp, (atom, nitrogen, oxygen), (p0, p1, p2), seed=seed)
    ev0 = f.forces()
    check(f.momentum() == b.ZERO and ev0.bonds == ((1, 2),), "launch")
    check(not any(i0 == 0 for i0, _ in mixed.neighbours(f.box, f.x)), "cross force")
    f = replace(f, p=b.plus(f.p, ev0.kick, -1))
    A = gap + internal + ev
    error = box.energy(f, ev0) / box.DEN + NO_DEPTH - A
    check(A >= LIMITS[j] - 1e-12 and abs(error) < 0.01, "incident energy")
    return f, dict(
        stream=j,
        i=i,
        address=address,
        seed=seed,
        X=mp.SYMBOLS[s],
        projectile=marks[0],
        mark=marks[1],
        b_A=impact,
        E=ev,
        K=internal,
        V=gap,
        A=A,
        offset=error,
        start=f.root(),
    )


FORWARD = ("N+OH", "N+O2", "N+O", "O+N2", "swap-in", "other-in")
REVERSE = {"O+N2": "N+NO", "N+OH": "H+NO", "N+O2": "O+NO"}
LOSSES = ("N+NO", "H+NO", "O+NO", "free", "swap-out", "other-out", "censored", "unresolved")


def partition(g: mp.Graph, key: Key) -> tuple[Key, ...]:
    return tuple(sorted({src.group(g, k) for k in key}))


def replacement(sp: Key, groups: tuple[Key, ...], key: Key) -> bool:
    return any(len(c) == 2 and set(c) != set(key) and {sp[z] for z in c} == {1, 2} for c in groups)


def spans_for(trace: mp.Trace, start: int, stop: int, key: Key, residence: int = 5) -> list[tuple[int, int, mp.Graph]]:
    """All fixed partitions lasting the requested time in [start,stop)."""
    if stop <= start:
        return []
    i = trace.at(start)
    out: list[tuple[int, int, mp.Graph]] = []
    need = math.ceil(residence / mp.DT)
    while start < stop:
        g = trace.g[i]
        groups = partition(g, key)
        i += 1
        while i < len(trace.t) and trace.t[i] < stop and partition(trace.g[i], key) == groups:
            i += 1
        end = min(stop, trace.t[i]) if i < len(trace.t) else stop
        if end - start >= need:
            out.append((start, end, g))
        start = end
    return out


def histories(
    trace: mp.Trace, start: int, stop: int, key: Key, residence: int = 5
) -> list[tuple[int, int, str, int, str]]:
    out: list[tuple[int, int, str, int, str]] = []
    for a, end, g in spans_for(trace, start, stop, key, residence):
        pair = src.reactants(trace.sp, g, key)
        if pair:
            label = REVERSE[pair.route]
        elif all(not g[k] for k in key):
            label = "free"
        elif replacement(trace.sp, partition(g, key), key):
            label = "swap-out"
        else:
            label = "other-out"
        out.append((a, end, label, pair.rest[0] if pair else -1, src.before(trace.sp, g, key)))
    return out


def outcome(trace: mp.Trace, e: src.Spell, next_tick: int, residence: int = 5) -> Row:
    key, t = e.key, e.exit
    info: Row = dict(
        match="live",
        after="-",
        until=-1,
        begin=-1,
        last_excl=-1,
        incoming=-1,
        free_before=-1,
        outside=-1,
        strict_out=0,
        qualifying="-",
    )
    if t > mp.END:
        return info
    stop = min(t + mp.LOOK, next_tick, mp.END)
    info.update(after=src.before(trace.sp, trace.g[trace.at(t)], key), until=stop)
    spans = histories(trace, t, stop, key, residence)
    if not spans:
        info["match"] = "censored" if stop == mp.END and stop < t + mp.LOOK else "unresolved"
        return info
    # Prefer named binary channels. Then explicit free pairs, then swaps.
    rank = {"free": 1, "swap-out": 2, "other-out": 3}
    first, last, label, third, _ = min(spans, key=lambda r: rank.get(r[2], 0))
    info.update(
        match=label,
        begin=first,
        last_excl=last,
        incoming=third,
        qualifying=";".join(f"{a}-{z}/{r}/{s}" for a, z, r, _, s in spans),
    )
    if third >= 0:
        ids = {*key, third}
        free = not trace.g[trace.at(t - 1)][third]
        outside = any(v not in ids for g in trace.g[trace.at(t) : trace.at(first)] for u in ids for v in g[u])
        info.update(free_before=int(free), outside=int(outside), strict_out=int(free and not outside))
    return info


def events(trace: mp.Trace, d: int, marks: Key, *, compare_prior: bool = True) -> list[Row]:
    spells = [s for s in src.spells(trace, d) if s.product == "NO"]
    if compare_prior and d < 4:
        prior = [
            r for r in src.read(src.ROOT / (src.OUT + "events.tsv")) if r["product"] == "NO" and int(r["draw"]) == d
        ]
        check([{k: str(v) for k, v in e.row(trace.sp).items()} for e in spells] == prior, "old NO spells")
    following: dict[Key, src.Spell] = {}
    rows: list[Row] = []
    for e in reversed(spells):
        nxt = following.get(e.key)
        following[e.key] = e
        next_tick = nxt.tick if nxt else mp.END + 1
        info = outcome(trace, e, next_tick)
        loss = "gap" if nxt and e.episode == nxt.episode else info["match"]
        row = e.row(trace.sp)
        # Law 30 adds a triplet flag above the three N+O2 label bits.
        marks_n = marks[e.key[0]] & 7
        check(marks_n in (2, 4), "closed N made NO")
        row.update(
            N_mark=marks_n,
            entry="new" if e.tick == e.episode else "return",
            next_tick=next_tick,
            exit_kind=loss,
            **info,
        )
        for fs in (1, 10):
            row[f"match{fs}"] = outcome(trace, e, next_tick, fs)["match"]
        rows.append(row)
    rows.reverse()
    labels: dict[tuple[str, int], str] = {}
    for r in rows:
        ident = r["ids"], r["episode"]
        if r["entry"] == "new":
            label = r["route"]
            if label == "other":
                label = "N+O" if r["free_N_O"] else "other-in"
                n, o = (int(v[1:]) for v in r["ids"].split(","))
                prior_spans = histories(trace, max(0, r["tick"] - mp.LOOK), r["tick"], (n, o))
                if label == "other-in" and any(p[2] == "swap-out" for p in prior_spans):
                    label = "swap-in"
            labels[ident] = label
        r["source"] = labels[ident]
    return rows


def accounting(rows: list[Row], t: int) -> Counter[str]:
    """Gross starts/ends, temporary gaps and graph occupancy at one snapshot."""
    result: Counter[str] = Counter()
    for e in rows:
        if e["tick"] > t:
            continue
        result["entries"] += 1
        result["raw_" + e["source"]] += 1
        result["first_" + e["source"]] += int(e["first"] == e["tick"])
        if e["entry"] == "new":
            result[e["source"]] += 1
            result["strict_" + e["source"]] += e["strict"]
        else:
            result["returns"] += 1
        if e["exit_excl"] <= t:
            result["exits"] += 1
            result[e["exit_kind"]] += 1
            result["strict_" + e["exit_kind"]] += e["strict_out"]
        else:
            result["live_" + e["source"]] += 1
            result["live"] += 1
    result["in_gap"] = result["gap"] - result["returns"]
    check(result["in_gap"] >= 0, "unmatched return")
    net = sum(result[k] for k in FORWARD) - sum(result[k] for k in LOSSES) - result["in_gap"]
    check(net == result["live"] == result["entries"] - result["exits"], "NO conservation")
    return result
