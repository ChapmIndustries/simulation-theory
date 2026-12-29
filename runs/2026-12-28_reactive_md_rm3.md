# RM-3 | Resolving the hot collision and counting shell contacts

PB, 2026-12-28. The brief is pinned to 65a5c4755db2fa448c5b47c7fa23c8137bcecd1b.
Physics and dependencies are from 3ebfda1ffbbb368444404d12f92e9cf671355626.
The [preliminary plan](2026-12-28_rm3_diagnostic_plan.md) had SHA-256
`5b2b3bc426965c5ee2ab8f0df4d5e29b003c027c544ecd207eb185801e2daebd`.
The [main registration](2026-12-28_reactive_md_rm3_REGISTRATION.md) had SHA-256
`63d9e30545692cfaa880be4b56d6f26dfee6216176e5a3b048acaf8c3293b872`.

**RM-3 PASS.** The 5.18 eV jump came from crossing a steep repulsive
core in a single coarse step. At dt/8 all three hot-H arrangements met
both energy limits. At dt/4 all three exceeded the span limit. Water
met the limits at every level. The shell-aware partition prediction
agreed with the independent census within 0.50% at all four densities.
Timed production work used about 1.12 CPU-hours.

| Gate | Registered test | Decision |
|---|---|---|
| A1 | Short order 1.5–2.5 in both fluids and all 1,2,4 spans decreasing | PASS |
| A2 | Every finest-level span and absolute shift within the prior G3 cuts | PASS |
| A3 | Exact identities, reversals, increments, matched starts and baseline root | PASS |
| B1 | All four count deviations within 3.5 combined SE | PASS |
| B2 | All SE, initial-condition splits, half splits and cache checks | PASS |

## Why the hot trajectory failed

The [RM-2 record](2026-12-28_reactive_md_rm2.md) identifies a jump at
18530→18531. In the targeted replay, atoms 6 and 13 were the nearest
pair and each other's only interacting neighbour at both endpoints.
They approached from 0.147593124 to 0.082538821 Å. Their cross energy
rose by 5.193758203 eV, offset by −0.009246039 eV elsewhere. The net
+5.184512164 eV accounts for the old span to reporting precision.

The drift-rounding contribution to the rigorous one-step bound was at
most 3.93e−8 eV. The floor of a table-slope impulse discussed in the
[review](../docs/reviews/REVIEW_UA_ReactiveMD_XB13_Gemini_2026-12-28.md)
belongs to v0.1. The [v0.2 law](../docs/contracts/CONTRACT_ReactiveMD_v0.2.md)
subtracts two integer energies directly. The HH taper is flat at these
core radii. Substituting the direct 70-digit Decimal exponential for
Hermite interpolation at all HH contacts changed the jump by 4.44e−8 eV.
On 601 axial switch samples the largest absolute changes were 2.993e−10 eV
in isolated potential and 54 integer impulse units.

| Substeps over that one interval | 1 | 3 | 6 | 12 |
|---|---|---|---|---|
| Signed synchronized energy defect (eV) | +5.39278926 | +0.38498246 | +0.09505381 | +0.02367399 |

The factor of 228 reduction from 1 to 12 and successive factors near four
from 3 to 6 to 12 identify time resolution during a very close collision
as the dominant error here. The targeted test uses synchronized kinetic
energy. The registered trajectories use the cross product. A single
collision does not resolve the separate slow wander in RM-1. Both earlier
verdicts stand.

## Equal-time trajectories

The [subcycle contract](../docs/contracts/CONTRACT_ReactiveMD_v0.3.md)
retains v0.2 impulses, scales half-step momentum with exact integers and
adds a separate clock domain. Each trajectory covers 65536 original ticks
(about 5.21242 ps) at dt/n, dt ≈ 0.0795352 fs. The final transition
contributes to the root. The final measured energy is one substep earlier.
H0 replays seed 581. H5 and H11 permute synchronized velocities without
changing total energy. Water uses the perturbed first minimum. Each short
window spans 64 original ticks. Shift is the difference between last
and first eighth means. Ticks below are in substeps. The last column
shows the absolute band comparison at every level. Only n=8 for H and
n=4 for water enter A2.

