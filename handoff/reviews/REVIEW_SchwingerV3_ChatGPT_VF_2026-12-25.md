VF  |  Second outside review of schwinger-n4-v3
25 December 2026  •  ChatGPT for Chris Chapman and Claude

FIX-THEN-FREEZE

Keep the science rule, shot count, echo depths, cut points and all-pairs rule unchanged. Fix the interpretation before freezing. The draft asks whether a model fits, and the stored LOW/FAIL sentence already pronounces that model incomplete. The design measures a contrast and compares it with two reference rates. It never calculates how surprising a science miss would be under the model. A single result cannot support that sentence.

The local Fez rehearsal passed 17/17 and replayed as PASS. Seven pair intervals were LOW and two were OPEN, so the secondary reading was OPEN. The real Fez v2 archive still fails 16/17. Its only miss is substantial at this shot count. I found no adjustable primary criterion once valid counts arrive. Neither the first review nor this review authorizes hardware. I left the draft and repository sources untouched, made no provider submission and used zero QPU seconds.

Scores on a 1–10 scale for the draft as reviewed

Physics       9   Exact discrete dynamics and a correct depolarizing inversion. A coherent gate can fool the echo in either direction.
Statistics    8   Valid single-run control of false agreement under the stated sampling assumptions. The categorical comparison has little power near the rates of interest and supplies no model-fit test.
Honesty       9   Clear prior failures, single attempt, retention limits and origin caveat. The LOW/FAIL message and opening question go beyond the evidence.
WHOLE         8   Ready for a small revision. The primary decision is sound. The new scientific interpretation needs the changes below.

Scope and provenance

Brief at 3d81a3a, file handoff/briefs/BRIEF_VF_SchwingerV3Read_ChatGPT_2026-12-25.md.
Review base https://github.com/ChapmIndustries/simulation-theory/tree/e9f3389335d52cd0e3cafaf5909933750868ab3e
Draft D = runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md
Code S = src/simtheory/quantum/schwinger_v3.py
Rules V = src/simtheory/quantum/schwinger_v1.py
Runner R = experiments/schwinger_run.py
Tests T = tests/test_schwinger_v3.py

I read D, S, T, the v2 Fez note, its JSONL, state, calibration and saved audit, and part 2 of handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md. I also checked the v0.2 contract, V, R, circuit and hardware helpers, the Kingston archive, the registered noise results and replay note, and the record threat model. Grok's condensed read reports 14 passed, 14 skipped on an earlier base and recommends FREEZE. I agree on the locked primary rule. I differ on the interpretation of the new diagnostic. All 28 v3 tests ran here, including the local Aer cases.

1  |  Exact changes for the owner

Required before freeze

1. Replace D21–22 with the following two paragraphs.

“Do all 17 checks pass for the retained science outcomes in this one job? Where do the same-job, isolated-pair echo intervals fall relative to the two prespecified simulation reference rates?

“The echo comparison is descriptive. No goodness-of-fit test, prediction of the probability of PASS, or inference about either earlier device run is registered.”

Use this corresponding text for S38, PREREG_V3["question"].

“Do all 17 conditional science checks pass, and where do the isolated-pair echo intervals fall relative to the two simulation reference rates? The comparison is descriptive.”

2. Replace the two interpretation cells in each of D103–104 and the corresponding four strings in S79–80 with exactly the same text. Leave the conditions, precedence and OPEN/UNRESOLVED rows unchanged.

LOW  / PASS    “Agreement with LOW echo proxies on every pair.”
LOW  / FAIL    “Miss with LOW echo proxies on every pair. This result alone does not reject the noise model.”
HIGH / PASS    “Agreement with HIGH echo proxies on every pair.”
HIGH / FAIL    “Miss with HIGH echo proxies on every pair. The cause remains undetermined.”

Append to D109.

“The bands describe effective rates under the echo model. A pair can be OPEN even when its point estimate is below 0.004 or above 0.008. Report all intervals even when the aggregate is OPEN or UNRESOLVED, with unavailable intervals marked as such. The two reference rates were simulated on one fixed Fez compilation with one seed per setting. They do not calibrate a decision boundary for another layout or device.”

The test at T68–76 reads its expected interpretation from the same table. Add a literal LOW/FAIL text assertion, preserve the no-override cases, pin the revised draft hash at T27, and rerun the tests and both local commands. Keep the reviewed draft hash below as historical evidence. A wording change in the registered dictionary changes its hash and the manifest. Any later status-only freeze must identify the new frozen hash and retain the draft evidence.

Recommended clarifications, with no change to acceptance

3. Replace D44–47 with the following.

“For a complete, valid batch, all 17 checks must pass. Any miss is FAIL. At ticks 3–7, passing the distance check also guarantees the field comparison. The 17 reported checks are dependent. Under independent, identically distributed shots within each science circuit, the chance of falsely certifying the joint conditional science claim in this one run is at most 1%. This bound excludes the echo interpretation, the underlying retention probability and a search across runs. Agreement concerns retained Z-basis outcomes of the discrete circuit. Different operations can produce those outcomes.”

4. Insert after D29 and reflect in the v3 selection text if adopted.

“Before reading queues, log the account and instance identifiers, selection window, budget calculation and next-window rule. Use the first complete timestamped queue list in that window. Compile only the selected device. If eligibility, calibration, compilation, audit or budget prevents submission, record the reason and postpone to the next declared window. Never substitute a device or rescan for a preferred layout.”

This limits pre-data discretion. It is separate from post-count tuning. Use nonsecret identifiers. If the v3 selection string changes, update T30–31 to check that override explicitly while preserving the science equality checks. D140–155 already handles one send and independent retrieval. An uncertain send must block any new attempt.

5. Replace D31–33 and the lead-in to the list with the following.

“Use four sites, (40,9,41), multipliers (2,1,2), the v1 gate sequence with the final diagonal omitted, ticks 2–7 and 16,384 shots per circuit. Compile science at level 3 with seed 11. Compile readout checks at level 0 on the measured wires and echoes at level 0 with seed 11 on the pinned pair, routing disabled for echoes. Require maximum absolute noiseless probability error ≤ 10⁻⁹. Disable gate and measurement twirling and dynamical decoupling. Apply no mitigation beyond the science charge filter. Use one SamplerV2 job in this order.”

