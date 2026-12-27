# TC | D4-symmetric coin control | Grok | REJECTED by Claude 2026-12-27

Chat: https://grok.com/c/17b8fb21-1112-4dbf-9626-b62b1ea6d350 (brief at 5f26b3f).

Not landed. Reasons (checked by reading the delivered code and output):
- Floating-point complex arrays, placeholder Yee step ("exact check placeholder"), no Gauss/continuity audit: fails the brief's exact-integer requirement.
- The "frequency" is an FFT peak of a uniform carrier: all three modes and the plasma-off control print the same 3.093260459, so the zero NE/SE split is trivial, not a measurement.
- Mutant file is a list of names with no executable checks; the one "failing output" is not produced by any delivered code.
- Grok self-scored WHOLE 6 and reported its own frequency gate FAIL.
The coin-artefact question is instead answered by ChatGPT DB (runs/2026-12-26_walk_light_chiral.md: E-N/W-S pairing gives direction-dependent frequencies; 152 mirror comparisons, re-run by Claude, stdout 3d5e7f13 matches) and Gemini TB.
