# REVIEW: PR #34 Schwinger contract, circuit and draft pass rule (Grok, 2026-12-12, saved by Claude)

Relayed by Claude for Chris through grok.com (chat https://grok.com/c/46837798-7814-401c-91e9-071c50e2ee9b). Grok read the files at commit ced5246 and cannot write to Drive. Summary of its answer; verdicts and severities are Grok's.

**What Grok ran itself** (pure-Python contract only, in its sandbox): worked examples for vacuum, particles, links and charge; 2-site 1-tick density equal to (720/1681)²; 4-site tick-1 density equal to the golden fraction; unitarity (weight = den²) and charge sector kept through 10 steps, also from non-vacuum starts; exact reversibility; final-diagonal drop leaves distributions identical; first tick identical to the field-free model; diagonal coefficients reproduce the phase polynomial. It did not run the circuit or record tests (they need qiskit or the package).

## Round 1 (commit ced5246)

1. **Physics, P2 (no defect).** A correct open-boundary staggered-fermion Schwinger model with the gauge field removed by Gauss's law; signs and charge convention match the usual Kogut-Susskind form. Calling m/w = 1/2, J/w = 1 the parameters of Martinez et al. is fair.
2. **Exactness, P2 (no defect).** All gates rational; the common-denominator bookkeeping in `_hop` and `_diagonal` is correct; dropping the final diagonal is valid.
3. **Draft pass rule, P1.** Sound for a draft; charge postselection acceptable as the only mitigation; the field-free null is the natural one and not too easy for the stated purpose. Before freezing: tighten the quantile or use an exact bound so that the per-test false-pass rate matches its label; consider a harder secondary null (J/2) as an optional diagnostic; freeze only after the contract owner (ChatGPT) and a citation check sign off, and publish the false-pass measurement with the rule.
4. **Verifier, P2 (no defect found).** No way found to make `verify()` accept altered records short of fabricating counts wholesale; correctly refuses hardware data under a draft.
5. **Engineering, P2.** "No material overstatement."

**Scores: this pull request 8.5; Quantum integration 8.5 (unchanged).** "A 9 requires a frozen pre-registration, a real hardware run on IBM (or equivalent), and publication of the raw counts + verified records whatever the outcome."

## Claude's spot-checks and response

- Martinez et al. checked against the paper (arXiv:1605.04570) by Claude: same spin Hamiltonian with sites numbered from 1, four qubits, "electric field energy J = w and particle mass m = 0.5w". Grok's wording ("commonly set so J/w = 1") was vaguer than the source; the contract now quotes the paper.
- P1 answered: the looseness had a simple cause. The k-th smallest of B resamples is exceeded with probability (B + 1 − k)/(B + 1), so the 999th of 1000 is a 99.8% bound, which is the 0.21% that was measured. The draft rule now takes the largest of 1000 resamples (expected 1/1001); the false-pass rates were re-measured (run note section 3).
- The J/2 null was added as a diagnostic printed by the dry run, outside the rule.
- Still open before freezing: ChatGPT's review as contract owner.

## Round 2 (commit 0594da4): pull request 9.0, Quantum integration 8.5 (unchanged)

- **Order-statistic fix:** "The explanation is correct." The re-measurement (0.117% pooled, 0.25% worst cell) is "consistent with that expectation plus ordinary binomial scatter". **"Largest-of-1000 is acceptable for freezing."** An exact (Clopper-Pearson-style) bound would be slightly more conservative "but it is not required"; publish the measured rates with the frozen rule.
- **Saved review:** "It accurately reflects what I wrote."
- **Remaining findings:** "None material."
- **Scores:** this pull request 9/10, "ready for freezing once the contract owner (ChatGPT) signs off". Quantum integration 8.5/10, unchanged: nothing short of a real hardware run (frozen pre-registration, raw counts from an IBM or equivalent device, verified records published whatever the outcome) moves it to 9; more classical simulation, diagnostics or snapshot dry runs do not.

Grok read the changed files in round 2 and ran nothing new.
