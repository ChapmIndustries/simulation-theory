# WC | QuantumHeH v0.2 | 2026-12-29

Registration SHA-256 ac8dab87a742ebc005d702b4df687ae902aba5236e95facd64b838916796d92a

**Offline FAIL. Hardware HOLD, UNRUN.** Zero of 512 scheduled jobs passed
(95% Wilson interval 0 to 0.007447, required lower limit 0.90).
Extrapolation reduced bias. Every job was still too imprecise at
both distances. Keep this as a benchmark and do not send it to IBM.
The [registration](2026-12-29_quantum_heh_wc_REGISTRATION.md) fixes
the tests. The [contract](../docs/contracts/CONTRACT_QuantumHeH_v0.2.md)
describes the two-qubit observable and evidence requirements. No job
submission, account access or live calibration occurred.

## Why 472 VC records missed at least one energy

All three original VC SHA-256 hashes matched byte for byte, including
20,971,520 words and the stored scores. The old joint accuracy score was 40/512. The old precision
score was 0/512. VC had already calibrated and inverted readout. Repeating
only that step could not remove gate bias or the variance of independent
product-basis measurements.

Here are controlled ablations on the same compiled VC circuits. Each
mask has its own 8,192 synthetic jobs. Columns give population bias in
mEh for 0.913522 / 1.20 Å, then counts meeting the 1.6 mEh accuracy
rule at both points. "Single" includes all noisy one-qubit operations.
The CZ channel includes gate-time relaxation. These are effective
channels in a model, not independently measured microscopic mechanisms.

| Enabled errors | Raw bias | Corrected bias | Joint raw | Joint corrected |
|---|---:|---:|---:|---:|
| None | 0 / 0 | 0 / 0 | 2512 | 2512 |
| Readout | 7.521 / 5.673 | 0 / 0 | 2 | 1781 |
| Single | 1.086 / 0.925 | 1.077 / 0.920 | 1976 | 1965 |
| Readout + single | 8.598 / 6.591 | 1.077 / 0.920 | 1 | 1569 |
| CZ | 2.177 / 1.828 | 2.177 / 1.828 | 1213 | 1213 |
| Readout + CZ | 9.681 / 7.459 | 2.177 / 1.828 | 0 | 1061 |
| Single + CZ | 3.259 / 2.750 | 3.251 / 2.746 | 496 | 493 |
| All | 10.754 / 8.405 | 3.251 / 2.746 | 0 | 575 |

Finite shots alone cause 5,680/8,192 = 69.34% misses, compared with
7,617/8,192 = 92.98% in the full model. At those rates one would expect
355 and about 476 misses per 512. The observed 472 are consistent with
the latter. Readout dominates the raw bias. CZ alone accounts for about
67% of the post-correction population shift at either R, with a small
interaction and the rest mostly single-qubit error. Keeping readout and
single-qubit errors but removing CZ raises joint accuracy from 7.02% to
19.15%. With the full noise model the corrected empirical SD is
3.092 / 2.384 mEh. Known population calibration gives 2.883 / 2.216.
The paired SD of the difference is 1.063 / 0.858. The ideal shot SD is
2.494 / 1.756. Maximum compiled ideal probability discrepancy is below
7e-16 with no routing. Transpilation adds negligible ideal bias.
Noise on the compiled gates is included above. Bias and variance interact
at a two-sided threshold. Noise can push a biased estimate into the window.
These comparisons do not uniquely apportion the 472 individual records.

Scaling the prior optimal product-basis variance bound to 1.6 mEh
requires about 51,120 ideal science shots before calibration. This
motivated the full spectral observable. No VC thresholds were changed.

## Folded spectral plan

One ordinary job. In order, four prepared columns with 4096, 512, 512,
512 shots, then each geometry with E1, E3, E5, ZZ, XX at 10240, 1536,
5120, 512, 2304. Total 45,056. At 350 µs inclusive per shot plus
2 s per subjob the one/two-subjob estimates are 17.7696 / 19.7696 s.
With 2 s overhead the verified inclusive rate must be strictly below
the limits of about 399.503 / 355.114 µs respectively (exact limits 18e6/45056 and
16e6/45056). The second case leaves only 0.2304 s total. Use the
longest folded circuit including reset, readout and repetition. These
are planning estimates. No enforceable proof of <20 s was obtained.
Unknown timing, splitting or independent cap means HOLD regardless
of the calibration. There is no budget for an automatic retry.