| Case | n | Short span eV | Full span eV | Shift eV | Min Å | Min tick | Max abs jump eV | From tick | Band |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| H0 | 1 | 0.09452648 | 5.184512 | 1.46162 | 0.05056976 | 41735 | 5.184512 | 18530 | FAIL |
| H0 | 2 | 0.02869704 | 0.9267547 | 0.0769475 | 0.05612359 | 53366 | 0.653993 | 76656 | FAIL |
| H0 | 4 | 0.006622501 | 0.1847283 | 0.02540655 | 0.0409827 | 217699 | 0.08279354 | 217700 | FAIL |
| H0 | 8 | 0.001685606 | 0.05600852 | -0.008400788 | 0.04228579 | 130999 | 0.0122023 | 395046 | PASS |
| H5 | 1 | 0.05254211 | 2.485916 | -0.6427595 | 0.07131946 | 16638 | 1.828758 | 29389 | FAIL |
| H5 | 2 | 0.0162239 | 0.4110914 | -0.03580236 | 0.1356992 | 122799 | 0.1818034 | 122800 | FAIL |
| H5 | 4 | 0.004802548 | 0.2999515 | -0.0359124 | 0.05451261 | 219370 | 0.1519368 | 219370 | FAIL |
| H5 | 8 | 0.0009601511 | 0.02663316 | -0.003711468 | 0.05071006 | 309065 | 0.008950711 | 16933 | PASS |
| H11 | 1 | 0.07571162 | 4.468733 | -2.024629 | 0.06348992 | 39789 | 4.448823 | 39789 | FAIL |
| H11 | 2 | 0.01995873 | 0.3323401 | 0.04052363 | 0.1042698 | 42721 | 0.1428556 | 65238 | FAIL |
| H11 | 4 | 0.005143618 | 0.1933667 | 0.0002141514 | 0.07536778 | 59510 | 0.08577629 | 59511 | FAIL |
| H11 | 8 | 0.001234641 | 0.07746462 | 0.004873635 | 0.03503074 | 112044 | 0.02340622 | 112042 | PASS |
| water | 1 | 7.640375e-09 | 1.126098e-08 | -9.300619e-10 | 0.9656436 | 23218 | 3.260713e-10 | 31098 | PASS |
| water | 2 | 2.127156e-09 | 8.829326e-09 | 3.726403e-09 | 0.9656427 | 54350 | 5.820773e-11 | 53474 | PASS |
| water | 4 | 6.034072e-10 | 1.008114e-08 | 2.079718e-09 | 0.9656427 | 108703 | 5.70532e-11 | 136755 | PASS |

The short-span orders log₂(S₁/S₄)/2 were 1.9176,
1.7258 and 1.9398 for H0, H5 and H11.
The H median was 1.9176 and water gave 1.8312.
Strict short monotonicity across all four cases was PASS.
Symmetric integration gives cubic local defects in smooth motion and
second-order span over a fixed window, until position rounding or changes
in collision history dominate. All short spans fell with refinement. Full
water spans remained near 1e−8 eV and increased slightly from n=2 to 4.
The H5 full span declined by only 1.37× from n=2 to 4 and then by
11.26× from n=4 to 8. Those ratios demonstrate why a long-run order
claim would overstate the evidence.

At dt/8 (about 0.009942 fs), the worst H span was 0.077465 eV
(H11) and largest absolute shift was 0.008401 eV (H0). Even though
the finest H11 trajectory reached 0.03503 Å, its largest single jump
was only 0.02341 eV. Subdivision can resolve a closer approach.
For these inputs, dt/8 is the coarsest tested step meeting the full
hot-H limits. No universal safe step follows from three trajectories.
The n=4 water span and shift were 1.0081e−8 and +2.0797e−9 eV.

The registered H caps are 0.10 eV span and 0.010 eV absolute shift.
Water caps are 1e−5 and 1e−6 eV. All 15 runs enter the analysis.
The raw JSON retains summaries and roots, without per-tick state dumps.
A3 covers 3,407,872 transitions and
3,407,857 adjacent increments. It includes
15 separate 256-step inverse checks and exact synchronized start
comparisons. The n=1 H0 projection ended at the published v0.2 root
`ca59eea7af40a7bc0f8354bf07767ac2321c63a14ad7ce3de4bdd0a3cdbe6a81`.
The output includes the root in each new domain. The three arrangements
share the same kinetic data and cannot estimate a population failure rate.

## Does shell-consistent counting close the deficit?

Each box contains 128 H at E=40 eV and zero total momentum. For a fixed
configuration the classical momentum integral gives (40−PE)₊^189.5.
A molecule requires an isolated two-site component with r<1.10 Å and
B>S/2. The same integer potential retains switched attraction and all
coordination effects up to 1.70 Å. This is a comparison of equilibrium
integrals. There is no assumption that a 5 ps trajectory has equilibrated.

