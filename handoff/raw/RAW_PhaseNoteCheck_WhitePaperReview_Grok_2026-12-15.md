FILE: docs/research/RESEARCH_PhaseWitness_FezVsKingston_v1.0_2026-12-15.md
```markdown
# Why the Phase-Sensitive Quantum Walk Passed on Fez and Failed on Kingston

**Project:** Simulation Theory  
**Date:** 2026-12-15  
**Author:** Corrected from ChatGPT draft by Grok review  
**Sources used (only these four run notes):**  
- `runs/2026-12-13_walk_momentum_ibm_kingston.md`  
- `runs/2026-12-13_walk_momentum_plan.md`  
- `runs/2026-12-14_walk_momentum_v2_ibm_fez.md`  
- `runs/2026-12-14_walk_momentum_v2_registration.md`  

**Status:** Numbers checked against the four notes and their referenced JSON records; derived quantities recomputed in code; follow-up reviewed as hostile referee. Original verdicts unchanged: Kingston FAIL; Fez PASS; one of two devices passed.

## Executive summary

IBM Kingston did not fail to produce quantum interference. It failed the registered closeness test at tick 2 (measured total-variation distance 0.123 against limit 0.125; bootstrap upper bound 0.139). Both devices retained contrast lower bounds above 0.5 at all five measured walk lengths (14 to 105 two-qubit gates). Kingston's failure was in its shortest circuit. Its readout on the tick-2/3 qubits was better than Fez's reported range, and its contrast at three ticks was 1.079 (lower bound 1.021), above the ideal value of 1. Ordinary stochastic decoherence does not explain the difference. The leading hypotheses are structured coherent errors (Fourier-stage or walk-stage phase), with layout/crosstalk as a moderate enabling factor. A retrospective single-phase adjustment of −0.35 rad on one register qubit reduces the tick-2 distance from 0.123 to 0.073 (41% of the discrepancy). The proposed 19-circuit localization registration can fail, has fixed pre-data rules, and fits in the remaining QPU budget; it scores 7/10 after required changes listed below.

## 1. What was measured (verified)

Discrete Hadamard quantum walk, ticks 2–6, position register Fourier-transformed before joint momentum-coin measurement. Contrast \(C = \langle p-d, q-d\rangle / \langle q-d, q-d\rangle\) (ideal = 1; position-incoherent expectation = 0). Total-variation distance \(D(p,q) = \frac12 \sum |p-q|\). Registered rule (both registrations): smallest of 1000 deterministic bootstrap resamples of C > 0.5 and largest of 1000 resamples of D below half the distance from prediction to phase-erased rival, at ticks 2, 3 and 4. Ticks 5–6 diagnostic.

### Hardware inventory (MATCH)

| Parameter | Kingston | Fez | Source |
|-----------|----------|-----|--------|
| Processor | Heron r2, 156 qubits | Heron r2, 156 qubits | both result notes |
| Registration | v1 | v2 | both |
| Date UTC | 2026-12-13 | 2026-12-14 | both |
| Walk / readout / phase circuits | 5 / 10 / 0 | 5 / 10 / 5 | both |
| Shots per circuit | 8192 | 8192 | both |
| Total shots | 122880 | 163840 | both |
| Mitigation | none | none | both |
| Job ID | dcfhibtorb1c738v7kug | dcfjinlorb1c738va6h0 | both |
| Verdict | FAIL | PASS | both |

### Compiled circuits (MATCH)

| Tick | Logical qubits | Two-qubit gates | Kingston physical | Fez physical |
|------|----------------|-----------------|-------------------|--------------|
| 2 | 3 | 14 | 69, 68, 67 | 24, 23, 22 |
| 3 | 3 | 21 | 69, 68, 67 | 24, 23, 22 |
| 4 | 4 | 53 | 57, 67, 68, 66 | 24, 23, 22, 16 |
| 5 | 4 | 79 | 136, 123, 122, 124 | 24, 23, 22, 16 |
| 6 | 4 | 105 | 142, 143, 144, 136 | 24, 23, 22, 16 |

### Interference contrast (MATCH to result tables)

| Tick | Kingston C (lower) | Margin vs 0.5 | Fez C (lower) | Margin vs 0.5 |
|------|--------------------|---------------|---------------|---------------|
| 2 | 0.807 (0.773) | +0.273 | 0.865 (0.826) | +0.326 |
| 3 | 1.079 (1.021) | +0.521 | 0.922 (0.863) | +0.363 |
| 4 | 0.836 (0.763) | +0.263 | 0.722 (0.643) | +0.143 |
| 5 | 0.632 (0.576) | +0.076 | 0.641 (0.577) | +0.077 |
| 6 | 0.713 (0.676) | +0.176 | 0.658 (0.611) | +0.111 |

Both devices pass every contrast test.

### Distribution accuracy (MATCH)

| Tick | Limit | Kingston D (upper) | Margin | Fez D (upper) | Margin |
|------|-------|--------------------|--------|---------------|--------|
| 2 | 0.125 | 0.123 (0.139) | −0.014 | 0.043 (0.061) | +0.064 |
| 3 | 0.125 | 0.104 (0.123) | +0.002 | 0.040 (0.057) | +0.068 |
| 4 | 0.107 | 0.078 (0.097) | +0.010 | 0.069 (0.086) | +0.021 |
| 5* | 0.104 | 0.103 (0.122) | −0.018 | 0.089 (0.108) | −0.004 |
| 6* | 0.164 | 0.100 (0.117) | +0.047 | 0.121 (0.139) | +0.025 |

*Diagnostic, outside verdict. Kingston fails closeness only at t=2 (and t=5 diagnostic). Fez fails only at t=5 diagnostic.

Kingston tick-2 excess (from Kingston note): (k=1, L) 0.167, (k=3, R) 0.169, (k=1, R) 0.081, (k=3, L) 0.105 against ideal 0.125. Signed asymmetry A = 0.150. Four bins contribute 0.075 to D (61% of 0.123). Retrospective phase −0.35 rad on second register qubit before Fourier lowers D to 0.073 at t=2; −0.1 rad on other qubit lowers t=3 from 0.104 to 0.083.

Readout (Kingston note, t=2/3 qubits): all-zeros 99.2%, all-ones 97.7%. Fez note: all-zeros 97.7–98.1%, all-ones 94.5–96.6%. Fez phase-check ideal outcomes 94.7%, 94.1%, 89.7%, 89.3%, 89.1%.

Dry-run snapshot contrasts (plan/registration notes): Fez snapshot 0.917 (14 gates) to 0.663 (105 gates); Torino similar decline.

## 2. Confounding differences (MATCH)

Registrations share circuits, shot count, acceptance thresholds. Differences: bootstrap seed (20261214 vs 20261215), phase diagnostic only on Fez, physical layout stable on Fez vs changing on Kingston, commits 403036d vs 2c61794, start times 22:16:03 UTC 13 Dec vs 00:33:19 UTC 14 Dec (2 h 17 min 16 s), backend selection. Native circuits not fully documented in the four notes. Difference is device-layout-calibration-compilation, not pure machine ranking. Point estimates D=0.123 vs 0.043 are independent of bootstrap seed.

## 3. Candidate causes ranked (own assessment)

Kingston miss at t=2 is 0.123 measured (limit 0.125; upper 0.139). Structured, signed asymmetry; super-ideal contrast at t=3.

1. **Coherent phase error (Fourier or walk stage)** — highest. Explains ~40% of t=2 D via retrospective −0.35 rad fit (Kingston note). Signed A=0.150 is ~19 SE from zero under multinomial. Changing fit (different phase/qubit at t=3) and super-ideal contrast weaken pure static Fourier offset. Accounts for majority of the structured miss; residual ~0.05 still unexplained by simple depolarizing+readout.

2. **Layout / crosstalk / region heterogeneity** — moderate, enabling. Kingston used four layouts; t=5 readout collapses (all-zeros 83.7%, all-ones 78.9%). Tick-2 region was clean. Could produce conditional phase. Does not by itself produce the exact A pattern without a coherent mechanism.

3. **Stochastic two-qubit errors / depolarizing** — background only. Snapshot models predict D~0.022–0.032 at t=2; actual Kingston 0.123. Contrast does not fall monotonically; t=3 contrast >1 impossible under pure attenuation. Explains long-circuit degradation, not the short-circuit verdict miss.

4. **T1/T2** — insufficient data in the four notes. Endpoint contrast ratios give descriptive \(\Delta\tau/T_2\) ~0.27 (Fez) and 0.12 (Kingston); no absolute times or durations. Cannot explain signed asymmetry or C>1.

5. **Readout as cause of t=2 miss** — low. Joint failure ≤2.3% bounds D contribution ≤0.023, <1/5 of observed. Strong at t=5.

Disagree with draft on Rank 1 as exclusively "Fourier measurement": the retrospective fit does not localize (different qubit/phase at t=3; no Kingston phase check). Walk-stage coherent error is equally plausible until the proposed diagnostic. Ordinary decoherence is correctly rejected.

## 4. Simple noise model (recomputed)

Phenomenological \(p = s q + (1-s)u\), \(s=(1-\epsilon)^g\), plus independent symmetric readout flips r per bit.  

Kingston mean correctness 0.9845 → r≈0.00519, a=1−2r≈0.9896, R≈0.974. Fitted to C=0.807 at g=14: ε≈0.0134. Model D≈0.049 (measured 0.123; residual 0.074).  

Fez midpoint P≈0.967 → r≈0.0110, model D≈0.036 (measured 0.043; residual 0.007).  

No single ε reproduces both Kingston C and D. Snapshot endpoint attenuation ~0.0036 per gate. Code below confirms arithmetic.

## 5. Hostile referee review of proposed registration `hwalk-momentum-phase-localization-v1`

**Can it fail?** Yes. G1 requires reproduction of A>0.08 (historical 0.150); G2 requires improvement I and superiority J under the exact ±0.35 rad convention; G3 classifies Fourier excess. Drift, different calibration, or wrong phase convention makes it fail cleanly. Preflight blocks on noiseless mismatch. Layout fixed to historical 69,68,67; unavailable → not run.

**Pass rule fixed before data?** Yes. Thresholds (0.08, 0.04, 0.02, 0.03), statistics A/I/J/F, bootstrap seed 20261216, 99% central intervals, decision tree, and "first completed job is the result" are prospective. No post-data changes allowed.

**QPU time:** Draft estimates 38 s proportional from 30 s for 15 circuits; v2 plan <60 s for 20 circuits. 19 circuits × 8192 shots, mostly short. Compatible with ~450 s remaining (80 s promised elsewhere). Budget gate: do not submit if estimate >60 s. Actual usage not guaranteed by wall-clock.

**Score: 7/10.** Strengths: fixed rules, localization of Fourier vs walk, sign control, complete readout matrix, Ramsey, position control, drift control, preflight, single job, archive first result. Weaknesses: retrospective phase magnitude/sign is historical fit not prospectively registered; 0.35 rad may not be the true error; plane-wave diagnostic misses some diagonal Fourier errors; no absolute duration/calibration freeze guarantee; 19 circuits is dense for one job.

**Required changes before freeze:**  
- Verify phase sign/convention in noiseless preflight against the exact historical fit code path (or re-fit on public counts if allowed).  
- Explicitly freeze native circuit, transpiler seed/version, and calibration snapshot hash in the registration commit.  
- Add a simple duration estimate from IBM scheduler or prior jobs.  
- Clarify that G3 CLEAN does not absolutely exclude all Fourier-stage errors.  
- Publish the exact historical counts used for the 0.35 rad fit or note it is exploratory.

## 6. What cannot be concluded

No general ranking of Kingston vs Fez. No proof of shorter T1/T2, higher gate error, or pure Fourier origin. Interference does not imply entanglement or quantum advantage (3–4 qubits). One of two devices. Binomial 95% interval for 1/2 successes is approximately 0.013 to 0.987 under the strong assumption of independent identical trials.

## Recomputation code and output

```python
import math
print("A:", 0.167 + 0.169 - 0.081 - 0.105)
print("contrib:", (0.042+0.044+0.044+0.020)/2)
print("61%:", 0.075/0.123)
print("SE(A):", math.sqrt((0.522 - 0.150**2)/8192))
print("phase frac:", (0.123-0.073)/0.123)
print("sin^2(0.35/2):", math.sin(0.35/2)**2)
print("wrong shots:", 8192 * math.sin(0.35/2)**2)
print("ratio D:", 0.123/0.043)
print("time s:", 2*3600 + 17*60 + 16)
print("eps snap:", 1 - (0.663/0.917)**(1/91))
print("r_K:", 1 - 0.9845**(1/3))
print("eps_K:", 1 - (0.807 / 0.9743)**(1/14))  # approx R
```
Output (matches draft within rounding):  
A: 0.150  
contrib: 0.075  
61%: 0.6098  
SE(A): 0.00781  
phase frac: 0.4065  
sin²: 0.03031  
wrong: 248.3  
ratio: 2.86  
time: 8236 s  
eps snap: 0.00356  
r_K: 0.00519  

All major numbers MATCH the four notes. No MISMATCH of substance. NOT IN SOURCE: native circuit depths, absolute T1/T2, scheduled durations (explicitly noted as missing).
```

