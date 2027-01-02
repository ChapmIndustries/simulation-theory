# RM-36g | One channel, one attempt

Parent 19a6b1abb2ec19b3fd00ef0e27aa3567b7b36ae2c5d3eea57fe3fe549978c902.
Accounting pin 81c9426aa198c65fd3297d52af6de8228124c5fed6ea99b01f2c0f0ec4787d6b.
Freeze before any law-30 computation. H2 already screened with zero
separated events. Other controls can still be running. Apply the parent
priority rule before activating a candidate, with no tuning or retries.

Law 30, 0x434D001D, domain st-chem-v29. Use the law-25 evaluator and
unchanged bonds, masses, preparation and integration. Correct only the
selected triad. For N+NO (fallback on the previous RM-36f failure),
retain a triplet incident fraction 3/(4 Q_NO) from the existing law-22
NNO partition using zeldovich_surfaces.draw(NNO,T,seed+permanent_id)
for the approaching N. Persistent, no second draw or post hoc weight.
For each ordered X-N-O with X nitrogen, bound N oxygen-capable (mark
2 or 4), closed incident X adds the existing law-21 compact barrier
B(r_XN - 0.50 Å, r_NO, 6 eV). Open adds zero. Q32 lengths, Q40 energies
and slopes, both analytic radial impulses as in mixed._pulse, same
rounding and summation. Sum all qualifying paths. Reversible in either
direction. Peak 2.25 Å, support 2–2.50 Å, target taper 1.50–2 Å.
6 eV is law 25's spectator wall, not a physical saddle fit. Predict
about 0.196 of the prior isolated rate, with deviations possible from
multiple paths. The remaining immutable N-O marks are unchanged.
Expect reduced NO loss, possibly insufficient to close the source gap.

Only if N+NH instead shows clear excess, target X-N-H in place of
X-N-O. Ignore N-O marks for this term, gate all targets, move the
bound taper inward by 0.15 Å (rounded Q32), use a connected fraction
1/6 (doublet of 12, Loison) via law-22 NOO draw == 2 at independent
nonce (seed+permanent_id) xor 2^63. Same wall. If OH is clearly
deficient and higher priorities fail, freeze a separate OH design
before proceeding. No union of corrections.

Run one independent 4096-shot test of the selected channel. For N+NO,
use RM-36f corrected beam stream 5 at i = 1000000..1004095,
3.6 Å entrance and exit, same connected-target conditioning, same
staggered input, vacuum audit, 5000 fs bound and separation test.
Count N2 + O only. Compare to 3.5e-11 from Baulch Table 4.1 p. 786.
For NH use the parent protocol with stream 5 at i = 0..4095 in the
RM-36g address space. Require the 95% Wilson interval including the
all-unresolved upper to lie inside the inclusive threefold band for
a positive isolated check. Report the ratio and actual count. Run
all 12 mixed boxes regardless of that outcome. Preserve the parent's
primary panel gate. Chain pin is this supplement's SHA-256.

Check native and Python agreement for active, inactive and competing
motifs, integer ledger conservation, invertibility, zero effect on
unrelated isolated channels, and no alteration of historical outputs.
The spot checks and isolated validation do not replace the panel test.