This describes schwinger_hw.py:96–125 and S160–182. The readout helper supplies no explicit seed. Its map and target are checked. The 10⁻⁹ audit is a numerical implementation check, separate from shot tolerances.

6. Add after D96.

“The simultaneous guarantee concerns arm means before inspecting the data. It covers model-based rates for reported pairs on the same coverage event when the assumptions hold. It is not a conditional 95% guarantee given resolution. Neither preparation and readout drift nor errors outside the assumed channel are covered.”

2  |  Independent target calculation

I constructed a six-by-six hopping matrix by summing over all 36 ordered pairs of intermediate neutral states for each matrix element, using pairs of exact fractions for complex numbers. The independent program evolves both models before importing the project scorer for comparison. This is an independent calculation from the equations, with access to the source during review. It is not a blinded implementation.

Use site 0 as the rightmost bit, z_j = 1−2b_j and s_j = (−1)^j. The total charge is Σ(z_j+s_j)/2 = 2−popcount. Start from X on sites 0 and 2, state 0101. Let P = Σ(1+s_j z_j)/2, L_j = Σ_{i≤j}(z_i+s_i)/2 and E = L₀²+L₁²+L₂². The neutral sector has binomial(4,2) = 6 outcomes. All ten other ideal probabilities vanish.

Basis index         3      5      6      9      10     12
Printed bits      0011   0101   0110   1001   1010   1100
P                   2      0      2      2       4      2
E                   1      0      1      1       2      3
P+2E                4      0      4      4       8      8

Take α = atan2(9,40). Since 40²+9² = 41², exp(−iα) = (40−9i)/41. The generator (XX+YY)/2 exchanges unequal bits and annihilates equal bits. At θ = 2α the unequal-bit block has diagonal (40²−9²)/41² = 1519/1681 and off-diagonal −i·2·40·9/41² = −720i/1681. Equal bits stay fixed. Let T = H₁₂ H₂₃ H₀₁, with rightmost hop first. For g = 2 or 0 let D_g(x) = [(40−9i)/41]^(P(x)+gE(x)). At t use

  p_g,t(x) = |[T (D_g T)^(t−1)]_{x,5}|²
  q = p_2,t       f = p_0,t       ν(p) = Σ p(x)P(x)/4 = (1−p(5)+p(10))/2.

The last diagonal has unit modulus and cannot change a Z probability. Turning off the field keeps the mass. As a cross-check, expanding P+2E gives constant 6, Z coefficients (5,1,3,−1)/2 and ZZ coefficients (2,1,1) on 01,02,12. RZ angles are α(5,1,3,−1), RZZ angles α(4,2,2), and XXPlusYYGate takes 4α. There are 3t logical hops and 3(t−1) ZZ rotations. The actual CZ counts in both stored hardware runs and this rehearsal are 22,38,54,70,86,102. Those are compiler results, not universal targets.

Both models normalize exactly at every tick. The first tick agrees between models. All 72 registered neutral probabilities and all six model densities agree exactly with V.targets. Both densities and TV(q,f) match the stored rational result fields. Rounded display follows. Appendix B gives the exact integers.

basis [3, 5, 6, 9, 10, 12] P,E [(2, 1), (0, 0), (2, 1), (2, 1), (4, 2), (2, 3)]
 t kind     p3           p5           p6           p9          p10          p12       density      TV(q,f)
 2    q 0.1650950043 0.1635426103 0.2216771318 0.2216771318 0.1641332846 0.0638748372 0.5002953371 0.1074800643
 2    f 0.1982179953 0.0582929918 0.2205619089 0.2205619089 0.2098830674 0.0924821277 0.5757950378 0.1074800643
 3    q 0.0266795690 0.4288692118 0.1344577115 0.1344577115 0.1450750959 0.1304607004 0.3581029420 0.3418806405
 3    f 0.0876583681 0.1882222829 0.0838408557 0.0838408557 0.2354631538 0.3209744838 0.5236204354 0.3418806405
 4    q 0.0525423086 0.6589821576 0.0577202779 0.0577202779 0.0519825755 0.1210524024 0.1965002089 0.3991968672
 4    f 0.0156392335 0.3388507723 0.0907478809 0.0907478809 0.0098201688 0.4541940635 0.3354846982 0.3991968672
 5    q 0.2933547820 0.4997809880 0.0344817578 0.0344817578 0.0304221289 0.1074785856 0.2653205704 0.4287471583
 5    f 0.1108508805 0.2535377313 0.0788771033 0.0788771033 0.1828955301 0.2949616515 0.4646788994 0.4287471583
 6    q 0.3695992502 0.3688739879 0.0352854543 0.0352854543 0.1246353475 0.0663205057 0.3778806798 0.4575418961
 6    f 0.2153125492 0.0656187928 0.0947771689 0.0947771689 0.4492397025 0.0802746177 0.6918104549 0.4575418961
 7    q 0.1696574461 0.4282666844 0.1261271772 0.1261271772 0.1297196182 0.0201018969 0.3507264669 0.3133063064
 7    f 0.1126111778 0.1849429512 0.2310420012 0.2310420012 0.2331962767 0.0071655920 0.5241266628 0.3133063064
72/72 probabilities and 6/6 model densities equal V.targets exactly.

3  |  Science margins and what the 1% means

The margins 1/20, 1/10, ratio 1/2, discard cap 1/2, α_test = 1/100 and N = 16,384 are inherited design choices. Physics does not determine them. The finite-shot penalties follow from these choices. In V251–290 let K be the measured neutral count and p̂ its normalized histogram. The gate is K ≥ 8192. K = 8192 is eligible. K = 0 or 8191 fails. I checked those boundaries and K = 16384 on synthetic counts, using rounded model counts for the retained part when K > 0. Readout and echo shots never enter K.

A. Each density score P/4 lies in [0,1]. Under either side of the null |ν(true)−ν(q)| ≥ 1/20, passing requires a deviation toward q in the one relevant tail. Hoeffding gives exp(−2K a²). Take L_A = 4606/1000 ≥ ln 100 = 4.605170186. Thus a = √(L_A/(2K)). A requires |ν(p̂)−ν(q)| < 1/20−a. No two-tail factor is needed for this equivalence decision.

