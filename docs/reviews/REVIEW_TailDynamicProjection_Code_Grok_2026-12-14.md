# Grok's second attempt at the code for fhp-tail-dynamic-projection-v1: partly usable, not committed

Condensed and saved by Claude, 2026-12-14 8 AM ET run. Source chat: https://grok.com/c/bf1dcae4-cf85-40dd-9967-7057e5775470
Pinned commit e275323. Nothing here was registered and no registered seed was used.

**What Grok delivered.** A 7.5 kB program fhp_tail_dynamic_projection (for experiments/) (manifest, pilot, production), a test
file of four tests (4 passed in 0.77 s in its sandbox), a pilot on the namespace `sandbox-check`, and a registration
text. No hard-coded numbers this time, and the production step is honestly marked NOT DONE.

**Why it is not committed.**
1. Production is a stub (two print lines). The Bonferroni family and the zero band are not implemented.
2. The blindness test does not call the pilot: it centres two arrays inside the test and compares two strings. It
   proves that subtracting a mean removes a constant, not that the program cannot print a sign.
3. The pilot's numbers are not credible: var_M = 1.2e-14 and var_B = 3.3e-12 for amplitudes whose production
   uncertainty is about 0.1 to 0.3. The single-seed template it builds (direct product of the mode correlators)
   and the normalisation differ from `fhp_tail_fourpoint.estimate`; the forecast half-widths that follow from it
   (4.9e-10 for 40 core-hours) are meaningless, and Grok itself falls back on its earlier 0.13.
4. The manifest hashes "namespace:index" rather than the registered strings of the draft, and pilot and production
   seeds differ only by index offset.
5. L = 32 is not possible (the C kernel needs a width that is a multiple of 64); Grok used 64, which is right.

**What is usable.** The module layout; centring before formatting and deleting the raw arrays; the statement of
what a precision-limited run can conclude: with a half-width of 0.13 against a zero band of 0.10, a 40 core-hour
production can only return UNDECIDED, so it should not be run as a registered test. Grok's science score for the
design: 7.5 ("precision-limited at 40 core-hours").

**Decision (team, Chris may override).** The dynamic-projection experiment is parked until either Chris's PC can
give it about 384 core-hours or a cheaper estimator is found. Two attempts by Grok did not produce the code; if it
is taken up again Claude writes it on top of `fhp_tail_fourpoint.py`.
