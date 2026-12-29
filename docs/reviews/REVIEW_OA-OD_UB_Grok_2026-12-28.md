# UB | Grok review of the OA-OD collection (base 3ebfda1) | saved by Claude 2026-12-29

Chat: https://grok.com/c/4a57d475-8e82-4dcb-bbe4-313be88a958e (brief at 65a5c47
handoff/briefs/BRIEF_UB_Grok_ReviewCollection_2026-12-28f.md). Condensed
faithfully; scores and mutant lines verbatim.

| Collection | Physics | Exactness | Engineering | Tests | Clarity | Honesty | WHOLE |
|---|---|---|---|---|---|---|---|
| A ReactiveMD v0.2 | 8.5 | 9.0 | 8.5 | 9.0 | 8.0 | 7.5 | 8.2 |
| B XB-14 NearFar | 8.5 | 8.5 | 8.0 | 8.5 | 8.0 | 8.5 | 8.3 |
| C DataAvailability v0.3 | 8.5 | 9.0 | 8.5 | 9.0 | 8.5 | 9.0 | 8.8 |
| D Clean-room ReactiveMD | 7.5 | 8.0 | 7.0 | 8.0 | 8.5 | 9.0 | 8.0 |

(Claude note: Grok lowered A's Honesty for a registered FAIL, which is the
opposite of the project's rule; a correctly reported FAIL is honest.)

## Findings
- P1: reactive_md.py v0.1 sigma overflow with L = 2**33, atoms at (2**32,0,0)
  and origin: sigma [0] (int64 square wrap), impulses +-15889492512 accepted.
  Matches the clean-room note. -> fixed by PA (ReactiveMD v0.1.1 guards).
- P2: v0.2 Decimal context is private (localcontext prec 70). No residual.
- P2: RM-2 G3b FAIL correctly reported.
- No P0 in A-C.

## Mutants (21; Grok's summary lines)
A reactive_bend (21 tests): parity flip 1F; STRENGTH+1 1F; U<<60 1F;
hermite >>95 6F; taper >>383 1F; Q<<33 8F; MASS H+1 1F; R2 denominator 1F;
ramp S//7 1F; angle 436 1F; **SURVIVOR** bond predicate S//2 -> S//3 (21 passed).
B near_far: unit denominator 1F; window 34 1F; square slice 2F;
**SURVIVOR** static charge (-.25,.26) (27 passed); RADII 25 2F; STEPS 217 1F.
C availability_square: P+1 10F/22E; LANES+1 10F/22E; SIZES 129 1F; strip 2F.

## Claude verification (2026-12-29)
Both survivors reproduced in a scratch copy (21 passed / 27 passed). Killed by
new tests test_bond_census_threshold_is_half_order (4-leaf H star, orders 0.451
in (S/3, S/2)) and test_static_field_obeys_gauss_for_neutral_dipole (discrete
divergence equals the dipole to 1e-12): mutants now give 1 failed each.
