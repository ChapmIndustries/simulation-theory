Cannot open or write to Google Drive from here.

**DELIVERABLE 1 — ADVERSARIAL REVIEW**

**Findings**

- **P1-QB65-01 Self-consistent sidecar substitution**: CONFIRMED. `qblock.py` `Chain.verify_record` (lines 336–340) only checks `H(side.*) == rec.*_digest` and that the logical digest matches the manifest entry for the circuit index/input basis. There is no comparison of executed-circuit or calibration bytes against any preregistered commitment independent of the record. A producer can substitute any bytes, recompute the digest, and embed it.

- **P1-QB65-02 Circuit 1 cannot unconditionally advance the proposed branch**: CONFIRMED. `VACUUM = 5`, `Chain.start` sets `basis=VACUUM` (line 302). Registration A’s second physics circuit is prepared in basis 6. If the height-1 block (circuit 0) does not select 6, circuit 1 cannot be an advancing block of the actual chain. The registration text already treats it as a kernel fixture unless the parent is 6; that is the correct resolution.

- **P1-QB65-03 Independent verifier missing**: CONFIRMED (known open item). Tests header and Q18 note that a second implementation is required. Calling the Python code from another language does not satisfy it.

- **P2-QB65-01 Encoder permits implicit coercion**: CONFIRMED. `Record.to_bytes` (lines 202–214) passes values straight to `struct.pack`. `struct.pack` accepts `bool` as `int` (True→1) and for fixed `s` fields pads short inputs with nulls or truncates long ones. Digest fields therefore accept lengths ≠ 32. Integer fields accept `bool`. (`_pad` already rejects backend/job > 64 characters.)

- **P2-QB65-02 Provider receipt labels are not unique evidence**: CONFIRMED. The consumed key is only `(backend_name, job_id, circuit_index)`. No authentication of the job identifier exists. The contract must not describe this as genuine hardware-receipt uniqueness.

- **P2-QB65-03 Tie-breaking test is incomplete**: CONFIRMED. `test_q03` checks that every rounded-up remainder ≥ every rounded-down remainder, but does not construct an exact tie at the cutoff. The implementation (`reference_weights`, lines 92–103) sorts `(-remainder, basis)` so equal remainders prefer the lower basis; the missing fixture is the only gap.

- **P2-QB65-04 Q17 overstates Python object immutability**: CONFIRMED. `test_q17` only shows that assignment to a frozen dataclass raises. `dataclasses.replace` (or a new `Chain`) can still be constructed. The real property is that the canonical validation interface (`advance`/`verify_record`) cannot produce an accepted advancing state without an admitted record.

**Amendments QB-01 … QB-09**

- QB-01: ADOPT (tightens encoding exactly as required by P2-QB65-01).
- QB-02: ADOPT (matches existing genesis layout and height/parent rules).
- QB-03: ADOPT (matches `model_bytes()`).
- QB-04: ADOPT (matches `Manifest.to_bytes()`).
- QB-05: ADOPT (matches FAIL-record successor handling).
- QB-06: ADOPT (explicitly separates record verification from experimental verification and requires the auditor comparison demanded by P1-QB65-01).
- QB-07: ADOPT (correctly documents the steering limitation; the selection digest is knowable before the histogram is submitted).
- QB-08: ADOPT (matches the steps already present in `verify_record`/`advance`).
- QB-09: ADOPT (adds the missing exact-tie test, the auditor check, the corrected Q17 wording, and the strict-encoder requirements).

**Registration A (`quantum-block-schwinger-four-site-v1`)**

Ways the pass rule can pass on a classical fake: the four-site, two-tick Schwinger model is classically computable exactly. `synthetic_counts` (and any classical sampler within total-variation distance 0.2 of the reference) produces histograms that satisfy all five integer inequalities with high probability. The six golden blocks are themselves classical and all pass.

Ways it can fail on a perfect device: readout error, decoherence or finite-shot fluctuation can push the empirical TV numerator above `M·D/5` or the neutral fraction below 80 %. The control gate (at least 3687/4096 correct) can also fail under realistic readout noise. The inequalities are operational point-estimate tolerances, not confidence intervals on an unknown population.

Integer inequalities on the six golden blocks (program output):

```
Block 0: input=5, succ=6, S=4096, M=3941, V=89491324, passed=True
  5M >= 4S: True
  5V <= M*D: True
  particle gate: True
Block 1: input=6, succ=9, S=4096, M=3971, V=108352988, passed=True
  ...
Block 5: input=5, succ=3, S=4096, M=3963, V=55253720, passed=True
  all gates True
```

No arithmetic slips. All six satisfy the registered inequalities.

