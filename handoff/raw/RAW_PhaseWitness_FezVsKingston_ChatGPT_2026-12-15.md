All four pinned files opened successfully. Google Drive is not required for this handoff; I am delivering the complete research note here for Claude to save.

I have respected the four-file restriction. Consequently, historical device calibration parameters not contained in those files are identified as unavailable rather than replaced with unverified specifications. The proposed follow-up registration is ready for implementation and review, but has not been executed or cryptographically frozen.

FILE: docs/research/RESEARCH_PhaseWitness_FezVsKingston_ChatGPT_2026-12-15.md

# **Why the Phase-Sensitive Quantum Walk Passed on Fez and Failed on Kingston**

**Project:** Simulation Theory\
**Date:** 2026-12-15\
**Author:** ChatGPT — Physics Modeller and Contract Author\
**Source commit:** `812efd23f2ed78463b28a0d41a782a23be3c0e9a`\
**Status:** Retrospective analysis and proposed prospective registration\
**Follow-up experiment:** `hwalk-momentum-phase-localization-v1`

## **Executive summary**

The most important finding is that IBM Kingston did not fail to produce quantum interference. It failed to reproduce the predicted joint momentum–coin probability distribution sufficiently accurately.

Both devices retained more than half the predicted interference contrast at all five measured walk lengths, including circuits containing 105 two-qubit gates.

Kingston's failure occurred in its shortest circuit, containing only 14 two-qubit gates. Its readout diagnostics were actually better than Fez's, and its interference contrast at three ticks exceeded the ideal value.

These observations make ordinary stochastic decoherence an inadequate explanation of the difference.

The leading hypothesis is a structured coherent error associated with the walk circuit, the Fourier measurement circuit, or their physical implementation on Kingston's selected qubits. A retrospective phase adjustment of −0.35 radians explains approximately 41% of Kingston's shortest-circuit distribution error.

The proposed follow-up separates errors originating in the Fourier measurement from errors accumulated during the walk. It also tests whether a coherent phase correction improves the distribution in the predicted direction.

The original verdicts remain unchanged: **Kingston FAIL; Fez PASS; one of two devices passed.**

## **1. What was measured**

A discrete Hadamard quantum walk was executed for two through six ticks. The position register was Fourier transformed before measurement, allowing interference between positions to affect the measured joint distribution of momentum and coin state.

Let:

- \\(q(k,c)\\) denote the ideal joint distribution.
- \\(d(k,c)\\) denote the position-dephased rival.
- \\(p(k,c)\\) denote the measured distribution.

The interference contrast is

\\[ C=\frac{\langle p-d,q-d\rangle} {\langle q-d,q-d\rangle}. \\]

The ideal walk has \\(C=1\\). A position-incoherent state has expected \\(C=0\\), even if its coin probabilities differ from the prediction.

The total-variation distance is

\\[ D(p,q)=\frac12\sum\_{k,c}|p(k,c)-q(k,c)|. \\]

The registered test requires both:

\\[ C\_{\min}>0.5, \qquad D\_{\max}<\frac12 D(q,d), \\]

where the extrema are calculated over 1,000 deterministic bootstrap resamples.

Both conditions must hold at ticks 2, 3 and 4. Ticks 5 and 6 are diagnostic measurements.

### **1.1 Hardware and circuit inventory**

| Parameter            | Kingston               | Fez                    |
| -------------------- | ---------------------- | ---------------------- |
| Processor            | Heron r2               | Heron r2               |
| Device qubits        | 156                    | 156                    |
| Registration         | v1                     | v2                     |
| Hardware date, UTC   | Dec. 13                | Dec. 14                |
| Walk circuits        | 5                      | 5                      |
| Readout circuits     | 10                     | 10                     |
| Phase-check circuits | 0                      | 5                      |
| Shots per circuit    | 8,192                  | 8,192                  |
| Total shots          | 122,880                | 163,840                |
| Error mitigation     | None                   | None                   |
| Job ID               | `dcfhibtorb1c738v7kug` | `dcfjinlorb1c738va6h0` |
| Verdict              | FAIL                   | PASS                   |

### **1.2 Compiled walk circuits**