C. Write TV(p,q) = ½Σ|p−q| = max_E[p(E)−q(E)]. The six neutral outcomes have 2⁶−2 = 62 nontrivial subsets, including complements. A one-sided bound for each subset gives Pr[TV(p̂,true) ≥ b] ≤ 62 exp(−2K b²). Take L_B = 8733/1000 ≥ ln 6200 = 8.732304571 and b = √(L_B/(2K)). The triangle inequality gives the test d = TV(p̂,q) < 1/10−b.

B. For t = 3…7 take S = d−TV(p̂,f)/2. Each TV term changes by at most TV(p̂,true), so S changes by at most 3b/2 on the same event. Require S < −3b/2. Tick 2 has no B gate even though the CLI prints S.

In each case use a positive gap g and strict 2Kg² > s²L. For A use (g,s,L) = (1/20−deviation,1,L_A), for B (−S,3/2,L_B), for C (1/10−d,1,L_B). This avoids both square-root rounding and a spurious pass from squaring a negative gap. Equality fails. At the usable extremes the limits are

  K        A less than       B less than       C less than
  8192     0.0332331300     −0.0346308395      0.0769127737
 16384     0.0381440325     −0.0244877014      0.0836748657

Conditionally on each circuit's own K, its kept observations are IID under the sampling assumption. The per-false-claim bounds are exp(−4.606) = 0.00999171 and 62 exp(−8.733) = 0.00999305. They hold at every usable K, and unusable K cannot pass. If any population condition is false, a run PASS implies that particular false condition passed. This intersection-union argument needs no independence between ticks and no division by 17. It does not give simultaneous confidence for arbitrary individual successes, a bound on device drift, or a 1% campaign guarantee. The observed half-retention gate alone does not certify a population retention rate.

Important redundancy. At t = 3…7, D = TV(q,f) exceeds 0.30 exactly at every tick, with minimum 0.3133063064. By the reverse triangle inequality S ≤ 1.5d−D/2. A passing C forces S < 0.15−1.5b−D/2 < −1.5b. Thus all five B checks are implied by the corresponding C checks. At Fez tick 6, B passed while C failed. Relative closeness can survive a miss on absolute distance. Retain 6 A + 5 B + 6 C for continuity. Neither 16/17 nor 17/17 is a binomial estimate of reliability.

4  |  Is the science criterion useful on Fez?

Keep it. A field-free population has distance D ≥ 0.1074800643 at every tested tick, already outside the 0.10 population margin. A and C also have different jobs. Density can look right when probability moves among the four states with P = 2. That is why checking the whole distribution matters. Conversely Kingston failed A at tick 4 despite passing C. Postselection can hide very poor unconditional performance. For example, 8192 retained outcomes distributed as the rounded model and 8192 nonneutral outcomes can pass. The test does not certify a unitary, a local Gauss-law measurement, the continuous-time Hamiltonian, or unconditional fidelity.

The rule has room for good data. For fixed usable sample sizes and IID retained draws, suppose every true conditional density error is ≤ 0.01 and every true conditional TV is ≤ 0.05. Let A_min and C_min be the exact A and C limits at K = 8192. Using two tails for power on A, 62 subsets for C, and C implying B, an upper bound on any science miss is

  12 exp[−2·8192(A_min−0.01)²]
  + 372 exp[−2·8192(C_min−0.05)²] < 0.004343.

This illustration excludes failure to retain enough shots and invalid evidence. It is a sufficient condition, not an estimate for a hardware day.

Real v2, job dcmi4me3bgfs73dtg670. I verified the 18 state-log count tables against the six records, recomputed all statistics and ran the stored-circuit audit. At tick 6, K = 10586 out of 16384 and TV = 0.0963476631. The confidence penalty is 0.0203095728, so C needs TV < 0.0796904272. It misses by 0.0166572358. The conditional density error is only 0.00800537. The apparent discrepancy is easy to understand from the probabilities.

  outcome   kept   empirical       target         difference
  0011      3455   0.3263744568    0.3695992502   −0.0432247933
  0101      3829   0.3617041375    0.3688739879   −0.0071698504
  0110       722   0.0682032874    0.0352854543   +0.0329178330
  1001      1045   0.0987152843    0.0352854543   +0.0634298300
  1010      1074   0.1014547516    0.1246353475   −0.0231805960
  1100       461   0.0435480824    0.0663205057   −0.0227724234

All positive excess is in E* = {0110,1001}. Both have density 1/2. The target puts 0.0705709086 there, versus 1767/10586 observed. A pass requires X(E*) < 10586·(q(E*) + 0.0796904272) ≈ 1590.67, hence ≤ 1590. This necessary condition is 177 counts away at the same K. I checked the integer boundary against the unsimplified rational inequality.

Sensitivity only. If a future retained sample were IID with precisely the v2 empirical law at that K, its probability of passing C would be at most BinomialCDF(1590,10586,1767/10586) = 1.57×10⁻⁶. This is a bound for a specified hypothetical population chosen after seeing v2. It is neither a p-value nor a forecast. Even with all 16384 shots retained, unchanged TV would fail. Yet TV ± b = [0.07603809,0.11665724] spans 0.10. The run failed to certify agreement. It did not establish that the true distance exceeds 0.10. Tick 7 passed with TV 0.06192172 despite 102 CZs versus 86 at tick 6. A gate-count rule would miss this pattern.

Additional deterministic control, exploratory. I propagated a 16×16 density matrix through the recorded physical gates, using the measured map and ideal single-qubit gates and readout. After each CZ on pair A I used (1−4r/3)ρ + (4r/3)(I_A/4 ⊗ Tr_A ρ), permuted back to wire order. No shots were drawn. On the historical Fez compilation and the local fake Fez compilation the resulting retention, TV and absolute density error agree to ten displayed decimals for all six ticks at r = 0, 0.002, 0.004, 0.005 and 0.008. Noiseless TV was below 10⁻¹². The uniform model removes physical pair heterogeneity.

  Tick 6    Pr(keep)     population TV    density error    C limit at mean K
  0.004     0.78835244   0.05177141       0.01220446       0.08161361
  0.005     0.74772589   0.06544881       0.01557718       0.08112071
  0.008     0.64820127   0.10712208       0.02619172       0.07972309

