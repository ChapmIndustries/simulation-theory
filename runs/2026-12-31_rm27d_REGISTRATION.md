# FA | RM-27d | Follow the occupied HOCO trajectories | 31 December 2026

Local SHA-256 freeze before replay or extension, no external timestamp.
Base 5d05fd0e60a4b13bc29466ef2ddae3d65ec04fec. No FA results seen.
Adopt RM-27c (2026-12-31_rm27c_REGISTRATION.md,
0a4ce3ee5e8de96bd98e7dfb04687aec12e533fff6d72c3e29be31a5b3347873)
including its RM-27 launch and observation rules, except as below.

**Prediction: joint FAIL.** The known 1000 K lower sample median
1120.77 fs already rules out a fully observed median at most 1000 fs.
I expect most delayed exits to be returns, all rates within a factor
of three, and a flatter slope that may pass. No fitting or new launches.

## Cohort and exact continuation

Recreate the unavailable raw stream by deterministic replay of all
52,000 original law-20 seeds. Require the RM-27c SHA-256
44c952fbf405f3d096b5f493d14f4a559eac558348664896f0f24baa4ad08557.
Original rows contain endpoint digests, not restorable coordinates.
Reconstruct and save exact end states with all observer history.
Require each selected row, including start and end roots, to match
the pinned replay before extension. Keep law 20 HOCO_PATH, its
integer update, clock, constants, locality, hysteresis and 0.1 eV
launch-relative guard fixed. No reset of time, staggered momenta,
links, occupancy counters, first spell, retention or maximum drift.
Process each sample once. Check exact momentum, endpoint potential
and energy change against the original Q40 drift bound (+12 units).
Any numerical failure invalidates the affected campaign. Deterministic
restart from verified checkpoints and equivalent implementation fixes
are allowed. Compare split and uninterrupted evolution on controls.

Extend every status 2 with running > 0 at the 1200 fs post-contact
deadline, by T = 1000, 1500, 2000 K respectively 224, 98, 30. Include
the re-entry. Other timeouts (23, 7, 1) remain zero in N. Follow until
the original retained H + CO2 (forward, status 1) or outgoing CO + OH
(back, 0) rule fires. First OFF alone is not a branching event.
Use floor(horizon_fs / DT) fine ticks after original contact, including
the last observation, with physical outcomes taking precedence over
timeout. Start at 20 ps, more than 16 times the old deadline and many
times the cited picosecond-scale crossed-beam averages. Different
ensembles and possible long tails make this a checkpoint, not a
guarantee. Continue **all** remaining cases to 100, 500, 2000 then
5000 ps as needed. Stop early only at full resolution. Aim for at
least 95% physical resolution per T and pooled, and zero first-spell
censors. If resources or the cap bind, label the result incomplete,
show last common completed checkpoint and residuals, never impute an
exit or delete a seed. Report per-stage counts and CPU cost.

## Decision and diagnostics

Use final available complete stage. Tabulate forward, return and
unresolved counts relative to each selected cohort. For the full N
(24000, 16000, 12000), report p = (old hits + delayed forward)/N
and k = p times RM-27c flux times its electronic factor once, with
95% Wilson intervals for p scaled identically for k. Quote the
all-remaining-timeouts-as-hits sensitivity separately. Use the same
Joshi–Wang +139/T binary reference, no ZPE or other postselection.

Compute first-spell Kaplan–Meier over every original ever-HOCO launch
(410, 276, 226), including the original completed first of the
re-entry unchanged. Update only the 223, 98, 30 open first spells.
First OFF ends a spell, censor at last ON, exits before tied censors,
first survival <= 1/2, exact-rational product. Report remaining
censors and check the uncensored lower median by sorted durations.

Use the actual RM-27c ea_gate unchanged. PASS iff all three point
ratios k/k_ref in [1/3,3], |S/S_ref - 1| <= 0.50 with endpoint
S = ln(k2000/k1000)/(1/2000 - 1/1000), and all three first-spell
medians in [100,1000] fs. Undefined fails. The brief's 1000–1500 K
secant is an additional diagnostic only. Report sampling uncertainty
separately from censoring. Compare classical stationary points to EG
with energy conventions identified. Only propose promotion if all
gates and follow-up requirements pass.