| Tick | Logical qubits | Two-qubit gates, both devices | Kingston physical qubits | Fez physical qubits |
| ---- | -------------- | ----------------------------- | ------------------------ | ------------------- |
| 2    | 3              | 14                            | 69, 68, 67               | 24, 23, 22          |
| 3    | 3              | 21                            | 69, 68, 67               | 24, 23, 22          |
| 4    | 4              | 53                            | 57, 67, 68, 66           | 24, 23, 22, 16      |
| 5    | 4              | 79                            | 136, 123, 122, 124       | 24, 23, 22, 16      |
| 6    | 4              | 105                           | 142, 143, 144, 136       | 24, 23, 22, 16      |

**Missing metadata:** compiled circuit depth, scheduled duration, individual gate durations and native instruction sequences are not stated in the four permitted files. Gate count must not be presented as circuit depth.

### **1.3 Interference contrast**

The margin is the registered lower bound minus 0.5. Positive margins pass.

| Tick | Kingston C | Lower bound | Margin | Fez C | Lower bound | Margin |
| ---- | ---------- | ----------- | ------ | ----- | ----------- | ------ |
| 2    | 0.807      | 0.773       | +0.273 | 0.865 | 0.826       | +0.326 |
| 3    | 1.079      | 1.021       | +0.521 | 0.922 | 0.863       | +0.363 |
| 4    | 0.836      | 0.763       | +0.263 | 0.722 | 0.643       | +0.143 |
| 5    | 0.632      | 0.576       | +0.076 | 0.641 | 0.577       | +0.077 |
| 6    | 0.713      | 0.676       | +0.176 | 0.658 | 0.611       | +0.111 |

Both devices passed every contrast test.

### **1.4 Distribution accuracy**

The margin is the distance limit minus the registered upper bound. Positive margins pass.

| Tick | Limit | Kingston D | Upper | Margin | Fez D | Upper | Margin |
| ---- | ----- | ---------- | ----- | ------ | ----- | ----- | ------ |
| 2    | .125  | .123       | .139  | −.014  | .043  | .061  | +.064  |
| 3    | .125  | .104       | .123  | +.002  | .040  | .057  | +.068  |
| 4    | .107  | .078       | .097  | +.010  | .069  | .086  | +.021  |
| 5\*  | .104  | .103       | .122  | −.018  | .089  | .108  | −.004  |
| 6\*  | .164  | .100       | .117  | +.047  | .121  | .139  | +.025  |

\*Diagnostic ticks outside the verdict.

### **Measured distribution error**

Total-variation distance; lower is better

Kingston

Fez

Registered limit

t = 2

0.123

0.043

t = 3

0.104

0.040

t = 4

0.078

0.069

t = 5

0.103

0.089

t = 6

0.100

0.121

The formal verdict uses bootstrap bounds, rather than these point estimates.

The difference at tick 2 is substantial:

\\[ 0.123/0.043=2.86. \\]

Kingston's distribution error was approximately 2.86 times Fez's.

Yet at tick 6 Kingston had both higher contrast and lower distribution error than Fez. This argues against a simple machine-wide quality ranking.

Sources: frozen registrations and hardware result tables.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub Raw+3



## **2. Confounding differences between the runs**

The two registrations are not identical, but the scientific acceptance conditions are.

| Variable              | Kingston                | Fez                    | Interpretation                    |
| --------------------- | ----------------------- | ---------------------- | --------------------------------- |
| Registration          | v1                      | v2                     | Separate prospective attempts     |
| Logical walk          | Same                    | Same                   | Controlled                        |
| Fourier measurement   | Same logical operation  | Same logical operation | Controlled at logical level       |
| Two-qubit gate counts | Same                    | Same                   | Controlled in aggregate           |
| Bootstrap seed        | 20261214                | 20261215               | Different resampling streams      |
| Acceptance thresholds | Same                    | Same                   | Controlled                        |
| Shots                 | 8,192                   | 8,192                  | Controlled                        |
| Phase diagnostic      | Absent                  | Present                | Additional information on Fez     |
| Physical layout       | Changes at longer ticks | Stable at longer ticks | Confounded                        |
| Execution commit      | `403036d`               | `2c61794`              | Different software revisions      |
| Start time, UTC       | 22:16:03                | 00:33:19               | Different calibration environment |
| Backend selection     | Least busy eligible     | Excludes Kingston      | Different selection condition     |
| Native transpilation  | Not fully documented    | Not fully documented   | Uncontrolled or unverified        |

The execution start times were separated by 2 hours, 17 minutes and 16 seconds.

The v2 registration explicitly retained the original circuit definitions and acceptance conditions. It did not introduce an easier interference experiment.

