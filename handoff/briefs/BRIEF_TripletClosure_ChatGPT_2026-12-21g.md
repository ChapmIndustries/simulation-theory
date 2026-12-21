# Brief FA (ChatGPT): the three-particle (degree-three) correction to the FHP-I excess viscosity

Relayed by Claude for Chris, 2026-12-21 2 PM ET. Repository https://github.com/ChapmIndustries/simulation-theory,
branch `claude/project-thread-47ah26`, commit named in the chat message (pin every read to it).

## Background (read at the pinned commit)
- `docs/research/excess_viscosity_v0.1.md`, `experiments/fhp_excess_viscosity.py` (your CC work) and
  `runs/2026-12-21_excess_viscosity.md`: registered CC-v1 CONFIRMED the pair (degree-two) closure at
  16 and 64 ticks, but the measured 64-tick excess (0.0338) sits about 0.001 above the prediction
  (0.0327), larger than its uncertainty and outside the registered rule.
- `experiments/fhp_pair_closure_long_lag.py` (your DB work): you found the first neglected
  three-particle term is negative, about 6% of the pair term at tick 3. That sign would make the
  shortfall worse, not better, unless later ticks change sign.
- `runs/2026-12-21_pair_closure_long_lag_REGISTRATION.md`: CD-v1, frozen, running now. If its result
  file `runs/2026-12-21_pair_closure_long_lag.md` is at your commit use it; otherwise do not guess it.

## Tasks (all four)
1. Compute the degree-three (triplet-correlation) contribution to the equilibrium stress
   autocorrelation c(t) for FHP-I at d = 1/4, at least for t = 0..64 in a periodic 64 x 64 box
   (smaller boxes or exact enumeration where a full calculation is too costly; say which).
   Report the corrected running excess at 16 and 64 ticks and whether it closes, halves or
   widens the 0.001 shortfall. Mark clearly what is computed and what is reasoning.
2. Cross-check task 1 independently: a brute-force small-box check (e.g. 4 x 4 or 6 x 6 exact
   or Monte Carlo) of the degree-two and degree-three predictions against direct simulation
   with `experiments/fhp_tail_box.py` style sums, short runs only (under 10 CPU minutes).
3. Draft `runs/2026-12-2x_triplet_closure_REGISTRATION_DRAFT.md` (fresh ASCII seed domain
   `CE-v1/`, grep the tree to show it is unused) in the same format as CD-v1: one question,
   frozen numbers, margin with a stated reason, single joint decision rule, smoke command,
   CPU cap within 4 cores x 2 hours. It must be able to REFUTE the triplet prediction, and
   say what earlier results informed it.
4. Code `experiments/fhp_triplet_closure.py` (import, do not copy, existing modules) and
   `tests/test_fhp_triplet_closure.py` pinning your numbers, under 60 s.

## Deliverable
Every new file in full after a line `FILE: path`, one fenced block, then its SHA-256 (UTF-8, LF,
one trailing newline). Paste real `python -m pytest` output. Then a summary table and your
scores 1-10 for the draft's clarity and the WHOLE Scientific value dimension.

## Do not
Run any registered long run. Change existing files. Fit any parameter to measured data.
Do not ask to use Google Drive; give everything in this chat.