The last column is illustrative. The decision uses actual K and empirical counts. At 0.008 the predicted tick-7 retention is 0.6090, close to the observed 0.5991, yet the predicted TV is 0.09298 and density error 0.05179, far above the observed 0.06192 and 0.00850. Matching discard alone cannot identify r. The registered control's 17/17 at 0.004 and 10/17 at 0.008 were one seeded draw each. Replaying the same draws supplies no additional replication. Fez-like noise can make the test hard. A different day, circuit context or device can change the distribution. No margin relaxation follows.

5  |  Echo derivation and limits

D51–96, S97–181. For each unordered physical pair used in any science CZ, count both directions and routing. Sort by lower then higher index. For each pair use (0,00), (0,11), (64,00), (64,11), low wire to c[0]. For each input apply H on both sides of the barrier-separated CZ sequence. CZ² = I, so a noiseless 0- or 64-gate circuit returns its input with probability one. The readout targets are point masses at 0000 and 1111. The two echo targets are point masses at 00 and 11. A noiseless echo therefore has arm means +1 and −1, both contrasts 1 and proxy 0. The noiseless answer alone would miss deletion of all 64 CZs. The compiled count, physical wires, mapping and manifest need their separate checks.

A shot has score +1 on 00, −1 on 11 and 0 on 01 or 10. A = (n00−n11)/N uses every shot. C_k = [A(k,00)−A(k,11)]/2. Replacing a pure ideal two-qubit output by I/4 with probability p gives fidelity 1−p+p/4, hence average infidelity r = 3p/4. This channel shrinks the trace-zero input difference by 1−4r/3 each time. With fixed preparation and readout and identical background operations, the input subtraction cancels a common offset and the ratio cancels the fixed contrast scale. For the population contrasts with C₀ > 0,

  ρ = C₆₄/C₀ = (1−4r/3)^64,   f(x) = ¾(1−x^(1/64)),   0 ≤ r ≤ ¾.
  ρ_low  = (373/375)^64 = 0.7101729089228783    at r = 0.004 = 1/250
  ρ_high = (371/375)^64 = 0.5034183951008969    at r = 0.008 = 1/125

These are ratios of means. The expected empirical ratio or root need not equal its population target. The thresholds and depth are fixed design choices. The implied contrast separation is about 0.20675 at unit starting contrast.

For independent shots within an arm, range length 2 gives the two-sided tail 2 exp(−Ne²/2). Union over 4M arms yields 8M exp(−Ne²/2). Setting this at most 0.05 requires e ≥ √[2 ln(160M)/N]. Round up to the 1/N grid, e = ceil(√[2N ln(160M)])/N. Taking a half-difference of two arms preserves error ≤ e, with no independence between arms required for this guarantee. I verified the program's floating ceiling against 80-digit arithmetic for each M from 1 through 372, covering the observed plans. It matched throughout.

   M    numerator / 16384     e                bound on any arm miss
   1        408               0.02490234375        0.04975539
   4        461               0.02813720703125     0.04880658
   6        475               0.02899169921875     0.04907883
   9        489               0.02984619140625     0.04876572

Use sample contrasts x = C₀, y = C₆₄. If min(x,y) ≤ e or y > x, the reading is UNRESOLVED. Otherwise the denominator is bounded away from zero. Take L = (y−e)/(x+e), U = min(1,(y+e)/(x−e)). Since f decreases, the interval is [f(U),f(L)]. LOW requires L > ρ_low, HIGH requires U < ρ_high. Equality at a cut is OPEN. Classification uses exact rational powers before the nine-place display. At M = 6, x = 1, y = 475/16384 is unresolved, 476/16384 is resolved HIGH, and y = x = 1 is resolved LOW. I tested these and both exact cut equalities. Any unresolved pair dominates the aggregate. Otherwise all pairs must be LOW or all HIGH to assign that label. All other combinations are OPEN. All pair weights in this decision are equal regardless of science usage. The ±0.0004 in T's seeded recovery test and its 10⁻¹² channel conversion check are software test tolerances only.

Why OPEN is expected near the proposed rates. For M = 6 and x = 1 a resolved pair must satisfy

  LOW     y > ℓ = ρ_low  + e(1+ρ_low)  = 0.7597537275   (point r < 0.003212953)
  HIGH    y < h = ρ_high − e(1+ρ_high) = 0.4598317412   (point r > 0.009049199).

At x < 1 replace e by e/x for the ratio thresholds. The undecided region widens. Evaluating the interval at the model means for x = 1 illustrates the distinction between continuous estimates and the label.

  uniform r    mean contrast ratio    interval at means         band
  0.004        0.71017291             [0.00319024,0.00481851]   OPEN
  0.005        0.65174934             [0.00415042,0.00586186]   OPEN
  0.008        0.50341840             [0.00700909,0.00901832]   OPEN

With ideal preparation and readout, pure independent CZ depolarization and independent samples across both depth-64 arms, x is exactly 1 and y averages 2N signed scores. For h ≤ ρ ≤ ℓ, all pairs are OPEN whenever every y falls in [h,ℓ]. The probability that even one pair is outside OPEN is bounded by 6{exp[−N(ℓ−ρ)²]+exp[−N(ρ−h)²]}. It is below 1.94×10⁻¹⁷, 5.98×10⁻⁸³ and 1.83×10⁻¹³ at 0.004, 0.005 and 0.008 respectively. This is a deliberately simplified model calculation. The label identifies extremes. The actual intervals carry the information that can distinguish these rates. No reason to move the cuts after rehearsal.

Why “effective” matters. I simulated a commuting coherent error U = exp(−iθ Z⊗Z/2) after each CZ. Its actual single-gate average infidelity is 1−(|Tr U|²+4)/20 = (4/5)sin²(θ/2). Hadamards turn the residual into an XX rotation, so the contrast ratio is cos(64θ). For M = 6 with ideal depth-zero arms, I passed nearest-integer synthetic depth-64 counts to S.estimate.

  θ = 3π/32    actual r = 0.017223866   ratio 1          proxy 0             LOW
  θ = 3π/512   actual r = 0.000067767   ratio 0.38268343 proxy 0.011172151   HIGH