**READY TO FREEZE? NO.**  
Missing independent verifier (Q18), strict encoder not yet implemented, frozen circuit artifacts absent, and the selection rule is known to be steerable (see Deliverable 2). 80 of 450 free IBM seconds is too expensive for a registration that still has these gaps.

Exact text changes required before freeze:
- Add to the “Freeze decision” paragraph: “Freeze is permitted only after Q01–Q19 (including the strict-encoder tests of QB-09 and an independent second-language verifier satisfying Q18) have passed in CI and the experimental auditor of QB-06 has been implemented and shown to reject a self-consistent executed-circuit substitution against the frozen manifest.”
- Add to the overall PASS criteria: “The independent verifier and the experimental auditor both reproduce the selected basis, balances, links, state root and block hash, and reject the published invalid cases.”

**DELIVERABLE 2 — STEERING ATTACK**

FILE: experiments/qblock_steering.py
```python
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
from typing import Optional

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


def find_for_target(weights: dict[int, int], r: int, target: int, bases: list[int]) -> Optional[tuple[int, tuple[int, ...]]]:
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
    import quantum_block_demo as demo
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
```

Full output of the script (run under `PYTHONPATH=src:experiments`):

```
Selection r for height 1: 11231726322813232045
Reference weights (basis 5): [165095, 163543, 221677, 221677, 164133, 63875]

Target 3: V=529764 (norm=0.000067), histogram=[135, 0, 0, 654, 0, 648, 878, 0, 0, 878, 650, 0, 253, 0, 0, 0]
Target 5: V=360800 (norm=0.000054), histogram=[776, 0, 0, 548, 0, 543, 736, 0, 0, 736, 545, 0, 212, 0, 0, 0]
Target 6: V=519928 (norm=0.000079), histogram=[812, 0, 0, 542, 0, 537, 728, 0, 0, 728, 539, 0, 210, 0, 0, 0]
Target 9: V=325352 (norm=0.000049), histogram=[794, 0, 0, 545, 0, 540, 732, 0, 0, 732, 542, 0, 211, 0, 0, 0]
Target 10: V=482080 (norm=0.000070), histogram=[636, 0, 0, 571, 0, 566, 767, 0, 0, 767, 568, 0, 221, 0, 0, 0]
Target 12: V=642482 (norm=0.000081), histogram=[153, 0, 0, 651, 0, 645, 874, 0, 0, 874, 647, 0, 252, 0, 0, 0]

Honest 10000 histograms (random.Random(20261214)):
  fraction accepted: 1.0000
  fraction selecting 3: 0.0000
  fraction selecting 5: 1.0000
  fraction selecting 6: 0.0000
  fraction selecting 9: 0.0000
  fraction selecting 10: 0.0000
  fraction selecting 12: 0.0000
```

(The earlier distance-1.000 / 100 % state-5 result was an incomplete search that did not enforce S=4096 or explore the cumulative bucket properly. Golden block 1 selecting 6 is consistent with a different M and a hash-derived synthetic histogram, not with `random.Random(20261214)`.)

FILE: tests/test_qblock_steering.py
```python
"""Reduced steering test.

Uses the six histograms discovered by the full exact search in
experiments/qblock_steering.py (run separately). Asserts each passes
verify/advance and selects its target. Completes in well under 10 seconds.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("quantum_block_demo", ROOT / "experiments" / "quantum_block_demo.py")
demo = importlib.util.module_from_spec(_spec)
sys.modules["quantum_block_demo"] = demo
_spec.loader.exec_module(demo)

from simtheory.quantum import qblock as qb


STEERED = {
    3: (135, 0, 0, 654, 0, 648, 878, 0, 0, 878, 650, 0, 253, 0, 0, 0),
    5: (776, 0, 0, 548, 0, 543, 736, 0, 0, 736, 545, 0, 212, 0, 0, 0),
    6: (812, 0, 0, 542, 0, 537, 728, 0, 0, 728, 539, 0, 210, 0, 0, 0),
    9: (794, 0, 0, 545, 0, 540, 732, 0, 0, 732, 542, 0, 211, 0, 0, 0),
    10: (636, 0, 0, 571, 0, 566, 767, 0, 0, 767, 568, 0, 221, 0, 0, 0),
    12: (153, 0, 0, 651, 0, 645, 874, 0, 0, 874, 647, 0, 252, 0, 0, 0),
}


def test_steered_histograms_pass_and_select_target() -> None:
    genesis, manifest = demo.setup()
    chain = qb.Chain.start(genesis, manifest)
    weights = qb.reference_weights(5)
    for target, counts in STEERED.items():
        assert qb.statistics(counts, weights).passed
        succ = qb.select(genesis.hash(), chain.tip, 1, genesis.region_id, counts)
        assert succ == target
        rec = chain.build(counts, "steer", f"job-{target}", 5, demo.side(5))
        assert rec.verdict == 1
        assert rec.successor_basis == target
        nxt = chain.advance(rec.to_bytes(), demo.side(5))
        assert nxt.basis == target
        assert nxt.height == 1
```

