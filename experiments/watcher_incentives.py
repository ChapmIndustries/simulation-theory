"""NC-B registered simulation, proof-backed cases and k=16 sensitivity study."""

from __future__ import annotations

import argparse
import platform
import random
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

from simtheory import data_availability as da
from simtheory import em_ledger
from simtheory import em_spot as spot
from simtheory import replica_core as rr
from simtheory import sampled_challenge as lc
from simtheory.challenge_wire import emit
from simtheory.contracts import watcher_incentives as w
from simtheory.replica_core import require
from simtheory.watcher_court import Contest

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-28_watcher_incentives_REGISTRATION.md"
PIN = "45f032e164005a75616557bd83de8bec5b9a313ecb94991796fee9af4dd29748"
T, PRIOR, STRESS = 32768, F(1, 16), F(1, 4096)
SIDES, DENOMS = (64, 256, 1024), (256, 64, 16)


def strings(xs):
    return [str(x) for x in xs]


def band(x, p):
    return max(0, 3*abs(x-T*p)-16)**2 <= 144*T*p*(1-p)


def trial(s, d):
    n = s*s
    m = n//d
    u = w.miss(n, m)
    entrants = w.entry(PRIOR, u)
    stress_entry = w.entry(STRESS, u)
    main = [w.value(PRIOR, u, j) for j in range(2)]
    stress = [w.value(STRESS, u, j) for j in range(2)]
    cut = [w.threshold(u, j) for j in range(2)]
    require(all(w.value(cut[j], u, j) == 0 for j in range(2)), "threshold")
    g = w.delivery(sum(entrants))
    exact = [1-u, *(u*g*e/max(1, sum(entrants)) for e in entrants), u*(1-g)]
    require(sum(exact) == 1, "outcome probabilities")
    seed = f"NC/attack/{s}/{d}"
    emit(kind="forecast", s=s, d=d, seed=seed, posterior=str(w.posterior(PRIOR, u)),
         u=str(u), m=m, cut=strings(cut), single=str(1-w.miss(n, 1)),
         producer_attack=str(-w.BOND*u), producer_mean=str(-PRIOR*w.BOND*u),
         early=str(1-exact[3]), stress_early=str(1-u*(1-w.delivery(sum(stress_entry)))),
         entry=entrants, stress_entry=stress_entry)
    rng = random.Random(seed)
    counts = [0]*4
    clean = false_losses = 0
    rewards = [0, 0]
    book = w.Funds()
    for j in range(T):
        picks = rng.sample(range(n), w.K)
        masks = [rng.getrandbits(w.ATTEMPTS) for _ in range(2)]
        order = rng.getrandbits(1)
        if any(i < m for i in picks):
            counts[0] += 1
        else:
            winner = w.first(masks[0]*entrants[0], masks[1]*entrants[1], order)
            if winner is None:
                end = book.mature("rejected")
                counts[3] += 1
            else:
                end = book.proved(winner)
                counts[winner+1] += 1
            require(end.producer == end.locked == 0, "producer escaped")
            for i in (0, 1):
                bounty = end.seats[i]-w.DEPOSIT
                require(bounty == w.REWARD*(winner == i), "wrong bounty")
                rewards[i] += bounty
        # Separate paired clean admissions, first silent and then with a griefer.
        honest = book.mature("finalized")
        griefer = j % 2
        false = book.false(griefer).mature("finalized")
        clean += honest.producer == false.producer == w.BOND and honest.seats == book.seats
        false_losses += false.seats[griefer] == 0 and false.reserve == w.DEPOSIT
    # Equal strata are reweighted: for every T attacks allow 15*T clean offers.
    admissions = 16*T - counts[0]
    net = [F(rewards[i], admissions)-entrants[i]*w.COST for i in (0, 1)]
    gates = [band(x, p) for x, p in zip(counts, exact, strict=True)]
    passed = (min(main) > 0 > max(stress) and entrants == (1, 1) and stress_entry == (0, 0)
              and exact[3] < F(1, 1000) and all(gates) and min(net) > 0 and min(counts[1:3]) > 0
              and sum(counts) == T and clean == false_losses == T)
    emit(kind="trial", s=s, d=d, n=T, counts=counts, clean=clean, false_losses=false_losses,
         exact=strings(exact), payoff=strings(main), stress=strings(stress), net=strings(net),
         bands=gates, observed_producer_attack=str(F(-w.BOND*(T-counts[0]), T)), passed=passed)
    return passed