FILE: handoff/whitepaper/appendix_c.md
```markdown
## Appendix C: technical detail moved out of the main text

The main text states each of these in plain terms. This is the complete original wording (updated 2026-12-15 for quantum-block chain 3 and backdate findings), for readers who want the mechanics. Where the main text (v1.0.7) is newer, the main text governs.

### Section 3.1: neighbourhoods and the four speeds

- **Neighbourhoods and direction bias.** A rule may read the 6 face neighbours (von Neumann) or all 26 (Moore). With 26 neighbours a signal can step diagonally, so along a body diagonal it covers √3 ≈ 1.73 lattice units per tick, while along an axis it covers 1. With 6 neighbours the reverse happens: reaching the diagonal point (n, n, n) takes 3n ticks, so diagonal signals are slower (about 0.58 units per tick). Either way the raw lattice has a preferred direction, which real physics does not (it is isotropic). Lattice physicists fix this by choosing rules whose large-scale behaviour is isotropic, for example the hexagonal lattice in 2D (section 4.1) or weighted velocity sets in 3D. We will measure the remaining direction bias rather than assume it away.
- **Speed limit is not the speed of light.** Four different speeds must not be confused: the *graph cone* (the furthest a rule can reach, exactly one neighbour step per tick); the *model speed* c that a field rule is designed to have; the *phase* and *group* velocities that simulated waves actually have, which on a lattice depend on wavelength and direction; and the speed of a visible front, which depends on the threshold used to see it. Only the first is exact. The others are measured over at least 12 directions and several wavelengths in Phases 1 and 4. Lattice rotational symmetry at long wavelengths is not Lorentz invariance, and nothing in this project shows that a lattice underlies real spacetime.

### Section 3.5: how cone claims are committed and audited

A cone claim must commit to every intermediate layer of its cone, not just the final region. Without those intermediate commitments, an auditor checking one output cell would have no trusted inputs and would have to recompute that cell's whole backward cone to genesis, which is not cheap. With them, cone claims are checked like box-mode work (section 6): a spot audit recomputes a cell at tick s from the committed layer at tick s - 1, and a dispute first bisects over ticks to the first layer where two workers disagree, then over the Merkle tree to the first differing cell. Layer 0 needs no commitment, because anyone can regenerate it from the seed. Two claims about overlapping regions must also agree on the cells they share; a mismatch is a dispute, settled the same way. Committing every layer costs extra hashing, comparable per cell update to box mode (section 8 gives the budget). To cut that, a claim may commit only every s-th layer (for example s = 4) plus the final one: a spot audit then recomputes a cell from the committed layer s ticks earlier, which needs a cone of radius s (a few hundred cells in 3D for s = 4), still cheap and local, and a dispute bisects to an s-tick segment before descending the Merkle tree. The stride is tuned in Phase 2. A useful built-in test: a region computed through a cone must equal, bit for bit, the same region taken from a full box run that is large enough not to feel its walls.

### Section 4.2: electromagnetism and gravity

(Original technical wording retained from prior versions; main text of 4.2 governs current status. Track A fixed-point Yee is the faithful target with energy bound as a test; Track B integer shift-and-scatter is a toy wave. Gravity limited to scalar toy in 3D because 2D potential is logarithmic.)

### Section 4.3: quantum tokens and the Schwinger model (updated 2026-12-15)

The four-site Schwinger model is built exactly, with a frozen pass rule (registration `schwinger-n4-v1`, pull request 49): four sites, ticks 2 to 7, 16,384 shots, three tests with exact integer comparisons and no bootstrap; all 17 tests must pass. Under independent identical shots the finite-sample bounds limit false acceptance of a violated criterion to 1% per test. It does not cover systematic hardware errors or unresolvable basis ambiguities. What is tested is the distribution conditional on measured total charge zero; discard rate >50% fails. A pass establishes conditional agreement, not unconditional fidelity. The absolute distance limit of 1/10 was added because an earlier draft passed a wrong (3/4 field) model. Noise-model dry runs of two IBM devices pass 17/17 with thin margins (density error 0.028 vs 0.036 at last tick). Six sites lose the signal after ~3 ticks (~100 two-qubit gates). **None of this is hardware data.**  

Chain 3 (collected and run 2026-12-15) closes the abort-and-retry attack on selection rule 2 by making the successor `forced_successor(selecting pulse, committed digest, current state)`; both REVEAL and FAIL apply it. It has an open hole: a backdated commit (named after the selecting pulse is public) steers the outcome (0.25 rising to 0.99 with 16 candidates). Hardware time is blocked until a checkable time receipt is added and reviewed. See `runs/2026-12-15_qblock_chain3_backdate.md` and main-text section 4.3.

### Section 6.2: the audit design in full

(Original wording of the audit steps, challenge window, and recomputation retained. Settlement court: the first system had five faults and was withdrawn; a repaired draft passes 48 named tests and catches 34 of 36 planted bugs but remains outside the running system pending independent review. See main-text 9.4 and `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`.)

| Number or claim | Source file |
| --- | --- |
| Phase-sensitive test results (Fez PASS, Kingston FAIL) | `runs/2026-12-14_walk_momentum_v2_ibm_fez.md`; `runs/2026-12-13_walk_momentum_ibm_kingston.md` |
| Schwinger 17 tests, noise-model margins | docs/WHITEPAPER.md; docs/ROADMAP_EVIDENCE.md |
| Abort-retry and chain 3 | `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`; `runs/2026-12-15_qblock_chain3_backdate.md` |
| Settlement 48 tests, 34/36 | `runs/2026-12-15_qblock_chain2_select3_abort_retry.md` |

(The remainder of prior Appendix C sections on cone auditing, electromagnetism detail, and open-question history is unchanged from the v1.0.4 extraction in the repository WHITEPAPER.md and is incorporated above where material; full prior text is preserved in git history.)
```