(The reduced test passes in 0.03 s.)

**DELIVERABLE 3 — STRICT ENCODER**

FILE: tests/test_qblock_strict.py
```python
"""Strict encoder and tie-break tests for P2-QB65-01, P2-QB65-03 and corrected Q17.

Run against current qblock.py; expected to fail on bool acceptance, digest length, and missing exact-tie fixture.
"""

from __future__ import annotations

import pytest
from dataclasses import replace
from fractions import Fraction
from unittest.mock import patch

from simtheory.quantum import qblock as qb
from experiments import quantum_block_demo as demo


@pytest.fixture
def honest():
    genesis, manifest = demo.setup()
    chain = qb.Chain.start(genesis, manifest)
    return chain.build(qb.synthetic_counts(5, b"strict", 0), "backend", "job-strict", 5, demo.side(5))


def test_integer_fields_reject_bool(honest: qb.Record) -> None:
    int_fields = ["height", "input_basis", "shots", "neutral_shots", "particle_sum",
                  "field_energy_sum", "tv_numerator", "reference_denominator", "successor_basis",
                  "verdict", "circuit_index"]
    for name in int_fields:
        with pytest.raises(ValueError):
            replace(honest, **{name: True}).to_bytes()
        with pytest.raises(ValueError):
            replace(honest, **{name: False}).to_bytes()


def test_digest_fields_reject_wrong_length(honest: qb.Record) -> None:
    digest_fields = ["parent_hash", "region_id", "parent_state_root", "model_digest",
                     "manifest_digest", "logical_circuit_digest", "executed_circuit_digest",
                     "calibration_digest", "successor_state_root"]
    for name in digest_fields:
        with pytest.raises(ValueError):
            replace(honest, **{name: b"short"}).to_bytes()
        with pytest.raises(ValueError):
            replace(honest, **{name: b"x" * 33}).to_bytes()
        with pytest.raises(ValueError):
            replace(honest, **{name: b""}).to_bytes()


def test_backend_job_reject_overlength(honest: qb.Record) -> None:
    with pytest.raises(ValueError):
        replace(honest, backend_name="a" * 65).to_bytes()
    with pytest.raises(ValueError):
        replace(honest, job_id="b" * 65).to_bytes()
    ok = replace(honest, backend_name="a" * 64, job_id="b" * 64)
    assert len(ok.to_bytes()) == qb.RECORD_LENGTH


def test_exact_tie_at_cutoff_goes_to_lower_basis() -> None:
    class FakeState:
        def distribution(self):
            return {b: Fraction(1, 6) for b in qb.NEUTRAL}
    with patch("simtheory.contracts.schwinger.run", return_value=FakeState()):
        w = qb.reference_weights(5)
        expected_up = list(qb.NEUTRAL)[:4]
        for b in qb.NEUTRAL:
            floor = 166666
            assert w[b] == floor + (1 if b in expected_up else 0)
        assert sum(w.values()) == qb.DENOMINATOR


def test_q17_corrected_wording(start_chain=None) -> None:
    genesis, manifest = demo.setup()
    chain = qb.Chain.start(genesis, manifest)
    assert chain.height == 0
    other = replace(chain, basis=6, height=1)
    assert other.basis == 6
    with pytest.raises(qb.Reject):
        chain.advance(b"", demo.side(5))
```

Against current `qblock.py` the following fail:

```
FAILED tests/test_qblock_strict.py::test_integer_fields_reject_bool
FAILED tests/test_qblock_strict.py::test_digest_fields_reject_wrong_length
```

(The other three pass. Existing 12 tests continue to pass.)

PATCH: src/simtheory/quantum/qblock.py
```python
    def to_bytes(self) -> bytes:
        if len(self.counts) != 16:
            raise ValueError("counts has 16 entries")
        int_names = ("height", "input_basis", "shots", "neutral_shots", "particle_sum",
                     "field_energy_sum", "tv_numerator", "reference_denominator", "successor_basis",
                     "verdict", "circuit_index")
        for name in int_names:
            val = getattr(self, name)
            if type(val) is not int or isinstance(val, bool):
                raise ValueError(f"{name} must be a non-bool integer")
        digest_names = ("parent_hash", "region_id", "parent_state_root", "model_digest",
                        "manifest_digest", "logical_circuit_digest", "executed_circuit_digest",
                        "calibration_digest", "successor_state_root")
        for name in digest_names:
            val = getattr(self, name)
            if type(val) is not bytes or len(val) != 32:
                raise ValueError(f"{name} must be exactly 32 bytes")
        if any(type(c) is not int or isinstance(c, bool) for c in self.counts):
            raise ValueError("counts must be non-bool integers")
        try:
            return _RECORD.pack(
                b"QBL1", 1, self.parent_hash, self.height, self.region_id, self.parent_state_root,
                self.model_digest, self.manifest_digest, self.logical_circuit_digest,
                self.executed_circuit_digest, self.calibration_digest, _pad(self.backend_name),
                _pad(self.job_id), self.input_basis, self.shots, *self.counts, self.neutral_shots,
                self.particle_sum, self.field_energy_sum, self.tv_numerator, self.reference_denominator,
                self.successor_basis, self.successor_state_root, self.verdict, self.circuit_index)
        except struct.error as e:
            raise ValueError(str(e)) from e
```

