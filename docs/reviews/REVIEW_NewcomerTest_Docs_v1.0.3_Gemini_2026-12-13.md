# Newcomer test of the white paper and roadmap v1.0.3 (Gemini, 2026-12-13)

Saved by Claude. Gemini read the Drive copies `SPEC_WhitePaper_v1.0.3_Claude_2026-12-13` and
`SPEC_Roadmap_v1.0.3_Claude_2026-12-13` (repository commit 8c957f8) in a new chat, between 4:30 and 4:35 PM ET,
with the instruction to use only the two documents. Chat: https://gemini.google.com/app/ce4bc6ce553aedc5

This is the second newcomer test. The first, on v1.0.2, is
`docs/reviews/REVIEW_NewcomerTest_Docs_v1.0.2_Gemini_2026-12-13.md` (5 of 5 right, clarity 7.4 / 7.8).

## Result in one table

| | v1.0.2 | v1.0.3 |
|---|---|---|
| Questions answered correctly from the documents alone | 5 of 5 | 5 of 5 |
| How hard to find | mixed | all five "easy" |
| Newcomer clarity, white paper | 7.4 | 7.8 |
| Newcomer clarity, roadmap | 7.8 | 8.1 |

Claude checked the five answers against the documents: all five are correct. What v1.0.4 did with
the asks is listed at the end.

## Gemini's reply (verbatim)

I was able to read both Google Docs directly from your Drive, though I cannot write a new file back to Drive without an explicit request to create one, so I am providing the full newcomer review directly here in chat.

**1. What has actually been built and tested so far?**

So far, the project has built and tested a deterministic 2D hexagonal lattice-gas simulation running on a ledger, with four separate implementations (Python, C, JavaScript, and Go) that produce identical block hashes on golden test vectors and on four 5,136-block forced channel-flow chains (plus a 476-case validation suite passed by Python, C, and Go). It has also built a CPU-based lazy light-cone rendering engine in NumPy with checkpointing and "skin eviction" (which keeps memory growth quadratic rather than cubic), a 1D integer electromagnetism script testing rounding rules, an educational single-file browser explorer with six interactive lessons, and a quantum-walk contract that passed registered distribution tests on two real IBM quantum processors (IBM Fez and IBM Kingston). Meanwhile, the Proof of Simulation audit/incentive protocol has been tested in simulators and across three separate OS processes on a single machine, and two further quantum test rules are written and frozen awaiting hardware runs.

Where found: White Paper Section 1 ("Where it stands"), Section 4.1, Section 4.3, Section 5, Section 7.3, Section 8, and Section 9.5; Roadmap Summary Table and Phases 1, 2, 3, 5, and 6.

Difficulty to find: Easy (summarized right up front in the "Where it stands" table in White Paper Section 1 and the Roadmap's opening Summary Table).

**2. Which physical predictions succeeded and which failed?**

In the 2D lattice-gas fluid tests, several predictions succeeded: sound speed matched the theoretical 0.7071 value (0.7078 ± 0.0013) with minimal direction spread (0.25%), viscosity's dependence on wave direction matched kinetic theory (+0.040 ± 0.005 vs. +0.0375 predicted), two independent methods of measuring viscosity (decaying shear waves and forced channel flow) agreed after a registered re-run, the grid's three unphysical "staggered momenta" carried stress and diffused 9-to-1 across vs. along their axes just as predicted, and a slow stress memory correlation was detected at the expected size in a 128 × 128 box (1.14 ± 0.24 of predicted). Conversely, two major fluid predictions failed: the prediction that viscosity grows logarithmically with wavelength at a specific Green-Kubo rate failed (0.0123 ± 0.0037 measured vs. 0.0072 ± 0.0025 predicted, before levelling off at 0.704, an unexplained ~5.9% excess above Boltzmann theory), and the mode-coupling prediction for how the slow stress correlation scales with box size failed twice (0.71 ± 0.29 and 0.57 ± 0.38 of the predicted box difference, and 0.64 ± 0.27 and 0.51 ± 0.36 when rebuilt from measured propagators). Additionally, an earlier channel-flow batch and a tie-bit randomness comparison failed on first runs before passing on larger registered replications.

Where found: White Paper Section 4.1 ("What we measured, in plain terms" table) and Section 9.5 (Q1); Roadmap Phase 1 (Exit tests 3, 4, 6, and "Left").

Difficulty to find: Easy (the new plain-language Q&A table in White Paper Section 4.1 lays out every pass and registered failure clearly).

**3. Has distributed Proof of Simulation been demonstrated on independent machines?**

No. All Proof of Simulation experiments, including spot audits, duplicate region checks, rollback repairs, bonded/signing data sources, sparse-region split audits, and full economic cost accounting, have only been run in software simulators or between three separate operating-system processes communicating over sockets (loopback) on a single computer using assumed token prices. Running the protocol across at least two physically separate, independent machines with bonded stake-weighted assignment remains an unstarted exit test.

Where found: White Paper Section 1 ("Where it stands" table), Section 2, Section 6.2 ("What has been measured"), Section 9.5 (Q3), and Section 11 (Question 2); Roadmap Summary Table and Phase 3 (Exit test 8).

Difficulty to find: Easy (explicitly flagged as "simulation only" in Section 1, Section 6.2, and the Roadmap Summary Table).

**4. Has the project demonstrated quantum advantage?**

No. The only quantum hardware runs completed so far are 1D quantum walks on 3 to 4 qubits (up to 123 two-qubit gates on IBM Fez and IBM Kingston), which a standard laptop can simulate classically in an instant. While those runs passed registered distribution tests, the white paper notes that classical computers only hit an exponential scaling wall past roughly 30 interacting qubits, whereas current noisy hardware loses the signal around 100 two-qubit gates (or about six sites in the Schwinger model). Thus, the current boundary is set by hardware noise far below the threshold of quantum advantage.

Where found: White Paper Section 4.3 ("Honest limit" and "Built and run"), Section 6.3, Section 9.3, and Section 9.5 (Q4); Roadmap Phase 5.

Difficulty to find: Easy (stated directly in White Paper Section 4.3 and Section 9.5 Q4).

**5. What are the next three important unresolved research tasks?**

In order of priority, the next three unresolved research tasks are: (1) running a registered four-point correlation test (using cloud compute and a C kernel) to determine which step of the mode-coupling theory causes the shortfall in the fluid's slow stress memory across different box sizes; (2) testing Proof of Simulation across at least two physically separate machines (such as Chris's PC and a cloud container) with an agreed rule for missed commitments; and (3) running the two already-frozen quantum tests, the four-site Schwinger model and the phase-sensitive quantum walk, on real IBM quantum hardware once Chris approves the jobs.

