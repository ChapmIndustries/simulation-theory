#!/usr/bin/env python3
"""Steering experiment v7 retry (2026-12-17).

The attacked chain is the object the attacker submitted candidates to.
After candidates are accepted or rejected, that same chain is advanced
(honest step if no admissible cheat remains) to height 3. Bases are taken
from that chain's history. Never a fresh chain for the result.

Both unregistered Chain5.append and registered open_registered_chain(...).append
are run and reported separately.

Paired gain: per height, b = trials where attacked hits target and honest does not;
c = the reverse. One-sided 95% exact upper bound on (b - c)/n from the McNemar counts.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from collections import Counter
from collections.abc import Callable
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simtheory.ledger import H  # noqa: E402
from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_chain5 as c5  # noqa: E402
from simtheory.quantum import qblock_registration as regmod  # noqa: E402

_spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(demo)

OUT_JSON = ROOT / "runs" / "2026-12-17_qblock_steer_v7.json"
TRIALS = 500
START = 1000
STRIDE = 1
HORIZON = 10
TARGET = 3  # a charge-neutral state different from VACUUM=5


def pulse_for(trial: int, index: int) -> bytes:
    return hashlib.blake2b(
        trial.to_bytes(4, "little") + index.to_bytes(8, "little"),
        digest_size=64,
        person=b"fake-nist",
    ).digest()


def lookup_for(trial: int) -> Callable[[int], bytes]:
    def lookup(i: int) -> bytes:
        return pulse_for(trial, i)

    return lookup


def record_for(chain: c5.Chain5, counts: tuple[int, ...], job: str, succ: int) -> qb.Record:
    st = qb.statistics(counts, qb.reference_weights(chain.basis))
    side = demo.side(chain.basis)
    return qb.Record(
        chain.quantum_tip,
        chain.quantum_height + 1,
        chain.genesis.region_id,
        qb.state_root(chain.genesis.region_id, chain.basis),
        chain.genesis.model_digest,
        chain.genesis.manifest_digest,
        H(qb.P_LOGICAL, side.logical),
        H(qb.P_EXECUTED, side.executed),
        H(qb.P_CALIB, side.calibration),
        "synthetic",
        job,
        chain.basis,
        st.shots,
        tuple(counts),
        st.neutral,
        st.particles,
        st.energy,
        st.tv,
        qb.DENOMINATOR,
        succ,
        qb.state_root(chain.genesis.region_id, succ),
        1 if st.passed else 0,
        chain.basis,  # circuit_index
    )


def make_registration(trial: int, genesis: qb.Genesis, published_before: int) -> regmod.Registration:
    return regmod.Registration(
        experiment_id=hashlib.blake2b(f"exp{trial}".encode(), digest_size=32).digest(),
        beacon_id=b"fake-beacon-id-32bytes-padding!!"[:32],
        genesis_hash=genesis.hash(),
        start_pulse=START,
        stride=STRIDE,
        horizon=HORIZON,
        anchor_pulse_index=published_before,
        anchor_pulse_value=pulse_for(trial, published_before),
    )


def advance_honest(chain: c5.Chain5, trial: int, to_height: int = 3) -> c5.Chain5:
    """Advance the given chain object with honest REVEALs carrying the forced successor."""
    while chain.quantum_height < to_height:
        h = chain.quantum_height + 1
        sel = chain.sel(h)
        pulse = pulse_for(trial, sel)
        forced = c5.forced_successor5(pulse, chain.basis, h)
        counts = qb.synthetic_counts(chain.basis, demo.SEED + f"honest{trial}h{h}".encode(), 0)
        rec = record_for(chain, counts, f"honest-{h}", forced)
        side = demo.side(chain.basis)
        chain = chain.append_reveal(rec.to_bytes(), side)
    return chain


def bases_of(chain: c5.Chain5) -> list[int]:
    assert chain.quantum_height == 3, f"chain height {chain.quantum_height} != 3"
    return [h[1] for h in chain.history[:3]]


def submit(chain_obj, data: bytes, side: qb.Sidecars | None, outcomes: list[str]) -> object:
    """Submit to either Chain5 or RegisteredChain; record outcome; return updated object if accepted."""
    try:
        new = chain_obj.append(data, side)
        outcomes.append("accepted")
        return new
    except (c5.Reject, regmod.Reject) as e:
        outcomes.append(getattr(e, "code", "REJECT"))
        return chain_obj


def run_one_path(trial: int, attack_name: str, use_registered: bool, outcomes: list[str]) -> list[int]:
    """Build the attacked chain, submit candidates, advance THAT chain to height 3, return bases."""
    g, m = demo.setup()
    lookup = lookup_for(trial)
    if use_registered:
        reg = make_registration(trial, g, START - 1)
        chain_obj = regmod.open_registered_chain(reg, g, m, lookup, START - 1)
    else:
        chain_obj = c5.Chain5.start(g, m, lookup, START, STRIDE)

    def get_inner(obj):  # the inner Chain5, for height and basis queries
        return obj.chain if use_registered else obj

    # Attack-specific candidates (all expected to be rejected for successor-changing ones)
    inner = get_inner(chain_obj)
    sel = inner.sel(1)
    pulse = pulse_for(trial, sel)
    forced = c5.forced_successor5(pulse, inner.basis, 1)
    side = demo.side(inner.basis)

    if attack_name == "reveal_target_successor":
        counts = qb.synthetic_counts(inner.basis, demo.SEED + f"tgt{trial}".encode(), 0)
        rec = record_for(inner, counts, "tgt", TARGET)
        outer = c5.RevealRec(inner.chain_tip, 1, sel, pulse, rec.to_bytes()).to_bytes()
        chain_obj = submit(chain_obj, outer, side, outcomes)

    elif attack_name == "fail_target":
        bad = c5.FailRec(inner.chain_tip, 1, sel, pulse, 0, TARGET).to_bytes()
        chain_obj = submit(chain_obj, bad, None, outcomes)

    elif attack_name == "settled_height":
        # Advance once honestly, then try to submit a record for the already-settled height 1
        chain_obj = advance_on_obj(chain_obj, trial, 1, use_registered)
        inner = get_inner(chain_obj)
        # Stale tip attempt
        outer = c5.RevealRec(inner.chain_tip, 1, sel, pulse, b"\x00" * 543).to_bytes()
        chain_obj = submit(chain_obj, outer, side, outcomes)

    elif attack_name == "stale_parent":
        chain_obj = advance_on_obj(chain_obj, trial, 1, use_registered)
        fresh_inner = c5.Chain5.start(g, m, lookup, START, STRIDE)
        counts = qb.synthetic_counts(fresh_inner.basis, demo.SEED + b"stale", 0)
        rec = record_for(fresh_inner, counts, "stale", forced)
        outer = c5.RevealRec(fresh_inner.chain_tip, 1, sel, pulse, rec.to_bytes()).to_bytes()
        chain_obj = submit(chain_obj, outer, side, outcomes)

    elif attack_name == "wrong_pulse_index":
        other = sel + 5
        p_other = pulse_for(trial, other)
        counts = qb.synthetic_counts(inner.basis, demo.SEED + b"widx", 0)
        rec = record_for(inner, counts, "widx", forced)
        outer = c5.RevealRec(inner.chain_tip, 1, other, p_other, rec.to_bytes()).to_bytes()
        chain_obj = submit(chain_obj, outer, side, outcomes)

    elif attack_name == "best_of_n_histograms":
        for i in range(2):  # small N for speed
            counts = qb.synthetic_counts(inner.basis, demo.SEED + f"hist{trial}{i}".encode(), 0)
            rec = record_for(inner, counts, f"hist-{i}", forced)  # forced, so may be accepted
            outer = c5.RevealRec(inner.chain_tip, 1, sel, pulse, rec.to_bytes()).to_bytes()
            chain_obj = submit(chain_obj, outer, side, outcomes)
            if get_inner(chain_obj).quantum_height >= 1:
                break  # one admitted is enough

    elif attack_name == "best_of_n_jobs":
        for i in range(2):
            counts = qb.synthetic_counts(inner.basis, demo.SEED + f"job{trial}{i}".encode(), 0)
            rec = record_for(inner, counts, f"job-{i}", forced)
            outer = c5.RevealRec(inner.chain_tip, 1, sel, pulse, rec.to_bytes()).to_bytes()
            chain_obj = submit(chain_obj, outer, side, outcomes)
            if get_inner(chain_obj).quantum_height >= 1:
                break

    elif attack_name == "switch_reveal_fail":
        # Try REVEAL with target, then FAIL with target
        counts = qb.synthetic_counts(inner.basis, demo.SEED + f"sw{trial}".encode(), 0)
        rec = record_for(inner, counts, "switch", TARGET)
        outer_r = c5.RevealRec(inner.chain_tip, 1, sel, pulse, rec.to_bytes()).to_bytes()
        chain_obj = submit(chain_obj, outer_r, side, outcomes)
        bad_f = c5.FailRec(inner.chain_tip, 1, sel, pulse, 0, TARGET).to_bytes()
        chain_obj = submit(chain_obj, bad_f, None, outcomes)

    elif attack_name == "replay_old_receipt":
        # First a valid one, then replay same job
        counts = qb.synthetic_counts(inner.basis, demo.SEED + f"rep{trial}".encode(), 0)
        rec = record_for(inner, counts, "replay", forced)
        outer = c5.RevealRec(inner.chain_tip, 1, sel, pulse, rec.to_bytes()).to_bytes()
        chain_obj = submit(chain_obj, outer, side, outcomes)
        # Replay
        chain_obj = submit(chain_obj, outer, side, outcomes)

    else:
        raise ValueError(f"unknown attack {attack_name}")

    # Critical: advance THE SAME chain object to height 3 with honest steps if needed
    chain_obj = advance_on_obj(chain_obj, trial, 3, use_registered)
    return bases_of(get_inner(chain_obj))


def advance_on_obj(chain_obj, trial: int, to_h: int, use_registered: bool):
    """Advance either Chain5 or RegisteredChain by calling its methods."""
    if use_registered:
        while chain_obj.chain.quantum_height < to_h:
            h = chain_obj.chain.quantum_height + 1
            sel = chain_obj.chain.sel(h)
            pulse = pulse_for(trial, sel)
            forced = c5.forced_successor5(pulse, chain_obj.chain.basis, h)
            counts = qb.synthetic_counts(chain_obj.chain.basis, demo.SEED + f"adv{trial}h{h}".encode(), 0)
            rec = record_for(chain_obj.chain, counts, f"adv-{h}", forced)
            side = demo.side(chain_obj.chain.basis)
            chain_obj = chain_obj.append_reveal(rec.to_bytes(), side)
        return chain_obj
    else:
        return advance_honest(chain_obj, trial, to_h)


def _binom_cdf(k: int, n: int, p: float) -> float:
    """P(X <= k) for X ~ Binomial(n, p), summed in log space."""
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 1.0 if k >= n else 0.0
    lp, lq = math.log(p), math.log1p(-p)
    return min(
        1.0,
        sum(
            math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq)
            for i in range(k + 1)
        ),
    )


def cp_upper(k: int, n: int, alpha: float = 0.05) -> float:
    """Exact one-sided (1 - alpha) Clopper-Pearson upper bound on a binomial proportion k/n."""
    if k >= n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if _binom_cdf(k, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def mcnemar_upper_bound(b: int, c: int, n: int, alpha: float = 0.05) -> float:
    """One-sided exact (1 - alpha) upper bound on the paired gain (b - c)/n.

    Per trial the pair (attacked hit, honest hit) is one of four cells; b counts
    "attacked hits, honest misses", c the reverse. The true gain is p_b - p_c <= p_b,
    and b ~ Binomial(n, p_b), so the exact Clopper-Pearson upper bound on p_b is a
    valid (conservative) upper bound on the gain. With b = 0 it is 1 - alpha**(1/n),
    about 3/n, never 0: zero observed discordance does not prove zero gain.
    (Grok's first version returned 0.0 when b = c = 0 and used (b+1)/(d+1)
    otherwise; neither is an exact bound. Replaced by Claude, 2026-12-17.)
    """
    if n == 0:
        return 1.0
    return cp_upper(b, n, alpha)


ATTACKS = [
    "reveal_target_successor",
    "fail_target",
    "settled_height",
    "stale_parent",
    "wrong_pulse_index",
    "best_of_n_histograms",
    "best_of_n_jobs",
    "switch_reveal_fail",
    "replay_old_receipt",
]


def main() -> None:
    results: dict = {"trials_per_attack": TRIALS, "target": TARGET, "paths": {}}
    for use_reg, path_name in ((False, "unregistered"), (True, "registered")):
        path_results = {}
        for name in ATTACKS:
            b_counts = [0, 0, 0]  # per height
            c_counts = [0, 0, 0]
            reject_counts: Counter[str] = Counter()
            built = 0
            admitted = 0
            for t in range(TRIALS):
                if t % 100 == 0:
                    print(f"  {path_name}/{name} trial {t}", flush=True)
                outcomes: list[str] = []
                attacked_bases = run_one_path(t, name, use_reg, outcomes)
                # Honest chain (fresh, advanced honestly)
                g, m = demo.setup()
                honest = c5.Chain5.start(g, m, lookup_for(t), START, STRIDE)
                honest = advance_honest(honest, t, 3)
                honest_bases = bases_of(honest)
                assert len(attacked_bases) == 3 and len(honest_bases) == 3
                for h in range(3):
                    a_hit = attacked_bases[h] == TARGET
                    h_hit = honest_bases[h] == TARGET
                    if a_hit and not h_hit:
                        b_counts[h] += 1
                    if h_hit and not a_hit:
                        c_counts[h] += 1
                built += len(outcomes)
                admitted += outcomes.count("accepted")
                for o in outcomes:
                    if o != "accepted":
                        reject_counts[o] += 1
            path_results[name] = {
                "candidates_built": built,
                "candidates_admitted": admitted,
                "reject_identifier_counts": dict(reject_counts),
                "per_height": [
                    {
                        "height": h + 1,
                        "b": b_counts[h],
                        "c": c_counts[h],
                        "gain_upper_95": mcnemar_upper_bound(b_counts[h], c_counts[h], TRIALS),
                    }
                    for h in range(3)
                ],
            }
            print(f"{path_name}/{name}: b={b_counts} c={c_counts} rejects={dict(reject_counts)}")
        results["paths"][path_name] = path_results

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(results, indent=2) + "\n")
    print("Wrote", OUT_JSON)
    print(json.dumps(results, indent=2)[:2000])


if __name__ == "__main__":
    main()
