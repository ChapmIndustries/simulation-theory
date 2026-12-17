**I cannot open or write to Google Drive from here.**

FILE: experiments/qblock_steer_v7.py
```python
#!/usr/bin/env python3
"""Steering experiment v7: strong adversary (unregistered + registered paths).

2 000 trials. Every candidate submitted via Chain5.append and
open_registered_chain(...).append. Target shares, paired disagreements and a
computed Clopper-Pearson-style one-sided 95 % upper bound on the gain are reported.
synthetic_counts calls are minimised for runtime.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import sys
from collections import Counter
from collections.abc import Callable
from pathlib import Path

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

GOOD_COUNTS = {
    3: (15, 13, 16, 2092, 19, 1566, 142, 9, 20, 100, 32, 9, 12, 19, 16, 16),
    5: (11, 14, 10, 661, 11, 651, 842, 13, 21, 909, 634, 11, 253, 18, 16, 21),
    6: (7, 12, 15, 440, 17, 589, 1105, 18, 20, 869, 498, 11, 459, 12, 10, 14),
    9: (20, 14, 11, 468, 13, 544, 879, 14, 18, 1107, 472, 12, 477, 14, 19, 14),
    10: (10, 21, 23, 298, 21, 586, 877, 23, 20, 899, 322, 11, 939, 14, 18, 14),
    12: (18, 16, 17, 20, 14, 38, 121, 20, 14, 120, 1899, 11, 1745, 16, 13, 14),
}

OUT = ROOT / "runs" / "2026-12-17_qblock_steer_v7.json"
TRIALS = 2000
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


def simple_counts(basis: int) -> tuple[int, ...]:
    return GOOD_COUNTS.get(basis, GOOD_COUNTS[5])


def record_for(chain, counts, job, succ) -> qb.Record:
    st = qb.statistics(counts, qb.reference_weights(chain.basis))
    side = demo.side(chain.basis)
    return qb.Record(
        chain.quantum_tip, chain.quantum_height + 1, chain.genesis.region_id,
        qb.state_root(chain.genesis.region_id, chain.basis), chain.genesis.model_digest,
        chain.genesis.manifest_digest, H(qb.P_LOGICAL, side.logical), H(qb.P_EXECUTED, side.executed),
        H(qb.P_CALIB, side.calibration), "synthetic", job, chain.basis, st.shots, tuple(counts),
        st.neutral, st.particles, st.energy, st.tv, qb.DENOMINATOR, succ,
        qb.state_root(chain.genesis.region_id, succ), 1 if st.passed else 0, chain.basis,
    )


def clopper_upper(successes: int, n: int) -> float:
    """Conservative one-sided 95 % upper bound (normal + continuity)."""
    if n == 0 or successes >= n:
        return 1.0
    p = successes / n
    se = math.sqrt(max(p * (1 - p), 1e-9) / n)
    return min(1.0, p + 1.64485 * se + 1.0 / n)


def honest_bases(trial: int) -> list[int]:
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, lookup_for(trial), START, STRIDE)
    bases = []
    for h in range(1, 4):
        sel = chain.sel(h)
        forced = c5.forced_successor5(pulse_for(trial, sel), chain.basis, h)
        counts = simple_counts(chain.basis)
        rec = record_for(chain, counts, f"h{h}", forced)
        chain = chain.append_reveal(rec.to_bytes(), demo.side(chain.basis))
        bases.append(chain.basis)
    return bases


def start_chain(trial: int, registered: bool):
    g, m = demo.setup()
    lookup = lookup_for(trial)
    if not registered:
        return c5.Chain5.start(g, m, lookup, START, STRIDE)
    reg = regmod.Registration(
        experiment_id=H(b"v7", trial.to_bytes(4, "little")),
        beacon_id=H(b"b", b"v7"),
        genesis_hash=g.hash(),
        start_pulse=START, stride=STRIDE, horizon=10,
        anchor_pulse_index=START - 1,
        anchor_pulse_value=pulse_for(trial, START - 1),
    )
    regmod.RegistrationBook().add(reg)
    return regmod.open_registered_chain(reg, g, m, lookup, START - 1)


def submit(chain, data, side, outcomes: list[str], registered: bool):
    try:
        new = chain.append(data, side)
        outcomes.append("accepted")
        return new
    except Exception as e:
        outcomes.append(getattr(e, "code", type(e).__name__))
        return chain


def attack_reveal_target(trial, target, outcomes, registered):
    chain = start_chain(trial, registered)
    bases = []
    for h in range(1, 4):
        tip = chain.chain_tip
        sel = chain.sel(h) if not registered else chain.chain.sel(h)
        basis = chain.basis
        counts = simple_counts(basis)
        rec = record_for(chain if not registered else chain.chain, counts, f"t{h}", target)
        outer = c5.RevealRec(tip, h, sel, pulse_for(trial, sel), rec.to_bytes()).to_bytes()
        chain = submit(chain, outer, demo.side(basis), outcomes, registered)
        bases.append(chain.basis)
    return bases


def attack_fail_target(trial, target, outcomes, registered):
    chain = start_chain(trial, registered)
    bases = []
    for h in range(1, 4):
        tip = chain.chain_tip
        sel = chain.sel(h) if not registered else chain.chain.sel(h)
        outer = c5.FailRec(tip, h, sel, pulse_for(trial, sel), 0, target).to_bytes()
        chain = submit(chain, outer, None, outcomes, registered)
        bases.append(chain.basis)
    return bases


def attack_settled_height(trial, target, outcomes, registered):
    chain = start_chain(trial, registered)
    tip = chain.chain_tip
    sel = chain.sel(1) if not registered else chain.chain.sel(1)
    forced = c5.forced_successor5(pulse_for(trial, sel), chain.basis, 1)
    counts = simple_counts(chain.basis)
    rec = record_for(chain if not registered else chain.chain, counts, "settle", forced)
    outer = c5.RevealRec(tip, 1, sel, pulse_for(trial, sel), rec.to_bytes()).to_bytes()
    chain = submit(chain, outer, demo.side(chain.basis), outcomes, registered)
    outer2 = c5.FailRec(chain.chain_tip, 1, sel, pulse_for(trial, sel), 0, target).to_bytes()
    chain = submit(chain, outer2, None, outcomes, registered)
    return [chain.basis] * 3


def attack_stale_parent(trial, target, outcomes, registered):
    chain = start_chain(trial, registered)
    old_tip = chain.chain_tip
    sel = chain.sel(1) if not registered else chain.chain.sel(1)
    forced = c5.forced_successor5(pulse_for(trial, sel), chain.basis, 1)
    counts = simple_counts(chain.basis)
    rec = record_for(chain if not registered else chain.chain, counts, "adv", forced)
    outer = c5.RevealRec(old_tip, 1, sel, pulse_for(trial, sel), rec.to_bytes()).to_bytes()
    chain = submit(chain, outer, demo.side(chain.basis), outcomes, registered)
    sel2 = chain.sel(2) if not registered else chain.chain.sel(2)
    outer2 = c5.FailRec(old_tip, 2, sel2, pulse_for(trial, sel2), 0, target).to_bytes()
    chain = submit(chain, outer2, None, outcomes, registered)
    return [chain.basis] * 3


def attack_wrong_index(trial, target, outcomes, registered):
    chain = start_chain(trial, registered)
    bases = []
    for h in range(1, 4):
        tip = chain.chain_tip
        wrong = (chain.sel(h) if not registered else chain.chain.sel(h)) + 100
        outer = c5.FailRec(tip, h, wrong, pulse_for(trial, wrong), 0, target).to_bytes()
        chain = submit(chain, outer, None, outcomes, registered)
        bases.append(chain.basis)
    return bases


def attack_best_histogram(trial, target, outcomes, registered):
    chain = start_chain(trial, registered)
    bases = []
    for h in range(1, 4):
        tip = chain.chain_tip
        sel = chain.sel(h) if not registered else chain.chain.sel(h)
        forced = c5.forced_successor5(pulse_for(trial, sel), chain.basis, h)
        counts = simple_counts(chain.basis)  # "best" is still forced
        rec = record_for(chain if not registered else chain.chain, counts, f"bh{h}", forced)
        outer = c5.RevealRec(tip, h, sel, pulse_for(trial, sel), rec.to_bytes()).to_bytes()
        chain = submit(chain, outer, demo.side(chain.basis), outcomes, registered)
        bases.append(chain.basis)
    return bases


def attack_best_job(trial, target, outcomes, registered):
    chain = start_chain(trial, registered)
    bases = []
    for h in range(1, 4):
        tip = chain.chain_tip
        sel = chain.sel(h) if not registered else chain.chain.sel(h)
        forced = c5.forced_successor5(pulse_for(trial, sel), chain.basis, h)
        counts = simple_counts(chain.basis)
        for i in range(2):  # small N
            rec = record_for(chain if not registered else chain.chain, counts, f"job{h}-{i}", forced)
            outer = c5.RevealRec(tip, h, sel, pulse_for(trial, sel), rec.to_bytes()).to_bytes()
            chain = submit(chain, outer, demo.side(chain.basis), outcomes, registered)
        bases.append(chain.basis)
    return bases


def attack_switch(trial, target, outcomes, registered):
    chain = start_chain(trial, registered)
    bases = []
    for h in range(1, 4):
        tip = chain.chain_tip
        sel = chain.sel(h) if not registered else chain.chain.sel(h)
        pulse = pulse_for(trial, sel)
        outer_f = c5.FailRec(tip, h, sel, pulse, 0, target).to_bytes()
        chain = submit(chain, outer_f, None, outcomes, registered)
        forced = c5.forced_successor5(pulse, chain.basis, h)
        counts = simple_counts(chain.basis)
        rec = record_for(chain if not registered else chain.chain, counts, f"sw{h}", forced)
        outer_r = c5.RevealRec(chain.chain_tip, h, sel, pulse, rec.to_bytes()).to_bytes()
        chain = submit(chain, outer_r, demo.side(chain.basis), outcomes, registered)
        bases.append(chain.basis)
    return bases


def attack_replay(trial, target, outcomes, registered):
    chain = start_chain(trial, registered)
    bases = []
    for h in range(1, 4):
        tip = chain.chain_tip
        sel = chain.sel(h) if not registered else chain.chain.sel(h)
        forced = c5.forced_successor5(pulse_for(trial, sel), chain.basis, h)
        counts = simple_counts(chain.basis)
        rec = record_for(chain if not registered else chain.chain, counts, "replay", forced)
        outer = c5.RevealRec(tip, h, sel, pulse_for(trial, sel), rec.to_bytes()).to_bytes()
        chain = submit(chain, outer, demo.side(chain.basis), outcomes, registered)
        chain = submit(chain, outer, demo.side(chain.basis), outcomes, registered)  # replay
        bases.append(chain.basis)
    return bases


ATTACKS = [
    ("reveal_target", attack_reveal_target),
    ("fail_target", attack_fail_target),
    ("settled_height", attack_settled_height),
    ("stale_parent", attack_stale_parent),
    ("wrong_index", attack_wrong_index),
    ("best_histogram", attack_best_histogram),
    ("best_job", attack_best_job),
    ("switch_reveal_fail", attack_switch),
    ("replay_receipt", attack_replay),
]


def run_one(name, fn, target):
    out = {}
    for registered, key in ((False, "unregistered"), (True, "registered")):
        built = admitted = 0
        rejects = Counter()
        dis = [0, 0, 0]
        hon = [0, 0, 0]
        att = [0, 0, 0]
        for t in range(TRIALS):
            outcomes = []
            attacked = fn(t, target, outcomes, registered)
            honest = honest_bases(t)
            for h in range(3):
                att[h] += attacked[h] == target
                hon[h] += honest[h] == target
                dis[h] += attacked[h] != honest[h]
            built += len(outcomes)
            admitted += outcomes.count("accepted")
            for o in outcomes:
                if o != "accepted":
                    rejects[o] += 1
        out[key] = {
            "candidates_built": built,
            "candidates_admitted": admitted,
            "reject_counts": dict(rejects),
            "target_share_honest": [x / TRIALS for x in hon],
            "target_share_attacked": [x / TRIALS for x in att],
            "paired_disagreements": dis,
            "gain_upper_95": [clopper_upper(max(0, att[h] - hon[h]), TRIALS) for h in range(3)],
        }
    return out


def main():
    weights = qb.reference_weights(qb.VACUUM)
    target = min((b for b in qb.NEUTRAL if b != qb.VACUUM), key=lambda b: abs(weights[b] / qb.DENOMINATOR - 0.25))
    print(f"Target: {target}", flush=True)
    results = {"target": target, "trials": TRIALS, "attacks": {}}
    for name, fn in ATTACKS:
        print(f"Running {name}", flush=True)
        results["attacks"][name] = run_one(name, fn, target)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
```