The displayed ratios are population values. The first returns perfect counts and interval [0,0.000679376]. The second has (n00,n11) = (11327,5057) and (5057,11327), giving empirical ratio 6270/16384 = 0.3826904296875 and interval [0.009988555,0.012410499]. These counterexamples are outside the channel assumptions. They demonstrate cancellation and accumulation, not a coverage defect in Hoeffding's inequality. A shared job also cannot establish simultaneous execution, the same local drift, or the same concurrent activity.

6  |  Execution, costs and discretion

The order is six science, twelve all-0/all-1 controls in tick order, then 4M echoes. This gives 18+4M circuits, N(18+4M) executions, 6+4M linked JSONL records because readouts are embedded, and 128M echo CZ instructions before shot repetition. Both historical layouts use six unordered pairs, only three at tick 7. The v3 Torino test uses four and this Fez snapshot uses nine. I counted the science QASM independently. All three runs in the audit below use 372 science CZs. A historical device name does not fix a future M.

  M       circuits  executions    seconds at 2 + 0.00035·executions     % of 600 s
  base       18       294912                   105.2192                    17.54
  4          34       557056                   196.9696                    32.83
  6          42       688128                   242.8448                    40.47
  9          54       884736                   311.6576                    51.94

The rounded draft rows are correct, including 40% calculated from unrounded time. The base row excludes probes. IBM describes this as a quick estimate for default delay and no advanced mitigation. Additional sub-jobs and actual durations matter. The standard Open Plan reference is 10 resource units per rolling 28 days for standard QPU use, equivalent to 600 s. I did not access the account balance. The archived Kingston note reports 80 s, and the v2 note has no measured usage. Do not infer remaining budget from either estimate. The local exercise consumed zero QPU time.

IBM documentation checked 25 December 2026
https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/estimate-job-run-time
https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview

After data there is no choice of ticks, K rule, shot count, field baseline, rate cut, pair subset, weighting, mitigation, rerun or best device in the stated verdict. S218–243 calculates the primary before assigning the secondary. Invalid evidence includes missing, extra, malformed or wrong-total results. A valid uninformative echo can never suppress a science FAIL or PASS. An INVALID batch must retain all recoverable science and cannot earn a redraw. The one-send language supersedes v1 retries.

Operational distinction. R293–325 refuses hardware even after a status edit. S185–215 and S246–294 enforce local calibration, software, the single local attempt and rebuilt plan. R488–505 also audits the logical, transpiled and readout texts. The CLI reads the chain and calibration, while the state log is separate evidence. I checked the state log directly. QASM import 0.6.0 was installed as instructed. Its version is absent from S's three-package runtime check. Record it with the environment. Never reuse the older 18-result, up-to-three-attempt driver for a future v3 hardware implementation. That implementation must independently enforce a single send, exact 18+4M completeness, ordered raw counts, and recovery of the same ID only. A changed hash, state log or manifest cannot establish provider origin by itself. Preserve the independent witness and provider reconciliation in D140–155. This review replays the archived evidence and makes no independent provider-origin claim.

7  |  Execution evidence

I used an editable install of the pinned files fetched through GitHub and checked the source bytes against their Git blob IDs. This was a file-level checkout without repository history. Local software metadata consequently says “unversioned-snapshot”. The full review base above identifies the fetched inputs. This is allowed for local rehearsal only. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pytest 9.2.0, Qiskit 2.6.3, Aer 0.18.4, IBM Runtime 0.52.1, qiskit-qasm3-import 0.6.0, simulator seed 2026. OMP_NUM_THREADS=4, OPENBLAS_NUM_THREADS=1 and RAYON_NUM_THREADS=4 for the registered commands.

123 distinct tests passed across the seven named Schwinger modules. No skips. The warning is an installed AnyIO pytest plugin deprecation. My first ancillary invocation lacked experiments/schwinger_wrong_models.py in the local subset, producing one FileNotFoundError and 94 passes. I fetched that unmodified file at the same commit and reran the complete ancillary set. The v3 tests passed on their first run. Here are the complete v3 and completed ancillary outputs, both draft commands and the v2 archive audit. All five commands below exited 0. The audit CLI returns 0 for a valid scientific FAIL and 1 for INVALID.

$ python -m pytest -q tests/test_schwinger_v3.py
............................                                             [100%]
=============================== warnings summary ===============================
../../../../opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages/anyio/pytest_plugin.py:14
  /opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages/anyio/pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
28 passed, 1 warning in 55.87s

$ python -m pytest -q tests/test_schwinger{,_circuit,_v1,_v2,_run,_noise}.py
........................................................................ [ 75%]
.......................                                                  [100%]
=============================== warnings summary ===============================
../../../../opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages/anyio/pytest_plugin.py:14
  /opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages/anyio/pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
95 passed, 1 warning in 81.03s (0:01:21)

$ python experiments/schwinger_run.py --registration v3 --backend fake_fez --out scratch/v3.jsonl
registration schwinger-n4-v3, hash 4926a7e9345ce77a3c17880ba042b2b781700b9a2a9e3b4e66403e3bb091c798
DRAFT snapshot: 54 circuits in one Aer job, manifest d27c2085564fc95c5a3d3f90e0a084ecbc9de055239e8e6aecf8ad051b8266cf
records: scratch/v3.jsonl, calibration: scratch/v3.calibration.json.gz

-- fake_fez (fake-snapshot), job aer-local:aac555ee-4002-499d-822e-b2ff87f9c300, 16384 shots per circuit --
tick  2q gates  kept   discarded  density raw/kept/exact   |dev|    TV to model raw/kept   S        A     B     C
   2        22  15065      0.081  0.494/0.495/0.500        0.0057   0.081/0.012            -0.0448  PASS  -     PASS
   3        38  14461      0.117  0.376/0.364/0.358        0.0057   0.122/0.018            -0.1513  PASS  PASS  PASS
   4        54  13890      0.152  0.248/0.216/0.197        0.0193   0.154/0.036            -0.1531  PASS  PASS  PASS
   5        70  13552      0.173  0.311/0.283/0.265        0.0175   0.187/0.037            -0.1587  PASS  PASS  PASS
   6        86  13038      0.204  0.401/0.385/0.378        0.0067   0.217/0.038            -0.1712  PASS  PASS  PASS
   7       102  12767      0.221  0.391/0.370/0.351        0.0196   0.227/0.035            -0.1139  PASS  PASS  PASS