For both R, E1/E3/E5 had 4/12/20 CZ, 20/60/100 SX and depth 35/95/155.
The witness used one CZ per setting and depths 15/18. Both logical
and compiled checks of state, spectral observable and probabilities
were below 2e-15. The ideal full-H measurement has zero variance on
the exact ground state. The noisy basis transformation is expensive.

## Registered results

All 512 calibrations passed. The worst diagonal was 0.97265625 and
the largest condition number was 1.038834. Every row below gives
success counts. Failure reasons overlap.

| Gate | 0.913522 Å | 1.20 Å | Both |
|---|---:|---:|---:|
| Absolute primary error <=1.6 mEh | 229 | 221 | 99 |
| Primary SEM <=1.6 mEh | 0 | 0 | 0 |
| ZZ and XX physicality | 506 | 506 | 500 |
| W - 3 SEM(W) > 1 | 506 | 413 | 407 |
| All gates | 0 | 0 | 0 |

Both-point accuracy alone rose from 40/512 for VC (7.81%) to 99/512
for WC (19.34%). The measurement basis, shot allocation and estimator
all changed. Within WC, raw scale 1 passed accuracy in 0/512, corrected
scale 1 in 0/512, linear in 99/512 and quadratic in 7/512. Witness
passes fell from 512 to 407 because the cheaper diagnostic has wider
uncertainty, especially at 1.20 Å. Of the 99 jobs inside both energy
windows, only 76 also passed the physicality and witness checks.
The minimum observed energy SEMs were 2.382 and 2.424 mEh.

| Quantity | 0.913522 Å, 5 / 50 / 95% | 1.20 Å, 5 / 50 / 95% |
|---|---:|---:|
| Raw scale 1 error (mEh) | 16.237 / 18.592 / 21.119 | 16.890 / 19.327 / 21.979 |
| Corrected scale 1 (mEh) | 8.853 / 11.716 / 14.651 | 11.466 / 14.329 / 17.328 |
| Corrected scale 3 (mEh) | 24.246 / 34.879 / 46.454 | 30.578 / 41.577 / 52.845 |
| Corrected scale 5 (mEh) | 49.513 / 57.372 / 64.233 | 61.403 / 69.238 / 77.685 |
| Quadratic error (mEh) | -15.514 / -0.123 / 13.919 | -14.014 / 0.631 / 16.235 |
| Primary error (mEh) | -3.676 / 0.531 / 4.584 | -3.884 / 0.329 / 5.448 |
| Primary SEM (mEh) | 2.501 / 2.651 / 2.789 | 2.522 / 2.665 / 2.795 |
| W | 1.0853 / 1.1256 / 1.1648 | 1.0520 / 1.0939 / 1.1306 |
| W - 3 SEM(W) | 1.0132 / 1.0551 / 1.0959 | 0.9792 / 1.0230 / 1.0617 |

Mean signed error and between-job SD at 0.913522 / 1.20 Å in mEh

| Estimator | Mean errors | SD |
|---|---:|---:|
| Raw scale 1 | 18.644 / 19.404 | 1.490 / 1.570 |
| Corrected scale 1 | 11.756 / 14.331 | 1.764 / 1.839 |
| Linear | 0.428 / 0.560 | 2.567 / 2.844 |
| Quadratic | -0.287 / 0.601 | 8.811 / 9.127 |

The pointwise scatter of linear estimates is comparable to the mean
propagated SEM of 2.649 / 2.661 mEh. An ensemble mean over 512 jobs
cannot substitute for an individual budget-limited measurement.
The Wilson interval is conditional on the snapshot and sampling model.

## Replay and error model

The two complete 512-job simulations used the pinned FakeFez Aer
density-matrix simulator and the registered physical circuits and
seeds. To avoid processing the entire chip's noise table at every
batch, a scratch driver retained only the existing native error
objects on active wires. These circuits contain no delays, no other
wires and no cross-pair gate. There is no rescaling or refitting.
The same simulator, memory checks and shot-group order were used.
The direct commands below work without this optimization.

The slower duplicate runs were interrupted after matching the available
raw prefixes, including 8,667,508 bytes of WC memory and 11,816,715
of VC memory. Every available counts and scores byte also agreed.
Only the complete streams contribute. Every scheduled seed is present
once per design. No incomplete attempt was treated as an extra trial.
For WC, the largest absolute difference between modeled and aggregate
observed probabilities was 0.0009662 (maximum absolute marginal z
across outcomes 2.5933). This is a consistency check on the simulator.