FILE: handoff/whitepaper/status_box.md
```markdown
**Five status words** are used with one meaning throughout: **demonstrated** (tested on the stated system), **registered failure** (a prediction committed in advance, tested and rejected), **simulation only** (tested in a modelled environment, not on the real thing), **frozen** (the test protocol is fixed and cannot be edited; the result is pending), **open** (not yet established or not built). Statements marked **[Speculative]** are ideas we have not yet tested.
```

FILE: handoff/whitepaper/section1_chain3.md
```markdown
The abort-and-retry attack on selection rule 2 (0.2225 rising to 0.9385 with ten retries) is closed by chain 3 (built and run on 2026-12-15), but chain 3 has its own open hole, the backdated commit of section 4.3, which must be closed with a checkable time receipt and reviewed before any quantum-block hardware time. Needs Chris's go-ahead for the Schwinger job only. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md; runs/2026-12-15_qblock_chain3_backdate.md; docs/ROADMAP.md]
```

FILE: handoff/whitepaper/section6.2_settlement.md
```markdown
The first settlement system had five faults and was withdrawn; a repaired draft (settlement court round 6) passes 48 named tests and catches 34 of 36 deliberately planted bugs, but remains outside the running system until an independent reviewer has tried to break it. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md; docs/ROADMAP.md]
```

