"""LC registered process-CPU sweep and entry point for the challenge runner."""

from __future__ import annotations

import io
import json
import platform
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean, median
from time import process_time_ns as cpu

from simtheory import em_spot as spot
from simtheory import sampled_challenge as lc

from . import replica_runner as rr

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-28_sampled_challenge_REGISTRATION.md"
PIN = "3a568769e05bb616eefbf07e0526f0147d81e4556bfbe7404442502116f44db4"
K = (8, 16, 32, 64)
FORECAST = {
    256: (".0022", ".0042", ".0079", ".0150"),
    512: (".00062", ".00118", ".00222", ".00422"),
    1024: (".000172", ".000328", ".000617", ".001172"),
}


def check_plan() -> None:
    rr.require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "LC registration changed")


def emit(**fields) -> None:
    print(json.dumps(fields, sort_keys=True, separators=(",", ":")), flush=True)


def unframe(raw: bytes) -> bytes:
    stream = io.BytesIO(raw)
    data = rr.receive(stream)
    rr.require(not stream.read(1), "extra frame")
    return data


def decision(checkpoint, before, after, child, k):
    session = lc.Window(checkpoint, 3, k)
    header = rr.frame(child.encode())
    start = cpu()
    challenge = rr.frame(session.begin(unframe(header)))
    t1 = cpu() - start
    start = cpu()
    proof = rr.frame(lc.serve(before, after, child, unframe(challenge)))
    service = cpu() - start
    start = cpu()
    ok = session.answer(unframe(proof))
    reply = rr.frame((b"P" if ok else b"R") + session.head.hash())
    t2 = cpu() - start
    rr.require(ok and unframe(reply) == b"P" + child.hash(), "bad sample receipt")
    rr.require(session.canonical is checkpoint and len(session.pending) == 1, "early finality")
    nonce = lc.REQUEST.unpack(unframe(challenge))[2]
    high = max(spot.sample(child, k, nonce))
    return session, [t1 + t2, service, len(header) + len(proof),
                     len(challenge) + len(reply), high, nonce.hex()]


def score(side, rows):
    rr.require(len(rows) == 5 and all(len(row["draws"][k]) == 5 for row in rows for k in K),
               "incomplete cost series")
    result = []
    for k, forecast in zip(K, FORECAST[side], strict=True):
        point = Fraction(forecast)
        draws = [d for row in rows for d in row["draws"][k]]
        paired = [Fraction(median(d[0] for d in row["draws"][k]), row["full"]) for row in rows]
        r = median(paired)
        result.append(dict(k=k, forecast=forecast, ratio=float(r), gain=float(1 / r),
                           band=point / 2 <= r <= point * 2, gain_ok=r <= Fraction(1, 20),
                           reach=side <= 256 or max(d[4] for d in draws) > 65535,
                           sample=median(d[0] for d in draws), serve=median(d[1] for d in draws),
                           forward=mean(d[2] for d in draws), reverse=mean(d[3] for d in draws)))
    return result


def cost(side):
    producer = rr.start("em", side)
    replica = rr.Replica("em", side)
    gate = lc.FullCheckpoint(rr.start("em", side).world)
    image = rr.snapshot(producer.world)
    old = spot.Tree(producer.world)
    rr.require(spot.genesis(old) == gate.tip and gate.flat == replica.tip, "genesis disagreement")
    rows = []
    for h in range(1, 6):
        start = cpu()
        block = producer.advance()
        advance = cpu() - start
        start = cpu()
        updated = rr.snapshot(producer.world)
        patch = rr.delta(image, updated)
        full_frame = rr.frame(b"B" + block.encode() + patch)
        prep = cpu() - start
        image = updated

        start = cpu()
        new = spot.Tree(producer.world, old)
        increment = cpu() - start
        start = cpu()
        rebuild = spot.Tree(producer.world)
        fresh = cpu() - start
        rr.require(new.root == rebuild.root and new.levels == rebuild.levels
                   and new.owners == rebuild.owners, "tree disagreement")
        del rebuild
        child = spot.successor(gate.tip, new)
        # A watcher with a local parent image needs the header and compressed
        # snapshot delta. Measure actual framing, independently of the flat arm.
        watcher = rr.frame(child.encode() + patch)
        start = cpu()
        response = rr.frame(replica.decide(unframe(full_frame)))
        full = cpu() - start
        rr.require(unframe(response) == rr.receipt(block) and replica.tip == block
                   and replica.image == updated, "full replica disagreement")

        draws = {k: [] for k in K}
        sessions = []
        for j in range(5):
            shift = (j + h) % len(K)
            for k in K[shift:] + K[:shift]:
                session, data = decision(gate, old, new, child, k)
                sessions.append(session)
                draws[k].append(data)
        for session in sessions:
            rr.require(session.close() == session.close() == "waiting", "premature expiry")
        start = cpu()
        status = sessions[0].close()
        audit = cpu() - start
        rr.require(status == "finalized", "full fallback rejected clean block")
        for session in sessions[1:]:
            rr.require(session.close() == "finalized", "cached replay rejected clean block")
        gate = sessions[0].canonical
        rr.require(gate.tip == child and gate.flat == block
                   and all(s.canonical is gate and not s.pending for s in sessions),
                   "canonical receipt disagreement")
        row = dict(height=h, side=side, advance=advance, prep=prep, fresh=fresh, incremental=increment,
                   changed=new.changed, rehashed=new.rehashed, full=full, audit=audit,
                   full_fwd=len(full_frame), full_rev=len(response), watcher_fwd=len(watcher),
                   flat=block.state_root.hex(), root=child.root.hex(), draws=draws)
        emit(observation=row)
        rows.append(row)
        old = new

    return report(side, rows)


def report(side, rows):
    scores = score(side, rows)
    summary = {key: median(row[key] for row in rows)
               for key in ("advance", "prep", "fresh", "incremental", "full", "audit", "changed", "rehashed")}
    summary.update({key: mean(row[key] for row in rows)
                    for key in ("full_fwd", "full_rev", "watcher_fwd")})
    emit(side=side, cpu_and_bytes=summary, scores=scores)
    return all(r["band"] and r["gain_ok"] and r["reach"] for r in scores)


def run(mode):
    check_plan()
    emit(plan=PIN, mode=mode, python=platform.python_version(), machine=platform.machine(),
         system=platform.system())
    if mode == "detection":
        from .challenge_detection import detect

        passed = detect()
    elif mode == "cost":
        passed = all([cost(side) for side in FORECAST])
    else:
        raise ValueError("unknown LC mode")
    emit(mode=mode, verdict="PASS" if passed else "FAIL")