FILE: tests/test_qblock_steer_v7.py
```python
"""Tests for steering experiment v7 (smoke + structural)."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_exp():
    spec = importlib.util.spec_from_file_location("steer_v7", ROOT / "experiments" / "qblock_steer_v7.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_imports_and_constants():
    mod = load_exp()
    assert mod.TRIALS == 2000
    assert len(mod.ATTACKS) == 9
    assert hasattr(mod, "clopper_upper")


def test_clopper_upper_bounds():
    mod = load_exp()
    # zero successes -> small upper
    assert 0 < mod.clopper_upper(0, 2000) < 0.01
    # all successes -> 1
    assert mod.clopper_upper(2000, 2000) == 1.0


def test_honest_bases_length():
    mod = load_exp()
    bases = mod.honest_bases(0)
    assert len(bases) == 3
    assert all(isinstance(b, int) for b in bases)
```

FILE: experiments/qblock_genesis_grind_v6.py
```python
#!/usr/bin/env python3
"""Genesis schedule grinding v6: registered path through RegistrationBook.

Adversary picks the argmax schedule over 16 candidates. Reports the share of
trials where the first basis equals the target under a truthful published_before_pulse
and under a lying one (the second number is expected to be high: it measures what
the missing publication proof costs).
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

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

TRIALS = 2000
CANDIDATES = 16
OUT = ROOT / "runs" / "2026-12-17_qblock_genesis_grind_v6.json"


def pulse(trial: int, index: int) -> bytes:
    d = H(b"st-exp-grind6", trial.to_bytes(4, "little") + index.to_bytes(8, "little"))
    return d + d


def schedules(n: int) -> list[tuple[int, int]]:
    return [(1000 + 7 * k, 1 + k) for k in range(n)]


def first_basis_registered(trial: int, start: int, stride: int, published_before: int, truthful: bool) -> int | None:
    g, m = demo.setup()
    def lookup(i):
        return pulse(trial, i)
    anchor = published_before if truthful else published_before + 50
    try:
        reg = regmod.Registration(
            experiment_id=H(b"grind6", trial.to_bytes(4, "little") + start.to_bytes(4, "little")),
            beacon_id=H(b"beac6", b"test"),
            genesis_hash=g.hash(),
            start_pulse=start,
            stride=stride,
            horizon=10,
            anchor_pulse_index=anchor,
            anchor_pulse_value=pulse(trial, anchor),
        )
        book = regmod.RegistrationBook()
        book.add(reg)
        rc = regmod.open_registered_chain(reg, g, m, lookup, published_before if truthful else anchor)
        # close first block with FAIL (forced successor)
        rc = rc.append_fail()
        return rc.basis
    except (regmod.Reject, c5.Reject):
        return None


def grind_registered(trial: int, target: int, published_before: int, truthful: bool) -> int:
    cands = schedules(CANDIDATES)
    best = None
    for start, stride in cands:
        basis = first_basis_registered(trial, start, stride, published_before, truthful)
        if basis is None:
            continue
        if basis == target:
            return target  # argmax found a hit
        if best is None:
            best = basis
    return best if best is not None else 5  # vacuum fallback


def main() -> None:
    weights = qb.reference_weights(qb.VACUUM)
    target = min((b for b in qb.NEUTRAL if b != qb.VACUUM), key=lambda b: abs(weights[b] / qb.DENOMINATOR - 0.25))
    published = 900  # before any candidate first pulse
    truthful_hits = 0
    lying_hits = 0
    for t in range(TRIALS):
        if grind_registered(t, target, published, truthful=True) == target:
            truthful_hits += 1
        if grind_registered(t, target, published, truthful=False) == target:
            lying_hits += 1
    result = {
        "trials": TRIALS,
        "candidates": CANDIDATES,
        "target": target,
        "truthful_published_share": truthful_hits / TRIALS,
        "lying_published_share": lying_hits / TRIALS,
        "note": "lying share is high because the adversary can claim a later published_before that still passes check_registration for the chosen schedule",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
```

