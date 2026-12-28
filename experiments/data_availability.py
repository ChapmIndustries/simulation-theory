"""MC preregistered experiment. From root run python -m experiments.data_availability."""

from __future__ import annotations

import argparse
import json
import platform
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import median
from time import process_time_ns as cpu

from simtheory import em_ledger, replica_core, spot_trials
from simtheory import em_spot as spot
from simtheory.ledger import u32

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-28_data_availability_REGISTRATION.md"
PIN = "965b9bf045703e12daa284d5d4224565b662fb6a1daf08e2b0f3e7068a4d9b3c"
T, K, Q = 2048, 16, 8
SIDES = (64, 128, 256, 512, 1024)
FORECAST = {256: (16_000_000, 140_000, 165_000_000),
            512: (65_000_000, 155_000, 740_000_000),
            1024: (260_000_000, 170_000, 3_300_000_000)}
require = replica_core.require


def emit(**data):
    print(json.dumps(data, sort_keys=True, separators=(",", ":")), flush=True)


def check_plan():
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "MC plan mismatch")


def nonce(kind, s, d, j):
    return sha256(f"MC1/{kind}/{s}/{d}/{j}".encode("ascii")).digest()


def interval(n, p):
    """First CDF crossings at 1/840 and 839/840. Common denominator b**n."""
    require(0 <= p <= 1 and n > 0, "invalid binomial parameters")
    if p == 1:
        return n, n
    a, b = p.numerator, p.denominator
    denominator, term = b**n, (b - a)**n
    cumulative = 0
    low = None
    for i in range(n + 1):
        cumulative += term
        if low is None and cumulative * 840 >= denominator:
            low = i
        if cumulative * 840 >= 839 * denominator:
            return low, i
        term = term * (n - i) * a // ((i + 1) * (b - a))
    raise AssertionError("incomplete CDF")