CZ pair, science uses, estimated r, simultaneous interval, band (snapshot only)
[21, 22] 6 0.003413780 ['0.002587014', '0.004248198'] OPEN
[22, 23] 18 0.002095764 ['0.001320430', '0.002874910'] LOW
[23, 24] 14 0.002903991 ['0.002103335', '0.003710618'] LOW
[25, 37] 116 0.002285678 ['0.001499131', '0.003076579'] LOW
[37, 45] 152 0.002237003 ['0.001443534', '0.003034791'] LOW
[44, 45] 44 0.002509287 ['0.001709917', '0.003313680'] LOW
[136, 143] 8 0.002416618 ['0.001633148', '0.003204704'] LOW
[141, 142] 4 0.002950441 ['0.002147163', '0.003759841'] LOW
[142, 143] 10 0.003255057 ['0.002440408', '0.004076747'] OPEN
Secondary: OPEN (agreement, noise comparison inconclusive)
run verdict (DRAFT snapshot, local Aer; registration 'schwinger-n4-v3'): PASS

$ python experiments/schwinger_run.py --registration v3 --check scratch/v3.jsonl
registration schwinger-n4-v3, hash 4926a7e9345ce77a3c17880ba042b2b781700b9a2a9e3b4e66403e3bb091c798

-- fake_fez (fake-snapshot), job aer-local:aac555ee-4002-499d-822e-b2ff87f9c300, 16384 shots per circuit --
tick  2q gates  kept   discarded  density raw/kept/exact   |dev|    TV to model raw/kept   S        A     B     C
   2        22  15065      0.081  0.494/0.495/0.500        0.0057   0.081/0.012            -0.0448  PASS  -     PASS
   3        38  14461      0.117  0.376/0.364/0.358        0.0057   0.122/0.018            -0.1513  PASS  PASS  PASS
   4        54  13890      0.152  0.248/0.216/0.197        0.0193   0.154/0.036            -0.1531  PASS  PASS  PASS
   5        70  13552      0.173  0.311/0.283/0.265        0.0175   0.187/0.037            -0.1587  PASS  PASS  PASS
   6        86  13038      0.204  0.401/0.385/0.378        0.0067   0.217/0.038            -0.1712  PASS  PASS  PASS
   7       102  12767      0.221  0.391/0.370/0.351        0.0196   0.227/0.035            -0.1139  PASS  PASS  PASS
CZ pair, science uses, estimated r, simultaneous interval, band (snapshot only)
[21, 22] 6 0.003413780 ['0.002587014', '0.004248198'] OPEN
[22, 23] 18 0.002095764 ['0.001320430', '0.002874910'] LOW
[23, 24] 14 0.002903991 ['0.002103335', '0.003710618'] LOW
[25, 37] 116 0.002285678 ['0.001499131', '0.003076579'] LOW
[37, 45] 152 0.002237003 ['0.001443534', '0.003034791'] LOW
[44, 45] 44 0.002509287 ['0.001709917', '0.003313680'] LOW
[136, 143] 8 0.002416618 ['0.001633148', '0.003204704'] LOW
[141, 142] 4 0.002950441 ['0.002147163', '0.003759841'] LOW
[142, 143] 10 0.003255057 ['0.002440408', '0.004076747'] OPEN
Secondary: OPEN (agreement, noise comparison inconclusive)
run verdict (audit of stored records; registration 'schwinger-n4-v3'): PASS
audit: PASS (42 records)

$ python experiments/schwinger_run.py --registration v2 --check runs/quantum/2026-12-24_schwinger_v2_ibm.jsonl
registration schwinger-n4-v2, hash e45a386b57857a19437794deab5428db894f5c2c273769b59ee014b7d6dcfbc2

-- ibm_fez (hardware), job dcmi4me3bgfs73dtg670, 16384 shots per circuit --
tick  2q gates  kept   discarded  density raw/kept/exact   |dev|    TV to model raw/kept   S        A     B     C
   2        22  14239      0.131  0.488/0.488/0.500        0.0123   0.131/0.032            -0.0321  PASS  -     PASS
   3        38  13445      0.179  0.372/0.351/0.358        0.0069   0.195/0.049            -0.1256  PASS  PASS  PASS
   4        54  11538      0.296  0.267/0.196/0.197        0.0007   0.313/0.064            -0.1484  PASS  PASS  PASS
   5        70  11217      0.315  0.321/0.270/0.265        0.0046   0.331/0.055            -0.1505  PASS  PASS  PASS
   6        86  10586      0.354  0.398/0.370/0.378        0.0080   0.391/0.096            -0.1092  PASS  PASS  fail
   7       102   9815      0.401  0.379/0.342/0.351        0.0085   0.401/0.062            -0.0893  PASS  PASS  PASS
run verdict (audit of stored records; registration 'schwinger-n4-v2'): FAIL
audit: FAIL (6 records)

Appendix A  |  Independent numerical checks

P and F below mean pass and fail in A,B,C order. A dash is the untested B at tick 2. S is still shown. Limits use actual K. The subset calculation is the sensitivity bound in section 4. The counterfactual minimum K of 327335 solves 2K(0.10−d)² > 8.733 with the observed d held fixed. It is outside the registered shot budget.

v1  t    K    abs.dev      A<        S          B<        TV         C<       ABC
v1 2 14390 0.00588950 0.03734924 -0.03677395      -      0.01965981 0.08258047 P-P
v1 3 14319 0.03064627 0.03731792 -0.10294903 -0.02619399 0.05197837 0.08253734 PPP
v1 4 13881 0.04011819 0.03711939 -0.10059349 -0.02660404 0.07199275 0.08226397 FPP
v1 5 13454 0.02909001 0.03691658 -0.12497467 -0.02702292 0.05959928 0.08198472 PPP
v1 6 12986 0.00279851 0.03668291 -0.15719711 -0.02750555 0.05308240 0.08166297 PPP
v1 7 12690 0.02232318 0.03652849 -0.11089373 -0.02782449 0.04687250 0.08145034 PPP
v1 16 / 17 passes, CZ total 372 edges 6 t7 edges 3
  [((2, 3), 50), ((3, 16), 170), ((16, 23), 130), ((109, 118), 4), ((118, 129), 10), ((128, 129), 8)]