However, identical logical circuits and two-qubit gate counts do not imply identical native circuits. Gate direction, pulse implementation, scheduling, routing and surrounding spectator qubits may differ.

Fez consistently used one physical region of the processor. Kingston moved between different regions for its longer circuits.

The observed difference is therefore best described as a **device-layout-calibration-compilation difference**, rather than an isolated machine effect.

The bootstrap seed change cannot explain the difference in point estimates: Kingston's \\(D=0.123\\) and Fez's \\(D=0.043\\) are calculated from their measured distributions independently of bootstrap resampling.

Whether Kingston would have obtained exactly the same formal verdict under the v2 bootstrap seed requires the original counts and checker, which are outside this review's permitted sources.

Sources: both registration notes and hardware records.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub Raw+2



## **3. Candidate causes, ranked by likelihood**

The following ranking concerns the unusual distribution error observed on Kingston at ticks 2 and 3, not the general sources of error in superconducting quantum computers.

The permitted documents identify the processors as Heron r2 but do not provide their individual calibrated two-qubit gate error rates, T1, T2, gate durations or crosstalk measurements. The quantitative device-specific evidence below therefore comes from the published experimental notes and their calibration-snapshot simulations.

### **Rank 1 — Coherent phase error in the Fourier measurement**

High plausibility; location not established

Kingston's tick-2 distribution contains the following deviations.

### **Evidence of structured probability distortion**

Kingston, tick 2

Probability

k=1, L

0.167

k=3, R

0.169

k=1, R

0.081

k=3, L

0.105

The dashed line marks the ideal probability of 0.125 in each of these four outcomes.

Define the signed asymmetry

\\[ A=p(1,L)+p(3,R)-p(1,R)-p(3,L). \\]

The ideal value is zero. Kingston produced

\\[ A=0.167+0.169-0.081-0.105 =\boxed{0.150}. \\]

These four outcomes alone contribute

\\[ \frac{0.042+0.044+0.044+0.020}{2} =0.075 \\]

to the total-variation distance.

Thus approximately 61% of the measured distance is attributable to deviations in these four bins:

\\[ 0.075/0.123=61.0\\%. \\]

Under a multinomial shot-noise calculation,

\\[ \operatorname{SE}(A) =\sqrt{\frac{0.522-0.150^2}{8192}} \approx0.0078. \\]

The observed asymmetry is approximately 19 standard errors from zero under this sampling model. It is not plausibly explained by ordinary independent shot noise.

The existing retrospective analysis found that adding a phase of −0.35 radians to one register qubit before the Fourier transform reduced the distance to the observed distribution from 0.123 to 0.073.

The fraction of discrepancy explained by this altered prediction is

\\[ \frac{0.123-0.073}{0.123} =40.7\\%. \\]

For a simple Ramsey experiment, the wrong-outcome probability corresponding to this phase is approximately

\\[ P\_{\rm wrong}=\sin^2(0.35/2) =0.0303. \\]

At 8,192 shots, that is approximately 248 wrong outcomes.

**Expected signature:** directional redistribution between momentum bins, a nonzero signed asymmetry and a predictable response to positive and negative phase corrections. Pure loss of coherence does not naturally produce this pattern.

A measurement-stage coherent error is the leading actionable hypothesis, although the retrospective phase fit does not establish where the error originated.

### **Rank 2 — Coherent error accumulated inside the walk**

High plausibility; close alternative to Rank 1

An erroneous phase generated during conditional shifts or coin operations can survive until the Fourier transform, where it produces the same kind of directional probability redistribution.

The reported retrospective phase correction differs between ticks:

| Tick | Fitted phase                        | Original D | Adjusted D | Relative reduction |
| ---- | ----------------------------------- | ---------- | ---------- | ------------------ |
| 2    | −0.35 rad                           | .123       | .073       | 40.7%              |
| 3    | −0.10 rad                           | .104       | .083       | 20.2%              |
| 4    | No substantial improvement reported | .078       | —          | —                  |

The changing fitted phase and affected qubit weaken the hypothesis of one universal, static Fourier-stage offset.

As an illustrative estimate, distributing 0.35 radians equally across 14 entangling gates gives

\\[ 0.35/14=0.025\text{ radians per gate}, \\]

or approximately 1.43 degrees per gate.

This is not a measured gate over-rotation. Real coherent errors propagate through intervening operations and need not add linearly.

