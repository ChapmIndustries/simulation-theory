"""Finite conditional LC trials on fixed, recommitted EM forks."""

from __future__ import annotations

from fractions import Fraction
from hashlib import sha256
from math import comb
from time import process_time_ns as cpu

from simtheory import em_spot as spot
from simtheory import replica_core as rr
from simtheory import sampled_challenge as lc
from simtheory import spot_trials
from simtheory.challenge_wire import emit, unframe

W, K, COUNT = 3, 16, 512
SIDES = (64, 256)
ARMS = ((0, False), (1, False), (2, False), (1, True))
require = rr.require


def digest(side, row, j, kind):
    return sha256(f"LC-b/{side}/{row}/{j}/{kind}".encode("ascii")).digest()


def survival(n, m, k, h, p, width):
    return Fraction(comb(n - m, k), comb(n, k)) * (1 - p) ** (h * width)


def interval(count, probability):
    """Two exact CDF crossings with denominator 720. No float tails."""
    if probability == 1:
        return count, count
    a, b = probability.numerator, probability.denominator - probability.numerator
    total = (a + b) ** count
    term = b ** count
    cumulative = 0
    low = None
    for d in range(count + 1):
        cumulative += term
        if low is None and 720 * cumulative >= total:
            low = d
        if 720 * cumulative >= 719 * total:
            return low, d
        term = term * (count - d) * a // ((d + 1) * b)
    raise AssertionError("incomplete distribution")


def submit(session, before, after, child):
    request = session.begin(unframe(rr.frame(child.encode())))
    proof = lc.serve(before, after, child, unframe(rr.frame(request)))
    return session.answer(unframe(rr.frame(proof)))


def watcher(side, child, frame):
    # Start on an independent local state. Neither the error set nor a producer
    # tree is supplied. Only compressed snapshot data and a header cross over.
    local = rr.start("em", side).world
    anchor = rr.snapshot(local)
    full = lc.FullCheckpoint(local)
    t = cpu()
    data = unframe(frame)
    header = data[:spot.HEADER.size]
    raw = rr.restore(anchor, data[spot.HEADER.size:], len(anchor))
    wire = full.dispute(header, raw)
    duration = cpu() - t
    if wire is None:
        raise ValueError("watcher missed the fork")
    t = cpu()
    checked = lc.check_fraud(full.tip, child, wire)
    check = cpu() - t
    require(checked, "invalid local dispute")
    return rr.frame(wire), duration, check


def control(gate, old, fork, bad, child, good, clean, block, nonce, evidence):
    session = lc.Window(gate, W, K, draw=lambda size: nonce)
    require(submit(session, old, bad, child) and session.close() == "waiting", "control miss")
    descendant = spot.Tree(fork.step(), bad)
    grandchild = spot.successor(child, descendant)
    require(submit(session, bad, descendant, grandchild) and session.close() == "waiting",
            "descendant admission")
    require(session.canonical is gate and session.head == grandchild, "early promotion")
    require(session.post(unframe(evidence)) == 2 and not session.pending, "suffix rollback")
    require(session.close() == "waiting" and session.head == gate.tip, "post-rollback state")
    require(submit(session, old, good, clean), "clean readmission")
    require(session.post(unframe(evidence)) == 0 and session.head == clean, "stale proof")
    for _ in range(W - 1):
        require(session.close() == "waiting" and session.canonical is gate, "early recovery")
    require(session.close() == "finalized" and not session.pending and session.head == clean
            and session.canonical.flat == block, "failed recovery")


def trial(gate, old, bad, child, nonce, missed, proofs, bits, h, reliable):
    session = lc.Window(gate, W, K, draw=lambda size: nonce)
    admitted = submit(session, old, bad, child)
    require(admitted == missed and session.canonical is gate, "wrong sample or early promotion")
    if not admitted:
        require(not session.pending and session.head == gate.tip, "sample rejection failed")
        return 0  # detected by sampling
    require(len(session.pending) == 1 and session.head == child, "missing pending entry")
    delivered = [False] * h
    first = W + 1
    for tick in range(1, W + 1):
        for i in range(h):
            arrives = tick == W if reliable else bool(bits[i] & (1 << (tick - 1)))
            if arrives and not delivered[i]:
                delivered[i] = True
                removed = session.post(unframe(proofs[i]))
                require(removed == int(first > W), "wrong proof disposition")
                first = min(tick, first)
        status = session.close()
        expected = "rejected" if tick == W and first > W else "waiting"
        require(status == expected and session.canonical is gate, "invalid finality")
    require(not session.pending and session.head == gate.tip, "fork residue")
    return first  # 1..W is a proof, W+1 survived to full replay