v2  t    K    abs.dev      A<        S          B<        TV         C<       ABC
v2 2 14239 0.01233972 0.03728234 -0.03210367      -      0.03202952 0.08248835 P-P
v2 3 13445 0.00689431 0.03691220 -0.12559113 -0.02703196 0.04919024 0.08197869 PPP
v2 4 11538 0.00066904 0.03587197 -0.14837964 -0.02918050 0.06403105 0.08054633 PPP
v2 5 11217 0.00462683 0.03567124 -0.15045335 -0.02959509 0.05520114 0.08026994 PPP
v2 6 10586 0.00800537 0.03525037 -0.10919502 -0.03046436 0.09634766 0.07969043 PPF
  E [6, 9] q(E) 0.07057090862779063 observed 1767 max 1590 delta 177 plug-in upper 1.5695683119758575e-06
  C excess, TV interval, expected K minimum at fixed TV 0.016657235826228134 0.07603809031512995 0.11665723582622814 327335
v2 7  9815 0.00849519 0.03468201 -0.08933534 -0.03163828 0.06192172 0.07890781 PPP
v2 16 / 17 passes, CZ total 372 edges 6 t7 edges 3
  [((21, 22), 116), ((22, 23), 152), ((23, 24), 44), ((143, 144), 10), ((144, 145), 28), ((145, 146), 22)]
v3  t    K    abs.dev      A<        S          B<        TV         C<       ABC
v3 2 15065 0.00570523 0.03763590 -0.04480260      -      0.01168764 0.08297519 P-P
v3 3 14461 0.00570316 0.03738034 -0.15129261 -0.02606507 0.01796513 0.08262329 PPP
v3 4 13890 0.01930253 0.03712356 -0.15306722 -0.02659542 0.03558403 0.08226972 PPP
v3 5 13552 0.01751591 0.03696397 -0.15874608 -0.02692504 0.03708500 0.08204998 PPP
v3 6 13038 0.00672585 0.03670950 -0.17122216 -0.02745064 0.03836586 0.08169957 PPP
v3 7 12767 0.01956413 0.03656918 -0.11393757 -0.02774045 0.03522212 0.08150636 PPP
v3 17 / 17 passes, CZ total 372 edges 9 t7 edges 3
  [((21, 22), 6), ((22, 23), 18), ((23, 24), 14), ((25, 37), 116), ((37, 45), 152), ((44, 45), 44), ((136, 143), 8), ((141, 142), 4), ((142, 143), 10)]
pair        C0           C64         L             U           classification
(21, 22)     0.98092651 0.73254395 0.69520848 0.80160436 OPEN
(22, 23)     0.98587036 0.82421875 0.78208094 0.89335078 LOW
(23, 24)     0.98965454 0.77206421 0.72802107 0.83549013 LOW
(25, 37)     0.97994995 0.80606079 0.76868446 0.87980599 LOW
(37, 45)     0.96929932 0.80062866 0.77144166 0.88399818 LOW
(44, 45)     0.97381592 0.78582764 0.75322306 0.86408897 LOW
(136, 143)   0.98953247 0.80487061 0.76029099 0.86978090 LOW
(141, 142)   0.98849487 0.76809692 0.72495430 0.83236240 LOW
(142, 143)   0.98831177 0.74816895 0.70551209 0.81172987 OPEN
Matched all stored v3 raw histograms, 9 pairs and aggregate Counter({'LOW': 7, 'OPEN': 2})

I also parsed and simulated all 60 stored QASM texts in the local run separately, including all 36 echo texts and the six logical originals in addition to the 54 compiled circuits. Here are maximum absolute probability errors by class.

logical      n= 6 max abs probability error=2.9976e-15
transpiled   n= 6 max abs probability error=3.33067e-15
readout      n=12 max abs probability error=0
echo         n=36 max abs probability error=6.66134e-16

Local evidence identity, SHA-256 on files unless specified

afa63720276eaf81ec549ba9f52e66eeab7b0c1621d780e59907a750985c2e3c  runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md
40e7aa21bcb27c53ce57b169a685e9849dc0038a57693e46d466766adaf9aa98  src/simtheory/quantum/schwinger_v3.py
ba1069eea65f94ad5edc33e2c64fac51885c29cafeb1dfc2666f5ac612832573  tests/test_schwinger_v3.py
b81b21d80035d269423e69a34a454c37694ced5d8d4f2192a5b63ef1614e3d66  runs/quantum/2026-12-24_schwinger_v2_ibm.jsonl
1905ba72dd5243eb3e81e82b360400f7d9f89082d93248bb39275b502aeef3c9  scratch/v3.jsonl
039612f0e7de3d9bc5c24d6ff20d1207149ce1a9500099edc56790053dcea075  scratch/v3.calibration.json.gz
805673520eef05d8de3390800eea2294426fb41ce72334cc89cdd56259de81e3  scratch/v3.jsonl.state.jsonl
ec9c361797a88a42e840a6cd80192934d4d851839bae9e0d4e20912a6d99a427  final record hash (BLAKE2b-256)

Appendix B  |  Exact target values, without decimal truncation

Each row group q_t or f_t gives the common denominator 41^j in its heading. Each subsequent line gives the basis index and integer numerator. Index 9 has the same numerator as 6. Every unlisted nonneutral index has numerator zero. With denominator D and numerators n_i, the exact density is (D−n₅+n₁₀)/(2D). For q and f with respective denominators D and G, the exact TV is Σ_i |G n_i − D m_i|/(2DG) over all six indices. These integers specify every science target and both derived quantities. No rounded display enters a decision.

q2 / 41^32
 3 671146526554656055801352481462334046540638730265600
 5 664835712719208644600124424203561199386348114689281
 6 901164984991393679908054929010295825065823600640000
10 667236930084256923394757675395817546553753600000000
12 259664883834774916309523687172417869274415104000000
f2 / 41^28
 3 285161616318319160479876089506760202690560000
 5 83861829694678812873977879830733640684330721
 6 317306157556631858171942183037513681373209600
10 301943295599199503882789430813985971240960000
12 133047218878060795689572616026175307776000000
q3 / 41^52
 3 19540665871969454690329989670039908316090638346766076771536559346945700297802297600
 5 314112644458414817572132191177639817115800971823130436531726445025308753219930373281
 6 98479597430514652029607872394989228915808785479125238246668960121995273894883846400