Nevertheless, it illustrates why small systematic errors can produce meaningful circuit-level distortions without destroying interference.

Kingston's tick-3 contrast of 1.079 is particularly important. Its bootstrap lower bound was 1.021. Simple attenuation of ideal interference cannot produce that expected value.

**Expected signature:** a clean standalone Fourier diagnostic alongside a distorted full walk; sensitivity to the number, ordering and compilation of walk operations; signed distribution errors rather than uniformly weakened contrast.

The first two hypotheses are close enough in plausibility that neither should be declared established.

### **Rank 3 — Physical layout and crosstalk**

Moderate plausibility

Kingston used four distinct physical layouts across five walk circuits. Fez used one three-qubit layout and one four-qubit extension of that layout.

Kingston's tick-5 readout region performed much worse than its tick-2 region.

| Kingston layout diagnostic | Tick 2 | Tick 5 |
| -------------------------- | ------ | ------ |
| All-zero correct           | 99.2%  | 83.7%  |
| All-one correct            | 97.7%  | 78.9%  |
| All-zero failure           | 0.8%   | 16.3%  |
| All-one failure            | 2.3%   | 21.1%  |

The all-zero failure probability increased by approximately 20.4 times. The all-one failure probability increased by approximately 9.2 times.

These are direct indications of physical-region heterogeneity, although they do not directly measure crosstalk.

A spectator-induced conditional phase could produce the observed interference asymmetry. For example, if the fitted 0.35-radian phase accumulated over an unknown interaction duration \\(\tau\\),

\\[ \Delta f=\frac{0.35}{2\pi\tau}. \\]

Expressed in terms of a duration measured in microseconds:

\\[ \Delta f\approx \frac{55.7}{\tau\_{\mu s}}\text{ kHz}. \\]

This is a conditional estimate, not a measurement of Kingston's residual coupling.

**Expected signature:** strong dependence on physical layout, spectator state or simultaneous operations; correlated errors between particular qubits; potentially coherent asymmetries.

Layout choice is also an enabling condition for the first two hypotheses, rather than a completely independent noise mechanism.

### **Rank 4 — Stochastic two-qubit gate errors**

Likely background contributor; weak explanation of the verdict difference

Both devices executed the same two-qubit gate counts.

From the published Fez calibration-snapshot simulation, contrast decreased from 0.917 at 14 gates to 0.663 at 105 gates.

An illustrative exponential attenuation model gives

\\[ \epsilon\_{\rm snapshot} =1-\left(\frac{0.663}{0.917}\right)^{1/91} \approx0.00356. \\]

This corresponds to approximately 0.36% effective contrast loss per additional two-qubit gate.

The analogous endpoint estimate on actual Fez is

\\[ 1-\left(\frac{0.658}{0.865}\right)^{1/91} \approx0.30\\%. \\]

These are effective attenuation estimates, not calibrated native-gate infidelities.

Kingston's contrast does not decrease monotonically with gate count. In particular, the increase from 0.807 to 1.079 between ticks 2 and 3 cannot be explained by a uniform depolarising mechanism.

**Expected signature:** decreasing interference contrast as circuit size increases, increasing probability in ideally suppressed outcomes, and broadly symmetric distribution distortion.

The longer-circuit results are consistent with stochastic errors contributing to the background noise. They do not establish stochastic errors as the primary cause of Kingston's shortest-circuit failure.

### **Rank 5 — T1 relaxation and T2 dephasing**

Plausible background contributor; insufficient measurements

For a circuit duration \\(\tau\\), simple relaxation and dephasing models give

\\[ P\_{\rm relaxation}=1-e^{-\tau/T_1}, \qquad V=e^{-\tau/T_2}. \\]

If Fez's endpoint contrast ratio were attributed entirely to additional dephasing, the inferred additional duration in coherence-time units would be

\\[ \frac{\Delta\tau}{T_2} =-\ln(0.658/0.865) \approx0.274. \\]

The equivalent Kingston endpoint estimate is

\\[ -\ln(0.713/0.807)\approx0.124. \\]

These estimates are descriptive only. They assume a common multiplicative noise mechanism and disregard changes in layout and circuit structure.

Actual T1, T2 and scheduled circuit durations are unavailable in the allowed sources. No absolute device-specific relaxation estimate is justified.

**Expected signature:** loss of interference visibility, population shifts toward the ground state, and sensitivity to inserted delays.

