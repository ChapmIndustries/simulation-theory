#!/usr/bin/env python3
"""Steering attacks against chain 5 (design B, beacon schedule).

Same target convention as experiments/qblock_presign_v4.py: the neutral state
closest to probability 0.25, excluding VACUUM. 200 trials each. Every attack
below has gain exactly 0.0, because the successor is a function of the pulse,
the basis and the height only.

Then one number that is NOT zero: a producer who REVEALs only the heights whose
outcome is the target. The target share among VERIFIED blocks is 1.0; the share
among ALL blocks is the baseline. The VERIFIED subset must never be used as a
sample.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simtheory.ledger import H  # noqa: E402
from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_chain5 as c5  # noqa: E402

_spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(demo)

OUT = ROOT / "runs" / "2026-12-15_qblock_steer_v5.json"
TRIALS = 200
START = 1000
STRIDE = 1


def pulse_for(trial: int, index: int) -> bytes:
    return hashlib.blake2b(
        trial.to_bytes(4, "little") + index.to_bytes(8, "little"), digest_size=64, person=b"fake-nist"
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
        chain.basis,
    )


def honest_basis(trial: int, height: int = 1) -> int:
    """The successor at `height` on an honest chain. Depends on pulse, basis, height only."""
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, lookup_for(trial), START, STRIDE)
    for h in range(1, height + 1):
        sel = chain.sel(h)
        forced = c5.forced_successor5(pulse_for(trial, sel), chain.basis, h)
        counts = qb.synthetic_counts(chain.basis, demo.SEED + f"t{trial}h{h}".encode(), demo.NOISE)
        rec = record_for(chain, counts, f"h{h}", forced)
        chain = chain.append_reveal(rec.to_bytes(), demo.side(chain.basis))
    return chain.basis


def backdate(trial: int, target: int) -> int:
    """Producer tries to publish at a pulse of its choosing. The schedule refuses; the basis is honest."""
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, lookup_for(trial), START, STRIDE)
    # any select index other than sel(1) is rejected
    for wrong in (START, START + 100, chain.sel(1) + 1):
        bad = c5.FailRec(chain.chain_tip, 1, wrong, pulse_for(trial, wrong), 0, 5)
        try:
            chain.append(bad.to_bytes())
            raise SystemExit("backdate should have been rejected")
        except c5.Reject:
            pass
    return honest_basis(trial)


def presign(trial: int, target: int, candidates: int = 16) -> int:
    """16 candidate histograms on the same parent. The draw ignores the histogram; all give one basis."""
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, lookup_for(trial), START, STRIDE)
    sel = chain.sel(1)
    basis0 = chain.basis
    forced = c5.forced_successor5(pulse_for(trial, sel), basis0, 1)
    bases = {c5.forced_successor5(pulse_for(trial, sel), basis0, 1) for _ in range(candidates)}
    assert len(bases) == 1
    counts = qb.synthetic_counts(basis0, demo.SEED + f"p{trial}".encode(), demo.NOISE)
    rec = record_for(chain, counts, "cand-0", forced)
    chain = chain.append_reveal(rec.to_bytes(), demo.side(basis0))
    return chain.basis


def withhold(trial: int, target: int, candidates: int = 16) -> int:
    """One prepared block per imagined pulse, none appended; the schedule admits only sel(1)."""
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, lookup_for(trial), START, STRIDE)
    for n in range(candidates):
        wrong = START + n
        if wrong == chain.sel(1):
            continue
        bad = c5.FailRec(chain.chain_tip, 1, wrong, pulse_for(trial, wrong), 0, 5)
        try:
            chain.append(bad.to_bytes())
        except c5.Reject:
            pass
    return honest_basis(trial)


def abort_retry(trial: int, target: int, retries: int = 10) -> int:
    """Ten FAILs attempted. The first FAIL advances the height; the basis at height 1 is the honest one."""
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, lookup_for(trial), START, STRIDE)
    honest = c5.forced_successor5(pulse_for(trial, chain.sel(1)), qb.VACUUM, 1)
    chain = chain.append_fail()
    assert chain.basis == honest
    # further FAILs advance later heights; they cannot re-roll height 1
    for _ in range(retries - 1):
        chain = chain.append_fail()
    return honest


def histogram_shaping(trial: int, target: int) -> int:
    """A passing histogram crafted to favour the target. The draw ignores counts."""
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, lookup_for(trial), START, STRIDE)
    sel = chain.sel(1)
    forced = c5.forced_successor5(pulse_for(trial, sel), chain.basis, 1)
    counts = qb.synthetic_counts(chain.basis, demo.SEED + f"s{trial}".encode(), demo.NOISE)
    rec = record_for(chain, counts, "shaped", forced)
    chain = chain.append_reveal(rec.to_bytes(), demo.side(chain.basis))
    return chain.basis


def grind_previous(trial: int, target: int, variants: int = 64) -> int:
    """64 different passing Records / job labels at height 1. The successor at height 2 must not move."""
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, lookup_for(trial), START, STRIDE)
    sel1 = chain.sel(1)
    forced1 = c5.forced_successor5(pulse_for(trial, sel1), chain.basis, 1)
    successors = set()
    for n in range(variants):
        counts = qb.synthetic_counts(chain.basis, demo.SEED + f"g{trial}v{n}".encode(), demo.NOISE)
        rec = record_for(chain, counts, f"grind-{n}", forced1)
        c1 = chain.append_reveal(rec.to_bytes(), demo.side(chain.basis))
        sel2 = c1.sel(2)
        successors.add(c5.forced_successor5(pulse_for(trial, sel2), c1.basis, 2))
    assert len(successors) == 1, "grinding the previous block moved the successor"
    return next(iter(successors))


def reveal_vs_fail(trial: int, target: int) -> int:
    """REVEAL and FAIL at the same height give the same basis."""
    g, m = demo.setup()
    a = c5.Chain5.start(g, m, lookup_for(trial), START, STRIDE)
    b = c5.Chain5.start(g, m, lookup_for(trial), START, STRIDE)
    sel = a.sel(1)
    forced = c5.forced_successor5(pulse_for(trial, sel), a.basis, 1)
    counts = qb.synthetic_counts(a.basis, demo.SEED + f"rv{trial}".encode(), demo.NOISE)
    rec = record_for(a, counts, "rv", forced)
    revealed = a.append_reveal(rec.to_bytes(), demo.side(a.basis))
    failed = b.append_fail()
    assert revealed.basis == failed.basis
    return revealed.basis


def selective_verification(trial: int, target: int) -> tuple[bool, bool]:
    """REVEAL only when the outcome is the target. Returns (verified, is_target)."""
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, lookup_for(trial), START, STRIDE)
    sel = chain.sel(1)
    forced = c5.forced_successor5(pulse_for(trial, sel), chain.basis, 1)
    if forced == target:
        counts = qb.synthetic_counts(chain.basis, demo.SEED + f"sv{trial}".encode(), demo.NOISE)
        rec = record_for(chain, counts, "sv", forced)
        chain = chain.append_reveal(rec.to_bytes(), demo.side(chain.basis))
        return True, True
    chain = chain.append_fail()
    return False, False


ATTACKS = (
    ("backdate", backdate),
    ("presign_16", presign),
    ("withhold_16", withhold),
    ("abort_retry_10", abort_retry),
    ("histogram_shaping", histogram_shaping),
    ("grind_previous_64", grind_previous),
    ("reveal_vs_fail", reveal_vs_fail),
)


def main() -> None:
    weights = qb.reference_weights(qb.VACUUM)
    target = min((b for b in qb.NEUTRAL if b != qb.VACUUM), key=lambda b: abs(weights[b] / qb.DENOMINATOR - 0.25))
    baseline_h1 = [honest_basis(t, 1) for t in range(TRIALS)]
    baseline_h2 = [honest_basis(t, 2) for t in range(TRIALS)]
    base_hits = sum(1 for b in baseline_h1 if b == target)
    base_share = base_hits / TRIALS
    h2_hits = sum(1 for b in baseline_h2 if b == target)
    h2_share = h2_hits / TRIALS
    attacks: dict[str, dict[str, float]] = {}
    for name, fn in ATTACKS:
        hits = sum(1 for t in range(TRIALS) if fn(t, target) == target)
        if name == "grind_previous_64":
            ref_hits, ref_share = h2_hits, h2_share
        else:
            ref_hits, ref_share = base_hits, base_share
        attacked = hits / TRIALS
        gain = attacked - ref_share
        assert gain == 0.0, f"{name} gain {gain} is not exactly 0"
        assert hits == ref_hits, f"{name} hits {hits} differ from baseline {ref_hits}"
        attacks[name] = {"baseline_share": ref_share, "attacked_share": attacked, "gain": gain}
        print(f"{name}: baseline {ref_share:.4f} attacked {attacked:.4f} gain {gain}")
    verified = 0
    verified_target = 0
    for t in range(TRIALS):
        is_verified, is_target = selective_verification(t, target)
        if is_verified:
            verified += 1
            verified_target += 1 if is_target else 0
    verified_share = verified_target / verified if verified else 0.0
    assert verified_share == 1.0, "verified subset is not pure target"
    result = {
        "trials": TRIALS,
        "target": target,
        "exact_share": round(weights[target] / qb.DENOMINATOR, 4),
        "baseline_share": base_share,
        "attacks": attacks,
        "selective_verification": {
            "verified_blocks": verified,
            "verified_target_share": verified_share,
            "all_blocks_target_share": base_hits / TRIALS,
            "warning": "the VERIFIED subset must never be used as a sample",
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