10 106255988432548411034776621656299015420468752183995761879625854243639157535580160000
12 95552104174953351900017516382002865040794585422037864117729692780170199433216000000
f3 / 41^44
 3 8040500387051104273887640830557129420079217085110242607162925107718400
 5 17264767421715006649785011599115448190809179444872997628023832419441761
 6 7690337463713223455068138080986220220454878626157573340827362236985600
10 21597956010338555269096578210382376754305332195902691272890453237760000
12 29441518434306030560420682284407392502699992545870069990150897664000000
q4 / 41^72
 3 6933409240564831906165204564448857960132725069077098315709413999781105113250087738511925997751364837379272171622400
 5 86958359844174757768310167813762158494696951023251854852161136699075152037510536561581152250572107721676517116310081
 6 7616686797450246048244400942231407111460899809126959289874560020108667508082182213894449382288350541250508226560000
10 6859547643222199012274834714221144392248773531710419804911510716281807042106776384113576502997634847971737600000000
12 15973904974184766830380476410068605966567962620522641219763448229342992158097595430899136478656139387722530816000000
f4 / 41^60
 3 91463299836066484280465590668010196186918488883162629115686396966782025729326999292451389440000
 5 1981709005901604331148160053262586153351013946917405765063408657644347191110701126603451233093601
 6 530722983711172156787924689208652385020657579501359647305128410884300827925944215720054366310400
10 57431525967639930646555699465159782264087084725470513785209787085926368863249579488218972160000
12 2656273910564788793946735917016840211493840285308373215888193087171904543845085505152614400000000
q5 / 41^92
 3 6974418285925366731608547633539457207765242643764996873189158026073290728900691965812430536215258462211007426209034204948142539073167648383347360000
 5 11882136836253205521867058980317357937375382825018956525075571699880359363861074271380784186977878539094526551246338471824412041738054807885737088481
 6 819793017178802879774002297624974181926746188926528787301717174529644217002417225249306188161372640548760065487143440721060520916296464977369606400
10 723276609142746788869742964967358401368461051820546891634483044130540227210483059423051484776778803207552377459418384381185935734873942668124160000
12 2555269791033635286216741614602649015752432357947126028040077336337893428072829301630541309267951691487761566200969574030031334346595858907136000000
f5 / 41^76
 3 41334458985607248469225002677638771455233858584632508288686550660155205184448247764133777739605710478947614486678710790400
 5 94540024510829214803460902868798204285686053443158352636724317278806871530849690751014275827479295629661077630725664652641
 6 29411966595936886590919567432770094034181181173159196881961206703194015738923711185299841374406323847913202760155200160000
10 68198716643784744214680351761295016819209714750266636248957323512219414804725800539100060012590126866555166056473600000000
12 109986318873083981642503618473279415084982037797306722068281440214893488090099667552202845765212977636578608866918400000000
q6 / 41^112
 3 1583153531643530103886164685169578984349262936172123443583612990725126005616371182554399767897479933298530071657942010071640165020016203636414569771251005620812338317507309353190400
 5 1580046919610513302265000405419023880144247350954383134663891302657019699071569444975489543269240133026054016147807757529027193852126019038639373197191953613654850625937531120119681
 6 151142870521183456378206697381217934165585603170555142593697191140715322963678616183285401795116144462280276952239475868412455306443042013841595963816185614350101726147262709760000
10 533867129141430697953898147446722878423049719658965511036417842698975998255106794593139480341679806725489301938281718602108831804473108692109339147272496517592871245289881600000000
12 284079426136668917390188224586111485668019693612939183498212378856426411959268669528545144278076427723177291932788375621423459130784506687675031338642769125829145422612135936000000
f6 / 41^92
 3 5118988584358459000275722788952349710248503486238285968556004437318060852110575215916329792463001273568633796836661584279320951440237484756541440000
 5 1560066296669070802464779577115594318958452668650762592321306878126168455581521577359814787440549148158741926761154508827548178636011625276684640481
 6 2253297578010987163612302683232652362022414023389452439473298890774182618384664894052187398314072642331449625216322757775931603262408675871017190400
10 10680533565300102356009767089335648209438225025877909547353173378294688657184844089201237448927368999887704068793145221234428662400972604310159360000
12 1908503954362953602135220966807873963425002028858820905365641980194088980403642378163663068101548070820389009266440686732731893723246121713664000000
q7 / 41^132
 3 130930857473509359199238249243018806781201974281554058712510851129469839222002023227573450889971809316032422377923894788078134588753858644986528135667008538807472220550323981637062193418745054620838984102699833600
 5 330509067043080425786400340780026324740495752010175829575664893901400055571059959554486852761637944973186635415524871314544804247997936306910005721084841692586895645416170407636643263724057281202688241855093192481
 6 97336956591846902449945170128439913825105818871605338889143149672583466375758575959881216080673867541610653893026695564205095117170817210000994993633680865687719928738036651783996598662049913003514520434557446400
10 100109374704571612686200261041370514539630516405327293022366601968189552952142618272217156942445785929646983211008775617855902342871464660320612080882635047487919401304502554575738153816585163738791471297372160000
12 15513369168574861918288899518942818652639334964613889956536982286146638644310082801457700423126825346928972623987261389853217269654245166688717358861369475980008269328297089779588447031355729760274155044864000000
f7 / 41^108
 3 170701770844221320551575867462263225429999153687476321125825377435461902735120990821469664076027864680766729931787619279979985672590811106503419149512223302436462829718022400
 5 280345964680036785225219632754425992603129871772669109186372855007682683780073616948308674920673256312301767941224340711091730347540486208429984045588555237645103973132455521
 6 350225257516041939137049986229863077805188362544720789319930986676792772561723465557201912266581367840388595535210209821763644060811947645977351138406689219080591028611897600
10 353490818279052435135757535894933373952780007085125425878795157952320296748370845413489830797591438943652167283588142759014390759430062273745805123366732559310016616898560000
12 10861970079258990727230316091944820725929357776506545815253382609533599359733828144974336829605966710707266421815955129087413985442425975079472589634818516521662283776000000

End of VF. Keep both historical FAILs closed. The required fixes change interpretation only.