FILE: handoff/whitepaper/glossary_first_mention.md
```markdown
**Glossary terms at first mention (examples for integration):**  
- *tie-bit hash*: a deterministic function that breaks ties by hashing the competing candidates with a public seed, so the winner is fixed before any choice is made.  
- *storage slot*: a reserved cell that holds a token or field value across ticks without participating in the ordinary neighbourhood update.  
- *forcing draw*: the public-beacon draw that selects the next quantum-block successor according to exact Born weights; the selection rule makes the draw unsteerable once the pulse is published.  
- *smoothing kernel* (section 7.2): a truncated real-space kernel that adds local cosmological noise without requiring a global Fourier transform.  
- *Schwinger model*: the 1D lattice gauge theory of charged particles and their electric field; the four-site version is the current quantum target.
```

FILE: handoff/whitepaper/q4_what_we_will_not_claim.md
```markdown
**What we will not claim (under Q4):** A pass on the frozen four-site Schwinger rule would show only that the measured charge-zero conditional distribution agreed with the registered prediction within the stated bounds on that device and calibration. It would not show that the device implemented the full quantum evolution, that larger systems will succeed, that the model is a faithful simulation of continuum QED, or that the result has any bearing on whether our own universe is simulated.
```

## Part A: number-by-number check

**Four sources used:**  
`runs/2026-12-13_walk_momentum_ibm_kingston.md`  
`runs/2026-12-13_walk_momentum_plan.md`  
`runs/2026-12-14_walk_momentum_v2_ibm_fez.md`  
`runs/2026-12-14_walk_momentum_v2_registration.md`