Ordinary dephasing alone does not explain the strong signed momentum asymmetry or Kingston's super-ideal contrast.

### **Rank 6 — Readout error as the cause of the tick-2 failure**

Low plausibility for tick 2; substantial contributor at tick 5

Kingston's short-circuit readout performance was superior to Fez's.

| Diagnostic       | Kingston, ticks 2–3 | Fez, reported range |
| ---------------- | ------------------- | ------------------- |
| All-zero correct | 99.2%               | 97.7–98.1%          |
| All-one correct  | 97.7%               | 94.5–96.6%          |

For a readout channel whose probability of altering an outcome is bounded by \\(r\_{\rm joint}\\),

\\[ D(p\_{\rm observed},p\_{\rm pre-readout}) \le r\_{\rm joint}. \\]

If Kingston's tested maximum joint readout failure of 2.3% were representative of all input bitstrings, readout could contribute at most 0.023 to total-variation distance.

That is less than one-fifth of the observed 0.123.

The qualification matters: all-zero and all-one calibration circuits do not measure the entire readout confusion matrix. State-dependent or correlated readout errors remain possible.

At tick 5, however, readout failure exceeding 20% on the all-one diagnostic is large enough to plausibly explain the registered distribution failure.

**Expected signature:** redistribution between bitstrings connected by bit flips, dependence on bit identity, and corresponding errors in computational-basis calibration circuits.

### **Published device-characteristic sources**

Within the four-file restriction, the available published characteristics are the device identities, layout-specific readout measurements, gate counts and calibration-snapshot predictions:

[Kingston hardware characteristics](https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/812efd23f2ed78463b28a0d41a782a23be3c0e9a/runs/2026-12-13_walk_momentum_ibm_kingston.md?utm_source=chatgpt.com)

[Fez hardware characteristics](https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/812efd23f2ed78463b28a0d41a782a23be3c0e9a/runs/2026-12-14_walk_momentum_v2_ibm_fez.md?utm_source=chatgpt.com)

[Fez, Torino and Marrakesh calibration-snapshot results](https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/812efd23f2ed78463b28a0d41a782a23be3c0e9a/runs/2026-12-14_walk_momentum_v2_registration.md?utm_source=chatgpt.com)

External IBM specifications were not retrieved because the brief explicitly restricted browsing to four files. Device-specific native-gate errors, T1, T2 and durations remain outstanding measurements.

## **4. Simple noise model and fitted effective error rates**

### **4.1 Model definition**

Consider a deliberately simplified model:

\\[ p\_{\rm pre-readout}=s q+(1-s)u, \\]

where \\(u\\) is the uniform distribution and

\\[ s=(1-\epsilon)^g. \\]

Here, \\(g\\) is the number of two-qubit gates and \\(\epsilon\\) is an effective depolarisation parameter per gate.

After this attenuation, apply independent symmetric readout flips with probability \\(r\\) per measured bit.

This is a phenomenological circuit-level model. It is not equivalent to simulating each native two-qubit gate's local quantum channel.

### **4.2 Readout parameter estimates**

Assuming identical, independent symmetric readout errors across three qubits,

\\[ P\_{\rm correct}=(1-r)^3. \\]

For Kingston, using the mean of its all-zero and all-one correctness measurements,

\\[ P_K=(0.992+0.977)/2=0.9845. \\]

Therefore,

\\[ r_K=1-0.9845^{1/3} \approx0.00519. \\]

For Fez, using the midpoints of the reported ranges as an approximation,

\\[ P_F=(0.979+0.9555)/2=0.96725, \\]

giving

\\[ r_F=1-0.96725^{1/3} \approx0.01104. \\]

Estimated symmetric readout-flip probabilities are approximately 0.52% and 1.10%, respectively.

The Fez estimate uses aggregated ranges, not exact tick-2 calibration values.

### **4.3 Fitting the tick-2 contrast**

The ideal tick-2 distribution has a momentum-dependent cosine structure. For conventional binary momentum encoding, its contrast contains two-bit and three-bit parity components.

Independent symmetric readout flips attenuate a parity component of weight \\(w\\) by \\((1-2r)^w\\).

Defining \\(a=1-2r\\), the resulting contrast model is

\\[ C=(1-\epsilon)^g \frac{a^2+a^3}{2}. \\]

For Kingston:

\\[ a_K=0.98962, \\]

