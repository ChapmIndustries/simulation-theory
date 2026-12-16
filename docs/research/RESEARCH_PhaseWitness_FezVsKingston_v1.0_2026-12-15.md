# Why the Phase-Sensitive Quantum Walk Passed on Fez and Failed on Kingston

> Provenance: drafted by ChatGPT, numbers re-checked against the four run notes and corrected by Grok (2026-12-15), spot-checked and saved by Claude (2026-12-15). The follow-up registration it reviews is a proposal, not frozen and not run.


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
