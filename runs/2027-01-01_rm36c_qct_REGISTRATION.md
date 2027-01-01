# JA · RM-36c · isolated calibration and independent QCT check

1 January 2027, base 0a7734f. Freeze this plan before new simulations.
The RM-36b measurements are already public. The separate box freeze must
precede any fresh box and is contingent on all three isolated ratios.

## Effective model and targets

On each ordered distinct O(i)–C(c)···O(j) add the law-21 compact peak
on cj at 2.25 Å with ci taper as in law 24. Use the local partners of j.
On an intact O2 arm the reactive peak is kB × 24000 K (47.693 kcal/mol),
on HOO kB × 9030 K. On bare O it is zero on the spin-open sheet. Use
6 eV for a closed encounter. Retain no extra term for an intact isolated
OH approaching CO. Interpolate using smooth O–O and O–H coordination,
include every derivative and keep integer paired kicks. Assign immutable
seeded electronic/steric marks, independent of position and velocity.
The labels are effective, not literal spin multiplicities. The committed
model will specify all tapers, ordering and quantization. Use a shared
carbon mark for two equivalent ends of an oxygen molecule.

2000 K, cm³ molecule⁻¹ s⁻¹. Compare O2 to Tsang & Hampson 14,3
4.2e-12 exp(-24000/T), HO2 to You et al. 1.57e5 T^2.18 exp(-9030/T)/NA.
For O compare high-pressure capture to FFCM-1 optimized R30
1.880e11 exp(-2430/RT)/NA. Model stabilization in the strong-collision
high-pressure limit by absorption on first CO2 capture. This is an
explicit limiting boundary condition. Also apply Lindemann falloff at
the initial box effective concentration using k0 = 1.4e21 T^-2.1
exp(-5500/RT)/NA². Use this effective rate for the extra O term in the
ODE. Never equate vacuum residence with stabilization. No fitted bath
heat, forced product or external absorption in box dynamics.

## Direct exchange flux for O2 and HO2

Classical equilibrium positive surface flux per incident pair. Sample the
CO and O2 or HOO internal Cartesian configurations independently as RM-36b.
Fix the C to donor O axis along x at a = 2.25 Å. Sample either O with
equal probability. Keep the *direct* part of this surface where the
second donor O is outside 2.5 Å from C, no other interfragment
interactions or extra barrier contribute, and the added energy equals
the specified peak. Other proposals contribute zero, remain in N.
Canonical atom velocities projected off total translation. Replace
the crossing pair normal relative speed by sqrt(2 kT Exp(1)/mu_CO)
inward at fixed pair COM momentum. Subtract the instantaneous kick
for staggering. Shoot both ways at opposite centered momenta. Reject
from the numerator any earlier crossing of either donor radius <= a
on the way back to separated original reactants. Require an intact
original pair return in reverse and separated CO2 + O or CO2 + OH
forward. Use the RM-36b 26 Å cube, face guard, 2048 phase segments,
outgoing COM radii, bond rules, 1200 fs horizon and ledger checks.
Report censored outcomes. Weight each connected success by
2 pi a² sqrt(8 kT/(pi mu_CO)) exp(-Epeak/kT) with the C,O *atomic*
reduced mass and Å³/fs × 1e-9. Multiply by the reactive-sheet fraction
once. This estimates the direct intact channel. It excludes paths through
previously perturbed complexes, closed-sheet overflight and fragmented
entrances. It cannot validate their absence. Count both O labels for HOO
including central attack. A mark for one channel may affect another
after exchange. Use physical conditional marks for validation.

## Calibration and holdout

Pilot 512 proposals per molecular channel. Force both molecular sheets open
and atomic spin closed in the pilot. Fit the open fraction to target divided
by the unthinned pilot coefficient, capped at one, quantized to 2^-20.
If fewer than eight successes extend to 2048 total proposals in that row.
No hits means use one and label the fit unresolved. O uses existing
RM-36b incident capture (160/1024, 4 Å disk) for the same calibration.
Freeze the fitted constants by hash before validation. No refits.
Use 1536 independent proposals per molecular row for validation, and
512 independent O shots with the RM-36b launch and capture measured
on every phase. For O the positive event is first isolated CO2 graph
(high-pressure sink). Keep the uninterrupted 200 fs count separate.
Condition on the incident sheet being open and average over the other
marks. Include failures and guards in N. Use seeds
370100000 + 100000 j + i in calibration and 370200000 + 100000 j + i
in validation (O2, HO2, O in order, zero based). Draw marks independently
of the trajectory stream. Report conditional Wilson 95% limits and rates,
drift, raw data digests and CPU. No selection on outcomes.
Require finite nonzero point estimates within [1/3,3] times the cited
targets, exact momentum/energy accounting, absolute drift <=0.1 eV.
These are calibration transfer screens, not confidence equivalence tests.
If any miss, report and withhold the box. Total CPU budget for all JA
including box, tests and setup 14400 s. No IBM or quantum activity.
