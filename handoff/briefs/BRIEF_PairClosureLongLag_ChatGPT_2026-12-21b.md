# Brief DB (ChatGPT): from 64 ticks to the long-wave viscosity with the pair closure

Relayed by Claude for Chris, 2026-12-21. Repository https://github.com/ChapmIndustries/simulation-theory,
branch `claude/project-thread-pu0bi2`, commit named in the chat message (pin every read to it).

## Background (read these files at the pinned commit)
- `docs/research/excess_viscosity_v0.1.md` and `experiments/fhp_excess_viscosity.py` (your brief CC):
  degree-two (pair-correlation) propagation of the FHP-I vertex at d = 1/4 predicts the
  Green-Kubo running viscosity 0.683997 at 16 ticks and 0.697861 at 64 (Boltzmann 0.665123).
- `runs/2026-12-20_excess_viscosity_REGISTRATION.md`: frozen; the registered 512-seed run
  (CC-v1/) is executing in this run. Its result will be in `runs/2026-12-21_excess_viscosity.md`
  if it is in the tree at your commit; if not, do not wait for it and do not guess it.
- The long-wave (hydrodynamic) values: about 0.704 (5.9% above Boltzmann) from decaying shear
  waves (WHITEPAPER §4.1 and Appendix A), and the Green-Kubo sum flat near 0.700.
  The tail-box tests (`experiments/fhp_tail_box.py` docstring) found box dependence past lag 64.

## Tasks (all four)
1. Extend `prediction()` to lags up to 1024 for L = 64, 128, 256 (it already runs in a periodic
   L x L box). Report c2(t) - b(t), running sums at 64, 128, 256, 512, 1024 for each L, the
   tick where the pair correction stops changing the sum by more than 1e-6 per tick, and the
   L dependence. Does the pair closure's infinite-time sum approach 0.700, 0.704, or neither?
   Mark clearly which numbers are computed and which are reasoning.
2. Bound or estimate what the closure leaves out: the degree-three (triplet) contribution at
   short lags, at least its first tick of return and sign, by an explicit small calculation
   (enumeration in a small box is fine). Say honestly if no bound is possible.
3. Draft registration `runs/2026-12-2x_pair_closure_long_lag_REGISTRATION_DRAFT.md` for the next
   decisive test (fresh ASCII seed domain `CD-v1/`, check it is unused by grepping the tree),
   in the same format as the CC registration: one question, frozen numbers, margins with a
   stated reason, single joint decision rule, smoke command, CPU cap that fits 4 cores x 2 hours.
   Prefer a test that can REFUTE the closure at long lags, not one that can only confirm.
4. Code: `experiments/fhp_pair_closure_long_lag.py` (reuse fhp_excess_viscosity by import, no
   copies) and `tests/test_fhp_pair_closure_long_lag.py` (pins your numbers, runs in < 60 s).

## Deliverable
Every new file in full, each after a line `FILE: path`, one fenced block, then its SHA-256
(UTF-8, LF, one trailing newline). Then a short summary table, your scores 1-10 for the draft's
clarity and the WHOLE Scientific value dimension, and what would move it to 9.
Run the tests yourself (python -m pytest) and paste the real output.

## Do not
Run the registered long run. Change any existing file except adding links. Fit any parameter
to measured data. Do not ask to use Google Drive; give everything in this chat.
