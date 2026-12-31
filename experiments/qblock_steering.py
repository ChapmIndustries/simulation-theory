"""FILE: experiments/qblock_steering.py
Steering attack on the quantum-block selection rule.

For the genesis parent (basis 5, height 1) finds, for each of the six neutral
states, a 4096-shot histogram that passes the acceptance rule and selects that
state, with the smallest total-variation numerator to the reference weights
reachable by exact search over M and small count shifts that place j in the
target's cumulative bucket.

Then draws 10_000 honest histograms with random.Random(20261214) from the
reference weights and reports selection fractions and acceptance fraction.
"""

from __future__ import annotations

import random
import struct

from simtheory.ledger import H
from simtheory.quantum import qblock as qb


def get_r(genesis: qb.Genesis, parent_hash: bytes, height: int = 1) -> int:
    digest = H(qb.P_SELECT, genesis.hash() + parent_hash + struct.pack("<Q", height) + genesis.region_id)
    return int.from_bytes(digest[:8], "little")


def proportional_counts(M: int, weights: dict[int, int], bases: list[int]) -> list[int]:
    D = qb.DENOMINATOR
    counts = [M * weights[b] // D for b in bases]
    rem = M - sum(counts)
    rems = sorted(((M * weights[b] % D, i) for i, b in enumerate(bases)), reverse=True)
    for i in range(rem):
        counts[rems[i][1]] += 1
    return counts


def tv_numerator(counts: list[int], M: int, weights: dict[int, int], bases: list[int]) -> int:
    D = qb.DENOMINATOR
    return sum(abs(D * c - M * weights[b]) for c, b in zip(counts, bases))


def selects(counts: list[int], j: int, target: int, bases: list[int]) -> bool:
    run = 0
    for b, c in zip(bases, counts):
        run += c
        if run > j:
            return b == target
    return False


def find_for_target(weights: dict[int, int], r: int, target: int, bases: list[int]) -> tuple[int, tuple[int, ...]] | None:
    D = qb.DENOMINATOR
    best_v = 10**18
    best_full = None
    for M in range(3277, 4097):
        j = r % M
        props = proportional_counts(M, weights, bases)
        candidates = [props]
        for delta in range(1, 21):
            for src in range(6):
                for dst in range(6):
                    if src == dst:
                        continue
                    trial = props[:]
                    if trial[src] < delta:
                        continue
                    trial[src] -= delta
                    trial[dst] += delta
                    candidates.append(trial)
        for trial in candidates:
            if not selects(trial, j, target, bases):
                continue
            v = tv_numerator(trial, M, weights, bases)
            if 5 * v > M * D or v >= best_v:
                continue
            full = [0] * 16
            for b, c in zip(bases, trial):
                full[b] = c
            full[0] = 4096 - M
            if qb.statistics(tuple(full), weights).passed:
                best_v = v
                best_full = tuple(full)
    if best_full is None:
        return None
    return best_v, best_full


def main() -> None:
    from simtheory.quantum import qblock_fixtures as demo

    genesis, manifest = demo.setup()
    chain = qb.Chain.start(genesis, manifest)
    r = get_r(genesis, chain.tip)
    print(f"Selection r for height 1: {r}")
    weights = qb.reference_weights(5)
    bases = list(qb.NEUTRAL)
    print("Reference weights (basis 5):", [weights[b] for b in bases])
    print()
    for target in bases:
        res = find_for_target(weights, r, target, bases)
        if res is None:
            print(f"Target {target}: NOT FOUND")
            continue
        v, full = res
        M = sum(full[b] for b in bases)
        print(f"Target {target}: V={v} (norm={v/(2*M*qb.DENOMINATOR):.6f}), histogram={list(full)}")
        succ = qb.select(genesis.hash(), chain.tip, 1, genesis.region_id, full)
        assert succ == target
        assert qb.statistics(full, weights).passed
    print()
    rng = random.Random(20261214)
    wlist = [weights[b] for b in bases]
    total_w = sum(wlist)
    select_count = {b: 0 for b in bases}
    accepted = 0
    N = 10000
    for _ in range(N):
        counts = [0] * 16
        for _s in range(qb.SHOTS):
            rdraw = rng.randrange(total_w)
            run = 0
            chosen = bases[-1]
            for i, b in enumerate(bases):
                run += wlist[i]
                if rdraw < run:
                    chosen = b
                    break
            counts[chosen] += 1
        st = qb.statistics(tuple(counts), weights)
        if st.passed:
            accepted += 1
            m = st.neutral
            j = r % m
            run = 0
            for b in bases:
                run += counts[b]
                if run > j:
                    select_count[b] += 1
                    break
    print(f"Honest {N} histograms (random.Random(20261214)):")
    print(f"  fraction accepted: {accepted / N:.4f}")
    for b in bases:
        print(f"  fraction selecting {b}: {select_count[b] / N:.4f}")


if __name__ == "__main__":
    main()
