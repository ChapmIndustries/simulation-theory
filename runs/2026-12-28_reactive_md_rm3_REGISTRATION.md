# RM-3 | PB | prospective plan | 2026-12-28

Base 3ebfda1ffbbb368444404d12f92e9cf671355626. Read RM-1/1b, RM-2 and
the review. The only new physics output before this freeze was the known
RM-2 event probe under SHA-256
5b2b3bc426965c5ee2ab8f0df4d5e29b003c027c544ecd207eb185801e2daebd.
That one-step probe suggested under-resolution at the core. It is excluded
from order estimation. The old RM-2 baseline itself is public and is a
replay, not a blind prediction. Freeze this document before any ladder,
integral, chain or behavioural test. One attempt per cell. No exclusions,
seed search, substitutions, fit or conditional extension. Invalid, nonfinite,
incomplete or failed audit = FAIL. A software repair must be disclosed.

## A. Resolution

Keep the exact v0.2 integer potential F, kick J, local reads, masses M,
position grid Q, U and box. Research subcycling only, no accepted blocks,
no retuning. Record under distinct experimental domain 0x434D0003,
including n in every new root. For h=dt/n, dt²=C_m/2^14, at x0 use
Rminus=n*(2Pminus+J0)-J0. Rplus=Rminus+2J. Move by nearest-even
Rplus/(2 n² M), reject a drift above Q in norm. Cross E is
(F+sum Rminus dot Rplus/(16 n² M))/U. Replace the product by
|Rminus+J|² for synchronized E, which must start identical across n.
At n=1 the original half-step P is exactly R/2.

Use the exact 16-H RM-2 hot() snapshot generator (581). Also rotate its
list of synchronized vectors 2Pminus+J0 left by 5 and 11 atom IDs without
moving the positions, before staggering. These stress cases share the same
energy, not independent samples of a population. For water take the first
RM-2 minimum offsets (2549675538, ±3292951572, 0), positive y first,
add (round(.004Q), round(.002Q), 0) to the first H, original Pminus=0.
For each H case take n=1,2,4,8. For water take 1,2,4. Each trajectory
runs 65536*n steps. Use all energies at t=0,...,65536*n-1, with the
last transition included in the final root. Full shift = last minus first
8192*n mean. Also collect the first 64*n samples for matched short spans.
Report minimum observed pair separation, peak absolute jump and its tick,
full spans, shifts, short spans and roots. Include the public RM-2 final
hot root as an implementation check (ca59eea7af40a7bc0f8354bf07767ac2321c63a14ad7ce3de4bdd0a3cdbe6a81
in the original domain). Report all levels even on failure.

Prediction: leapfrog is symmetric before spatial rounding. Smooth local
trapezoid defects are cubic in h, giving O(h²) energy error over fixed
time, with an O(h²) difference between cross and synchronized kinetic
energy. Expect about fourfold span reduction per halving over short times.
Different close encounters after chaotic separation and rounding of tiny
water displacements can spoil long-run ratios. Do not impose an asymptotic
slope on unmatched collision histories. Use the same physical duration
at every level and include the severe close-encounter risk in the full gate.

* A1. For each fluid separately, take the median across its cases of
  log2(short_span_1/short_span_4)/2. Both must be in [1.5,2.5].
  Each case must have strictly decreasing, positive short spans at 1,2,4.
* A2. At the finest registered level of each fluid every full H span
  must be <=0.10 eV and absolute shift <=0.010 eV. Water limits are
  0.000010 and 0.000001 eV respectively. Also report those same checks
  at all coarser levels for context only. Measure the old cross observable.
* A3. Every step preserves species and total R exactly, first 256 substeps
  undo exactly per trajectory, synchronized starts match and the original
  root check holds. Check every adjacent cross increment against
  [2|4(Fnew-Fold)+sum D dot (Jold+Jnew)|+sum |Jold+Jnew|_1]/(8U).
  Use integer comparisons for increments and the A2 cuts.

## B. Static mass action

