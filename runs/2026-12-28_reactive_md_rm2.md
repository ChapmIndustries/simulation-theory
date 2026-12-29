# RM-2 | Where the missing hydrogen energy went

2026-12-28 · OA · ReactiveMD v0.2 · proposed ruleset 0x434D0002

Registration SHA-256
`e62c4ca058fd8c0602cc29bdcdad09d1d40acb76df756f7f2738b8f4b1ab439e`
was recorded before kernel execution. Source base
`2864ae48a46026c9decdc298adcf6996fdba89e1`.

**RM-2 FAIL.** G1, G2, G4 and G5 passed. G3 failed in hot H.
The water minimum and vibration checks passed. The dense hydrogen
shortfall is reproducible without time integration. The ideal model
counts energy inside the molecular window and overlooks substantial
attraction just outside it. Removing only that shell energy recovers
95.5% of the missing dimer count. The more accurate force definition
does not resolve the time step needed in a very fast close encounter.

## Frozen decisions

| Gate | Requirement | Observation | Decision |
|---|---|---|---|
| G1 | Both angles within 1°, radii within 0.03 Å, below linear | 104.499999735°, 104.499999757°, both 0.969660 Å, 1.227817 eV below linear | PASS |
| G2 | Six rigid modes below 20 cm⁻¹ in magnitude, three assigned positive modes within 3% | max rigid 0.913, largest target error 1.489%, all assignments agree | PASS |
| G3a | Water span ≤1e−5 eV, absolute shift ≤1e−6 eV | 1.12610e−8 and 9.30062e−10 | PASS |
| G3b | Hot H span ≤0.10 eV, absolute shift ≤0.010 eV | 5.18451 and 1.46162 | FAIL |
| G4 | Species, momentum, 256-step undo and all increment bounds, both runs | all exact checks and inequalities held | PASS |
| G5 | Dilute count error ≤5%, temperature ≤3%, count SE ≤1.5%, start split ≤4% of prediction | −3.546%, −0.0724%, 0.155%, 0.475% | PASS |

G3 is conjunctive. The two raw 65536-tick trajectories are observations
through tick 65535 plus the final transition. They are not authorized
ledger blocks at the failed band. Time per step was 0.0795352008653 fs,
giving 5.21242 ps per trajectory. No outcome was discarded.

## What water measures

The starting geometries converged to H offsets (2549675538,±3292951572,0)
and (2549675537,±3292951572,0) in position integers. Both energies
were −9.2420000004 eV. Linear water at the same nominal OH radius was
−8.014182635 eV. These are tests of a bent local minimum. They do not
demonstrate formation yield, a global minimum, or a fit to atomization
energy. The angle centre and bend stiffness used the targets as inputs.
The stretches inherit OH data. The registered Hessian comparison
uses classical small oscillations against the supplied fundamentals.

| Mode | Target cm⁻¹ | Hessian cm⁻¹ | Error | Trajectory FFT cm⁻¹ |
|---|---:|---:|---:|---:|
| Bend | 1595 | 1589.293 | −0.358% | 1587.054 |
| Symmetric stretch | 3657 | 3711.439 | +1.489% | 3711.658 |
| Antisymmetric stretch | 3756 | 3765.523 | +0.254% | 3762.854 |

For the three mass-unweighted eigenvectors, absolute projections on
(r Δθ, symmetric, antisymmetric) were (1.460,0.013,0),
(0.103,1.019,0) and (0,0,1.035). Independent peaks use the registered
Hann window and a roughly 6.4 cm⁻¹ bin. The rigid-mode residuals include
two small negative curvatures at sub-cm⁻¹ scale, retained in the output.

## Hydrogen at fixed total energy

An ideal bound integral ends at 1.10 Å but attractive HH contacts persist
through 1.70 Å. At 128 atoms, 40 eV and zero total momentum the ideal
relation is E=A T₀+n₀u₀ where A=1.5(N−1)k_B, n₀ is the dimer prediction
and u₀ the mean energy of a bound pair. The midpoint integral at 30 Å
gives I=451.3230 Å³, n₀=32.71693, T₀=11134.80 K, u₀=−4.36438 eV.
The unchanged RM-1 predictor gives 32.71673 and 11134.78 K. At 256 Å
the new prediction is 11.94267, 5695.98 K and −4.48018 eV.

For equilibrium only, integrate out the 3(N−1) continuous momentum
components subject to fixed total energy. Position weights are proportional
to (E−PE)^(189.5) below E. This diagnostic samples the actual integer
potential and a classical momentum shell. It neither generates blocks
nor assumes that discrete trajectories equilibrate in 5 ps. The MH
proposal is a half box, half neighbour-cube mixture. If m cubes cover a
point, q is proportional to 1+m L³/[(N−1)(2w+1)³] in lattice units.
Use q(old)/q(new), including cube corners outside the interaction sphere.
Deleting a shell term is a counterfactual energy change for sampling only.