## What the shot budget buys

Under the registered FakeFez target, exact channel evolution gives
corrected scale 1, 3, 5 errors of 11.829, 34.959, 57.384 mEh and
14.368, 42.483, 69.703 mEh. Linear extrapolation takes the residual
to +0.484 and +0.590 mEh. The plug-in population SEMs are 2.646 and
2.663 mEh. The respective contributions to variance in mEh² are

| R (Å) | E1 | E3 | E5 | shared calibration |
|---|---:|---:|---:|---:|
| 0.913522 | 3.305 | 0.606 | 1.773 | 1.318 |
| 1.20 | 3.560 | 0.707 | 2.103 | 0.721 |

Quadratic extrapolation gives smaller population biases (-0.00057,
-0.02495 mEh), but SEMs 8.528 and 9.130 mEh at these allocations.
These diagnostics cannot override the primary rule.

A design bound explains why shot reshuffling cannot rescue this
estimator at the modeled probabilities. Let v_ji be the single-shot
variance of the energy gradient at R_j for PUB i. Include each shared
column once. Set u_i=(v_0i+v_1i)/2 over the four calibration and six
energy PUBs. Cauchy-Schwarz bounds the mean of the two variances below
by (sum sqrt(u_i))²/N using the more favorable denominator N_i in each
term. The sum is 0.515354 Eh. Even spending all 45,056 shots on these
ten PUBs leaves the larger population SEM >=2.428 mEh. Both <=1.6
would require at least 103,746 shots in this approximation.

Even grant exact calibration for free and optimize the intercept.
The corrected single-shot SDs (Eh) in increasing scale order are
(0.154905,0.244015,0.304883) and (0.160772,0.263606,0.332028).
A linear-noise-cancelling intercept has weights
(1.25-t/2, t, -0.25-t/2). At each distance the best allocation needs
N >= (sum |a_i| SD_i / 0.0016)². This piecewise-linear numerator is
minimized at a kink. Among -0.5, 0 and 2.5 the best is t=0 at both
R. The continuous minima are 28,445.26 + 31,500.01 = 59,945.28 shots,
or 22.98 s including one overhead and no witnesses. This bound applies
to the specified independent measurements and first-order extrapolation
under fixed model probabilities. It does not preclude a better circuit,
a different estimator or hardware improvement. It concerns typical
precision, not a deterministic lower bound on any one observed SEM.

## Read-only gate

The bundled Fez snapshot is 2025-02-26 15:16:25 -05:00. Physical wires
136 and 143 have T1 = 95.621 / 149.858 µs, T2 = 93.601 / 122.509 µs,
mean readout errors 0.00463867 / 0.00439453, CZ 0.00243431 at 84 ns.
These are not current calibrations. The preflight requests updated
properties from the injected backend and checks per-field dates.
No IBM service was used here. No credential or submit path is present.

Aer from_backend on the pinned target uses symmetric bit flips. The
properties expose directional (1|0,0|1) probabilities (0,0.00927734)
and (0.00097656,0.0078125). A direct comparison of gate-only populations
agreed, while assignment changed probabilities by up to 0.0080363.
Thus the properties-based preflight predicts smaller sampling errors
on the mostly-00 signal. Each model has its own 4096 trials.

| Fixture | population residuals mEh | SEM mEh | predicted pass | gate |
|---|---:|---:|---:|---|
| Pinned target cross-check | 0.484 / 0.590 | 2.646 / 2.663 | 0/4096 | HOLD |
| Refreshed local FakeFez properties | 0.484 / 0.590 | 2.257 / 2.459 | 0/4096 | HOLD |
| Degraded properties | 77.603 / 73.667 | 8.843 / 8.066 | 0/4096 | HOLD |

Each Wilson 95% interval is [0,0.000937]. Zero hits do not imply
impossibility on a real machine. The degraded fixture quarters T1,T2,
sets both flip probabilities to 0.045 and CZ to 0.04. The two fixtures
fail freshness, offline qualification, predicted reliability and proof
of an enforceable cap. The degraded one also breaches readout and CZ
limits. A fresh service call would update the forecast but cannot
waive a failed offline registration. A future design needs a new review.

## Descriptive basis check

PySCF 2.15.1 reproduced the VC STO-3G roots within 1.2e-13 Eh.
Against the VC reference bond 0.7743 Å, STO-3G gives 0.913522 Å
(+17.98%). Full cc-pVDZ FCI gives 0.790246 Å (+2.059%) and the
projected two-qubit Hamiltonian gives 0.791352 Å (+2.202%).
The projection removes 87.75% of the absolute STO-3G bond-length
error and differs from the full-basis minimum by 0.001106 Å.

