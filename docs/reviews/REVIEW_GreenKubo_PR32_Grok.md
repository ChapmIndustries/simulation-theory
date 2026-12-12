# REVIEW: Green-Kubo, saturation and anisotropy (pull request 32), Grok

Saved by Claude from the chat https://grok.com/c/e0fdf08e-d553-478f-ac82-04eada16b450 on 2026-12-12, about
1:40 PM ET. Commit reviewed: edcf412. Grok cannot write to Drive or GitHub. Its text is condensed here; scores,
findings and verdict are as it gave them.

**Verdict: approve. Pull request 8.6 / 10. Scientific value dimension 8.4 / 10. No P0, no merge-blocking finding.**

What it ran: `experiments/fhp_boltzmann_dispersion.py` (with the collision map) in its own sandbox, from a clone at
the pinned commit. What it only read: both run notes, the ChatGPT review, the relevant parts of the Python scripts
and the C kernel. It was asked not to defer to ChatGPT's review.

## Checks it reports

- Reproduced nu_B(0) = 0.665123 at d = 1/4, and the k^2 coefficients, about -2.54 (class P) and +1.17 (class A).
- Reproduced the Boltzmann values at the wave numbers of the anisotropy test: 0.6466 (P, m = 6), 0.6319 (P, m = 8),
  0.6767 (A, m = 4), so D_B = +0.0375. "The linearised Boltzmann operator and the shear-eigenvalue selection are
  correct for this collision rule."
- Statistics: Student t over seeds and Welch differences are the right tools; the seed-block bootstrap is the right
  way to handle shared seeds in the exploratory fit.
- Preregistration discipline "strong and rare": predictions fixed before the data, the failure reported as
  DISAGREE, the older b = 0.0165 claim withdrawn, follow-up and controls registered before their data were read.
- Physics: nothing overstated in a way that changes the conclusions; the anisotropy is presented as confirmation
  of known structure, not a discovery.

## Findings

| ID | Finding | Response |
|---|---|---|
| P1-G-01 | The registered window (t = 32 to 128) was a slow kinetic transient, not an asymptotic 1/t tail; the registration's assumption that the Boltzmann transient is gone by t = 32 was false. The DISAGREE is informative, not a clean test of the asymptotic relation. | Agreed, and already stated in the note. The next registration of a tail must first show the window is asymptotic (lags to 4,096 or more) before fixing A. |
| P1-G-02 | SATURATION rules out the fixed forecasts on the table; it does not tightly bound a smaller logarithm. The notes say this and should keep saying it. | Kept. |
| P2-A-01 | The two direction classes are not at the same k; the caveat in the note should stay. | Kept. |
| P2-G-01 | Long-time stress correlations under PRF versus BLAKE2b tie bits are untested (same as ChatGPT P2-32-09). | Open; listed as next work. |

## Why not higher (its words, condensed)

Pull request: the ill-posed Green-Kubo window, and SATURATION being a comparison of forecasts, not a tight bound.
Scientific value: the main physical questions (size of any remaining tail, staggered-mode contribution) are still
open, and the anisotropy result is a confirmation of known structure.

## Effect on the scorecard

ChatGPT gave scientific value 9.2 in its second round, Grok 8.4. The scorecard takes the lower: **8.4**.