def real(d):
    chain = rr.start("em", 64)
    genesis = chain.world
    before = spot.Tree(genesis)
    parent = spot.genesis(before)
    chain.advance()
    clean = chain.world
    fork = clean.copy()
    m = 4096//d
    for i in range(m):
        fork.bz[i//64][i % 64] ^= 1
    em_ledger.audit_transition(genesis, fork)
    tree = spot.Tree(fork)
    bad = spot.successor(parent, tree)
    nonces: dict[bool, tuple[int, bytes]] = {}
    for j in range(4096):
        nonce = sha256(f"NC/real/{d}/{j}".encode("ascii")).digest()
        hit = min(spot.sample(bad, w.K, nonce)) < m
        nonces.setdefault(hit, (j, nonce))
        if len(nonces) == 2:
            break
    require(len(nonces) == 2, "no bracket")
    gate, watcher = lc.FullCheckpoint(genesis), lc.FullCheckpoint(genesis)

    def begin(world, after, hit):
        child = spot.successor(parent, after)
        pub = da.Publication.from_state(child, world)
        seed = nonces[hit][1]
        draws = iter((seed, sha256(b"chunks"+seed).digest()))
        court = Contest(gate, pub.offer.encode(), draw=lambda n: next(draws)[:n])
        sample, light, bulk = court.requests
        ok = court.admit(lc.serve(before, after, child, sample), pub.light(light), pub.bulk(bulk))
        require(ok == (not hit), "sample disagreement")
        return court

    caught = begin(fork, tree, True)
    require(caught.status == "unadmitted" and caught.funds is None, "sample booked")
    c = begin(fork, tree, False)
    offer, image = c.claim()
    header = da.decode(watcher.tip, offer).child.encode()
    proof = watcher.dispute(header, image)
    if proof is None or not lc.check_fraud(parent, bad, proof):
        raise ValueError("no proof")
    for _ in range(w.WINDOW-1):
        require(c.close() == "pending", "early close")
    require(c.slot == 6 and c.post(1, proof) == "proved" and c.post(0, proof) == "ignored",
            "deadline dispute")
    require(c.funds == w.Funds(0, 0, (9, 393), 128) and c.canonical is gate, "wrong winner")
    silent = begin(fork, tree, False)
    for _ in range(w.WINDOW):
        silent.close()
    require(silent.status == "rejected" and silent.canonical is gate
            and silent.funds == w.Funds(0, 0, (9, 9), 512), "silent replay")
    valid = begin(clean, spot.Tree(clean), False)
    require(valid.close() == "pending" and valid.post(0, proof) == "false", "false challenge")
    for _ in range(w.WINDOW-1):
        valid.close()
    require(valid.status == "finalized" and valid.canonical.flat == chain.blocks[-1]
            and valid.funds == w.Funds(0, 512, (0, 9), 9), "clean slashed")
    emit(kind="proof", s=64, d=d, hit=nonces[True][0], miss=nonces[False][0],
         child=bad.hash().hex(), witness=sha256(proof).hexdigest(), length=len(proof),
         outcomes=[a.status for a in (caught, c, silent, valid)], passed=True)
    return True


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase", choices=("trials", "crossover"))
    args = p.parse_args()
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "NC-B plan mismatch")
    emit(kind="plan", sha=PIN, phase=args.phase, python=platform.python_version(), host=platform.platform())
    if args.phase == "trials":
        rows = [trial(s, d) for s in SIDES for d in DENOMS]
        rows.extend(real(d) for d in DENOMS)
        passed = all(rows)
    else:
        from simtheory import watcher_crossover
        passed = watcher_crossover.run()
    emit(kind="result", phase=args.phase, passed=passed)
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