The prediction uses 127-atom environments sampled with a positive
reference weight g. Insert one tag with proposal q. If W is the full
128-atom weight, the expectation of W/(g q V) in each tag sector equals
its partition integral up to a common factor. For uniform volume probability
mixed equally with a cube around a uniform atom, qV=(1+m f)/2 where m
counts covering cubes, including their corners, and f equals the box volume
divided by the number of centres and the discrete cube volume. The trial
has 127 possible centres. Moving an existing background atom has 126.
The log-tangent extension of g keeps support even when K127≤0.
Every insertion re-evaluates the changed star and its incident energies,
including partners' orders, then restores the cache.

Write D for the tag in a true dimer, S for any other tag with at least one
shell contact, and R for the remainder. Exchangeability gives the expected
dimer count 64 Z_D/(Z_D+Z_S+Z_R). The odds correction is
[Z_D/(Z_S+Z_R)] / [127 I_b(T_ideal)/V]. It includes partner availability,
finite N, the energy constraint and coordination as well as shell contacts.
A dimer tag with a shell neighbour stays in D. The S share therefore is
not the fraction of all atoms touching the shell.

The output frozen before observation has SHA-256 `83bddabdb6d2fc0da91b3a62c3bf8b3a5deff1c5374f04dce1837d356818c7c3`.
The observation uses a different 128-site chain and direct census.
Prediction and observation use disjoint random streams but share the
underlying energy and adjacency implementation. The direct cache checks
compare to fresh v0.2 evaluations at chain starts and ends. They do not
certify every intermediate cache entry.

| L Å | Atoms/Å³ | Predicted ± SE | Census ± SE | Dev | Allowed abs dev | z | B1 | B2 |
|---|---:|---:|---:|---:|---:|---:|---|---|
| 30 | 0.0047407 | 28.67475 ± 0.08916 | 28.56275 ± 0.07083 | -0.391% | 1.390% | -0.98 | PASS | PASS |
| 38 | 0.0023327 | 26.08748 ± 0.08061 | 26.06671 ± 0.04184 | -0.080% | 1.218% | -0.23 | PASS | PASS |
| 48 | 0.0011574 | 23.63736 ± 0.11361 | 23.75467 ± 0.04050 | +0.496% | 1.786% | +0.97 | PASS | PASS |
| 80 | 0.0002500 | 19.07029 ± 0.11163 | 19.11538 ± 0.02097 | +0.236% | 2.085% | +0.40 | PASS | PASS |

The maximum absolute deviation was 0.496%. The error is
census/prediction−1. The denominator in z is the quadrature sum of
the two arm SEs. The 3.5 multiplier is a registered descriptive limit.
Twelve chains per arm cannot guarantee nominal coverage. Exactness refers
to the partition identity. Finite sampling, self-normalization bias and
floating-point evaluation of offline weights remain.

At 30 Å the shell-aware prediction gave 28.675 versus 28.563
observed. The ideal estimate was 32.717. Even at 80 Å the ideal
shortfall was 6.95% of prediction. The disjoint-edge estimate missed
by less than 1% everywhere but consistently overpredicted the mean.
These patterns support shell attraction as the main reason for the
ideal-law deficit in this model. The present test cannot establish
real-gas accuracy or explain each historical dynamical mean.

| L Å | Ideal T K | I_b Å³ | Odds factor | D share | S share | R share | Census T K | Mean shell PE eV |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 30 | 11134.8 | 451.323 | 0.3823728 | 0.448043 | 0.1157472 | 0.4362098 | 11108.46 | -18.12437 |
| 38 | 10252.03 | 668.0999 | 0.4449951 | 0.4076169 | 0.08702839 | 0.5053547 | 10259.17 | -14.40663 |
| 48 | 9452.362 | 1016.66 | 0.501607 | 0.3693338 | 0.06684887 | 0.5638174 | 9489.435 | -11.51295 |
| 80 | 7967.863 | 2784.959 | 0.6144282 | 0.2979733 | 0.03605925 | 0.6659675 | 7984.568 | -6.674783 |

## Analytic comparison

For isolated switched HH energy v, use I_b=∫_{r<1.10} exp(−βv)d³r
and B₂s=−½∫_{1.10≤r<1.70}[exp(−βv)−1]d³r. The shell contributes
to the energy as well as the statistical weight. The disjoint-edge
approximation retains matchings with J=I_b−4π(1.10)³/3−2B₂s.
In Z_m=Z_{m−1}+(m−1)J Z_{m−2}/V the last atom is either unmatched
or linked to one of m−1 partners. Multiplying the short-range Boltzmann
weight by a counting variable and differentiating gives C I_b with
C=N(N−1)Z_{N−2}/(2V Z_N). Differentiating in β brings in energy from
both regions. Solve the resulting mean-energy equation at 40 eV.
This uses the whole isolated HH switch, omits overlapping graphs and
uses a temperature saddle in place of the exact fixed-energy integral.
There are no fitted offsets. These secondary errors have no decision role.