Where found: White Paper Section 11 ("The next three research questions, in order"); Roadmap ("The next three research questions, in order").

Difficulty to find: Easy (listed as a dedicated numbered subsection in both documents).

**Unclear terms or sentences in the main text (not appendices)**

Even with the expanded glossary, a newcomer without a background in computational physics, quantum computing, or blockchain engineering would struggle with several undefined terms and dense passages in the main text:

Physics and maths terms:

- "quadratic, Gaussian mode-coupling approximation" and "Boltzmann two-point propagators" (Section 4.1 and 9.5 Q1): the glossary defines "mode coupling" and "propagator" broadly, but not what makes the approximation "quadratic" or "Gaussian", nor what "Boltzmann" vs. "measured" propagators mean in context.
- "linearised Boltzmann operator gives a k² correction" (Roadmap Phase 1): undefined in the glossary or main text.
- "Courant number" and "checkerboard (shortest-wavelength) mode" (Section 4.2 and Roadmap Phase 4): used repeatedly to explain why the 1D electromagnetism test drifts or hits a stability limit, with no plain explanation of what a Courant number is.
- "cayley-type updates", "TE mode", "divergence constraints", and "orbit drift from retardation" (Section 4.2): dropped in without explanation.
- "Gaussian integers over a power of √2", "staggered fermions", "nearest-neighbour Trotter layers", and "Fourier-transformed and read out as momentum, where a state with no coherence between positions gives exactly zero interference contrast" (Section 4.3 and Section 11): heavy quantum-computing and lattice-gauge jargon not explained in the main text.
- "inverse Fourier transform of the square root of the power spectrum" (Section 7.2): undefined mathematical procedure.
- "finite-sample inequalities" (Section 4.3): unexplained statistical term.

Blockchain and cryptography terms:

- "tie-bit hashes" / "tie bits" (Section 8 and Roadmap Phase 3): mentioned in Section 4.1 as "random tie-breaking", but Section 8 suddenly prices audit overhead in "tie-bit hashes" and mentions a PROPOSAL_TieBitPRF_v0.1 without explaining how tie bits are hashed or why each audited cell needs six sources' tie bits.
- "counter-based draw keyed to the seed" (Section 4.1): unexplained cryptographic/PRNG phrase.
- "SSTORE" / "storage slot" and "EVM" (Section 8): "storage slot" isn't in the glossary, making the Ethereum gas calculation opaque to non-Ethereum readers.
- "tagged frames under a pairwise key" and "court clock" (Section 9.5 Q3 and Roadmap Phase 3): networking/protocol terms from PR 52 that appear in the main text without context.

**Single hardest section to read and why**

White Paper Section 4.2 ("Level 2: fields (light and gravity)") is the single hardest section to read. Unlike Section 4.1, which now opens with a clean, plain-English Q&A table, Section 4.2 plunges immediately into dense numerical-analysis and electromagnetism jargon (Yee scheme, integer leapfrog update, Courant number, checkerboard mode, round-half-to-even, 2D TE mode, signed permutations, Cayley-type updates, scalar potential φ, ∇²φ = 4πGρ, retardation) in two unbroken, tightly packed walls of text, while simultaneously juggling past 1D experiments, future 2D/3D plans, and abstract linear-algebra proofs about orthogonal integer matrices.

**Newcomer clarity scores (1 to 10, not rounded up)**

White Paper clarity score: 7.8 / 10. How to raise it most: Break Section 4.2 and Section 4.3 into structured summaries with plain-English takeaways (matching the Q&A table format of Section 4.1) and define core recurring terms like Courant number, tie-bit hashes, and Gaussian integers where they first appear.

Roadmap clarity score: 8.1 / 10. How to raise it most: Move the dense, PR-by-PR chronological status histories inside each phase's exit-test bullets (especially Phase 1's "Left" paragraph and Phase 3's Exit Tests 7 and 8) into the Appendix so the main roadmap reads strictly as clean current milestones and remaining tasks.

## What v1.0.4 did with this (Claude)

- White paper 4.2 and 4.3 now open with a plain summary and a results table in the form of 4.1; the
  original technical text is unchanged in Appendix D.
- White paper 3.1, 3.5 and the 6.2 design list are shortened the same way.
- Roadmap: the Phase 1 stress-tail history and the Phase 3 "since version" histories moved to the
  appendix; the exit tests keep one line of status each.
- Terms: see the "Changes in v1.0.4" list in each document for which were defined and which were
  moved out of the main text.
