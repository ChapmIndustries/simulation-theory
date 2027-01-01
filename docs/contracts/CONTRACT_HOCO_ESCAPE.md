# HOCO_ESCAPE • scope of the classical decay model

This statement applies to isolated HOCO* under [law 26](../../src/simtheory/contracts/reactive_md/hoco_escape.py)
(0x434D0019, st-chem-v25). It interprets the existing rule. It changes
no ledger bytes, signatures, forces, acceptance bands or observers.
The [law definition](../../runs/2027-01-01_rm27g_REGISTRATION.md)
and earlier decisions remain in force.

## What the rule can predict

A four-site trajectory has continuous classical modes represented on
an integer grid. The trans minimum is effectively 104.62 kJ/mol below
OH + CO. This includes a 0.19883395 eV upward displacement of the
electronic model. The rule has no per-mode zero-point floor, discrete
vibrational levels, quantized torsion or tunnelling. Do not credit
an additional half quantum at launch, prohibit decay below a fragment
ZPE, or use an empirical rate multiplier. Classical rotation and angular
selection are still present. No spin or thermal factor applies to an
already prepared isolated adduct. All state counting here is offline.

At RM-27f grains 315, 370, 425 the excesses above OH + CO are
0.284786, 0.523455, 0.762125 eV. Total decay rates below are in ps⁻¹.

| Observable or model | 315 | 370 | 425 |
| --- | ---: | ---: | ---: |
| RM-27g, law 26, 16 ps | 0.042993 | 0.299938 | 0.981183 |
| Published-input quantum RRKM, WKB | 0.196538 | 1.262552 | 3.542230 |
| Same, WKB removed | 0.193609 | 1.255552 | 3.530805 |
| Classical RRKM on published model, 0 K heights retained | 0.010275 | 0.270415 | 1.460783 |
| Classical RRKM, estimated zero-point contributions removed | 0.016797 | 0.265989 | 1.239039 |
| Classical harmonic RRKM on law 26 sites | 0.208499 | 2.973522 | 12.595959 |
| RM-27h, law 26, 16 ps | 0.047233 | 0.308055 | 0.952549 |

The zero-point-removed reference uses
projected frequencies and hindered-rotor ground levels to estimate
electronic heights. The estimate is conditional on a choice of energy
zero and on the rotor model. The principal difference in total rates
comes from counting discrete vibrational states at the exits relative
to the well. Removing WKB changes total decay by at most 1.5%.
Even with classical state counting, the
lowest-energy rate is particularly sensitive to the adopted origins.

## Acceptance and limits

Use the [RM-27h plan](../../runs/2027-01-01_rm27h_REGISTRATION.md) and
[measured results](../../runs/2027-01-01_rm27h.md). Count confirmed exits
divided by all occupied ps through 16 ps, including re-entries and
censored exposure. Require 1/3 ≤ ratio ≤ 3 at every energy against
the zero-point-removed classical reference. The registered point
estimates pass at 2.812, 1.158 and 0.769. At grain 315 the approximate
95% interval reaches 3.077 and retaining 0 K heights gives 4.597.
Treat the low-energy result as sensitive to the reference convention.
The archived quantum-reference failure stands. Branching, the
incident thermal rate, long-time survival and pressure dependence
are outside this test.

Matching an aggregate classical rate does not establish a correct
surface. The harmonic saddle approximation overpredicts the old
trajectory rates by factors 4.85, 9.91 and 12.84. A restricted
phase-space section, a harmonic local model and the effective
hazard of a prepared rotating population have different assumptions.
Errors can compensate. Use J-resolved measurements and a second
preparation before attributing a residual to a particular barrier.
Do not infer a universal ceiling on classical trajectories from this
comparison or transfer the calibration to another reaction.
