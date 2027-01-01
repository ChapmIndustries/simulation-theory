# JA · RM-36c · paired box registration

1 January 2027 · physics revision 0a7734f. Hash before any new box preparation,
numerical reference, box prefix, trajectory or score. The RM-36 and RM-36b
observations and isolated flux measurements are prior information. No change to
any of those registrations. Use the frozen law and holdout values below.

- QCT registration 85118f893a86d5bc7134bf7358cc455b90a6a14dff7ce90fb927291317a5997b
- Fit registration cf95f9c905972f3f18fd6e451f83a1985f9e10f39ff9519df310934fc1d14139
- 2000 K holdout TSV 2f39c32870f792e25018bc704b0b6cd5d34ad8c5bc73235a9b95952414925e51

## Four pairs

Only proceed after three 2000 K direct-channel holdout ratios in [1/3,3].
Keep the original RM-36 protocol (2026-12-31_rm36_REGISTRATION.md,
1673efefd3cad27ba179be4000a3701b400073f725f555a6c23a47d932258613)
with the following explicit changes. Four independent preparations, each
used unchanged on law 25 and law 24. For zero-based draw d = 0,1,2,3
use b = 363231 + 1000 d. Placement Random(b), independent synchronized
bath seed b+1, permanent-site preparation seed b+2 (N nonce b+2+ID).
No reuse of the original draws. Law 25 uses the contractual carbon
marks from seed b+2. Verify common x, species, starting kicks and
post-contact p within each pair. Different identity commitments required.
Never filter on marks. These are separate volumes, not a fourfold density.

18 Å side, 2000 K, 22 H2, 24 O2, 24 CO, 8 N2, 23 OH, 16 N, 8 O in this
order. Same 5³ placement, minimum-distance rejection, thermostat every
2048 phases including initialization, no draw at endpoint, 8 phases
per block. Census by the same instantaneous isolated bond components.
Record full series every 4096, score pre-refresh at 262144, 524288
and 786432. Preserve every trial. No outcome-dependent
stopping criterion. The first repeat of law 25 draw zero from genesis
in a separate process must give identical audit, census, graph changes,
restart stream and metadata including frame and chain. The additional
three law-25 repeats are also planned if CPU permits. Additional checks
must match but do not count as independent data.

## Gates

Use the ten RM-36 measured channels plus three from the pinned holdout.
O2 and HO2 use measured k. O uses measured spin-weighted k∞ with the
fixed initial Lindemann factor (k0 [M]eff divided by k∞ + k0 [M]eff).
Use the recorded ode_k column exactly. Same 13-channel reference for
both arms so that only the simulated law varies. Use the original RK4
step, check all species at three times on half steps to 1e-6 molecule.
No observed box populations, fitted after-the-fact coefficients, seed
choices or extra spin weights. H2O, OH, CO2, NO crossed with the three
times give 12 primary checks. At each compare the sum of the four
integer observations to mu = 4 times the unrounded single-volume
expectation. For mu < 10 use inclusive discrete Poisson quantiles
(.025,.975), including [0,0] at zero. Otherwise use inclusive
[mu/2,2mu]. Score law 24 separately. Do not include it in the primary
verdict. These correlated prediction screens give no joint confidence
level. I expect CO2 to stay low and at least one OH or NO miss.

Check immutable IDs and H67 O103 N32 C24 at each block, momentum
including recoil, and gas + centered heat + independently accumulated
integration correction exactly from post-initialization. Require peak
absolute correction at most 0.1 eV. Native differential fixtures and
every segment endpoint must agree with Python forces, energy and graph.
All 12 law-25 gates, implementation, accounting, convergence, paired
completeness and required replay must pass. A completed miss is FAIL.
Insufficient data or unverifiable implementation is INCONCLUSIVE.
No real-gas, equilibrium or validation of microscopic lifetimes inferred.

## Budget

Total cap 14400 CPU s including calibration and checks. Allocate up to
1380 CPU s per primary, comparator and mandatory repeat (9 jobs).
Allow other repeats only if projected total including them is below
the cap with at least 300 s reserved. Use actual charges to limit those
jobs. No rescoring on a subset of the four pairs. Report elapsed process
CPU including children and any partial jobs.
