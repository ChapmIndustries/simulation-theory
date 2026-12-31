# GE · RM-27e · 31 December 2026

Local SHA-256 preregistration on 0ab0d45339e46bd02bf667bee81b1cb6ed9f0f5c.
No external timestamp. Literature search, prior results and design only
before freeze. No new trajectory, proxy calculation or pilot. Prediction
given RM-27d: expect growing product probability and shorter first
episodes with T. The endpoint slope may fail on fresh sampling. Expect
some disagreement with statistical trapping. RM-27d remains FAIL.

## Fixed run

Use experiments/carbon.py ge-run. Keep HOCO_PATH (law 20, 0x434D0013),
the full-disk RM-27c canonical launch, integrator and observer of RM-27d
unchanged. Adopt the RM-27c and RM-27d registrations (pins 0a4ce3ee…
and 341ed3b7… verified in code) for those rules only. Unchanged sources
relative to the base include

    f698ccb0a9daa5613d7ac7ffc595153426a4b446dcfdb474382e22b52259f39a  experiments/carbon.cpp
    7598f33cc6b6358a38f35486d08891646cf6a3d469a93fcd5ad6ae57a6a4e13b  src/simtheory/contracts/reactive_md/hoco_path.py

Use Python Random with seed 27420261231 * 10**7 + 1000*T + i,
i = 0,...,N−1 in (K,N) = (1000,24000), (1500,16000), (2000,12000).
New namespace. No reused launches, replacement, truncation of N, tuning
or selection by outcomes. Identical deterministic restart allowed.
Stop production before 10,800 aggregate user plus system CPU seconds
(including workers). Budget exhaustion or numerical failure means
incomplete, no verdict from a subset. No extra production launches.

First deadline floor(1200 fs / dt) ticks after contact. No-contact
guard at three times that many ticks from launch. Resume EVERY status 2,
including those outside HOCO, to absolute deadlines 20, 100 and 500 ps
from the original contact, each rounded down. Stop at first physical
outcome. At a deadline physical outcomes take priority. Retain both
CO links alone and H farther than 2.2 Å for ceil(150 fs / dt) intervals
for H + CO2. Both outgoing CO + OH assignments count as returns.
Use the existing isolated integer FA stepper, same neighbour reads,
checkpoint excluding duplicate observation, exact momentum and potential
checks, launch-relative drift bound (Q40 maximum + 12 ulps) ≤ 0.1 eV,
exact endpoint energy check. No vibrational filter. Keep open and guard
rows in denominators without success credit. Also report the upper
sensitivity if all such rows succeed. Hash ordered raw data, report
counts, steps, energy, Wilson 95% sampling intervals and CPU cost.

## Primary decision on point estimates

1. Require 1/3 ≤ k/kJW ≤ 3 at each T. k = (hits/N) × π(4.1 Å)² ×
   mean relative speed × 1e−9 for Å/fs × the existing single electronic
   factor 1/(1+exp(−139.2×1.4387768775/T)). Units cm³ molecule⁻¹ s⁻¹.
   Use Joshi & Wang, doi:10.1002/kin.20137, binary low-pressure expression
   1.17e−19 T^2.053 exp(+139/T) + 9.56e−12 T^(−0.664) exp(−167/T).
2. Require |S/SJW − 1| ≤ 0.50 for S = ln(k2000/k1000)/(1/2000−1/1000).
   A zero rate fails. Use exact comparisons on the binary64 rate scales
   times rational sampling fractions as in RM-27c.
3. Require 1/3 ≤ median / published thermal median ≤ 3 at every T.
   Count every launch that ever has exactly two CO and one OH link
   under the existing hysteresis, once. Time first ON to first OFF
   regardless of re-entry. Right censor a still-running first spell
   at last ON. First Kaplan–Meier survival ≤ 1/2, exits before tied
   censors. Report the full risk sets. An unobserved median is unknown.
4. Require 1/3 ≤ B / published thermal B ≤ 3 at every T, where B is
   retained H + CO2 via ever-HOCO / all ever-HOCO trajectories. Report
   returns, unresolved and any bypass separately. No electronic weight
   on a conditional branch. Empty cohort means unknown.

Use collisionless OH + CO capture at each T, all complexes including
returns. At freeze no verified matching thermal median or conditional
branch was located at any of the three T. All six literature cells are
therefore frozen as unavailable. Do not use a recalled range, beam
means, bath populations, thermalized HOCO, the old band, late survivors
alone or a calculation below as published data. An observed failed
component gives FAIL, otherwise any unknown gives INCONCLUSIVE. PASS
requires every component. New evidence requires new registration and
seeds. Report rate and slope even when external targets are missing.

## Separate, prospective literature-based model comparison

Apply exactly the same ×3 and slope rules also to the following fixed
RRKM estimate of lifetime and branching. Label the joint result
separately. This is a new calculation using Nguyen et al.,
doi:10.1021/jz300443a, SI rovibrational table and Table S1, with no
trajectory input. It estimates time to chemical escape under rapid
internal equilibration. Geometric first departure may occur earlier.

Use trans, cis, TS1 (return) and TS2 (product), HEAT classical energies
−123.24, −116.08, −2.63, +10.45 kJ/mol respectively. Divide by
0.0119626565638697 kJ mol⁻¹ per cm⁻¹ and add half the sum of real
FC-CCSD(T)/ANO2 frequencies. Set TS1 to zero. Count harmonic states
by Beyer–Swinehart at integer cm⁻¹. For each species round the relative
origin, each real frequency for counting only, and the two rotational
terms separately to nearest integer, ties even. For J=0..420 and
K=−J..J use Bbar J(J+1) + (A−Bbar)K², Bbar=(B+C)/2. Sum over K at
fixed J. Unit symmetry numbers. No bath, precomplex, other saddles,
tunnelling, recrossing or anharmonic correction.

At E=10,30,...,39990 cm⁻¹ form cumulative open state counts N1,N2
and pooled trans+cis density rho from the inclusive E±50 window divided
by 101. Use only N1>0 and rho>0. For each T normalize weights
(2J+1) N1 exp(−1.4387768775 E/T). Average N2/(N1+N2) for product
branch and exp(−2.99792458e−5 (N1+N2) t/rho) for survival at t fs.
Bisect survival=1/2 on [0,1e9] fs for 60 steps. No fitting or swapping
references. Score finite-horizon point estimates, with ambiguity
from open rows stated explicitly. This comparison cannot establish
literature validation or supersede the original decision.
