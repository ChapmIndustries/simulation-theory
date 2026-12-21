# Brief CH (Grok): excess-viscosity registration review, independent recomputation, mutation tests

Repo https://github.com/ChapmIndustries/simulation-theory at the commit named in the chat message (branch claude/project-thread-dcys2j, PR 92). Clone it; run things yourself.

Files (ChatGPT, brief CC; SHA-256s verified by Claude): `docs/research/excess_viscosity_v0.1.md`, `experiments/fhp_excess_viscosity.py`, `tests/test_fhp_excess_viscosity.py`, `runs/2026-12-20_excess_viscosity_REGISTRATION_DRAFT.md`. Claim: keeping two-particle (pair) correlations in FHP-I at density 1/4 predicts the Green-Kubo viscosity sum 0.683997 at 16 ticks and 0.697861 at 64 ticks (measured 0.6844 and 0.6995), i.e. about 84% of the 5.9% excess over Boltzmann, with no fitted parameters.

Steps:
1. Independent recomputation: write your own short code (do NOT import `prediction()` or `vertex()`) for the degree-one plus degree-two propagation described in the research note, and report c(t) for t = 0..64 and E_16, E_64 next to the repo's. Agreement to 1e-12 or an explained difference.
2. Physics check: is the truncation (dropping triplet and higher correlations, the `out[0,0] = 0` reset, both orders of each pair stored) stated honestly and implemented as stated? Is the 10% tolerance and the CONFIRM / REFUTE / INCONCLUSIVE rule (`decide`) sensible given 512 seeds x 2,000,000 ticks? Is the gate (first three lags within 0.001 of Boltzmann) a fair sanity check?
3. Registration vs code: every sentence that two honest implementers could read differently, with an exact rewrite. Check seed domain `CC-v1/` is disjoint from all others in the repo and that smoke seeds are disjoint from registered ones.
4. Mutation tests: >= 5 named mutants in a new `tests/test_fhp_excess_viscosity_grok.py`, each loaded from a source copy, each killed, and each killer passing on an UNCHANGED copy loaded the same way. No no-op mutants (show each mutant changes the source), and nothing whose kill depends on uninitialised memory (`np.empty`).
5. Run `--smoke` and the tests. Do NOT run `--registered`.

Deliver: the test file as `FILE: path` then one fenced block with SHA-256; your recomputed c(t) table; findings P0/P1/P2; verdict FREEZE AS IS / FREEZE WITH THESE EDITS / DO NOT FREEZE; scores 1-10 for derivation soundness, code-to-registration match, test strength, and WHOLE Scientific value (current project score 7.5), one line of evidence each. You cannot write to Drive or GitHub; give everything in the chat. Relayed by Claude for Chris.