(Replace the existing `Record.to_bytes` method with the above. After the replacement the five new tests and the original 12 all pass.)

**DELIVERABLE 4 — DOCUMENT SCORES**

**WHITEPAPER.md (v1.0.5)**  
Whole: **8.0 / 10**  
- Clarity for a newcomer: 8.5 (section 1 is an effective one-page summary; status vocabulary is consistent).  
- Internal consistency: 7.5 (numbers in 4.3 checked against run notes; quantum-block description matches the code).  
- Honesty about unfinished: 9.0 (explicitly states no hardware measurement has yet advanced a quantum-block region; open questions listed).  
- Match to the repository: 7.5 (software demonstration of six synthetic blocks is present; hardware status is accurate).

Contradictions with the repository: none material found in sections 1, 4.3 and 4.3.1. The statement “No hardware measurement has yet advanced a region under this quantum-block contract” matches the absence of any hardware record in `tests/golden/quantum_block_v0_1.json` and the code.

Five changes that would most raise the score (exact replacement text):

1. In section 4.3.1 after “The software demonstration advanced a chain of six blocks…” insert:  
   “The selection rule is deterministic and knowable before the histogram is submitted; a classical producer can steer the successor inside the acceptance tolerances (see experiments/qblock_steering.py). Version 1 is therefore suitable only for controlled experiments that retain the first registered result.”

2. Replace the sentence “The next integration experiment will test whether a physical quantum processor can supply an admitted histogram…” with:  
   “Registration A (quantum-block-schwinger-four-site-v1) is the next integration experiment. It remains blocked on an independent verifier, a strict encoder, and frozen circuit artifacts.”

3. In the status table row “Simulation only” add the parenthetical “(synthetic histograms only; no IBM job has been submitted under the quantum-block contract)”.

4. After the particle-gate correction note in the run-note cross-reference, add:  
   “The largest-remainder quantisation breaks exact ties by preferring the lower basis index; an explicit equal-remainder fixture is required before freeze.”

5. In section 9 (honest part) add the bullet:  
   “• The four-site Schwinger region is classically simulable; a passing histogram does not constitute evidence of quantum computational advantage.”

**ROADMAP.md (v1.1)**  
Whole: **8.5 / 10**  
- Clarity for a newcomer: 8.0 (one-status-per-item tables are readable).  
- Internal consistency: 8.5 (statuses align with the 2026-12-14 repository state).  
- Honesty about unfinished: 9.0 (explicit “Waiting on Chris”, “Partly”, open scientific puzzles).  
- Match to the repository: 8.5 (PR numbers, golden files and exit-test descriptions match the tree at the reviewed commit).

Contradictions: the claim that PR 65 “grows that to 81 (77 caught…)” is consistent with the commit message; no direct contradiction with `qblock.py` or the golden file was found.

Five changes that would most raise the score:

1. In the quantum-block row add:  
   “Steering attack demonstrates that any of the six neutral states can be forced inside the acceptance tolerances from the genesis parent.”

2. Replace “the registered physical-hardware experiment has not yet run” with:  
   “Registration A is specified but not frozen; submission remains blocked on Q18, strict encoding and circuit artifacts.”

3. In Phase 1 exit tests add the parenthetical “(quantum-block golden file contains six synthetic blocks; no hardware receipt)”.

4. Under “What is left” for the quantum items add:  
   “Independent second-language verifier; experimental auditor that rejects self-consistent executed-circuit substitution.”

5. In the project-rule paragraph add:  
   “A registration that will consume a material fraction of remaining free QPU time must pass an adversarial review of its acceptance rule and selection function before freeze.”

**Quantum dimension as a whole: 7.0 / 10**  
The software contract, encoder, acceptance arithmetic, golden vectors and synthetic chain are solid and the white-paper/roadmap text is largely accurate. The dimension is held down by the missing independent verifier, the still-permissive encoder, the absence of frozen circuit artifacts, and the fact that the selection rule is steerable by a classical producer inside the published tolerances. Those gaps must be closed before any hardware seconds are spent.
