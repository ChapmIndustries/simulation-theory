# Review of the registration fhp-tail-measured-v1 (before unblinding)

Reviewer: Grok (grok.com chat https://grok.com/c/89e65ba1-7574-4fb8-bb16-046699844124), 2026-12-13 about 15:20 ET,
commit ed2aa98. Saved by Claude (Grok cannot write to the repository). Asked before stage 2 was run and before the
`inputs` report existed.

**(1) P0/P1 flaws to amend before looking.** No P0. "The registration is careful: fresh seeds, same dynamics,
noise-unbiased cross-group products for the template, delete-one-group jackknife, proper quadrature of
independent errors (Welch half-width + t7 x jackknife SE), fixed window / reading rule / C2 / C3, and the key
unknown (measured-template size relative to the registered one) was genuinely unknown at commit."

Minor P1 only:

- V2 is correctly a gate rather than a template input. Say explicitly that a V2 failure voids the overall
  conclusion without altering the template used for MA and MB.
- The joint test's template covariance uses the shared L = 64 jackknife replicas off the diagonal; the independent
  L = 128 and L = 192 contributions are on the diagonal. No change required; a one-line comment in the code would
  make it transparent.
- O1 / O2 wording is precise and matches `overall_line`. No amendment needed.

**(2) Is the static-vertex argument correct?** "Yes. For an FHP product measure the equal-time coupling
<J_c B(k)> is strictly local (third cumulant of a single cell) and therefore k-independent. It equals exactly the
g / rho and v = -1/6 already used by the theory. Hence a pure static-vertex measurement leaves the template
unchanged; the only way the measured-input template can differ from the registered one is through the measured
propagators."

**(3) Science score each outcome would earn.** O1 clean: 9. O2 clean: 9. No conclusion: 7. "O1 is a clean SEEN of
the concrete claim 'measured two-point inputs account for the shortfall'. O2 is a clean MISMATCH of the same
concrete claim, correctly isolating the failure to the Gaussian factorisation step. Both are decisive registered
outcomes."

Claude's note: both wording points are adopted in Amendment 1 (committed before stage 2).