Use N=128 H, zero net momentum, E=40 eV, boxes L=30,38,48 Å (RM-1/1b)
and 80 Å (new dilute test). Test classical equilibrium, not mixing of
molecular dynamics. Use the integer v0.2 HH potential including every
coordination update and switch. A counted molecule is a connected
component of exactly two with r<1.10 Å and B>S/2. Integrate out continuous
momenta. For K=40-PE, weight is K_+^a with a=3(N-1)/2-1=189.5.
Floating analysis is outside the ledger. No information from observed
counts, temperatures or shell energies goes into predictions.

Report the isolated midpoint bound integral I_b(T) over [0,1.10) and
the switched shell B2s(T)=-1/2 integral_shell (exp(-v/kT)-1) d³r on
[1.10,1.70), dr=.0001 Å, rounded integer radii. Give ordinary ideal
predictions from the RM-2 solver. For an analytic secondary prediction
use disjoint Mayer edges J=I_b-4π(1.10)^3/3-2B2s. Z_0=Z_1=1,
Z_m=Z_(m-1)+(m-1)J Z_(m-2)/V. With C=N(N-1)Z_(N-2)/(2V Z_N),
solve 40=1.5(N-1)kT+C integral_[0,1.70) v exp(-v/kT) d³r and
predict C I_b. Use k=8.617333262e-5 eV/K and 64 bisections in
[3000,20000] K. This approximation drops overlapping graphs. Show
its error but do not use it for acceptance.

Primary prediction uses an exact configurational correction to the
isolated bound law. Compute a separate 127-body reference integral
with insertion of the 128th tag, never the validation sample. Write
z_D for the tag partition in an exact dimer, z_R for all remaining
positions, including switches in both. The exact odds z_D/z_R
replace the ideal odds (N-1) I_b/V for a tag with N-1 independent
partners. Report their quotient at the ideal T as the correction factor.
n_pred=N/2 * z_D/(z_D+z_R) by exchangeability. Split z_R further
by whether the tag has any neighbour in the switch shell. This is
a parameter-free numerical partition prediction, not a closed-form law.

Sample backgrounds with g(K)=K^a for K>=40 eV, and its positive
log-tangent continuation 40^a exp(a(K/40-1)) below 40, using the
same exponent for 127. This avoids losing insertions that can rescue
inaccessible backgrounds. For each trial tag point y, accumulate
K128(y)_+^a/[g(K127) q(y) V] in the appropriate sector. q is a half
uniform volume and half uniform neighbour-cube mixture on the periodic
lattice. Include all cube overlaps and corners. Restore the background.
Use the ratio of pooled sums, with delete-one-chain jackknife SE.
The identity is exact, the sampled ratio has finite-run uncertainty and
possible finite-sample bias. Freeze prediction output before validation.

Run 12 independent chains per box per arm j=0..11. Seed =
930000+1000*L+100*arm+j, arm 0 insertion, 1 validation. Start from
the RM-2 5 Å lattice, even j singles, odd paired (last atom unpaired
for 127). Use 160000 single-atom MH relocation attempts, discard
32000, insert once after every second retained attempt in arm 0,
and take a raw census every 64 attempts in arm 1. Use Python Random,
the same uniform/cube mixture as RM-2 for relocations, width parameter
floor(1.7Q), with reverse/forward q and the appropriate target for each
arm. Use full K_+^a in arm 1. Check cached potentials against a fresh
v0.2 evaluation at start and finish. Report per-chain results, acceptance,
starts, pooled half splits and validation shell energy and temperature.
Prediction and validation have disjoint seeds and independent Monte Carlo
noise but share the physical potential.

* B1. For each box require |mean_observed/n_pred - 1| <=
  3.5 sqrt(SE_pred²+SE_obs²)/n_pred. SE_obs is the sample standard
  deviation of the 12 census means divided by sqrt(12). No model allowance.
  3.5 is a descriptive multi-box threshold, not guaranteed coverage.
* B2. Each arm SE <=1% of n_pred, absolute difference of paired vs
  single estimates and first vs second retained halves each <=4% of
  n_pred per arm per box. All cache audits must pass. No pooling boxes.

RM-3 PASS iff A1, A2, A3, B1 and B2 all pass. No modification to older
registrations or verdicts. Target under two CPU-hours.