\\[ R_K=\frac{a_K^2+a_K^3}{2} \approx0.9743. \\]

With \\(g=14\\),

\\[ 0.807=0.9743(1-\epsilon_K)^{14}, \\]

\\[ \epsilon_K =1-(0.807/0.9743)^{1/14} \approx\boxed{0.01335}. \\]

For Fez:

\\[ a_F=0.97792, \\]

\\[ R_F\approx0.9458, \\]

\\[ 0.865=0.9458(1-\epsilon_F)^{14}, \\]

\\[ \epsilon_F =1-(0.865/0.9458)^{1/14} \approx\boxed{0.00636}. \\]

Kingston

# **1.34%**

Effective gate attenuation fitted to tick-2 contrast

Fez

# **0.64%**

Effective gate attenuation fitted to tick-2 contrast

These are fitted effective rates, not experimentally measured gate-error probabilities.

### **4.4 Can these rates reproduce the actual outcomes?**

For the same tick-2 model, the predicted total-variation distance, including symmetric readout flips, is

\\[ D\_{\rm model}=\frac{1-sa^3}{4}. \\]

Kingston:

\\[ s_K=0.807/0.9743\approx0.8283, \\]

\\[ D_K\approx \frac{1-0.8283(0.98962)^3}{4} \approx0.049. \\]

Fez:

\\[ s_F=0.865/0.9458\approx0.9146, \\]

\\[ D_F\approx \frac{1-0.9146(0.97792)^3}{4} \approx0.036. \\]

| Quantity                        | Kingston | Fez  |
| ------------------------------- | -------- | ---- |
| Measured contrast               | .807     | .865 |
| Fitted contrast                 | .807     | .865 |
| Measured distance               | .123     | .043 |
| Model distance                  | .049     | .036 |
| Unexplained distance difference | .074     | .007 |

### **Where the simple noise model breaks**

Measured versus modelled tick-2 distribution distance

.123

.049

**Kingston**

Residual: .074

.043

.036

**Fez**

Residual: .007

Orange/blue: measuredGrey: modelled

The residual for Kingston is approximately ten times larger than Fez's.

Alternatively, fitting Kingston's measured distance instead of its contrast requires

\\[ sa_K^3=1-4(0.123)=0.508, \\]

\\[ s\approx0.524, \\]

\\[ \epsilon\approx1-0.524^{1/14} \approx4.5\\%. \\]

That rate predicts contrast of approximately 0.511, rather than the observed 0.807.

**The requested single error rate that reproduces both Kingston observables does not exist within this model.**

Moreover, neither device's complete five-tick result can be reproduced exactly by one stationary attenuation rate.

This model failure is a scientific result of the analysis. Introducing a fictitious fitted rate that reproduces the verdict while contradicting the measured contrast would conceal the principal phenomenon requiring explanation.

## **5. REGISTRATION — Phase-error localization experiment**

**Registration ID:** `hwalk-momentum-phase-localization-v1`

**Status:** Proposed for prospective freeze.

### **5.1 Research question**

Does the structured phase-sensitive distortion previously observed on Kingston originate predominantly in the Fourier measurement circuit, or does it require execution of the walk circuit?

Secondary question: does a fixed phase adjustment improve the observed distribution in the direction predicted from the historical result?

### **5.2 Device and layout**

Use `ibm_kingston`, with the historical short-circuit layout:

`69, 68, 67`.

Do not substitute another device or layout under this registration.

If the layout is unavailable, the experiment is not executed.

Record and freeze the logical-to-physical mapping, transpiler version, seed, optimization configuration, native instructions, scheduled duration, current calibration parameters and layout before collecting hardware outcomes.

Compile the walk and Fourier blocks once. Preserve the common Fourier suffix across diagnostic variants using explicit compilation boundaries. Do not allow independent optimization to silently produce different suffix implementations.

### **5.3 Circuit inventory**

Every circuit receives 8,192 shots.

| ID    | Circuit                                                                        | Purpose                       |
| ----- | ------------------------------------------------------------------------------ | ----------------------------- |
| R0–R7 | Prepare each three-bit computational-basis state                               | Complete readout matrix       |
| W0    | Original two-tick walk and Fourier transform                                   | Reproduce anomaly             |
| W+    | W0 with +0.35 rad on historical target register qubit before Fourier transform | Predicted cancellation        |
| W−    | W0 with −0.35 rad on same qubit                                                | Opposite-sign control         |
| F0–F3 | Prepare each of four register plane waves; apply shared Fourier block          | Fourier correctness           |
| FX    | Target register qubit Ramsey sequence, X analysis                              | Cosine component              |
| FY    | Same Ramsey sequence, Y analysis                                               | Sine component                |
| P0    | Original two-tick walk, position-basis measurement                             | Position control              |
| W1    | Independently sampled copy of W0                                               | Drift/reproducibility control |