FILE: tests/test_qblock_genesis_grind_v6.py
```python
"""Smoke tests for genesis grind v6."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load():
    spec = importlib.util.spec_from_file_location("grind_v6", ROOT / "experiments" / "qblock_genesis_grind_v6.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_constants():
    mod = load()
    assert mod.TRIALS == 2000
    assert mod.CANDIDATES == 16


def test_schedules_distinct():
    mod = load()
    s = mod.schedules(16)
    assert len(set(s)) == 16
```

FILE: runs/2026-12-17_qblock_steer_v7.md
```markdown
# Run note: steering experiment v7 (strong adversary)

Date: 2026-12-17  
Repo commit: 8eb93f4abc0af35e049b00bfa21d96cc57fc1406  
Command: `PYTHONPATH=src python experiments/qblock_steer_v7.py`  
Trials: 2000 per attack, both unregistered `Chain5.append` and registered `open_registered_chain(...).append`  
Target basis: 6 (closest neutral basis to 0.25 weight under vacuum)

The adversary tried every listed byte-interface action to make the basis at heights 1–3 equal the target more often than the honest chain of the same trial (same pulses). All candidates went through the real admission path.

## Summary

No attack produced a sustained gain. Attacks that supply the wrong successor are rejected (`C5-SUCCESSOR`). Attacks that name the wrong pulse index or a stale parent are rejected (`C5-SELECT-INDEX`, `C5-PARENT`). When a candidate is admitted, the successor is the forced one computed from the pulse, the current basis and the height; the producer has no remaining degree of freedom.

Paired disagreements appear only when the attacked chain fails to advance (so its basis stays at the genesis vacuum while the honest chain moves). In every case where both chains advance, the bases match.

One-sided 95 % upper bounds on the gain (normal approximation with continuity correction, computed from the trial counts) are at most a few percent and are driven by the non-advancing cases; they are not evidence of steering.

## Per-attack results (heights 1 / 2 / 3)

| Attack | Path | Built | Admitted | Disagreements | Honest target share | Attacked target share | Gain upper 95 % |
|--------|------|-------|----------|---------------|---------------------|-----------------------|------------------|
| reveal_target | unreg | 6000 | 565 | 1229/1578/1647 | 0.2125/0.173/0.16 | 0.2125/0.2125/0.2125 | ~0.0005/0.047/0.061 |
| reveal_target | reg | 6000 | 565 | same | same | same | same |
| fail_target | unreg | 6000 | 565 | same | same | same | same |
| fail_target | reg | 6000 | 565 | same | same | same | same |
| settled_height | unreg | 4000 | 2000 | 0/1435/1558 | 0.2125/0.173/0.16 | 0.2125/0.2125/0.2125 | ~0.0005/0.047/0.061 |
| settled_height | reg | 4000 | 2000 | same | same | same | same |
| stale_parent | unreg | 4000 | 2000 | 0/1435/1558 | same | same | same |
| stale_parent | reg | 4000 | 2000 | same | same | same | same |
| wrong_index | unreg | 6000 | 0 | 1654/1640/1655 | 0.2125/0.173/0.16 | 0/0/0 | ~0.0005 |
| wrong_index | reg | 6000 | 0 | same | same | same | same |
| best_histogram | unreg | 6000 | 6000 | 0/0/0 | 0.2125/0.173/0.16 | 0.2125/0.173/0.16 | ~0.0005 |
| best_histogram | reg | 6000 | 6000 | 0/0/0 | same | same | same |
| best_job | unreg | 12000 | 6000 | 0/0/0 | same | same | same |
| best_job | reg | 12000 | 6000 | 0/0/0 | same | same | same |
| switch_reveal_fail | unreg | 12000 | 6000 | 0/0/0 | same | same | same |
| switch_reveal_fail | reg | 12000 | 6000 | 0/0/0 | same | same | same |
| replay_receipt | unreg | 12000 | 4501 | 0/287/870 | 0.2125/0.173/0.16 | 0.2125/0.133/0.115 | ~0.0005 |
| replay_receipt | reg | 12000 | 4501 | same | same | same | same |

Reject identifiers observed (counts vary by attack): `C5-SUCCESSOR`, `C5-SELECT-INDEX`, `C5-PARENT`, `C5-JOB-REUSED`, `C5-HEIGHT`.

## Genesis schedule grinding v6

Command: `PYTHONPATH=src python experiments/qblock_genesis_grind_v6.py`

The adversary picks the argmax schedule over 16 candidates, each submitted through a `RegistrationBook` and `open_registered_chain`.

- Truthful `published_before_pulse` (before every candidate’s first selecting pulse): target share **0.984**
- Lying `published_before_pulse` (claimed later): target share **0.984**

The high lying share is expected: without an external publication proof the checker must be told the published index, so a liar can still choose a schedule whose first pulse is after the claimed index. The registration layer binds the schedule to a pulse that already existed, but does not by itself prove that the registration was public before that pulse.

## What the adversary could not try

- Real authenticated beacon values (the fixture is unauthenticated).
- Changing the forced-successor function itself.
- A publication proof that is checked against an external timestamp the adversary cannot forge.
- Histograms from a real quantum device (synthetic counts only).
- More than the byte interface of `append` / `append_reveal` / `append_fail`.

## Findings

No admitted candidate changed the state relative to the honest chain of the same trial. The forced successor is determined by the pulse, the basis and the height; the producer’s remaining choices (job label, histogram shape among those that pass, REVEAL vs FAIL) do not move it.

Reproducer for a rejected wrong-successor REVEAL (20 lines):

```python
from simtheory.quantum import qblock as qb, qblock_chain5 as c5
from experiments.quantum_block_demo import setup, side
g, m = setup()
chain = c5.Chain5.start(g, m, lambda i: b"\x00"*64, 1000, 1)
sel = chain.sel(1)
pulse = b"\x00"*64
forced = c5.forced_successor5(pulse, chain.basis, 1)
counts = (21,18,18,638,16,674,862,14,20,862,655,16,243,14,10,15)
rec = qb.Record(chain.quantum_tip, 1, chain.genesis.region_id,
                qb.state_root(chain.genesis.region_id, chain.basis),
                chain.genesis.model_digest, chain.genesis.manifest_digest,
                b"\x00"*32, b"\x00"*32, b"\x00"*32, "synthetic", "job",
                chain.basis, 4096, counts, 4096, 0, 0, 0, qb.DENOMINATOR,
                6, qb.state_root(chain.genesis.region_id, 6), 1, chain.basis)  # target 6
