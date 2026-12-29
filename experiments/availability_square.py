"""OD registered run. PYTHONPATH=src python3 -m experiments.availability_square"""

import json
import platform
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path
from statistics import median
from struct import Struct
from time import process_time_ns as cpu

from simtheory import data_availability as mc
from simtheory import em_spot as spot
from simtheory import replica_core as rc
from simtheory import square_proofs as od
from simtheory.contracts import availability_square as rs

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-28_availability_square_REGISTRATION.md"
PIN = "7a37599df15bd88e4a005b8849827fa5c700a1c1d3ec6d6e5179e0d917986df5"
# Exact wire bytes, verification and publication caps in ns.
GATES = {64: (30_921, 10_000_000, 500_000_000),
         256: (123_145, 50_000_000, 4_000_000_000),
         1024: (491_849, 250_000_000, 60_000_000_000)}


def emit(**values):
    print(json.dumps(values, sort_keys=True, separators=(",", ":")), flush=True)


def check_plan():
    if sha256(PLAN.read_bytes()).hexdigest() != PIN:
        raise ValueError("OD registration mismatch")


def fixture(s):
    chain = rc.start("em", s)
    parent = spot.genesis(spot.Tree(chain.world))
    chain.advance()
    return parent, spot.successor(parent, spot.Tree(chain.world)), rc.snapshot(chain.world)


def trials(s, legacy, square):
    """Hash nonce || q little-endian u32 draws || u8 hit, in trial order."""
    total = 4096
    k = s // 8
    m, n = k * k, 4 * k * k
    axis = (0, *range(k, 2 * k))
    rectangle = frozenset(i * (2 * k) + j for i in axis for j in axis)
    pair = frozenset((0, m))
    passed = True
    for q in (1, 4, 8, 16, 32, 64):
        p_od = 1 - Fraction(comb(n - (k + 1)**2, q), comb(n, q))
        p_mc = Fraction(q, m)
        order = p_od < p_mc == 1 if (s, q) == (64, 64) else p_od > p_mc
        record = Struct(f"<{q}IB")
        for arm, api, pub, size, missing, hidden, p in (
            ("OD", od, square, n, rectangle, rectangle, p_od),
            ("MC", mc, legacy, m, pair, frozenset((0,)), p_mc),
        ):
            trace = sha256()
            x = 0
            ok = order
            for j in range(total):
                nonce = sha256(f"OD3/{arm}/{s}/{q}/{j}".encode("ascii")).digest()
                request = api.query(pub.offer, q, nonce)
                picks = api.sample(pub.offer, request)
                if (len(picks) != q or tuple(picks) != tuple(sorted(set(picks)))
                        or not 0 <= picks[0] <= picks[-1] < size):
                    raise ValueError(f"invalid draw {arm=} {s=} {q=} {j=}")
                hit = not hidden.isdisjoint(picks)
                x += hit
                trace.update(nonce + record.pack(*picks, hit))
                if j < 8:
                    clean = pub.light(request)
                    erased = pub.light(request, missing)
                    ok &= api.check(pub.offer, request, clean)
                    ok &= api.check(pub.offer, request, erased) == (not hit)
                    if j == 0:
                        reply_bytes = len(clean)
                    ok &= len(clean) == reply_bytes
            ok &= max(0, 3 * abs(x - total * p) - 16)**2 <= 144 * total * p * (1 - p)
            ok &= p != 1 or x == total
            emit(kind="sample", s=s, q=q, arm=arm, p=float(p), x=x, trials=total,
                 request_bytes=len(request), reply_bytes=reply_bytes,
                 wire_bytes=len(request) + reply_bytes, trace=trace.hexdigest(), passed=ok)
            passed &= ok
    return passed


def publications(parent, child, slab):
    s = child.side
    times = {"MC": [], "OD": []}
    first = {}
    same = True
    for j, order in enumerate((("MC", "OD"), ("OD", "MC"), ("MC", "OD"))):
        for arm in order:
            if arm == "MC":
                start = cpu()
                legacy = mc.Publication(child, slab)
                wire = legacy.offer.encode()
                elapsed = cpu() - start
                prior = legacy.offer
            else:
                start = cpu()
                square = od.Publication(prior, slab)
                wire = square.offer.encode()
                elapsed = cpu() - start
            times[arm].append(elapsed)
            same &= first.setdefault(arm, wire) == wire
        if j != 2:
            del square, legacy
    same &= od.decode(parent, first["OD"]).legacy == legacy.offer
    medians = {a: median(v) for a, v in times.items()}
    ok = same and medians["OD"] < GATES[s][2]
    emit(kind="encode", s=s, times_ns=times, median_ns=medians, same=same,
         offer=first["OD"].hex(), slab_sha=sha256(slab).hexdigest(), passed=ok)
    return legacy, square, ok


def evidence(square):
    d = square.offer.d
    s = 4*d
    words = square.views[0]
    last = words[-1]
    damaged = bytes([last[0] ^ 1]) + last[1:]
    bad = od.Publication.commit(square.offer.legacy, (*words[:-1], damaged))
    proofs = [bad.axis_proof(a, d-1) for a in (0, 1)]
    times = [[], []]
    accepted = [True, True]
    for _ in range(7):
        for a, proof in enumerate(proofs):
            start = cpu()
            result = od.verify_axis(bad.offer, proof)
            times[a].append(cpu() - start)
            accepted[a] &= result
    passed = True
    for a, proof in enumerate(proofs):
        other = od.verify_axis(square.offer, proof)
        honest = od.verify_axis(square.offer, square.axis_proof(a, d-1))
        ok = (accepted[a] and not other and not honest and len(proof) == GATES[s][0]
              and median(times[a]) < GATES[s][1])
        emit(kind="proof", s=s, axis=a, size=len(proof), times_ns=times[a],
             median_ns=median(times[a]), sha=sha256(proof).hexdigest(), accepted=accepted[a],
             wrong_offer=other, honest=honest, field_fault=rs.valid(damaged), passed=ok)
        passed &= ok
    return passed


def reconstruction(square, image):
    d = square.offer.d
    h = {0, *range(d//2, d)}
    erased = tuple(None if r in h and c in h else square.views[0][r*d+c]
                   for r in range(d) for c in range(d))
    stalled = False
    try:
        od.pin(square.offer, erased)
    except rs.Stalled:
        stalled = True
    restored = (*erased[:-1], square.views[0][-1])
    start = cpu()
    try:
        pinned = od.pin(square.offer, restored)
    except ValueError as exc:
        emit(kind="pin_error", message=str(exc), s=4*d)
        pinned = b""
    elapsed = cpu() - start
    ok = stalled and pinned == image
    emit(kind="recovery", s=4*d, hidden=erased.count(None), stalled=stalled,
         equal=pinned == image, snapshot_sha=sha256(pinned).hexdigest(), pin_ns=elapsed, passed=ok)
    return ok


def run_size(s):
    parent, child, image = fixture(s)
    legacy, square, ok = publications(parent, child, image[32:])
    ok &= trials(s, legacy, square)
    del legacy
    ok &= evidence(square)
    ok &= reconstruction(square, image)
    return ok


def main():
    check_plan()
    emit(kind="start", plan=PIN, python=platform.python_version(), arch=platform.machine(),
         implementation=platform.python_implementation(), clock="process_time_ns")
    passed = True
    for s in GATES:
        passed &= run_size(s)
    emit(kind="registered", passed=passed)
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(main())