Total: 19 circuits and 155,648 shots.

The correction signs must use the same phase convention as the historical fit. Verify them through noiseless simulation before freezing. The historical −0.35-radian fitted error predicts that the opposite adjustment should compensate it.

The standalone Ramsey circuits are supporting diagnostics; the common Fourier-block tests are the primary measurement-stage controls.

### **5.4 Quantum-time budget**

The v1 plan estimated approximately 30 seconds for 15 circuits with 8,192 shots each.

A proportional estimate gives

\\[ 30\times19/15=38\text{ seconds}. \\]

The new circuits are predominantly short calibration and diagnostic circuits rather than long walks.

The estimate is therefore compatible with the requested 60-second budget. The prior v2 plan also estimated less than one minute for 20 circuits at the same shot count.

Actual quantum usage is not established by wall-clock job duration.

**Budget gate:** submit only if the available processor-time estimate for the complete job does not exceed 60 seconds. If this cannot be established, do not execute under this registration.

No additional hardware jobs are authorized by this experiment.

### **5.5 Preflight simulation**

Before submission, generate noiseless expected distributions for every circuit.

Verify that:

- Both W0 and W1 reproduce the exact registered tick-2 prediction.
- Plane-wave inputs produce their deterministic Fourier outcomes under the project's Fourier sign convention.
- Injecting −0.35 radians at the historically identified location produces a positive signed asymmetry under the recorded convention.
- Adding +0.35 radians reverses that injected error.
- The Fourier suffix is identical at the native instruction level for the circuits intended to share it.

Failure of any preflight condition blocks hardware submission.

### **5.6 Registered statistics**

The primary anomaly statistic is

\\[ A=p(1,L)+p(3,R)-p(1,R)-p(3,L). \\]

The historical reference is \\(A=0.150\\).

Define

\\[ A_0=(A\_{W0}+A\_{W1})/2. \\]

Define the improvement associated with the predicted correction:

\\[ I=D(p\_{W0},q)-D(p\_{W+},q). \\]

Define the sign-control statistic:

\\[ J=D(p\_{W-},q)-D(p\_{W+},q). \\]

For Fourier circuit \\(F_j\\), define \\(E_j\\) as the measured probability of any incorrect output.

Using the readout matrix measured by R0–R7, define \\(B_j\\) as the probability of an incorrect readout when the circuit's ideal output bitstring was prepared directly.

Define the readout-adjusted excess error diagnostic

\\[ F=\frac14\sum\_{j=0}^{3}(E_j-B_j). \\]

This subtraction is a diagnostic comparison, not a complete inversion of the readout channel.

For the Ramsey circuits, publish the signed quadratures and estimated phase

\\[ \widehat{\phi}=\operatorname{atan2}(Y,X), \\]

using the preflight-verified sign convention.

Publish all raw counts. Calculate deterministic multinomial bootstrap confidence intervals using 10,000 resamples, with seed `20261216`, separately resampling the contributing circuits.

Use central 99% intervals for the registered decisions. Denote their lower and upper bounds by L and U.

The following numerical thresholds are prospective design choices motivated by the historical 0.150 asymmetry, 0.050 retrospective distance improvement and estimated 0.0303 phase-induced error probability. They are not previously measured thresholds.

### **5.7 Decision rules**

**Gate G1 — Reproduction of the anomaly**

Require:

\\[ L(A_0)>0.08. \\]

Also require that the two W0 measurements are stable enough that

\\[ U(|A\_{W0}-A\_{W1}|)<0.04. \\]

Otherwise classify the historical anomaly as NOT REPRODUCED or UNSTABLE, respectively.

**Gate G2 — Coherent correction response**

Require both:

\\[ L(I)>0.02, \qquad L(J)>0.03. \\]

This requires improvement in the predicted direction and superiority over the opposite-sign correction.

If either condition fails, coherent correction is NOT ESTABLISHED.

**Gate G3 — Fourier measurement anomaly**

