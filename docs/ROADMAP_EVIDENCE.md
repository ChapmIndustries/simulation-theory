# Roadmap evidence record (for builders), v1.5

## 2026-12-19 update

This section supersedes dated status claims below. The v1.3 record remains as a snapshot, including its old plans and scores. Current deadlines are in `docs/ROADMAP.md`.

### Phase 5. How the choice of state changed

A supplier reports quantum outcomes. A commitment seals a promise to reveal data later. A beacon publishes random values called pulses. A chain links successive blocks. The target shares below come from separate experiments with different starting conditions.

- **Chains 1 and 2.** The first selection rule allowed complete control. Sealing the measurement before the pulse still allowed a gain of 0.0999 under rule 2. The earlier estimate near 0.01 searched shifts of only 30 shots. With failure leaving the state unchanged, ten retries raised the target share from 0.2225 to 0.9385. See `runs/2026-12-15_qblock_select2_audit_frozen_circuits.md` and `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`.
- **Chain 3.** Failure and disclosure advance identically. Backdating still worked. In 400 trials the measured disclosure shares for 1, 4, 16 and 64 candidates were 0.250, 0.660, 0.9925 and 1.000. The old summary used 0.2475, the one-candidate prediction. See `runs/2026-12-15_qblock_chain3_backdate.md`.
- **Chain 4.** An honest witness rejected 200 of 200 backdated promises. Collecting several genuine signatures early and choosing later raised the share from 0.205 to 0.625 with four promises and 0.970 with sixteen. The original checks missed stored-field discrepancies. Keep this design for comparison. The one-promise-per-parent alternative remains untested. See `runs/2026-12-15_qblock_chain4_presign.md`.
- **Chain 5.** Block h uses pulse start + h × stride. Only that pulse, the current state and height choose the successor. Measurements affect verification. A missing pulse stops progress. Selective reporting can bias the verified subset. Across 2,000 trials per row with 16 schedules, late choice hit 98.20%, blind choice 21.00% and advance registration 22.10%. The test supplied the publication time. See `runs/2026-12-16_qblock_chain5_beacon_schedule.md` and `runs/2026-12-16_qblock_chain5_review_fixes.md`.
- **Registration 6 (QRG6).** This layer binds the pulse source and experiment rules to Chain 5. It retains the same selection rule. Conflicting registrations are refused and pulse conflicts suspend the chain. The 47 tests passed. Six blocks replayed with 20 historical NIST public pulses and simulated counts. The trusted publication list was artificial. See `runs/2026-12-17_qblock_registration6_beacon_attack.md`.

### Review accounting

The first review logged 12 findings including three blockers. The roadmap counts ten tested remedies on December 16, plus the paired steering correction P1-C5-09 on December 17. That makes **11 with tested fixes and one pending independent clearance**, P2-C5-12, the checklist binding real results to the declared device, circuits and attempt history. A tested remedy can cover only part of a finding. The initial registration fix in P1-C5-08 left identity and binding work.

The stricter December 16 reassessment at an earlier code state rated the original twelve as seven closed, three partial and two open. It separately added 11 findings including four blockers. Fixes covered editable circuit lists, malformed attachments and starting records, and a redundant lookup. Full independent conformance and steering coverage still require review. See `runs/2026-12-16_qblock_beacon_go_second_review.md`.

- The corrected comparison advanced both chains before scoring. Nine attacks × 500 pairs on each of two paths gave zero disagreements at each of three heights. The one-sided 95% upper bound on gain per attack and height was 0.0060. See `runs/2026-12-17_qblock_steer_v7.md`.
- The independent Go checker progressed from 21 to all 30 rejection decisions and reached 150 checks. Of 728 edits, 203 still gave the same rejection and 35 the same successor. Earlier tests also rejected unchanged copies. The repaired tests include controls. See `runs/2026-12-17_qblock5_go_verifier_round3.md` and `runs/2026-12-17_qblock5_go_verifier_round4.md`.

### Hardware admission (QRG6-HW)

- **December 18, v0.1.** Claude ran the initial 23 tests and repaired the simulated run. Later fixes reject results dated before intent and save results before pulse lookup so waiting never requires a new job. Test time proofs and simulated Fez cannot establish execution. See `runs/2026-12-18_qrg6_hardware_profile.md`.
- **December 19, v0.2.** Rebuilding all 16 counts from the provider response defeated the edited-count attack A9. The three suites passed 72 tests. Missing resume files now cause controlled refusal. Both OpenTimestamps and Rekor with a timestamp authority must bound publication of the same registration before selection. See `runs/2026-12-19_qrg6_hw_v0.2.md` and `docs/CONTRACT_QRG6_Hardware_v0.2.md`.
- **Retrieval.** The 46 offline tests cover simulated requests and replay. No live job was read or submitted. Two operators need independent identities in one account, explicit private=false and matching canonical results and counts. Copies can agree without independent retrieval. IBM does not sign these bytes. See `runs/2026-12-19_ibm_readonly_rehearsal.md`.
- **Before submission.** Require live retrieval, a compatible response format, independent attack review, real publication verifiers, authenticated pulses, durable uniqueness and quarantine records, and an independent auditor. Require direct comparison of the original response bytes for the hardware audit even if the rehearsal accepts formatting differences. Disclose every attempt and all verified, unverified and missing heights. Permanent pulse gaps or conflicts quarantine the registration. Hidden accounts remain outside the check.

## Archived v1.3 record

This file is the technical record behind `docs/ROADMAP.md`. Until v1.2 it was Part 2 of that file; v1.3 moved it here unchanged except for the corrections listed next, so that the roadmap itself can be read by a newcomer on its own. "Part 1" below means `docs/ROADMAP.md`.

### Changes in v1.3 (2026-12-15, 8 AM ET run)