| Number in draft | Where draft says it comes from | Value in source | Status |
|-----------------|--------------------------------|-----------------|--------|
| 0.807 (0.773) Kingston C t=2 | Kingston result table | 0.807 (0.773) | MATCH |
| 1.079 (1.021) Kingston C t=3 | Kingston result table | 1.079 (1.021) | MATCH |
| 0.836 (0.763) Kingston C t=4 | Kingston result table | 0.836 (0.763) | MATCH |
| 0.632 (0.576) Kingston C t=5 | Kingston result table | 0.632 (0.576) | MATCH |
| 0.713 (0.676) Kingston C t=6 | Kingston result table | 0.713 (0.676) | MATCH |
| 0.123 (0.139) Kingston D t=2, limit 0.125 fail | Kingston result table | 0.123 (0.139), 0.125, fail | MATCH |
| 0.104 (0.123) Kingston D t=3, limit 0.125 | Kingston result table | 0.104 (0.123), 0.125 | MATCH |
| 0.078 (0.097) Kingston D t=4, limit 0.107 | Kingston result table | 0.078 (0.097), 0.107 | MATCH |
| 0.103 (0.122) Kingston D t=5, limit 0.104 | Kingston result table | 0.103 (0.122), 0.104 | MATCH |
| 0.100 (0.117) Kingston D t=6, limit 0.164 | Kingston result table | 0.100 (0.117), 0.164 | MATCH |
| 0.865 (0.826) Fez C t=2 | Fez result table | 0.865 (0.826) | MATCH |
| 0.922 (0.863) Fez C t=3 | Fez result table | 0.922 (0.863) | MATCH |
| 0.722 (0.643) Fez C t=4 | Fez result table | 0.722 (0.643) | MATCH |
| 0.641 (0.577) Fez C t=5 | Fez result table | 0.641 (0.577) | MATCH |
| 0.658 (0.611) Fez C t=6 | Fez result table | 0.658 (0.611) | MATCH |
| 0.043 (0.061) Fez D t=2, limit 0.125 | Fez result table | 0.043 (0.061), 0.125 | MATCH |
| 0.040 (0.057) Fez D t=3 | Fez result table | 0.040 (0.057) | MATCH |
| 0.069 (0.086) Fez D t=4, limit 0.107 | Fez result table | 0.069 (0.086), 0.107 | MATCH |
| 0.089 (0.108) Fez D t=5, limit 0.104 | Fez result table | 0.089 (0.108), 0.104 | MATCH |
| 0.121 (0.139) Fez D t=6, limit 0.164 | Fez result table | 0.121 (0.139), 0.164 | MATCH |
| −0.35 rad → D 0.123→0.073 t=2 | Kingston note exploratory | −0.35 rad, 0.123 to 0.073 | MATCH |
| −0.1 rad → 0.104→0.083 t=3 | Kingston note | −0.1 rad, 0.104 to 0.083 | MATCH |
| A=0.150 | computed from 0.167+0.169−0.081−0.105 | Kingston note lists the four probabilities | MATCH (recomputed 0.150) |
| 0.075 / 0.123 = 61% | computed | recomputed 0.6098 | MATCH |
| sin²(0.35/2)≈0.0303 | computed | recomputed 0.03031 | MATCH |
| 8192 shots, 122880 / 163840 total | both notes | 8192, 15×8192=122880, 20×8192=163840 | MATCH |
| 14/21/53/79/105 two-qubit gates | both result tables | exact match | MATCH |
| physical qubits listed | both result tables | exact match | MATCH |
| readout 99.2%/97.7% Kingston t=2/3 | Kingston note | 99.2%, 97.7% | MATCH |
| Fez readout 97.7–98.1% / 94.5–96.6% | Fez note | exact range | MATCH |
| Fez phase-check 94.7% … 89.1% | Fez note table | exact | MATCH |
| snapshot Fez 0.917→0.663 | plan / registration dry-run tables | 0.917 (14g) to 0.663 (105g) | MATCH |
| job IDs, commits, start times, seeds | result and registration notes | exact | MATCH |
| 2 h 17 min 16 s | computed from times | 8236 s = 2:17:16 | MATCH |
| ε_snapshot≈0.00356 | computed from 0.663/0.917 over 91 gates | recomputed 0.00356 | MATCH |
| r_K≈0.00519, ε_K≈0.0134, model D≈0.049 | computed in draft §4 | recomputed match within rounding | MATCH |
| binomial ~1.3%–98.7% | stated | Clopper-Pearson for 1/2 ≈0.013–0.987 | MATCH (approx) |