The 42 chains attempted 10,080,000 moves. Each arm averages six means,
3000 retained samples per chain. SE is between-chain standard deviation
divided by √6. Counts require a two-H component under the original bond
criterion. Short means r<1.10 Å. Shell means 1.10≤r<1.70 Å. Larger
reports mean atoms in components of at least three, not mean clusters.

| Model | H₂ mean ± SE | T (K) | Shell PE (eV) | Larger | Singles / paired starts | Acceptance |
|---|---:|---:|---:|---:|---:|---:|
| 30 Å legacy | 28.6868 ± 0.0705 | 11130.7 | −17.980 | 0.215 | 28.789 / 28.585 | 33.45% |
| 30 Å full | 28.5489 ± 0.0458 | 11117.2 | −18.221 | 0.199 | 28.502 / 28.595 | 33.44% |
| 30 Å remove shell V | 32.5281 ± 0.0288 | 11078.9 | 0 | 0.241 | 32.544 / 32.512 | 31.18% |
| 30 Å remove shell W | 23.5324 ± 0.4021 | 12146.1 | −56.458 | 0.459 | 24.049 / 23.016 | 38.82% |
| 30 Å remove both | 32.4961 ± 0.0549 | 11107.7 | 0 | 0.447 | 32.582 / 32.410 | 32.06% |
| 30 Å double c | 28.6657 ± 0.0550 | 11112.7 | −17.566 | 0.034 | 28.624 / 28.707 | 32.74% |
| 256 Å full | 11.5192 ± 0.0186 | 5691.9 | −1.851 | 0.0003 | 11.548 / 11.491 | 49.28% |

Legacy configurational sampling reproduces the prior dynamical ≈28.7
mean and −12% gap without any kicks. This disfavors integrator error
as the main cause. Legacy versus full differs by 0.138 ± 0.084,
below the three-SE rule. In the full arm raw short edges averaged 28.702.
Changing census alone would recover only about 0.153 of 4.168 missing
dimers. Density reduction leaves a measurable residual even though G5
passes. The dilute count remains 0.4234 below ideal, about 23 chain SE.
The gate is an accuracy tolerance, not an equality test.

### Signed energy budget

Let D be energy of counted dimer edges, C energy of all other short edges,
and Sₑ shell energy. With bars denoting means, the identity is

    n̄−n₀ = [−A(T̄−T₀) − (D̄−n̄u₀) − C̄ − S̄ₑ] / u₀.

Use the new midpoint ideal as a common reference, including for the
legacy row. Terms below are equivalent numbers of dimers. Temperature
is obtained from the kinetic budget, so this decomposition checks
accounting and does not by itself assign causation.

| Arm | Kinetic | Dimer correction | Short other | Shell | Total |
|---|---:|---:|---:|---:|---:|
| Legacy | −0.0156 | +0.1725 | −0.0673 | −4.1198 | −4.0301 |
| Full | −0.0662 | +0.1362 | −0.0630 | −4.1750 | −4.1680 |
| No shell V | −0.2103 | +0.0963 | −0.0749 | 0 | −0.1889 |
| No shell W | +3.8038 | +0.0883 | −0.1406 | −12.9361 | −9.1845 |
| Neither | −0.1020 | +0.0204 | −0.1393 | 0 | −0.2209 |
| Double c | −0.0831 | +0.0640 | −0.0072 | −4.0249 | −4.0512 |
| Dilute | −0.0151 | +0.0048 | −0.0001 | −0.4131 | −0.4234 |

At full density, D̄=−124.004, C̄=−0.275 and S̄ₑ=−18.221 eV. The
outer pairs supply nearly the entire missing energy. Interventions
separate this effect from the way neighbours modify bond strength.

- Holding W fixed and removing direct shell V adds 3.9791 ± 0.0541 dimers,
  95.47% of the full gap, resolved by the registered rule. Removing both
  adds 3.9471 ± 0.0715. Their mutual difference is −0.0320 ± 0.0620.
- Doubling c changes count by +0.1168 ± 0.0716 (1.63 SE, unresolved)
  even as larger-cluster occupancy drops. Bond order still matters.
  Removing shell W alone reduces the count by 5.0166 ± 0.4047,
  a resolved worsening. Shell neighbours then contribute attractive
  energy without charging other bonds for that coordination. The
  difference of deletion effects is 4.985 ± 0.409 dimers.