def forecast():
    rows = {}
    for kind, sides, ds, k in (("owner", SIDES, (256, 64, 16), K), ("hide", SIDES[2:], (64, 8), Q)):
        for s in sides:
            n = s * s if kind == "owner" else s * s // 64
            for d in ds:
                p = spot_trials.probability(n, n // d, k)
                lo, hi = interval(T, p)
                row = dict(s=s, d=d, population=n, m=n // d, draws=k, p=str(p),
                           probability=float(p), lo=lo, hi=hi)
                rows[kind, s, d] = row
                emit(kind="forecast", arm=kind, **row)
    return rows


def score(kind, row, wire, attempt, bad):
    trace = sha256()
    hits = 0
    largest = -1
    require(len(bad) == row["m"], "wrong number of faults")
    for j in range(T):
        seed = nonce(kind, row["s"], row["d"], j)
        indices, hit = attempt(seed)
        require(hit == (not bad.isdisjoint(indices)), f"intersection mismatch {j}")
        require(len(indices) == row["draws"] and tuple(sorted(set(indices))) == indices
                and indices[0] >= 0 and indices[-1] < row["population"], "wrong draw")
        hits += hit
        largest = max(largest, indices[-1])
        trace.update(seed + b"".join(map(u32, indices)) + bytes([hit]))
    wide = kind == "owner" and row["s"] > 256
    ok = row["lo"] <= hits <= row["hi"] and (not wide or largest > 65535)
    emit(kind=kind, wire=wire.hex(), hits=hits, trials=T, rate=hits/T, highest=largest,
         sha=trace.hexdigest(), passed=ok, **row)
    return ok


def fixture(s):
    chain = replica_core.start("em", s)
    initial = chain.world
    before = spot.Tree(initial)
    parent = spot.genesis(before)
    chain.advance()
    return initial, before, parent, chain.world


def owner_case(row, initial, before, parent, clean):
    s = row["s"]
    bad = {(97 + 66027*j) % (s*s) for j in range(row["m"])}
    fork = clean.copy()
    for i in bad:
        fork.bz[i//s][i % s] ^= 1
    em_ledger.audit_transition(initial, fork)
    after = spot.Tree(fork)
    child = spot.successor(parent, after)

    def trial(seed):
        indices = spot.sample(child, K, seed)
        proof = spot.openings(before, after, indices)
        return indices, not spot.verify(parent, child, indices, proof)

    return score("owner", row, child.encode(), trial, bad)


def owners(s, rows):
    data = fixture(s)
    emit(kind="single", s=s, probability=str(Fraction(K, s*s)))
    return all([owner_case(rows["owner", s, d], *data) for d in (256, 64, 16)])


def hiding(s, rows):
    from simtheory import data_availability as da

    _, _, parent, clean = fixture(s)
    child = spot.successor(parent, spot.Tree(clean))
    image = replica_core.snapshot(clean)
    pub = da.Publication(child, image[32:])
    offer = da.decode(parent, pub.offer.encode())
    m = offer.count
    bulk = da.bulk_query(offer)
    recovered = da.pin(offer, pub.bulk(bulk, frozenset(range(m))))
    require(recovered == image, "backup recovery failed")
    emit(kind="recovery", s=s, lost=m, snapshot=sha256(recovered).hexdigest())

    def case(d):
        bad = {(13 + 37*j) % m for j in range(m//d)}
        missing = frozenset(bad | {m+i for i in bad})
        wire = pub.bulk(bulk, missing)
        require(wire == b"", "incomplete bulk accepted by server")
        try:
            da.pin(offer, wire)
        except ValueError:
            pass
        else:
            raise AssertionError("unavailable snapshot pinned")

        def trial(seed):
            req = da.query(offer, Q, seed)
            indices = da.sample(offer, req)
            response = pub.light(req, missing)
            require(bool(response) == bad.isdisjoint(indices), "unexpected service outcome")
            return indices, not da.check(offer, req, response)

        return score("hide", rows["hide", s, d], offer.encode(), trial, bad)

    return all([case(d) for d in (64, 8)])


def expected_sizes(s):
    size = 40*s*s
    m = s*s//64
    h = (2*m).bit_length() - 1
    return [36 + 8*(1 + 2560 + 32*h), 72, size, 36, 2*size, 32*(4*m-1), size+32]


def cost(s):
    from simtheory import data_availability as da
    from simtheory import sampled_challenge as lc

    _, before, parent, clean = fixture(s)
    after = spot.Tree(clean)
    child = spot.successor(parent, after)
    header = child.encode()
    truth = replica_core.snapshot(clean)
    obs = {k: [] for k in ("publish", "pin", "light", "base", "bulk_service",
                           "light_service", "sizes", "base_wire")}
    for repeat in range(5):
        t = cpu()
        pub = da.Publication(child, replica_core.snapshot(clean)[32:])
        wire = pub.offer.encode()
        obs["publish"].append(cpu()-t)
        offer = da.decode(parent, wire)
        t = cpu()
        request = da.bulk_query(offer)
        mid = cpu()
        payload = pub.bulk(request)
        end = cpu()
        pinned = da.pin(offer, payload)
        obs["pin"].append(cpu()-end + mid-t)
        obs["bulk_service"].append(end-mid)
        require(pinned == truth and offer.child == child, "custody mismatch")
        tree_bytes = sum(len(level) for level in pub.layers)*32
        for j in range(5*repeat, 5*repeat+5):
            seed = nonce("light", s, 1, j)
            t = cpu()
            view = da.decode(parent, wire)
            query = da.query(view, Q, seed)
            mid = cpu()
            response = pub.light(query)
            end = cpu()
            ok = da.check(view, query, response)
            obs["light"].append(cpu()-end + mid-t)
            obs["light_service"].append(end-mid)
            require(ok, "light failed")
            seed = nonce("base", s, 1, j)
            t = cpu()
            tip = spot.decode(parent, header)
            picks = spot.sample(tip, K, seed)
            standard = lc.REQUEST.pack(b"LCQ1", K, seed)
            dt = cpu()-t
            proof = lc.serve(before, after, tip, standard)
            t = cpu()
            ok = spot.verify(parent, tip, picks, proof)
            obs["base"].append(cpu()-t + dt)
            require(ok, "baseline failed")
            obs["base_wire"].append([len(header)+len(proof), len(standard)])
            obs["sizes"].append([len(wire)-len(header)+len(response), len(query),
                                 len(payload), len(request), len(pub.coded), tree_bytes, len(pinned)])
        del pub, pinned, payload
    medians = [median(obs[k]) for k in ("publish", "light", "pin")]
    gates = [2*f <= 5*v and 2*v <= 5*f for f, v in zip(FORECAST[s], medians, strict=True)]
    size_ok = obs["sizes"] == [expected_sizes(s)]*25
    ratio = median(x/y for x, y in zip(obs["light"], obs["base"], strict=True))
    passed = all(gates) and size_ok
    emit(kind="cost", s=s, wire=wire.hex(), medians_ns=medians, forecast_ns=FORECAST[s],
         cpu_ok=gates, sizes_ok=size_ok, paired_fraction=ratio, passed=passed, **obs)
    return passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("forecast", "owner", "hide", "cost", "all"))
    parser.add_argument("--side", type=int, choices=SIDES)
    args = parser.parse_args()
    check_plan()
    emit(kind="plan", sha=PIN, python=platform.python_version(), host=platform.platform(), phase=args.phase)
    rows = forecast()
    if args.phase == "forecast":
        return
    decisions = []
    for name, sides in (("owner", SIDES), ("hide", SIDES[2:]), ("cost", SIDES[2:])):
        if args.phase not in (name, "all"):
            continue
        for s in sides:
            if args.side is None or s == args.side:
                if name == "owner":
                    decisions.append(owners(s, rows))
                elif name == "hide":
                    decisions.append(hiding(s, rows))
                else:
                    decisions.append(cost(s))
    require(decisions and all(decisions), "missing cases or failed MC gate")


if __name__ == "__main__":
    main()
