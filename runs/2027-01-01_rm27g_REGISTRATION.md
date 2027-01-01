# RM-27g | JE | 1 January 2027 | HOCO_ESCAPE

Local prospective freeze on archive 0a7734f6d54ee410efebf9ba95252d33e87d07e8.
No external timestamp. No law 26 evaluations, sampled starts or trajectories
yet. Inputs already examined are RM-27c–f, the Blitz et al. paper and XML,
a replay of both MESMER grids, law 20 statics, harmonic RRKM and restricted
classical flux through fixed C–O(H) sections. The lowest flux was inside
the switch, not at the fitted saddle. The raw trans depth also exceeds
the zero-point-inclusive anchor by 19.18 kJ/mol. I expect faster decay
than RM-27f, but a FAIL or unresolved low-energy branch is likely. These
energies are calibration targets. This is a fresh-ensemble retest.

## Fixed intervention

HOCO_ESCAPE 26, 0x434D0019, st-chem-v25. Law 20 plus one scalar per
ordered motif, energy owned by carbon, opposing radial impulses. Keep
its frame dynamics, masses, step, neighbours, old terms and observer
unchanged. Let S(x;a,b) be the clamped cubic 3t²−2t³ on [a,b] in Å,
with t=(x−a)/(b−a). Use the RM-27c r,s,h and other three distances.
Add to the potential, in eV,

    [A − (A + B) S(s;1.38,1.83)] × product of six windows
    A = 0.19883395, B = 0.15000000.

Use all six law 20 rises in the original order (r,s,h,C…H,O…O,
terminal O…H). On the first three apply the complementary fall at
(1.42,1.65), (1.92,2.04) and (1.00,1.24), respectively. Take Q32
floor distances then Q40, nearest even as in hoco_path._rise and
carbon._mul. Propagate derivatives by the product rule in that order.
For this extra term round each Q40 derivative times unit component
before rounding the negative product divided by 4096 to a pulse.
All changes vanish near both exit saddles. No rate clock, ZPE filter,
explicit J selection, stochastic kick, or energy-dependent switch.

A is (29.59 × 4.184 − 104.62)/96.48533212331002 rounded to 8 places.
The same upward offset on both wells retains the electronic torsional
profile. B is a model choice on the scale of the missing outgoing
phase space. At the middle and high grains the approximate release
needed to undo 2.93× and 3.43× flux attenuation at the inner sections
is about 0.12 and 0.20 eV using a 6.5-power law. Use one round
intermediate value. This is an effective classical intervention, not
an electronic structure determination. Check stationary energies,
connectivity and the same static section scan after the freeze. Report
any defects without refitting. These diagnostics have no vote.

## Frozen trajectory designs

Adopt runs/2026-12-31_rm27f_REGISTRATION.md
(SHA-256 96bfa0526238b02ab9c8edcc7289f3a4ba7bf51d6d978227dd3a873f8a4bb203)
in full for the isolated sample with the following replacements.
Use law 26 throughout. Use Python Random seed
27620270101 × 10^7 + 1000g + i for g = 315, 370, 425 and i = 0..319.
Same OH + CO threshold alignment, core, Jacobian, zero COM, kinetic
shell, acceptance envelope and exact checks. For above-trans excitation
use the new 104.62 kJ/mol depth. Confirm exits through floor(16000 fs/dt)
including 150 fs product retention. No follow-up or substitution.
Count every occupied sample including re-entries. D / summed occupied
ps includes censored exposure. Report trajectory-level SE, both counts,
B_H among confirmed with Wilson 95%, completion interval, timeout rate,
exp(−16k_ref), angular strata and drift. Aim for strictly below 10%
unconfirmed in each grain. Report this precision target separately,
never delete timeouts or extend the deadline.

Compare with the two-bath-verified RM-27f micro-rates, SHA-256
6e8d0e25e1b857e63f013431df3181e78bd7d6d262990ca1a3bb6ada1e2060fe
of runs/2026-12-31_rm27f_reference.tsv. For each g require total
rate / ME rate in [1/3,3]. For each g require [H/N,(H+U)/N]
wholly within B_ME ± 0.05, equivalent for the complementary channel.
A disjoint interval fails. Partial overlap is INCONCLUSIVE. If the
unresolved fraction reaches 10%, even the width of the interval
alone precludes a branch pass except for exact edge coincidence.

Adopt runs/2026-12-31_rm27c_REGISTRATION.md
(SHA-256 0a4ce3ee5e8de96bd98e7dfb04687aec12e533fff6d72c3e29be31a5b3347873)
for the thermal sample. Use law 26 and seeds
27720270101 × 10^7 + 1000T + i, i from 0 to N−1 for (T,N) =
(1000,24000), (1500,16000), (2000,12000). Preserve full disk,
classical diatoms, encounter, 1200 fs limit, retention, raw flux,
one electronic factor and Joshi–Wang reference. Only the RM-27c
endpoint slope votes here. Require |S/S_ref − 1| ≤ 0.50 for
S = ln(k2000/k1000)/(1/2000 − 1/1000), undefined fails. Report
the original three-component thermal verdict separately as context.

PASS requires three rate passes, three branch passes and a slope
pass. A definite miss overrides unresolved comparisons on valid data.
Otherwise INCONCLUSIVE. No adaptive N, pilot, seed replacement or
post-result parameter change. Any invalid run, missing data or resource
stop is INCONCLUSIVE. Require unique starting roots, exact momentum,
endpoint potential parity, launch shell tolerance 0.0001 eV for
adducts and exact rational endpoint drift within native max + 12 Q40
units ≤ 0.1 eV. Compare representative trajectories with reference
arithmetic and short steps with the Python law. Allow documented
implementation corrections with identical deterministic restarts only.
Cap total compute at 14,400 aggregate CPU seconds including diagnosis
and reference, with early stop and headroom. Save raw hashes and
summaries, omit individual streams above 2 MB from repository.
