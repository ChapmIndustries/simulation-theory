# Newcomer test of documents v1.0.2, Gemini

Saved by Claude from the chat https://gemini.google.com/app/1bb4e724627e143e on 2026-12-13, 4:25 PM ET. This is the test ChatGPT proposed in its review of v1.0.2: a reader with no project history is given only the two documents and five questions, with no coaching. Gemini read the Drive copies of the white paper and roadmap at commit 5698c4b (it cannot read the repository). It was told to use only the two documents. Caveat: Gemini wrote two research notes for this project on 2026-12-11 and 12, so it is not a perfectly fresh reader; it had seen none of the code, results or later documents. Condensed by Claude; answers are shortened, scores and lists are complete.

## The five questions

| Question | Gemini's answer (shortened) | Correct? (checked by Claude against the documents) | How hard to find (Gemini) |
|---|---|---|---|
| 1. What has been built and tested? | A 2D hexagonal lattice gas inside a custom ledger, four implementations with identical block hashes and a shared file of 476 validation cases (JavaScript lacks the verify tool); a browser explorer with six lessons and a seventh in review; a CPU light-cone renderer with checkpoints and skin eviction; 1D integer electromagnetism experiments; a multi-process Proof of Simulation simulator on one machine; a quantum walk run on two IBM computers; a Schwinger circuit built but not run on hardware | Yes | Easy: "summarized clearly on the first page of both documents in status tables" |
| 2. Which predictions succeeded and which failed? | Succeeded: sound speed, baseline viscosity within the contract's tolerance, direction dependence of viscosity, staggered momenta (stress within 2%, 9-to-1 diffusion), the walk on two devices. Failed: the logarithmic growth rate of viscosity; the box-size dependence of the slow stress correlation, "roughly half to two-thirds of the prediction even after replacing theoretical inputs with measured ones (p = 0.003)"; a first cross-method viscosity check that failed before a re-run passed; the round-half-up rule in 1D electromagnetism | Yes | Some digging: outcomes are in the status table and section 9.5, the complete list needed sections 4.1, 4.2 and roadmap Phase 1 |
| 3. Proof of Simulation on independent machines? | No: simulators and three processes over local sockets on a single machine; nothing on two or more physically separate machines | Yes | Easy |
| 4. Quantum advantage? | No: 3 to 4 qubits, simulable instantly, a demonstration of distribution fidelity; noise models lose the six-site Schwinger signal near 100 two-qubit gates | Yes | Easy |
| 5. Next three research tasks? | (a) the four-point test of where the mode-coupling approximation fails, and the 5.9% viscosity excess; (b) energy-stable fixed-point electromagnetism and the 3D fluid rule; (c) Proof of Simulation on two real machines with one missed-commitment rule, and the two frozen quantum tests on hardware | Yes (a fair reading; the documents give no single ranked list) | Some digging: "there is no single top 3 list" |

Five of five answered correctly from the documents alone.

## Clarity for a newcomer (Gemini's scores, not rounded up)

- **White paper: 7.4.** "The idea in one page overview, the five standardized status words, the plain-language italic openers, the concrete worked example in section 4.1.1, and the candid Honesty section make the core concept and current state remarkably clear for a newcomer. It loses points because sections 4.1 to 4.3 and appendix B are heavily bogged down in specialist physics and cryptography jargon, inline pull-request citations, and unglossed terms that interrupt the reading flow."
- **Roadmap: 7.8.** Easier to navigate: every phase opens in plain words and the summary table separates done, left and waiting on. "It loses points mainly because later updates (v0.8 to v1.0.2) were grafted directly onto the original exit-test bullets in dense blocks of text, making several exit tests read like nested patch notes rather than clean milestones."
- **Hardest section:** white paper 4.1. "After a gentle introduction, section 4.1 suddenly plunges into dense statistical mechanics and hydrodynamic theory ... inside long, multi-clause paragraphs packed with pull-request numbers, run-note filenames, and statistical error bars."

## Terms Gemini could not follow without outside knowledge

Physics and mathematics: Navier-Stokes equations, Galilean invariance, Reynolds number, linearised Boltzmann operator, Green-Kubo sum, wavenumber, e-fold, connected four-point correlations, quadratic Gaussian mode-coupling approximation, staggered momenta, Courant number, checkerboard mode, Yee scheme, Cayley-type updates, Lorentz invariance, Planck length, perihelion precession, Gaussian integers, Dirac quantum cellular automaton, staggered fermions, Trotter layers, momentum readout, postselection bias, Bell's theorem, superdeterminism.

Computing and cryptography: CI, golden vectors, sanitizers, bit-packed kernel, memoised renderer, BLAKE2b and BLAKE3, counter-based draw, fixed-point integers, round-half-to-even, EVM and gas, devnet, ERC-20 and NFT, proof of authority, eclipse attack, cartel fraction, pairwise key, loopback interface.

Sentences it singled out: the registered stress-tail conclusion in 4.1; "the linearised Boltzmann operator gives a k² correction"; the Gaussian-integer sentences of 4.3; the gas arithmetic of section 8.

## What follows from it (Claude)

The status table and plain-words leads do their job: a reader with only the documents gets the present state right, including every "no". The remaining work is inside the sections, which is also what Grok's final review says: (1) rewrite white paper 4.1 so that each result is one plain sentence followed by its numbers, with theory terms either glossed or moved to an appendix; (2) rewrite the roadmap's exit-test bullets as clean milestones with a one-line status, and move the layered "since v0.8 / v1.0.1 / v1.0.2" detail under them; (3) gloss or remove the terms listed above; (4) add a ranked "next three research tasks" list, since both documents made the reader assemble one. None of this is done in v1.0.2.