Classify the Fourier diagnostic as ANOMALOUS if

\\[ L(F)>0.02. \\]

Classify it as CLEAN AT THE REGISTERED SCALE if

\\[ U(F)<0.02. \\]

Otherwise classify it as INCONCLUSIVE.

An anomalous Fourier error alone is not sufficient to identify a coherent phase mechanism. Publish its bit-resolved distribution and the Ramsey quadratures alongside the classification.

### **5.8 Interpretation**

### **Registered decision tree**

**Does the Kingston asymmetry reproduce?**

G1

No / unstable

**Inconclusive**

Historical condition not reproduced

Yes

**Does the correction work?**

G2

When G1 and G2 both pass:

**Fourier anomalous**

Measurement-stage contribution supported.

**Fourier clean**

Walk-stage origin favored.

If G2 fails or G3 is inconclusive, phase localization is not established.

| Outcome                                 | Registered conclusion                                                    |
| --------------------------------------- | ------------------------------------------------------------------------ |
| G1 passes, G2 passes, Fourier anomalous | Coherent correction supported; measurement-stage contribution plausible  |
| G1 passes, G2 passes, Fourier clean     | Coherent correction supported; walk-dependent error favored              |
| G1 passes, G2 fails                     | Historical distortion reproduced; simple phase-offset model insufficient |
| G1 fails                                | Historical anomaly not reproduced at this calibration                    |
| Stability condition fails               | Drift or sampling instability prevents localization                      |
| G3 inconclusive                         | Measurement-versus-walk localization unresolved                          |

A clean plane-wave diagnostic does not mathematically exclude every possible Fourier-stage coherent error. In particular, an error diagonal in the tested input basis may escape a probability-only diagnostic. The localization conclusion must therefore remain comparative rather than absolute.

### **5.9 Publication and stopping rule**

Execute one authorized hardware job after prospective freeze and Chris's approval.

Archive the first completed job regardless of outcome. Publish the complete readout matrix, raw distributions, exact circuit definitions, native circuits, calibration snapshot, time usage, bootstrap bounds and all registered diagnostic classifications.

No threshold changes, alternate layout searches or second attempts are permitted under the same registration ID.

The experiment does not replace either previous registered verdict.

## **6. What cannot be concluded from two runs**

The evidence does not establish that Kingston is generally inferior to Fez.

Kingston outperformed Fez on several individual measurements, including contrast at ticks 3, 4 and 6 and distribution distance at tick 6.

Nor do the results establish that:

- Kingston's T1 or T2 times were shorter.
- Kingston's calibrated entangling gates had higher infidelity.
- Crosstalk caused the observed asymmetry.
- The coherent error was generated specifically inside the Fourier transform.
- A single phase correction would repair every walk length.
- The historical discrepancy remains present on Kingston today.
- The observed interference implies entanglement, quantum advantage or a uniquely quantum ledger mechanism.

Two devices measured under different physical layouts and calibration conditions cannot establish a population-level hardware success probability with useful precision.

Even treating the two outcomes as independent representative Bernoulli trials, which is a strong and questionable assumption, one success in two trials gives an exact 95% binomial interval of approximately 1.3% to 98.7%.

The scientifically defensible result is narrower and more useful:

Both devices produced substantial phase-sensitive interference. Fez reproduced the theoretical distribution within the registered acceptance conditions. Kingston did not establish that accuracy at tick 2. Its structured probability distortion is poorly described by ordinary depolarisation plus symmetric readout noise and is partly explained by a retrospective coherent phase model.

A targeted localization experiment is now more informative than another unrestricted replication.

### **Final assessment**

The Kingston failure should be preserved as a scientifically valuable result rather than treated as an inconvenient precursor to the Fez success.

The failed noise-model fit identifies a concrete discrepancy between simplified calibration-based predictions and actual phase-sensitive hardware behavior. The proposed experiment converts that discrepancy into a prospective, falsifiable diagnostic.

**Review disposition:** retain both historical verdicts; approve the follow-up for implementation and noiseless preflight verification before prospective freeze.

**Review limitations:** all four authorized documents were read. No additional repository files, historical calibration archives or external device specifications were inspected. Arithmetic and analytical models were evaluated from the published summary values; no raw-count reconstruction, software execution or hardware experiment was performed. Circuit-depth and duration metadata, independent verification of the historical phase fit, and a guaranteed processor-time estimate remain outstanding.

END OF FILE