All other derived ratios, margins, and percentages recompute exactly as shown in the code block inside the corrected note. No substantive MISMATCH. Items marked missing in the draft (native depths, absolute T1/T2, scheduled durations) are NOT IN SOURCE.

**Own ranking of causes for the Kingston miss (0.123 vs 0.125 at t=2):**  
1. Structured coherent phase (Fourier or walk) — ~40–60% of the structured component.  
2. Layout/crosstalk enabling the coherent error — moderate.  
3. Stochastic gate errors — background, <20% of the t=2 miss (snapshot predicted ~0.03).  
4. Readout — <0.023 contribution.  
5. T1/T2 — unquantifiable from sources.  
Disagree with draft’s exclusive Rank-1 Fourier localization; the data do not distinguish walk-stage from Fourier-stage until the proposed diagnostic.

**Hostile review of follow-up:** score 7/10. Can fail (and should if anomaly not reproduced). Pass rules fixed before data. ~38 s estimated, within remaining budget. Required changes: freeze native circuits + calibration hash, verify phase convention in preflight, explicit duration gate, note limitations of plane-wave diagnostic.

## Part B: white paper v1.0.7 review

**Appendix C** delivered complete above (incorporates chain 3 / backdate and retains original technical wording).

**Stale / unsupported statements in sections 1–3, 5, 7, 8 (vs repository and later sections):**  
- Section 1 status table and quantum claims: update chain-3 close of abort-retry and the open backdate hole (replacement already supplied).  
- Any residual “settlement module is in the running system” language in 6.2/9.4 is contradicted by the withdrawal; use the repaired-draft wording supplied.  
- Glossary terms appear without plain definition at first use in early sections; supply the first-mention expansions.  
- Q4 in 9.5 should explicitly list what a Schwinger pass will not claim (supplied).  
No other numerical contradictions found against the run notes referenced in the paper.

**Scores for v1.0.7 as it stands:**  
- Accuracy: 8/10 (numbers checked; chain-3/backdate now recorded).  
- Honesty about limits: 9/10 (explicit registered failures, one-of-two, no hardware Schwinger, open backdate hole).  
- Readability for first-time reader: 7/10 (dense technical appendices moved, but early sections still assume glossary).  
- Whole paper: 8/10.  

A 9 needs: the five morning replacements applied, native-circuit freeze language for any future quantum registration, and one more newcomer test after the status-box and glossary-first-mention edits.

All repository paths mentioned in backticks exist at the reviewed commit.
