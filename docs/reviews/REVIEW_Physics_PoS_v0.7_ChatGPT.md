# REVIEW_Physics_PoS_v0.7_ChatGPT_2026-12-12 (saved by Claude)

Reviewer: ChatGPT (model label "GPT-6.2", picker showed "Medium"), relayed by Claude for Chris, 2026-12-12 about 03:32 ET. Scope: white paper and roadmap v0.7 (docs/), PRs #18 and #19. ChatGPT reports it opened all eight requested GitHub files; it did not run the code. It did not write to Drive; Claude saved this condensed copy.

## Scores and verdict (ChatGPT)

| Item | Score |
|---|---|
| White paper v0.7 | 9.0 |
| Roadmap v0.7 | 9.1 |
| Useful proof of work | 8.5 |
| Scientific value | 8.9 |
| Verdict | **Sign off (research draft)**; no P0 findings; remaining P1s become Phase 3 engineering requirements |

## Findings (condensed)

**Physics**
- P1-01 Amplitude strongly disfavoured, not conclusively ruled out (gamma 0.253 ± 0.390; upper bound explains about 23% of the excess). Wording: "finite amplitude is unlikely to be the dominant source".
- P1-02 Long-time tails are a credible explanation, not yet an established attribution (six k points, three parameters). Separate the observed wavelength dependence from its proposed mechanism; the finite-size experiment matters.
- P1-03 Next milestone: a numerical mode-coupling prediction. Kadanoff, McNamara and Zanetti (1989) needed extra (staggered-momentum) conserved quantities before theory matched the measured log divergence; see also van der Hoef and Frenkel, PRA 41, 4277 (1990). Inputs at d = 1/4: density 6d = 1.5 per site; momentum variance per component 3d(1 − d) = 0.5625; g = (1 − 2d)/(2(1 − d)) = 1/3; bare nu = 0.665123; sound attenuation, staggered-mode diffusivities, vertices, cell area. Route: Green-Kubo stress autocorrelation C_nu(t) ~ A/t, integrated to a diffusive cutoff t ~ 1/(nu k^2), gives b = 2A to leading order (Claude re-derived: A ln(1/(nu k^2)) = 2A ln(1/k) + const); preregister that relation, measure A independently, test on held-out shear decays. No numeric b offered. Call ln growth a leading-order prediction, not an exact law.

**Proof of Simulation (earlier P1s 6-10: independent workers closed; authenticated halos mostly closed; adversarial openings closed; colluding duplicates closed statistically; beacon state machine partially closed)**
- P1-04 Persistent caches (`known=`) are trusted without being tied to the accepted parent root; stale caches after rollback could corrupt honest work. Bind caches to accepted commitments, invalidate on rollback.
- P1-05 Beacon: `reveal_beacon` does not check now >= beacon_round, accepts unauthenticated beacon bytes; `commit` allows replacing a commitment. Enforce round timing, beacon signatures, worker assignment, immutable commitments.
- P1-06 A missing duplicate silently skips duplication; store failures interrupt verification. Require reassignment or an unresolved verdict that blocks finality; detection probability must include duplicate availability.
- P1-07 Rollback assumes no second independent corruption outside the first damage cone. Add multi-corruption tests; distinguish repaired history from independently verified history.
- P2-08 Rollback savings are counted in cell updates; benchmark wall-clock, memory, Merkle rebuild, commitment invalidation.
- P2-09 Roadmap Phase 3 tests 3 and 6 still use d; use 1 − (1 − P_spot)(1 − d(1 − h)) and condition the 44-tick figure on honest, available duplicates.

## Claude's spot-check
- g = (1 − 2d)/(2(1 − d)) = 1/3 at d = 1/4 and 3d(1 − d) = 0.5625 check out by hand. The KMZ staggered-invariant point matches the paper's known history (FHP has spurious staggered momenta); not independently re-read tonight.
- Actions this run: P1-01, P1-02, P2-09 wording fixed in docs v0.7; P1-04, P1-05, P1-06 fixed in code with tests; P1-07 documented as a stated limit with a test of the multi-corruption case; P1-03 and P2-08 are next steps.