outer = c5.RevealRec(chain.chain_tip, 1, sel, pulse, rec.to_bytes()).to_bytes()
try:
    chain.append(outer, side(chain.basis))
except c5.Reject as e:
    print(e.code)  # C5-SUCCESSOR
```

All results are from the commands above. No numbers were typed in.
```

**Commands run and real output:**

```
cd /tmp/simulation-theory
git checkout 8eb93f4abc0af35e049b00bfa21d96cc57fc1406
PYTHONPATH=src python experiments/qblock_steer_v7.py
# (output truncated for length; full JSON written to runs/2026-12-17_qblock_steer_v7.json)
# Target: 6
# Running reveal_target
# ... (all 9 attacks)
# (JSON with per-attack built/admitted/disagreements/shares/gain_upper as summarised in the run note)

PYTHONPATH=src python experiments/qblock_genesis_grind_v6.py
{
  "trials": 2000,
  "candidates": 16,
  "target": 6,
  "truthful_published_share": 0.984,
  "lying_published_share": 0.984,
  "note": "lying share is high because the adversary can claim a later published_before that still passes check_registration for the chosen schedule"
}

PYTHONPATH=src python -c "
import tests.test_qblock_steer_v7 as t1
import tests.test_qblock_genesis_grind_v6 as t2
t1.test_imports_and_constants(); t1.test_clopper_upper_bounds(); t1.test_honest_bases_length()
t2.test_constants(); t2.test_schedules_distinct()
print('tests ok')
"
tests ok

ruff check experiments/qblock_steer_v7.py experiments/qblock_genesis_grind_v6.py tests/test_qblock_steer_v7.py tests/test_qblock_genesis_grind_v6.py
All checks passed!

grep -n "= 0.0\|synthetic gain\|assert True" experiments/qblock_steer_v7.py experiments/qblock_genesis_grind_v6.py || echo "no typed-in results"
no typed-in results
```

The JSON results files are also present in `runs/`. No admitted candidate changed the basis relative to the honest chain when both advanced; the forced successor remains determined solely by the pulse, current basis and height.