| L Å | Ideal n | Dev vs ideal | Mayer T K | I_b(T) Å³ | B₂s(T) Å³ | Mayer n | Dev vs Mayer |
|---|---:|---:|---:|---:|---:|---:|---:|
| 30 | 32.71693 | -12.697% | 11171.32 | 444.6613 | -45.1798 | 28.83723 | -0.952% |
| 38 | 29.30783 | -11.059% | 10294.35 | 654.6272 | -58.86807 | 26.24779 | -0.690% |
| 48 | 26.22944 | -9.435% | 9495.036 | 992.3275 | -78.17618 | 23.83471 | -0.336% |
| 80 | 20.54384 | -6.953% | 8001.277 | 2711.096 | -155.1344 | 19.17199 | -0.295% |

## Mixing and precision

Each of 96 chains attempted 160,000 moves with 32,000 discarded.
Insertion totals 3,072,000 weighted trials, validation 96,000 retained
censuses. Acceptance is for actual relocations. Prediction uses pooled
sector sums and a delete-one-chain jackknife. Census SE is across chain
means. Splits are recomputed within subsets. B2 requires each split
difference ≤4% and SE ≤1% of the prediction. This gate name is distinct
from the shell virial coefficient B₂s.

| L Å | Arm | Singles / paired | First / last half | Relative SE | Acceptance |
|---|---|---:|---:|---:|---:|
| 30 | insert | 28.6532 / 28.6963 | 28.5665 / 28.7825 | 0.311% | 33.32% |
| 30 | census | 28.6677 / 28.4578 | 28.5587 / 28.5668 | 0.247% | 33.43% |
| 38 | insert | 26.0982 / 26.0767 | 26.0281 / 26.1470 | 0.309% | 36.01% |
| 38 | census | 26.0748 / 26.0587 | 26.0700 / 26.0634 | 0.160% | 36.12% |
| 48 | insert | 23.5723 / 23.7022 | 23.5509 / 23.7235 | 0.481% | 38.67% |
| 48 | census | 23.6786 / 23.8307 | 23.7327 / 23.7766 | 0.171% | 38.76% |
| 80 | insert | 19.1076 / 19.0328 | 18.9333 / 19.2064 | 0.585% | 43.48% |
| 80 | census | 19.1663 / 19.0644 | 19.0623 / 19.1684 | 0.110% | 43.61% |

## Reproduce from repository root

Use Python 3.11+ and NumPy. The recorded environment was Python 3.12.16
and NumPy 2.3.5. Set PYTHONPATH to src and the repository root. Commands
below include the optional ladder argument to collect all gates in the
last JSON. In this handoff the two studies ran concurrently and the
saved summaries were joined and checked separately after both finished.
CPU timings vary and therefore raw stream hashes may differ on replay.

    export PYTHONPATH=src:.
    python experiments/rm3_diagnose.py
    python experiments/reactive_md_rm3.py ladder --workers 8 > ladder.json
    python experiments/reactive_md_rm3.py predict --workers 7 > prediction.json
    sha256sum prediction.json
    python experiments/reactive_md_rm3.py observe --pred prediction.json --ladder ladder.json > observed.json
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_reactive_subcycle.py tests/test_reactive_bend.py tests/test_reactive_md.py
    python experiments/rm3_mutants.py

Timed worker CPU was 2523.09 s for dynamics, 892.88 s for
prediction chains and 616.60 s for validation chains, about
1.120 CPU-hours combined. This sum excludes process startup,
analytic controls, tests and tooling. The two targeted diagnostic runs
used 9.87 CPU seconds together. Ledger operations use exact integers or
rationals. All floating statistics and random relocations are offline.

The initial diagnostic called the existing RM-2 hot generator and replay
helper. Direct mypy traversal found five typing errors in those imported
experiment files. The delivered diagnostic uses the new genesis and
subcycle functions instead. Its second run reproduced every non-timing
field exactly. An initial test misclassified the outer contact at
0.95+0.74144=1.69144 Å. The corrected fixture checks both sides of the
1.70 Å boundary. No physics, gates or samples changed. Final results
were 56 tests passed (20 new), all 25 isolated behavioural mutants killed
by their named tests, and successful Ruff and mypy checks for all eight
new Python files. See the single handoff for raw streams, per-chain
results, mutations and the independent decision check.

Raw trajectory output SHA-256 `852251531c4904a1885143d4aa54f9738b81b9a361c596ef26c09c879d0ba3f5`.
Raw validation output SHA-256 `f613f679e0b9e34107918b607e271e020637a307a3faf15f7fdcaa0ddab0d0fe`.