- The no-W arm shows poor mixing signals. The start groups differ by
  1.033 dimers and the largest within-chain half split is 1.671. Individual
  mean shell PE ranges from −66.64 to −45.97 eV. Treat the magnitude
  and interaction estimate cautiously. The strongest comparison, no-V
  versus full, does not require that arm. Full and dilute pooled first vs
  second halves are 28.621 / 28.477 and 11.521 / 11.517. Six chains give
  limited precision and the three-SE comparisons are descriptive.

A useful next prediction would include interacting unbound pairs in
both the energy balance and chemical activities. A constant subtraction
of the observed shell PE would reuse the answer. This experiment does
not supply a parameter-free correction for other densities.

## Energy failure and prospective replay

| 16 H, 65536 ticks | Initial E (eV) | Span (eV) | Last minus first 8192 mean (eV) |
|---|---:|---:|---:|
| Registered v0.2 | 457.372731 | 5.184512 | +1.461620 |
| Matched v0.1 | 457.372734 | 1.096335 | +0.105951 |
| Scale check v0.2 | 5.136876 | 0.050082 | +0.016823 |
| Scale check v0.1 | 5.136878 | 0.053535 | +0.031034 |

The chosen hot momenta produced about 476.35 eV kinetic energy for
16 atoms (kinetic scale ≈245681 K). This greatly overshoots the RM-1
scale. Both use the same physical inputs up to lattice rounding.
v0.2 performed worse in this stress test. Small initial differences
can change which very close encounters occur. One trajectory per
law cannot rank long-time drift. In particular v0.1 clamps radial
derivatives below 0.1 Å and v0.2 uses the actual energy differences.
The thermostated and long 128-atom runs of earlier work were not repeated.

The cross-energy increment bound held at all 65535 adjacent times
in each registered trajectory. Water maximum bound 3.292e−10 eV,
sum 1.0262e−5 eV. Hot H maximum 5.184512203 eV, sum 278.030 eV.
The sum is conservative. Exact finite differences cannot prevent a
large finite-time integration error.

After seeing the original failure, a separate exploratory plan was
hashed as `6b1d8cf7884ada281618ba2c549f59426bb407e8232f3f3587907bdeea4c52e7`
before the replay. It verified the registered final root. At ticks
18530→18531, atoms 6 and 13 closed from 0.147593 to 0.082539 Å.
Cross K fell from 439.5753 to 435.6655 eV, PE rose from 17.2382
to 26.3326 eV, giving the entire 5.184512 eV span in one tick.

Starting from that same synchronized phase point, the ordinary K+U
defect over the same interval was as follows.

| Substeps | 1 | 2 | 4 | 8 | 16 |
|---|---:|---:|---:|---:|---:|
| Signed eV | +5.392789 | +0.912295 | +0.215130 | +0.053351 | +0.013309 |

Synchronized kinetic energy differs from the gate's half-step cross
product. The near fourfold reduction per halving at fine resolution
implicates time resolution in this collision. It does not establish a
long-run solution. Scaling initial momenta by 9/40 gives the two
diagnostic rows above at roughly the RM-1 energy per atom. Even the
new scaled run's shift is above 0.010 eV. Keep G3 failed. A new test
should freeze equal-duration, equal-energy timestep comparisons over
multiple seeds and report minimum separation and defect together.

## Reproduction and scope

On the pinned base with Python 3.11+, NumPy and pytest, from repo root,
use the following commands. Preserve LF in registrations.

    PYTHONPATH=src:. python3 experiments/reactive_md_rm2.py all
    PYTHONPATH=src:. python3 experiments/rm2_collision.py
    PYTHONPATH=src:. python3 -m pytest -q tests/test_reactive_bend.py tests/test_reactive_md.py
    PYTHONPATH=src:. python3 experiments/rm2_mutants.py

Runner parts are also available as water, hot, legacy and equilibrium.
JSON includes each chain and trajectory roots. The initial split pass
used 825.58 CPU seconds for equilibrium, 66.92 for water, 41.46 for hot
H and 44.32 for old H. The MH loop dominates this study. For larger
dynamical systems, the repeated integer potential evaluations per edge
are a scaling bottleneck. Cache the changed terms before attempting
63 ps at 128 atoms and compare every kick with the reference.

Both targeted files passed (21 new, 15 existing). An initial mutation
pass exposed insufficient floor-versus-tie coverage and a reporting
filter missing pytest's expected-exception failures. The drift example
now distinguishes floor from nearest-even and the filter recognizes
DID NOT RAISE. Final 20/20 isolated behavioral mutations were killed
by the complete 21-test file, with clean control. The handoff retains
both passes, their actual diffs, failure traces and raw streams. A
post-launch deterministic ordering fix sorts shared oxygen factors
by atom ID for ≥3 common O. None of the registered systems has more
than one O. No registered thresholds, seeds or laws were tuned.