def case(side, row, m, producer, block, old, good, image, gate):
    n = side * side
    fork, errors = spot_trials.corrupt(producer.world, row, m)
    bad = spot.Tree(fork, good)
    child = spot.successor(gate.tip, bad)
    require(len(errors) == m and {i for i, (a, b) in enumerate(
        zip(good.owners, bad.owners, strict=True)) if a != b} == errors, "injection mismatch")
    require(fork.gauss_residuals() == producer.world.gauss_residuals()
            and fork.token_totals() == producer.world.token_totals(), "trivial invariant fault")
    packet = rr.frame(child.encode() + rr.delta(image, rr.snapshot(fork)))
    watchers = [watcher(side, child, packet) for _ in range(2)]
    proofs = [w[0] for w in watchers]
    require(proofs[0] == proofs[1], "watchers disagree")
    i = lc.FRAUD.unpack_from(unframe(proofs[0]))[3]
    require(i == min(errors), "wrong first bad owner")
    counts = [[0] * (W + 2) for _ in ARMS]
    transcript = sha256(child.encode() + proofs[0])
    first_miss = None
    for j in range(COUNT):
        nonce = digest(side, row, j, "sample")
        bits = [digest(side, row, j, kind)[0] for kind in ("w0", "w1")]
        missed = errors.isdisjoint(spot.sample(child, K, nonce))
        if missed and first_miss is None:
            first_miss = j
        for arm, (h, reliable) in enumerate(ARMS):
            when = trial(gate, old, bad, child, nonce, missed, proofs, bits, h, reliable)
            # Independently predict the first delivery from the joint bit mask.
            mask = (bits[0] if h else 0) | (bits[1] if h == 2 else 0)
            mask = 4 if reliable else mask & 7
            predicted = (mask & -mask).bit_length() if mask else W + 1
            require(when == (predicted if missed else 0), "prediction mismatch")
            counts[arm][when] += 1
            transcript.update(nonce + bytes([*bits, arm, when]))
    require(first_miss is not None, "missing control")
    clean = spot.successor(gate.tip, good)
    control(gate, old, fork, bad, child, good, clean, block,
            digest(side, row, first_miss, "sample"), proofs[0])
    arms: list[dict[str, object]] = []
    for (h, reliable), hist in zip(ARMS, counts, strict=True):
        require(sum(hist) == COUNT and hist[0] == counts[0][0], "unpaired counts")
        p = Fraction(1) if reliable else Fraction(1, 2)
        prob = survival(n, m, K, h, p, W)
        low, high = interval(COUNT, prob)
        arms.append(dict(h=h, reliable=reliable, probability=float(prob), low=low, high=high,
                         hist=hist, ok=low <= hist[-1] <= high))
    emit(side=side, m=m, root=child.root.hex(), owner=i, watcher_fwd=len(packet),
         proof_frame=len(proofs[0]), watcher_ns=[w[1] for w in watchers],
         check_ns=[w[2] for w in watchers], control=first_miss, canonical_bad=0,
         digest=transcript.hexdigest(), arms=arms)
    return all(a["ok"] for a in arms)


def detect():
    results: list[bool] = []
    for side in SIDES:
        producer = rr.start("em", side)
        image = rr.snapshot(producer.world)
        old = spot.Tree(producer.world)
        gate = lc.FullCheckpoint(rr.start("em", side).world)
        require(spot.genesis(old) == gate.tip, "wrong parent")
        block = producer.advance()
        good = spot.Tree(producer.world, old)
        for row, m in enumerate((1, 16, side * side // 16)):
            results.append(case(side, row, m, producer, block, old, good, image, gate))
    return all(results)