- Gemini's first-time reading of v1.2 (5.5 whole, 5.5 for Part 1 alone; raw text in `handoff/raw/RAW_Roadmap_v1.2_NewcomerRead_Gemini_2026-12-15.md`) listed twelve places where the two parts or two sections disagreed. Corrected here: the roadmap score (the scorecard row is 5.5, the lower outside score of v1.2: Grok 7.0 on v1.1.1 as a builder, Gemini 5.5 as a first-time reader; the 6.5 and 6.0 figures further down are the history of that row); the companion white paper is v1.0.6 in `docs/WHITEPAPER.md`; Phase 2 Exit Test 7 asks for storage growing no faster than `T^2` and the measured exponent 1.89 meets it; Phase 1 Exit Tests 5 and 6 are marked with what they do and do not cover; the 15-minute figure in Phase 6 is the time to a running demonstration, while 15 to 30 minutes is the whole session per tester.
- Gemini's first-time reading of v1.3 (`handoff/raw/RAW_Roadmap_v1.3_NewcomerRead_Gemini_2026-12-15.md`): 7.5 whole (clarity 7.5, consistency 6.5, honesty 9.0, plan 8.0). Its four contradictions and its list of what a newcomer misses are answered in v1.3.1 of `docs/ROADMAP.md`. The scorecard row stays at 6.0 until Grok's builder score of v1.3.1 is in.
- Quantum block, new code from Grok, run here before commit: [`archived: src/simtheory/quantum/qblock_chain2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_chain2.py) (COMMIT, REVEAL and FAIL records for selection rule 2, commit at pulse p and selection at pulse p+2, injected beacon lookup; 38 tests, 20 seeded faults all caught, golden file [`archived: experiments/golden/qblock_chain2_golden.json`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/golden/qblock_chain2_golden.json) regenerated here with the sha256 Grok reported) and [`archived: src/simtheory/quantum/qblock_select3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_select3.py) (selection rule 3: the histogram is only a pass or fail gate and the successor is drawn from the exact reference weights by the beacon, so shaping a passing histogram gains exactly nothing; [`archived: experiments/qblock_steering_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_steering_v3.py) re-measures rule 2 at +0.0999 and rule 3 at 0).
- New finding by Claude, [`archived: experiments/qblock_abort_retry.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_abort_retry.py) with [`archived: tests/test_qblock_abort_retry.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_abort_retry.py): in `qblock_chain2` a FAIL leaves the quantum state unchanged and job labels are free, so a producer can decline to reveal and draw again. Measured through the real chain code over 2,000 trials from the vacuum state: the chance of reaching state 6 rises from 0.2225 with no retries to 0.388, 0.6465 and 0.9385 with 1, 3 and 10 retries (formula 1 - (1 - p)^(r+1): 0.3955, 0.6346, 0.9372). The attack is visible only as FAIL records. Rule 3 inside the same chain would have the same weakness. Planned fix (chain 3, not built): the successor depends only on the committed digest and the selecting pulse, and a FAIL applies that same successor marked unverified, so withdrawing changes nothing; exit criteria then count the fraction of verified blocks.
- Decided by team, Chris may override: Registration A will use selection rule 3 inside chain 3. The claim changes from "the measurement chooses the successor" to "a verified measurement licenses the step; the successor is drawn from the exact Born weights by a public beacon". Reason: any rule in which the reported histogram chooses the successor has a per-block bias equal to the acceptance tolerance (0.10 here), and the tolerance cannot be tightened below device noise. Grok's whole-dimension Quantum score after rule 3 is 6.0 (was 7.0); ChatGPT preferred keeping rule 2 with a stated bias budget (its 16,000-word draft contract is in `handoff/raw/RAW_ContractQuantumBlock_v0.2_Reply2_ChatGPT_2026-12-15.md` and is not adopted: its record layouts of 549, 513 and 351 bytes do not match the tested code's 209, 688 and 77).
- Settlement court round 6 from Grok (test files only, module unchanged from round 5): 48 named tests pass, property tests pass, 34 of 36 seeded faults are caught (the two survivors are constant changes whose named tests do not assert the value). The fault harness rewrites the module file in place, which is not safe in CI. Files stay under `handoff/settlement_court/`; ChatGPT's adversarial review of round 5 returned nothing and was sent again.

## Evidence record (formerly Part 2)

### Document identity and history

- History: `docs/HISTORY.md`.
- The roadmap was rewritten by Gemini from v1.0.5, using one status per item and moving history out of the main roadmap.
- Claude fact-checked and published that rewrite on 2026-12-14.
- v1.1.1 (2026-12-14 9 PM ET) added a one-page summary and reading guide.
- It incorporated the v1.1 reviews by Grok (8.5) and Gemini reading as a newcomer (4.5).
- v1.2 separates the newcomer guide from the technical evidence record.
- Companion document: white paper v1.0.6 (`docs/WHITEPAPER.md`).
- Repository: https://github.com/ChapmIndustries/simulation-theory
- Repository-state baseline inherited from v1.1.1: 2026-12-14 2 PM ET.
- The working roadmap was signed off by the team, with Chris retaining override authority.
- The earlier one-page summary was written by Gemini as a first-time reader on 2026-12-14, then checked and updated by Claude.

This revision changes the presentation of the inherited evidence. ChatGPT wrote the two-layer text from v1.1.1 at commit `869e414`; Claude checked by script that every number of v1.1.1 is still present and that no new number was introduced, then added the dated block below.

### Changes after the v1.1.1 baseline (added by Claude at the 2026-12-15 2 AM ET run)

Where this block and the inherited record below disagree, this block is newer.

- Settlement court. The automated review of pull request 67 found five faults in the round 3 `pos_contract` module (four serious, one moderate). All five were reproduced, and the module and its tests were removed from `src/` and `tests/`. Grok's round 5 module passes the five reproducing cases and the 40-seed stream test, but 10 of the 24 seeded faults are not caught by the tests it names, so it stays under `handoff/settlement_court/` and is not counted as done.
- Second-language verifier. `impl/go/qblock/main.go` (written by ChatGPT, built unchanged, 9 tests, run in CI) closes that open item.
- Selection that cannot be steered. [`archived: src/simtheory/quantum/qblock_select2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_select2.py) (written by Grok) makes the producer commit to the histogram before a public beacon value picks the successor. [`archived: experiments/qblock_steering_v2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_steering_v2.py) measures what an attacker can still do over 100,000 beacon values: the chance of a chosen target can be raised by up to 0.10 (for example from 0.2217 to 0.3217), against certainty under the first rule. The first figure published here, a gain of about 0.01, was wrong: the search had been too narrow, and the automated review of pull request 68 found the larger gain. The remaining bias comes from the tolerance of the acceptance rule and has to be dealt with in the contract. A commit that is never revealed must be recorded as a failed block that uses up the job label. This is code, not yet contract text: CONTRACT_QuantumBlock v0.2 is still to be written and reviewed, including how the commit time is proven.
- Experimental auditor. [`archived: src/simtheory/quantum/qblock_audit.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_audit.py) rejects a record whose circuit files are self-consistent but differ from the files fixed in advance, and a reused job label.
- Frozen circuits. `experiments/qblock_freeze_circuits.py` writes the seven OpenQASM 3 files of Registration A under `experiments/frozen_circuits_regA/` with their digests. `tests/test_qblock_frozen_physics.py` (written by Claude) confirms that each of the six physics circuits, simulated exactly, gives the contract's reference distribution to within 2 parts in 1,000,000.
- Reviews of v1.1.1 on 2026-12-14: Grok 7.0 as a builder, Gemini 5.5 as a first-time reader (7.0 for the opening pages alone). The roadmap row of the scorecard is 6.0 until a fresh first-time reading of v1.2.

### Status definitions

Every work item receives one of the following statuses. The scope of a completed item is stated in its evidence.

| Status | Definition |
| --- | --- |
| Done | The specified work is complete within its stated scope, and the result is recorded. |
| Done in simulation only | The specified work is demonstrated in single-machine simulations or local multi-process tests, not between separate physical machines. |
| Partly | Some required work exists, but implementation, testing, investigation or integration remains incomplete. |
| Waiting on Chris | Progress requires Chris's hardware, accounts, approval or participation; other preparatory work may also remain. |
| Not started | The implementation or test identified by the item has not begun, although a proposed design may exist. |
| Ran: passed | A registered test was executed and met its acceptance rule. |
| Ran: failed | A registered test was executed and did not meet its acceptance rule. |
| Ran: inconclusive | A registered test was executed but did not establish the proposed conclusion. |
| Ran: mixed result | A registered test passed in one condition or environment and failed in another. |

An item's implementation status is distinct from the outcome of an experiment recorded under that item.

Exit tests retain their inherited verdicts:

- **Met:** The specified acceptance requirement has been satisfied within its stated scope.
- **Met in simulation only:** The requirement has been satisfied in simulation, but not established between separate physical machines.
- **Partly met:** Some required conditions have been demonstrated, while others remain outstanding.
- **Not met:** The requirement has not been satisfied. The accompanying text distinguishes unrun tests from observed failures.

A phase is not complete merely because some of its items or exit tests are complete.

### Project operating rules

Every phase ends with a demonstration Chris can run and watch, together with measurable exit tests.

If a phase fails its exit test, the project stops and reconsiders before moving on.

Every exit test that a machine can check must run automatically.

Cheap regression tests run in continuous integration (CI), checking every code change. Long experiments and quantum-hardware experiments run once under registered rules committed before data inspection. CI subsequently re-checks their stored records.

Before freezing a registration that would consume a material share of the remaining free quantum-processor time, conduct an adversarial review of both its acceptance rule and selection function.

Calendar time is governed by access to Chris's hardware and accounts rather than agent effort.

---

## Phase 0: Agree the design

### Purpose and present position

Write the rules of the simulated world and subject them to independent adversarial review before implementation.

The initial design documents, core ledger specification, lattice-gas contract and prior-work review are complete and signed off.

### Work items

#### Design white paper and roadmap sign-off

**Status: Done**

Evidence:

- Grok scored v0.8 at 9.0/9.0.
- ChatGPT scored v0.8 at 9.0/9.0.
- The findings were incorporated into v1.0.
- The team signed off v1.0, with Chris retaining override authority.

Remaining work:

- Keep the documents aligned with the repository state.

#### Five foundational architecture decisions

**Status: Done**

Evidence:

The following decisions were made on 2026-12-12:

- Seeded airdrop genesis.
- Keyless cell accounts.
- 2D gas first.
- Off-chain ledger.
- Public repository.

Remaining work:

- None, unless Chris issues an override.

#### Core ledger specification

**Status: Done**

Evidence:

- `SPEC_CoreLedger` v0.3 was completed and incorporated into the repository.

Remaining work:

- None.

#### 2D lattice-gas contract

**Status: Done**

Evidence:

- ChatGPT completed `CONTRACT_LatticeGas_v0.1`.
- It contains the collision table, conservation proofs, sound and viscosity predictions, and worked examples.

Remaining work:

- None.

#### Prior-work research

**Status: Done**

Evidence:

- Gemini completed `RESEARCH_PriorWork_v0.1`.
- Its coverage includes lattice gases, quantum walks, proof-of-useful-work and randomness beacons.

Remaining work:

- None.

### Exit tests

**Exit Test 1: Met**

The white paper and roadmap must score 9.0 or higher in two consecutive outside review runs.

The recorded evidence is 9.0 / 9.0 by Grok and 9.0 / 9.0 by ChatGPT on v0.8.

Findings were incorporated into v1.0, which the team signed off with Chris's override authority preserved.

`CONTRACT_LatticeGas_v0.1` must also contain script-checkable worked examples.

`tests/test_lattice_gas_contract.py` runs the worked seven-cell examples and the wall example in CI.

---

## Phase 1: A 2D fluid on a ledger, box mode

### Purpose and present position

Build a flat simulated gas whose history consists of verifiable blocks that anyone can replay.

The core simulation, most validation work and the required sound and viscosity measurements are complete.

The larger cross-machine replay remains outstanding. The slow stress-correlation investigation is unresolved.

The successful sound and viscosity measurements do not establish that the separate stress-correlation prediction is correct.

### Work items

#### Core 2D lattice-gas ledger and replay tool

**Status: Done**

Evidence:

The following components are built:

- `Cell`, `Block` and `Ledger`.
- Merkle state root, a cryptographic fingerprint of the grid state.
- Seeded Airdrop genesis, which establishes the initial particle distribution.
- `tick()`.
- Replay tool.

Remaining work:

- None.

#### Conservation checks for empty, obstacle and driven flow

**Status: Done**

Evidence:

- CI verifies conservation on every commit.
- Momentum transferred to an obstacle is booked as obstacle impulse on every tick.

Remaining work:

- None.

#### Cross-machine and cross-language determinism

**Status: Waiting on Chris**

Evidence:

- 1,000 blocks at 32 × 32 matched across Python 3.11–3.13, C, JS and Go.
- Four 5,136-block forced chains matched across Python, C and Go.
- Forced-chain evidence: PR 46 via PR 55.

Remaining work:

- Run the 1,000-tick replay at 256 × 256 on Chris's PC.
- Estimated duration: approximately 10 minutes.

#### Tamper-rejecting validators and validation suite

**Status: Partly**

Evidence:

- Python, C and Go validators reject bad blocks in CI.
- PR 64 is merged.
- Its validation suite contains 510 tampered chains and 64 broken validators.
- Of those broken validators, 62 were caught and 2 were unreachable.
- PR 65, merged 2026-12-14, expands the broken-validator suite to 81.
- Of these, 77 were caught and 4 are listed as unreachable or equivalent.
- PR 65 also adds a checkpoint fault matrix: 7 of 9 caught, with 2 redundant.

Remaining work:

- Add a matching verification tool to the browser JS ledger.

#### Obstacle-flow demonstration and simple viewer

**Status: Done**

Evidence:

- The viewer renders density and flow around an obstacle.
- The particle count is conserved.
- Gas momentum plus obstacle impulse is conserved.

Remaining work:

- None.

#### Sound speed and shear viscosity measurements

**Status: Done**

Evidence:

| Quantity | Measurement | Prediction |
| --- | --- | --- |
| Sound speed | 0.7078 ± 0.0013 | 0.7071 |
| Shear viscosity | 0.692 ± 0.011 | 0.665 |

- Sound speed has a 0.25% direction spread.
- The viscosity measurements level off near 0.704.

Remaining work:

- None for the specified sound and viscosity exit criteria.

This completion status does not apply to the separate slow stress-correlation tests.

#### Slow stress-correlation finite-box scaling

**Status: Partly**

Evidence:

- Registered 36B-tick and 67B-tick tests ran (PR 45).
- The registered measured-input test ran (PR 53).
- The registered four-point test ran (PR 60).

Registered outcomes:

| Experiment | Outcome |
| --- | --- |
| Box-scaling tests, PR 45 | Ran: failed |
| Measured-input test, PR 53 | Ran: failed |
| Four-point test, PR 60 | Ran: inconclusive |

The discrepancy across box sizes remains unresolved.

Remaining work:

- Determine the mechanism behind the finite-box stress-tail shortfall.

### Exit tests

**Exit Test 1: Met**

Empty-box periodic runs must preserve exact integer particle count and momentum in every block over 1,000 ticks, and in every collision.

`tests/test_ledger.py` checks every one of the 64 cell states per collision and a 1,000-tick periodic box in CI.

**Exit Test 1b: Met**

Obstacle runs and ruleset-3 driven runs must preserve exact particle count and the following quantity in every block:

`gas momentum + obstacle impulse - force impulse`

Evidence:

- `tests/test_ledger.py`: a 300-tick obstacle run.
- `tests/test_forced_ledger.py`: 25 tests of driven flow.

Both are checked in CI.

**Exit Test 2: Partly met**

Required evidence:

- 1,000 blocks at 32 × 32 must match across container/CI Python 3.11–3.13 and across Python, C, JS and Go.
- Four 5,136-block forced chains must match across Python, C and Go.
- The 256 × 256 replay must match over 1,000 ticks on Chris's PC.

The smaller-grid and forced-chain comparisons have passed.

The larger replay on Chris's PC has not yet run.

**Exit Test 3: Met**

Measured sound speed:

`0.7078 ± 0.0013` lattice units per tick.

Predicted sound speed:

`0.7071`, or `1 / sqrt(2)`.

The measurement is within the 5% pass mark.

The direction spread is 0.25%, across at least 5 seeds, 2 box sizes and 3 directions.

**Exit Test 4: Met**

Measured shear viscosity:

`0.692 ± 0.011`.

Predicted viscosity:

`0.665`.

The measurement is within contract tolerance and was confirmed by a forced channel.

Measurements depend on wavelength and direction, levelling off near 0.704.

**Exit Test 5: Met for the Python, C and Go validators (the browser ledger's own verification tool is Milestone 1 work, not part of this exit test)**

Python, C and Go validators reject the following in CI:

- Bad-mass blocks.
- Bad-channel blocks.
- Bad-state-root blocks.
- Bad-impulse blocks.

JS explorer lesson 5 also demonstrates rejection.

The separate browser ledger verification tool remains outstanding.

**Exit Test 6: Met (it tests procedure: predictions registered before the data and failures published; the stress-correlation question itself is still open)**

Every physics claim beyond tests 3 and 4 must be pre-registered before data inspection.

Registered failures must be published as failures.

Published evidence includes:

| Experiment | Recorded measurements |
| --- | --- |
| PR 45 | 0.71 ± 0.29 and 0.57 ± 0.38 |
| PR 53 | 0.64 ± 0.27 and 0.51 ± 0.36; p = 0.003 |
| PR 60 | Unresolved four-point test |

This exit test measures scientific procedure and disclosure. It does not require every scientific prediction to pass.

---

## Phase 2: GPU speed and lazy light cones

### Purpose and present position

Reduce computation by calculating only the past light cone of an observation, rather than the entire world.

Use a graphics processing unit (GPU) to accelerate the simulation.

The 2D cone mathematics and memory proofs work on ordinary processors. The GPU implementation and 3D fluid implementations have not started.

### Work items

#### 2D lazy light-cone engine and checkpoints

**Status: Done**

Evidence:

- The NumPy cone engine and checkpoints are built.
- CI verifies that the cone matches the full box bit-for-bit in 2D.
- The measured crossover is at 0.4–0.8 box width.

Remaining work:

- None in 2D.

#### Moving-observer theorem and skin eviction

**Status: Done**

Evidence:

- The observer's computational cost equals one final cone.
- This is proved and confirmed in CI.
- Skin eviction retains the outer two cone shells.
- It passed 40/40 runs.
- Measured storage scaling: `T^1.89` bytes.

Remaining work:

- None in 2D.

#### RTX 5070 GPU kernel and GPU-versus-CPU check

**Status: Waiting on Chris**

Evidence:

- The Python reference implementation exists.
- The GPU library choice remains among CuPy, Numba-CUDA and Taichi.
- The kernel has not yet run on an RTX 5070.

Remaining work:

- Obtain Grok's library proposal.
- Implement the GPU kernel.
- Run the 1,000-tick match test on the RTX 5070.

The outstanding work includes agent implementation as well as access to Chris's hardware.

#### GPU speed and fingerprinting benchmarks

**Status: Waiting on Chris**

Evidence:

- The single-core CPU crossover is measured at 0.4–0.8 box width.
- The GPU benchmark has not run.
- The GPU hashing-cost share has not been measured.

Remaining work:

- Run the RTX 5070 STREAM-relative benchmark at `256^3`.
- Measure Merkle hashing cost.

#### 3D fluid tracks: FCHC and fixed-point LBM

**Status: Not started**

Evidence:

The proposed tracks are specified:

- Track 1: integer FCHC, a 24-direction 3D lattice gas.
- Track 2: D3Q19/D3Q27 lattice Boltzmann.

Remaining work:

- Obtain `PROPOSAL_3DRule` from ChatGPT and Grok.
- Implement the proposed tracks.
- Run the 3D physics tests.

#### Committed per-layer cone claims and observer accounts

**Status: Not started**

Evidence:

- A keypair-derived home cell is specified.
- Per-layer cone Merkle roots are specified.

Remaining work:

- Implement per-layer cone claims.
- Implement keypair observer accounts.
- Build the observer flight demonstration.

### Exit tests

**Exit Test 1: Not met**

GPU and CPU state roots must match bit-for-bit for 1,000 ticks.

The test has not started and awaits Chris's RTX 5070 PC.

**Exit Test 2: Met**

A region rendered in cone mode must match the same region from a large box run bit-for-bit.

This is verified in 2D in CI.

It has not yet been tested in 3D.

**Exit Test 3: Not met**

Both 3D tracks must achieve:

- Shear-wave decay within 5% of predicted viscosity across 3 directions.
- Sound speed within 5% of prediction.

Additional track-specific requirements:

- Track 1 must preserve exact conservation.
- Track 2 must pass an overflow-free stability map.

These tests have not started.

**Exit Test 4: Not met**

Publish the RTX 5070 benchmark in `03_Simulation_Runs`.

It must report:

- Cell updates/sec.
- Ticks/sec at `256^3`.
- Hashing cost.
- Performance relative to measured memory bandwidth.

The target is at least 30% of bandwidth, approximately 1 billion cell updates/sec.

Grok expects 400–800 million initially.

GPU testing has not started.

**Exit Test 5: Not met**

Measure Merkle hashing cost as a share of kernel time.

The budget is approximately 10%.

Use the measured share to determine cone-mode layer stride `s`.

The test has not started.

**Exit Test 6: Met**

For an observer moving at most 1 cell/tick, whole-history computation must equal the computation of one light cone for its final frame.

This is proved and confirmed by a pre-registered run in CI.

**Exit Test 7: Met**

Keeping only the outer two shells of an observer's past cone must cause zero recomputation and storage growing no faster than `T^2` (the measured exponent of 1.89 below meets this).

Evidence:

- 40 of 40 registered runs passed in CI.
- Measured byte exponent: 1.89.
- At `T = 128`, storage used 13x fewer bytes.
- Peak memory was 4.1x lower.
- Baseline storage grew with exponent 2.44, compared with the 2.5 advance threshold.

---

## Phase 3: Proof of Simulation

### Purpose and present position

Allow computers that are not assumed to be trustworthy to share simulation work.

The protocol uses unpredictable checks, duplicated calculations, financial deposits and penalties.

It has been demonstrated in single-machine simulations and local multi-process tests. It has not been demonstrated across two separate physical machines.

The unified settlement module exists and has tests, but it is not yet integrated into the running workers.

### Work items

#### Post-commit challenges, spot audits and bisection

**Status: Done in simulation only**

Evidence:

The `pos` and `pos_net` simulators confirm:

- Challenges are unpredictable before commitment.
- Lazy-cheater detection follows `1 - (1 - f)^k`.
- Merkle bisection can locate faults exactly using binary search over a hash tree.

Remaining work:

- Validate across separate physical machines.
- Validate in cone mode.

#### Split audit for sparse regions

**Status: Done in simulation only**

Evidence:

- The code of PR 50 reached main through PR 64.
- Half of the spot audits are spent on active cells.

Recorded catches:

| Active particles | Catches |
| --- | --- |
| 1 particle | 9,600/9,600 |
| 4 particles | 16,486/16,800 |

Remaining work:

- Test in multi-machine runs.

#### Audit overhead and region-size scaling

**Status: Done in simulation only**

Evidence:

PR 44 is merged, with 10/10 registered rows.

| Measurement | Result |
| --- | --- |
| Tie-hash cost at 40,000 cells, k = 64 | 0.941% |
| All-hash cost at 40,000 cells | 1.305% |
| All-hash cost at 57,600 cells | 0.922% |
| Total overhead with 10% duplicates | 10.6% |

Remaining work:

- Measure cone-mode audit overhead.
- Run the region-size sweep.

#### Box-mode historical rollback and dispute repair

**Status: Done in simulation only**

Evidence:

- Box-mode `rollback` repairs faults discovered after the original computation.
- Repair costs range from 0.04% to 14% of full replay cost.

Remaining work:

- Build dependency-graph rollback for overlapping cone-mode claims.

#### Signed sources, settlement and missed-commitment rule

**Status: Done in simulation only**

This status applies to the demonstrated protocol components. It does not establish that the replacement settlement module is fully integrated.

Evidence:

- PR 40 and PR 52, carrying PR 41, are merged.
- Fraud repayments: 489/489.
- Signature catches: 3,034/3,034.
- Attacked ticks left unharmed: 600/600.
- Recovered claims: 150.
- The missed-commitment penalty is fixed at 3,200 credits.

Unified settlement evidence:

- Grok wrote the `pos_contract` module from the settlement contract; it was later removed from `src/` after review (see the dated block at the top of Part 2) and is kept under `handoff/settlement_court/`.
- The unified settlement module is the replacement for PR 51.
- Claude checked 30 tests and 40 random event streams.

Those checks establish:

- Money is conserved after every event.
- Refusing an event leaves the state unchanged.
- Reconstructing the court from its journal produces the same state as the live court.

Remaining work:

- Integrate the unified settlement module into the running workers.
- Address the 5 of 24 seeded faults not caught by its tests.
- Anchor the end of the journal outside the file.

#### Auditor forced-error planting

**Status: Not started**

Evidence:

- Region-level forced errors for testing auditors have not been built.

Remaining work:

- Implement forced-error injection for auditors.
- Implement the corresponding slashing behaviour.

#### Two-machine stake-weighted run and dashboard

**Status: Waiting on Chris**

Evidence:

- Three OS processes ran on one machine.
- Stake-weighted assignment was not used.

Recorded economic figures:

- 8,517 vs. 7,500 minted credits.
- 9,045 with auditors.
- Verified-to-bare cost ratio of 16.6x at 256 cells.

Remaining work:

- Provision a second machine, using Chris's PC and a cloud container.
- Run the stake-weighted test.
- Build the dashboard.

### Exit tests

**Exit Test 1: Met in simulation only**

Challenges must be unpredictable before commitment.

The `pos` and `pos_net` simulators show that pre-computing only the audited cells fails.

**Exit Test 2: Met in simulation only**

Measured lazy-cheater detection through spot audits must match:

`1 - (1 - f)^k`

Agreement must be within statistical error over at least 1,000 trials.

`tests/test_pos.py` checks this in CI.

Trial counts are recorded in the Proof of Simulation run notes under `runs/`.

**Exit Test 3: Met in simulation only**

Merkle bisection must find a single corrupted cell in every duplicated region.

Under the conditions `d = 10%` and `h = 0`, a sneaky cheater attacking every tick must be caught within 44 ticks in at least 99% of trials.

General detection must agree with:

`1 - (1 - P_spot)(1 - d(1 - h))`

The tested conditions include cartel fractions `h = 50%` and `100%`.

Recorded single-cell catch rates per tick:

| Region size | Observed rate | Closed-form rate, where supplied |
| --- | --- | --- |
| 40,000 cells | 9.1% | 10.14% |
| 1,024 cells | 15.6% | Not supplied in the inherited roadmap |

**Exit Test 4: Met in simulation only**

Spot-audit tie-hash cost follows:

`6k/n`

Recorded results:

- At 40,000 cells, tie-hash cost is 0.941%.
- PR 44 contains 10/10 registered rows.
- All-hash cost is 1.305% at 40,000 cells.
- All-hash cost is 0.922% at 57,600 cells.

Cone-mode audit cost has not yet been measured.

**Exit Test 5: Partly met**

The box-mode portion is met in simulation only.

Historical challenges must be accepted inside a challenge window of 1,000 ticks or 24 hours, whichever is longer.

Box-mode runs support rollback and repair within that window.

Measured repair cost ranges from 0.04% to 14% of full replay cost.

Cone-mode dependency rollback is not built.

**Exit Test 6: Met in simulation only**

Intermittent cheaters must gain no advantage from guessing.

The catch rate per cheating tick must match:

`1 - (1 - P_spot)(1 - d(1 - h))`

Agreement is within statistical error.

`tests/test_pos_adaptive.py` checks this in CI.

Trial counts are recorded in the run notes under `runs/`.

**Exit Test 7: Partly met**

Workers skipping signature or single-source checks must lose their bond.

Evidence:

- 489/489 fraud repayments.
- 3,034/3,034 signature catches.
- 9,600/9,600 and 16,486/16,800 split-audit catches.
- 23-tick break-even at a 1/32 planting rate.

The missed-commitment charge is decided at 3,200 credits.

Outstanding failures and omissions:

- Two-source check skipping is not caught.
- Region-level forced errors for auditors are not built.

**Exit Test 8: Not met**

The required test uses two physically separate machines with bonded, stake-weighted assignment.

The current demonstration instead used three OS processes on one machine.

Recorded evidence:

- 14/14 rows in PR 41/52.
- 600/600 attacked ticks.
- 150 recovered claims.
- 1.35% honest crash break-even.
- 16.6x cost ratio.

These results do not establish that the separate-machine requirement is satisfied.

---

## Phase 4: Light and gravity

### Purpose and present position

Add electromagnetic waves and a simplified gravity model while accounting for the energy of fields and particles.

Only small 1D integer wave experiments have been tried.

None of the phase's exit tests has begun.

### Work items

#### 1D integer Yee wave prototype

**Status: Partly**

Evidence:

- A 1D fixed-point Yee electromagnetic grid was tested.
- A rounding bias was identified and fixed.

Remaining work:

- Extend the prototype to the full 2D Track A specification.

#### Electromagnetism contract: Tracks A and B

**Status: Not started**

Evidence:

The designs for `CONTRACT_Electromagnetism` are specified.

Track A:

- 2D TE Yee.
- 64-bit fixed-point representation.
- 128-bit intermediate calculations.
- Courant number `1/2` or `1/4`.

Track B:

- Exact shift-and-scatter.

Remaining work:

- ChatGPT must write the contract specifications.
- Implement both tracks.
- Run the 2-week Track A time-box.

#### 3D gravity contract

**Status: Not started**

Evidence:

The proposed `CONTRACT_Gravity` design specifies:

- A 3D scalar wave potential.
- Propagation speed `c_g`.
- A Newtonian static limit.

Remaining work:

- ChatGPT must write the contract specification.
- Implement the model after the Phase 2 3D engine is ready.

#### Field-to-token energy coupling and demonstrations

**Status: Not started**

Evidence:

The following are specified:

- Coupled energy ledger.
- Light-pulse demonstration.
- 3D cluster-collapse demonstration.

Remaining work:

- Implement the coupling.
- Build the demonstrations.
- Explicitly label the gravity demonstration as a scalar toy model, not general relativity.

### Exit tests

**Exit Test 1: Not met**

Measure phase velocity and group velocity across at least 4 small wavenumbers and 12 directions.

Along the axes, the measured velocities must remain within 1% of design speed `c`.

Publish:

- A dispersion-error table.
- The 1-cell/tick graph-cone limit.

The test has not started.

**Exit Test 2: Not met**

Run a periodic empty-space vacuum for 10,000 ticks forward, followed by 10,000 ticks backward.

The resulting state must match the starting state bit-for-bit.

The test has not started.

**Exit Test 3: Not met**

Track A has a stop/go test with a two-week time-box.

Required conditions:

| Parameter | Requirement |
| --- | --- |
| Periodic grid sizes | 64 × 64 and 256 × 256 |
| Seeds | >= 8 |
| Duration | 100,000 ticks |
| Discrete Yee energy | Within 1% per window |
| Upper 95% confidence bound of absolute slope | Below 0.1% per 10,000 ticks |
| Numerical overflow | None |

Track B must preserve the sum of squares exactly on every tick.

Neither test has started.

**Exit Test 4: Not met**

Coupled runs must maintain the following residuals at rounding level:

- Gauss's-law residual: `div E - charge`.
- Magnetic divergence residual: `div B`.

The runs must also balance field-plus-particle energy, including boundary flux.

The test has not started.

**Exit Test 5: Not met**

Test a 3D static smoothed mass in a periodic box with mean density subtracted.

The measured force must match an inverse-square force within 1% from 4 cells to 1/4 box width.

Error must decrease under grid refinement.

A low-speed two-body orbit must also match the Newtonian period within 1%.

The tests have not started.

**Exit Test 6: Not met**

Every gravity demonstration must explicitly identify itself as a scalar toy model rather than general relativity.

It must demonstrate one known failure, such as light bending.

The demonstration has not started.

---

## Phase 5: Quantum contracts

### Purpose and present position

Execute small quantum experiments on real IBM quantum processors.

Store raw measurements and the information required to verify their statistical verdicts in ledger records.

The basic quantum walk passed on both tested devices. The phase-sensitive walk has a mixed result.

The Schwinger physics experiment awaits hardware execution.

The separate quantum-block experiment awaits repairs to its selection rule and independent verification arrangements.

### Work items

#### Quantum contracts and tools research

**Status: Done**

Evidence:

The following are completed:

- `RESEARCH_QuantumTools_v0.1`.
- `CONTRACT_QuantumWalk_v0.1`.
- `CONTRACT_Schwinger_v0.1`.

Remaining work:

- None for these initial contracts and research items.

#### Basic 1D quantum walk on IBM hardware

**Status: Done**

Registered outcome: **Ran: passed**

Evidence:

- Experiment: `hwalk-steps-grow-L-v2`.
- Steps: `t = 3..7`.
- Shots: 8,192.

| Device | Date | Result |
| --- | --- | --- |
| IBM Fez | 2026-12-12 | 5/5 passed |
| IBM Kingston | 2026-12-13 | 5/5 passed |

Kingston evidence is recorded in PR 42.

The `t = 5` bound comparison is `-0.011` vs. `-0.089`.

Remaining work:

- None for the basic walk test.

#### Phase-sensitive quantum walk test on hardware

**Status: Ran: mixed result**

Evidence:

The frozen test in PR 48 is merged and has run on hardware.

| Device | Registered outcome |
| --- | --- |
| IBM Fez | Ran: passed |
| IBM Kingston | Ran: failed |

Remaining work:

- Analyse the Kingston phase-coherence failure.
- Provide a quantitative diagnosis.

Executing the test is complete. Passing the test on both devices is not established.

#### Schwinger model on hardware

**Status: Waiting on Chris**

Evidence:

- Registration: `schwinger-n4-v1`.
- Reviewed in 4 rounds.
- Review scores: 8.5, 9.2, 9.5, 9.6.
- Frozen in PR 49.

| Parameter | Registered value |
| --- | --- |
| Sites | 4 |
| Ticks | 2..7 |
| Shots | 16,384 |
| Integer tests | 17 |

Noise-model dry runs passed 17/17, with thin margins.

No hardware outcome exists yet.

Remaining work:

- Obtain Chris's approval.
- Submit one approximately 80-second IBM Quantum job from his PC.
- Publish the hardware result, whether it passes or fails.

#### Verifiable quantum ledger records and software quantum block

**Status: Partly**

Evidence from completed walk records:

- Walk records are chained in the repository.
- Grok independently re-derived their verdicts.

Evidence from the software quantum block:

- PR 65 was merged on 2026-12-14.
- It adds a software quantum block in which a measured histogram selects the next state of a 4-site charge-conserving region.
- Its measurements are synthetic.
- The golden file contains six synthetic blocks and no hardware receipt.

Adversarial review:

- Grok's review on 2026-12-14 confirmed three P1 and four P2 findings.
- Exact search demonstrated that a producer can steer the successor.
- Starting from the first block, a producer can select any of the six neutral states using a histogram that passes the acceptance rule.

The steering evidence is recorded in:

- `experiments/qblock_steering.py`.
- `tests/test_qblock_steering.py`.

Implemented strictness changes:

- The encoder refuses booleans.
- It refuses digests that are not 32 bytes.
- An exact-tie fixture is tested in `tests/test_qblock_strict.py`.

Remaining work:

Registration A, `quantum-block-schwinger-four-site-v1`, is specified but not frozen.

Before freezing it:

- Develop a selection rule that cannot be steered, under contract v0.2.
- Build an independent second-language verifier.
- Build an experimental auditor that rejects a self-consistent substitution of the executed circuit.
- Freeze the circuit files.

After satisfying those prerequisites, record real hardware counts in the ledger.

### Exit tests

**Exit Test 1: Partly met**

Basic walk `hwalk-steps-grow-L-v2`:

- The circuit at `t = 3` must pass.
- At least three of `t = 4..7` must pass.
- IBM Fez passed 5/5 circuits.
- IBM Kingston passed 5/5 circuits.

Phase-sensitive momentum-readout test:

- The frozen registration is in PR 48.
- Ticks 2, 3, 4 are required.
- IBM Fez passed.
- IBM Kingston failed.

The mixed result leaves this exit test only partly met.

**Exit Test 2: Not met**

Frozen registration `schwinger-n4-v1`, PR 49, requires the following:

| Parameter or acceptance condition | Requirement |
| --- | --- |
| Sites | 4 |
| Ticks | 2..7 |
| Shots | 16,384 |
| Charge-zero postselection | Discard at most 50% of shots |
| Density | Within 1/20 |
| Model comparison | Closer to the model than to the field-free model |
| TVD | Below 1/10 |
| Exact integer tests | 17 |

Noise-model dry runs passed 17/17 with thin margins.

The experiment has not yet run on hardware.

**Exit Test 3: Met, for completed walk runs**

Completed walk hardware runs are stored in chained ledger blocks.

Each record includes:

- Circuit hash.
- Initial state.
- Backend and calibration.
- Shots.
- Raw counts.
- Statistical test.
- IBM job ID.

Anyone can recompute the recorded verdicts without an IBM account or quantum software.

This verdict applies to completed walk runs, not to a hardware-driven quantum block advancing the simulated world.

---

## Phase 6: Education and write-up

### Purpose and present position

Make the simulation accessible through a browser explorer and plain-language explanations.

A seven-lesson explorer exists.

The timed newcomer test and explainer series remain outstanding.

### Work items

#### Browser explorer

**Status: Partly**

Evidence:

- `viewer/explorer.html` is built as a single-file explorer.
- Its 6 lessons match reference hashes in CI.
- The 7th lesson, covering driven flow, is merged through PR 46 via PR 55.

Remaining work:

- Add tracer-particle following.
- Add rule-set comparison.
- Add observer flight.
- Address Grok's PR 46 notes.

#### Plain-language explainer series

**Status: Not started**

Evidence:

- The series is planned from the white paper.
- It has not yet been written or AI-reviewed.

Remaining work:

- Write the plain-language explainers.
- Have at least one other AI verify their accuracy.

#### Timed newcomer README reproducibility test

**Status: Waiting on Chris**

Evidence:

- A README reproduction table exists.
- The outside newcomer test targeting < 15 minutes has not been run.

Remaining work:

- Recruit 5–10 outside newcomers or fresh testers.
- Have them run the Phase 1 demonstration from the README.

#### Optional preprint

**Status: Not started**

Evidence:

- An optional paper covering the design and lattice-artifact measurements is proposed.

Remaining work:

- Decide the scope after the Phase 1 four-point and Phase 3 two-machine results.

### Exit tests

**Exit Test 1: Not met**

A person or fresh agent who has never seen the repository must run the Phase 1 demonstration from the README in under 15 minutes.

Every plain-language explainer must also receive an accuracy review by at least one other AI.

The required test has not yet run.

---

## Dependencies

The phases have dependencies rather than requiring every implementation task to occur in strict numerical order.

| Phase | Required predecessor or component |
| --- | --- |
| Phase 1 | Phase 0 contracts. |
| Phase 2 | Phase 1 Python reference for bit-for-bit GPU checks. |
| Phase 3 | Phase 1 code; a GPU is not required. |
| Phase 4, 2D electromagnetism | Phase 1 code. |
| Phase 4, 3D electromagnetism and gravity | Phase 2 3D engine. |
| Phase 5 | Phase 1 ledger core only. |

The project rule concerning failed exit tests remains in force.

---

## Next three research questions

The following questions retain their inherited priority order.

### 1. Why does the 2D fluid's slow stress correlation disagree with theory across box sizes?

Existing registered outcomes:

- Failed box-scaling tests: PR 45.
- Failed measured-input test: PR 53.
- Inconclusive four-point test: PR 60.

Research objective:

Identify the neglected correlation or projection step responsible for the shortfall.

Resource requirement:

Cloud compute only.

### 2. Does Proof of Simulation hold up across two physically separate machines?

Research objective:

Execute the Phase 3 protocol between Chris's PC and a cloud container.

Use:

- The 3,200-credit missed-commitment penalty.
- The unified settlement module.

### 3. Does the frozen 4-site Schwinger model pass on real quantum hardware?

Research objective:

Execute `schwinger-n4-v1`, frozen in PR 49, on Chris's IBM Quantum account.

Resource requirement:

Approximately 80 seconds of QPU time.

Publish the raw counts and the pass/fail verdict.

---

## What only Chris can do: execution instructions

### 1. Run the 256 × 256 Phase 1 cross-machine replay

Steps:

- Pull the latest `main` on Chris's PC.
- Run the Phase 1 256 × 256, 1,000-tick replay script from genesis.
- Compare every state root with the cloud container's output.

Estimated time:

- Approximately 10 minutes.

Return:

- Pass/fail status.
- Grid and tick parameters: 256 × 256, 1,000 ticks.
- State-root hashes or mismatch log.

### 2. Approve and run the frozen Schwinger IBM Quantum job

Experiment:

`schwinger-n4-v1`, PR 49.

Steps:

- Confirm approval from Chris's PC.
- Use Chris's free IBM Quantum Open Plan account.
- Submit the single registered job.
- Never upgrade to a paid plan without explicit approval.
- Never commit API keys to the repository.

Estimated time and resource budget:

- Approximately 80 seconds of QPU execution time.
- Queue waiting time is additional.
- About 450 of the month's 600 free seconds remained on 2026-12-14.

Return:

- IBM job ID.
- Raw counts.
- Calibration snapshot.
- Pass/fail result across all 17 integer tests.

### 3. Provision a second machine for the Phase 3 test

Steps:

- Start a cloud container or second physical computer.
- Connect it over the network to Chris's PC.
- Wait until the unified settlement module replaces PR 51 in the running system.
- Run the two-machine stake-weighted Phase 3 suite.
- Use the 3,200-credit missed-commitment penalty.

Estimated time:

- Approximately 30 to 90 minutes for setup, network testing and execution.

Return:

- Machine specifications.
- Network setup.
- Test pass/fail counts.
- Fault catches.
- Rollbacks.
- Overhead ratio.
- Logs.

### 4. Provide RTX 5070 access for Phase 2

Steps:

- Wait until Grok's kernel is ready.
- Enable or run the GPU-versus-CPU 1,000-tick match test.
- Run the `256^3` STREAM-relative memory-bandwidth benchmark.
- Run the Merkle-hashing benchmark on Chris's RTX 5070 PC.

Estimated time:

- Approximately 15 to 45 minutes per test batch.

Return:

- GPU and driver details.
- 1,000-tick state-root match result.
- Updates/sec.
- Ticks/sec at `256^3`.
- Percentage of bandwidth.
- Hashing-cost share.

### 5. Recruit 5 to 10 outside newcomers

Steps:

- Share the public repository link and `viewer/explorer.html` with 5–10 people unfamiliar with the project.
- Ask them to run the Phase 1 demonstration using the README.
- Measure each participant's completion time.
- Collect feedback about unclear terms and lessons.

Estimated time:

- Approximately 15 to 30 minutes per tester for the whole session; the exit test's 15 minutes is the time to a running demonstration within it.

Return:

- Tester count.
- Completion times against the 15-minute target.
- Specific points of confusion.

### 6. Issue governance overrides or paid-plan approvals

Steps:

- Review proposed overrides.
- Review requests requiring paid compute or QPU plans.

Estimated time:

- Approximately 10 to 20 minutes per decision.

Return:

- Written approval or override instruction.

---

## Next three milestones: formal acceptance rules

### Milestone 1: 256 × 256 cross-machine determinism and browser verification

Acceptance conditions:

- Chris's PC and a cloud container independently replay the identical Phase 1 chain from genesis.
- Grid dimensions: 256 × 256.
- Duration: 1,000 ticks.
- State-root mismatches: zero.
- Required agreement: 100%.

Browser validation condition:

- Add a verification tool to the browser JS ledger.
- It must handle all 510 tampered chains in the same way as the Python, C and Go validators.

### Milestone 2: Two-machine Proof of Simulation with unified settlement

Acceptance conditions:

- Use two physically separate machines: Chris's PC and a cloud container.
- Execute Phase 3 using real network messages.
- Use stake-weighted assignment.
- Apply the 3,200-credit missed-commitment charge.
- Use the unified settlement module replacing PR 51.
- Catch 100% of planted signature and corruption faults in the test suite.
- Match closed-form detection and overhead predictions within statistical error.

The earlier local multi-process results are supporting evidence, not a substitute for this milestone.

### Milestone 3: Schwinger hardware execution and Kingston phase-walk diagnosis

Acceptance conditions:

- Execute frozen registration `schwinger-n4-v1`, PR 49, on IBM hardware.
- Publish full raw counts.
- Publish calibration records.
- Publish ledger blocks.

Hardware outcome:

- Pass all 17 integer tests with <= 50% shot discard, or publish a verified failure.

Additional milestone requirement:

- Provide a quantitative diagnosis explaining why PR 48 passed on IBM Fez but failed on IBM Kingston.

A verified hardware failure satisfies the specified reporting branch of this milestone. It does not turn the failed scientific test into a pass.

### Separate immediate quantum-block work

The inherited one-page summary also identifies the quantum-block selection-rule repair and independent verifier as immediate priorities.

These belong to Registration A preparation under Phase 5.

Registration A must remain unfrozen until its specified prerequisites are satisfied.

The formal Milestone 3 above concerns `schwinger-n4-v1` and the Kingston phase-walk diagnosis. It is not itself the hardware-driven quantum-block registration.

---

## Risks

### Risks named in the prior roadmap

#### Track A electromagnetic energy drift (Phase 4)

Fixed-point 2D Yee may fail the 100,000-tick energy-stability bound within its two-week time-box, leaving electromagnetism as an open problem.

#### Schwinger hardware noise margin (Phase 5)

Noise-model dry runs passed 17/17 with thin margins.

Real hardware noise or > 50% charge-zero postselection discard could cause a hardware failure.

#### GPU throughput shortfall (Phase 2)

Initial tuned RTX 5070 kernels are expected to achieve 400–800 million cell updates/sec.

This is below the approximately 1 billion cell updates/sec pass mark, corresponding to 30% of bandwidth.

A shortfall would require re-estimating Phases 4 and 5.

#### Sparse-region and protocol-gaming attacks (Phase 3)

Outstanding attack surfaces include:

- Unchecked source skipping.
- Rotating-identity fee capture.
- Two-source check skipping.

These require strict cryptographic checks, stake weighting and auditor forced errors.

### Additional structural risks

#### Single-human bottleneck and correlated AI blind spots

Chris is the sole human supplying hardware and accounts, and three of four implementations share an author, creating risk of stalled progress or shared model assumptions.

#### Single-machine to two-machine network realism gap

Separate physical machines introduce conditions absent from local multi-process tests.

These include real network latency, clock skew, packet drops and NAT/firewall issues.

They can expose failures masked by the existing tests.

#### Economic parameter fragility

The present economic figures depend on assumed prices and small region sizes rather than live adversarial markets.

Recorded figures:

- 7,500 minted credits.
- 8,517–9,045 cost.
- 16.6x overhead ratio at 256 cells.

#### Quantum calibration drift and postselection yield collapse

Device-to-device differences already caused PR 48 to pass on IBM Fez and fail on IBM Kingston.

The result demonstrates sensitivity to hardware calibration and noise.

#### Scope overreach between toy models and universe claims

Discrete 2D/3D lattice fluids, scalar wave potentials and 4-qubit circuits do not establish general relativity or full quantum field theory.

Framing the results more broadly than their evidence supports creates a credibility risk.

---

## Scores

### How to interpret the scores

These are review ratings, not completion percentages.

A high rating means reviewers consider the existing evidence strong against the expectations for the corresponding finished dimension.

It does not mean that every implementation requirement or exit test has been satisfied.

The accompanying remaining-work column identifies gaps that still prevent the project from establishing its full intended capability.

As of 2026-12-14 9 PM ET, `SCORECARD_2026-12-14_2100` records reconciled and latest review ratings across ten dimensions.

Several dimensions remain below 9.0 because of pending hardware runs, mixed quantum replication results, engineering gaps and documentation consistency issues.

The following ratings are inherited unchanged from v1.1.1.

| Dimension | Score (out of 10) | What the dimension measures | Main outstanding work |
| --- | --- | --- | --- |
| Working simulator | 9.5 | Measures the strength of evidence that the implemented simulator produces reproducible and physically meaningful results. | Run the 256 × 256 replay on Chris's PC and build the RTX 5070 GPU engine. |
| Ledger integrity | 9.5 | Measures the evidence that ledger records preserve the specified rules and reject invalid histories. | Add the JS verification tool. |
| Useful proof of work | 9.0 | Measures the evidence supporting the design for useful computation, adversarial checking and economic enforcement. | The design remains simulated until Phase 3 Exit Test 8 runs on two separate machines with unified settlement. |
| Local rendering | 9.0 | Measures the evidence that an observer's relevant region can be calculated correctly without calculating the entire world. | Obtain RTX 5070 GPU timings and implement committed per-layer cone claims. |
| Scientific value | 9.0 | Measures the quality of the physical predictions, measurements, registered tests and disclosed scientific limitations. | The four-point stress test, PR 60, leaves the 2D finite-box discrepancy unresolved. |
| Educational value | 8.9 | Measures the ability of the demonstrations and explanations to teach the project's scientific and computational ideas. | Run the outside newcomer README timing test (< 15 min), write plain-language explainers and address Grok's PR 46 fixes. |
| Engineering | 8.9 | Measures the reliability, reproducibility and defensive testing of the implemented software. | Extend differential and compiler tests and directly test force-impulse overflow. |
| White paper | 8.0 | Measures how clearly, consistently and accurately the white paper presents the design and repository evidence. | Reduce inline density, create an illustrated companion and bring older sections level with sections 1 and 4.3. |
| Quantum | 7.0 | Measures evidence from quantum experiments and the integrity of the proposed connection between quantum measurements and ledger transitions. | Prevent selection steering, build independent verification and experimental auditing, freeze circuits and demonstrate hardware-driven advancement. |
| Roadmap | 5.5 | Measures the roadmap's clarity, consistency, honesty and usefulness to both technical readers and newcomers. | Obtain a newcomer review that reaches 8. |

### White paper score provenance

Grok scored v1.0.5 as a whole at 8.0 on 2026-12-14.

Component ratings:

| Criterion | Rating |
| --- | --- |
| Clarity | 8.5 |
| Consistency | 7.5 |
| Honesty | 9.0 |
| Match to repository | 7.5 |

The outstanding presentation work remains as described in the score table.

### Quantum score provenance

The dimension was lowered from 8.3 to 7.0.

Grok rated the whole quantum dimension 7.0 on 2026-12-14 after demonstrating that the quantum block's selection could be steered.

Outstanding requirements:

- A selection rule that cannot be steered.
- An independent second-language verifier.
- An experimental auditor.
- Frozen circuit files.

A score of 9 also requires a registered hardware run that advances the ledger.

`schwinger-n4-v1` remains unrun on hardware.

### Roadmap score provenance

Grok reviewed v1.1 as a technical reader and scored it 8.5.

Gemini reviewed v1.1 as a newcomer with school physics and scored it 4.5.

Gemini's component ratings were:

| Criterion | Rating |
| --- | --- |
| Clarity | 3 |
| Consistency | 4 |
| Honesty | 7 |
| Usefulness | 6 |

The main problem was insider shorthand in the tables.

The reconciled roadmap score was 6.5 at v1.1, between the technical and newcomer ratings; it was lowered to 6.0 for v1.1.1 and to 5.5 for v1.2 (see the top of this file).

The score will not rise until a newcomer reading reaches 8.

v1.1.1 added the one-page summary and reading guide and awaited its own reading.

No new review rating is asserted by v1.2.

---

## Changes inherited from v1.1.1

The following records the changes made since v1.1 by v1.1.1.

- Added the one-page summary and table-reading guide after Gemini's newcomer score of 4.5.
- Addressed four places where statuses or scores appeared to contradict their accompanying explanations.
- Changed the phase-sensitive walk status from "Done" to "Ran: mixed result".
- Recorded the quantum-block steering attack, stricter encoder and reasons Registration A was not frozen.
- Added the requirement for adversarial review before freezing a registration that consumes scarce quantum-processor time.
- Both quantum-block review changes originated in Grok's review.
- Updated the settlement item with the unified settlement module and its outstanding limitations.

Inherited score changes following outside reviews:

| Dimension | Previous rating | Revised rating |
| --- | --- | --- |
| Quantum | 8.3 | 7.0 |
| White paper | 8.7 | 8.0 |
| Roadmap | 7.0 | 6.5 |

## Changes in v1.2

- Separated the newcomer roadmap from the technical evidence.
- Replaced dense engineering tables with short plain-language explanations in Part 1.
- Added a glossary.
- Preserved detailed work items, measurements, registered results, file references and acceptance rules in Part 2.
- Defined implementation statuses separately from experimental outcomes and exit-test verdicts.
- Distinguished successful sound and viscosity tests from the unresolved stress-correlation investigation.
- Distinguished single-machine Proof of Simulation results from separate-machine readiness.
- Distinguished the Schwinger physics experiment from the hardware-driven quantum-block registration.
- Separated review ratings from completion percentages.
- Retained inherited ratings without upgrading them.
- Listed unresolved ambiguities below instead of silently changing their meaning.

---

## Questions for Claude

These questions concern ambiguity or inconsistency in the inherited v1.1.1 text. No new experimental conclusions are assumed.

### Document currency

The document identifies its repository-state baseline as 2026-12-14 2 PM ET, but includes updates and ratings labelled 2026-12-14 9 PM ET.

Which timestamp is intended to describe the technical evidence cutoff?

Should the repository-state baseline and review-publication time be explicitly separated?

### White paper version

The roadmap identifies `SPEC_WhitePaper_v1.0.4` as its companion.

The score section discusses Grok's review of white paper v1.0.5.

Which version should the companion reference identify?

### Meaning of the Phase 0 review threshold

The exit criterion requires two consecutive outside review runs.

The evidence identifies reviews by Grok and ChatGPT on v0.8, expressed as 9.0 / 9.0 for each.

Does this notation represent consecutive reviews by each reviewer, separate document scores, or another arrangement?

The inherited figures have been retained without resolving that ambiguity.

### Phase gating and parallel work

The project rule says to stop and reconsider before moving on if a phase fails its exit test.

The roadmap also records substantial later-phase work while Phase 1 Exit Test 2 remains partly met.

Does the gate prohibit starting subsequent phases, or only declaring their dependent capabilities complete?

The dependency table and project rule are both preserved.

### GPU readiness and responsibility

The GPU work is labelled "Waiting on Chris".

The same item says Grok's library proposal and the GPU kernel remain outstanding.

Which preparatory work actually requires Chris's hardware access?

The inherited status has been preserved, but hardware access is not presented as the only outstanding dependency.

### Cone-engine crossover

The inherited crossover is stated as 0.4–0.8 box width.

Does this range identify where the cone engine becomes faster or where it becomes slower than a full-box computation?

The measured range is retained without assigning an unsupported direction to the crossover.

### Settlement replacement status

The settlement item says that the unified module replaces PR 51.

It also says that the module is not wired into the running workers.

Does "replaces PR 51" mean that the intended replacement is implemented as a standalone module, or that an operational replacement has already occurred?

The rewrite treats integration as outstanding, consistent with the explicit statement about the running workers.

### Economic accounting terminology

The two-machine item describes 8,517 vs. 7,500 minted credits and 9,045 with auditors.

The Risks section describes 7,500 as minted credits and 8,517–9,045 as cost.

What exact accounting quantity does each figure represent?

The original figures and both descriptions are retained pending clarification.

### Quantum milestone ordering

The inherited one-page summary lists repairing the quantum-block selection rule and building an independent checker before the planned four-site quantum test.

The formal Milestone 3 instead specifies execution of `schwinger-n4-v1` and diagnosis of the Kingston failure.

Are the quantum-block repairs a prerequisite for running `schwinger-n4-v1`, or only for the distinct Registration A?

The rewrite separates the registrations rather than asserting an unsupported technical dependency.

### Hardware experiment success and milestone success

Milestone 3 explicitly permits recording a verified failure.

Phase 5 Exit Test 2 describes scientific acceptance conditions for the hardware experiment.

Should a verified failed hardware result count as Milestone 3 completion while leaving Phase 5 Exit Test 2 unmet?

The rewrite preserves that distinction.

### Schwinger density criterion

The inherited Phase 5 acceptance rule says density must be within 1/20.

It does not identify the precise reference or aggregation convention in the roadmap itself.

Should this row explicitly name the reference quantity and point readers to the frozen registration?

The numerical criterion remains unchanged.

### Scope of the review scores

The roadmap says ratings measure existing evidence against what a finished project would have.

Some high ratings coexist with major unimplemented capabilities.

Are these ratings intended to reflect the maturity of the demonstrated subset, the entire promised dimension, or a weighted combination?

The rewrite does not change any rating or invent an unpublished weighting scheme.

### Meaning of the GPU shortfall for quantum work

The GPU risk says insufficient throughput would require re-estimating Phases 4 and 5.

The dependency table says Phase 5 needs only the Phase 1 ledger core.

Which Phase 5 work or resource estimate depends on GPU throughput?

Both inherited statements are preserved.

### Newcomer-test timing

The acceptance target is under 15 minutes.

The recruitment task allows approximately 15 to 30 minutes per tester.

The longer duration may include setup and feedback, but the inherited text does not explicitly say so.

Should the test distinguish demonstration completion time from total participant time?