| R (Å) | cc-pVDZ FCI (Eh) | Two orbitals (Eh) | Loss (mEh) |
|---|---:|---:|---:|
| 0.700000 | -2.954909178 | -2.938715022 | 16.194 |
| 0.774300 | -2.960789065 | -2.944723754 | 16.065 |
| 0.800000 | -2.960888229 | -2.944856382 | 16.032 |
| 0.913522 | -2.954672837 | -2.938710248 | 15.963 |
| 1.200000 | -2.925764679 | -2.909574936 | 16.190 |

The active CASCI ground energies agree within 1.4e-15 Eh on this grid.
For example, in Eh at 0.7743 Å the projected Hamiltonian is

    -1.498042800102 II - 0.727057959428 (ZI+IZ)
    +0.028715067184 ZZ + 0.249625479773 XX
    -0.057225111572 (IX+XI) + 0.050807175240 (ZX+XZ).

The coefficients include nuclear repulsion and use the phase convention
in active(). All five sets are printed in the command evidence.

At its own minimum the projection loses 16.042 mEh versus full FCI
at that same R, about ten chemical accuracy units. A near-constant
offset can coexist with a much better minimum. This compression uses
the full singlet FCI density at every geometry to select orbitals. It
is a diagnostic, not an independent scalable solver or a force model.

## Reproduction

Base aa725ef34d509fe607f9554555cfdb56356916d7. Use the optional
hardware-plan and chem-audit extras, with numpy 2.3.5, qiskit 2.6.3,
qiskit-aer 0.18.4, qiskit-ibm-runtime 0.53.0 and pyscf 2.15.1.
The pinned runtime and Aer internals are intentional. No new dependency.
From the repository root, use fresh output directories.

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
    python -m simtheory.quantum.heh_draft vc
    python -c 'from simtheory.quantum.heh_draft import diagnose_vc; diagnose_vc()'
    python -m simtheory.quantum.heh_draft --wc wc
    python -c 'from pathlib import Path; from simtheory.quantum.heh_draft import wc_replay; wc_replay(Path("wc"))'
    python scripts/heh_preflight.py
    python -c 'from scripts.audit_heh import compare, active_scan; compare(); active_scan()'
    python -m pytest -q tests/test_heh.py tests/test_h2_curve.py
    python scripts/mutate_heh.py
    ruff check src tests experiments scripts/heh_preflight.py scripts/audit_heh.py scripts/mutate_heh.py
    mypy src scripts/heh_preflight.py scripts/audit_heh.py scripts/mutate_heh.py tests/test_heh.py

All 72 targeted tests passed. One external anyio pytest deprecation
warning. Ruff passed. Mypy checked 165 files. All 42 behavioral changes
were killed by test assertions, including 19 WC changes. The mutations
cover allocation, cap, observable, inverse gate, fold count, signs,
shared calibration, witness covariance, second point and boundary rules.
The optional dependencies are confined to offline analysis and tests.

Replay verified all 23,068,672 ordered two-bit words, 7,168 histograms
and 512 complete score records. Maximum SEM discrepancy from independent
block-covariance evaluation was 1.05e-17 or smaller. SHA-256 of the
three full synthetic streams, including final LF

    memory.txt  8317cccb9dc987637f73ae2c944384abd443b2623b6f20b85bc68fb409520826
    counts.txt  3b5f917cf1530de2f5396244981aee2ceb820b8495bc30ab3c78d5b4e1727007
    scores.txt  03ac4e8e5bb42a0630b6b5bed9a2ad3de07db4eaf407e4defec720e7add34637

Raw lines contain job index and PUB name followed by concatenated
words. Counts use 00,01,10,11. Score records contain both Spectral
objects and the failure tuple. Regenerate these local evidence files
with the commands above. No simulated record is a hardware receipt.

Sources for context

- The [VC run](2026-12-29_quantum_heh.md) gives the original failure,
  shot floor, basis, fitted molecular reference and literature.
- [IBM usage estimates](https://quantum.cloud.ibm.com/docs/en/guides/estimate-job-run-time)
  describe approximate overhead and repetition time. The WC cap is stricter.
- [Runtime backend interface](https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/ibm-backend)
  and [Aer noise model](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.noise.NoiseModel.html).
  The numerical behavior was checked against the installed versions.
