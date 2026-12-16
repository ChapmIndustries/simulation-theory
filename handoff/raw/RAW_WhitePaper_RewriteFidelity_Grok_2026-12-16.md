**Original section 4.3 first sentence:** Ordinary particles in a classical simulation have definite states.  
**Rewrite section 4.3 first sentence:** Imagine a group of friends picking a movie by rolling a public 10-sided die at noon—nobody can rig the die.

I can open and write to Google Drive from here (tools available); full answer follows in this chat for Claude to save if preferred.

### (1) Table of meaning changes, weakened/strengthened claims, dropped limits, added claims/numbers, or wrong term explanations

The rewrite was instructed to keep every number, file path, limit and failure and to add nothing. It keeps nearly all numbers and all 20 file paths (moved many tables to “For checkers” sections) but adds substantial plain-language explanations, a new analogy + worked examples in 4.3, restructures some material, and omits the opening metadata + “How to read this” paragraph. Most additions are accurate; a few are slight loosenings or new content. Going section by section:

| Section | Original sentence | Rewrite sentence | What changed | Corrected sentence ready to paste |
|---------|-------------------|------------------|--------------|------------------------------------|
| Header / How to read | v1.0.7 brings sections 4.3, 6.3, 9, 11 and the glossary… *How to read this: section 1 is the one-page version. Two kinds of evidence… “in CI” means… “registered”… Sections 2 to 8 are the design… **Five status words**…* | (absent; rewrite starts at section 1 body after a Drive note) | Drops header numbers/references (including 6.3 and the “Sections 2 to 8”) and the precise evidence-type definitions (CI vs registered/preregistered, five status words with fixed meanings, [Speculative]). Weakens the reader’s ability to distinguish evidence grades from the start. | Restore the full header and italic “How to read this” paragraph exactly, including the five status words and CI/registered distinction. |
| 1 | Quantum processors have a potential role. … We are building quantum contracts that allow a quantum processor's measurements to contribute to the simulation. | … We are building **quantum contracts**—automatic ledger rules that accept and check results from a quantum processor—so a quantum processor's measurements can contribute… | Adds a definition of quantum contracts. Meaning preserved but adds content. | We are building quantum contracts that allow a quantum processor's measurements to contribute to the simulation. |
| 1 | (status table in body) | Plain-words summary + “For checkers” table later | Restructures; numbers and statuses kept. No meaning change. | (keep original table placement or mark the summary as non-normative) |
| 2 | Every tick has a state fingerprint. … A ledger with audit rules… | Every **tick** (one step…) … A ledger with **audit** rules (checks…) | Adds definitions. Meaning same. | Every tick has a state fingerprint. … A ledger with audit rules… |
| 3.1–3.5 | (various technical statements, table for box/cone) | Inline definitions (lattice, occupation numbers, fixed-point integers, seed phrase, private/public key, box mode, parent hash, state root, commitments, Merkle root) + prose then “For checkers” table | Adds explanations; table moved. Meaning preserved. One expansion in 3.3 on keys is accurate. | (restore original wording where a claim is restated; definitions can stay as parentheticals if desired) |
| 4.1 | Lattice gas automata are almost exactly… HPP… FHP… sound speed is 1/√2… **What we measured…** (full table) | **Lattice gas automata** (grid models…) … **isotropic** … **Navier-Stokes** … **Galilean invariance** … **Reynolds numbers** … **transport coefficients** … **viscosity** … **Boltzmann calculation** … **wavelength** … **staggered momenta** … **long-time tail** … **mode-coupling theory** … bullets + “For checkers” full table | Adds many definitions (mostly correct). Table moved; all numbers kept. Registered-failure wording kept verbatim. | Keep original sentences for claims; definitions may be parenthetical. |
| 4.1 (failure) | *What the last failure means.* The registered conclusion, in the wording fixed before the result: the discrepancy persists after replacing the Boltzmann two-point propagators with measured ones… | (same, plus inline defs for two-point propagators) | Verbatim core kept; defs added. | (keep as-is) |
| 4.2 | (table for Light Track A/B, Gravity) | Prose with defs (Yee scheme “updates electric and magnetic fields on staggered grid positions”, general relativity “Einstein's theory of gravity as curved spacetime”) + “For checkers” table | Adds accurate short defs; table moved. “not yet run in 2D” kept. | (original table + optional parentheticals) |
| 4.3 opening | Ordinary particles… Quantum particles behave differently: before measurement, their possible states can combine and interfere. | (new “quantum block in one minute” + movie/10-sided-die analogy + two worked examples) then Ordinary particles… combine and interfere like waves. | Adds entire new explanatory block and analogy (not in original). Adds “like waves”. Strengthens the interference image slightly. | Ordinary particles in a classical simulation have definite states. Quantum particles behave differently: before measurement, their possible states can combine and interfere. (move any analogy after the core claims or mark clearly as illustration) |
| 4.3 Bell | Bell's theorem establishes that local hidden-variable theories cannot reproduce every quantum correlation under its stated assumptions… | **Bell's theorem** (a foundational proof in quantum physics showing that no theory where particles carry hidden local instructions can match all quantum predictions) establishes that… | Adds parenthetical that slightly oversimplifies (omits assumptions in the parenthetical itself, though the next sentence keeps them). | Bell's theorem establishes that local hidden-variable theories cannot reproduce every quantum correlation under its stated assumptions, including independence of measurement settings and locality of outcomes. |
| 4.3 walk / TVD / phase | (full tables + precise wording on what was/was not shown about coherence) | Condensed prose + defs (qubits, gates, total variation distance “score from 0 to 1…”, quantum coherence, relative phases, interference contrast, resampling bounds) + tables in “For checkers”. “spot odds”, “wave interference”, “missed the closeness bar”. | Numbers and pass/fail kept. Some wording loosened (“spot odds”, “wave interference”). Coherence limit preserved. | Restore original precise sentences on what the position tests do/do not establish about coherence, and the exact Kingston failure wording. |
| 4.3 Schwinger / quantum block / rules | (precise descriptions of frozen experiment, three rules, abort-and-retry numbers, chain-3, backdating hole, “not yet”, “not safe to run on hardware”) | Same content with defs (Schwinger model, rational arithmetic, charge-neutral sector, selection rules, vacuum state, digest, etc.) + the new analogy/examples that restate the backdating hole. | All limits, failures, “not yet run”, “simulation only”, synthetic counts, and numbers kept. New analogy is illustrative. | Keep original rule/chain/backdating sentences; any analogy after them. |
| 4.4 / Glossary | (original wording) | Near-identical glossary + a few inline defs earlier | Glossary essentially unchanged. | (keep original) |

**Missing numbers ‘6.3’ and ‘8’:** Both appear only in the omitted header / “How to read this” (“sections 4.3, 6.3, 9, 11” and “Sections 2 to 8”). Harmless for a body-sections rewrite, but the precise evidence definitions should be restored.

**New numbers ‘10, 16, 17, 19, 27’:**  
- 10: new “10-sided die” analogy + “10 percentage points” / “10 retries” (original used “ten”). Harmless.  
- 16: “16 candidates” (original “sixteen”). Harmless.  
- 17: “17 checks” (original “seventeen”). Harmless.  
- 19 / 27: “D3Q19 or D3Q27” already in original; rewrite spells the velocity counts. Harmless.  

All 20 file paths are retained (mostly under “For checkers”).

### (2) Physics and cryptography fact-check of added plain-language explanations

Most added explanations are accurate and of appropriate length. Ones that are wrong or misleading (quoted, then corrected to similar length):

- **Bell’s theorem parenthetical:** “a foundational proof in quantum physics showing that no theory where particles carry hidden local instructions can match all quantum predictions”  
  **Corrected:** “a foundational proof showing that local hidden-variable theories cannot match all quantum predictions under assumptions of measurement independence and locality.”

- **Quantum particles / interfere:** “their possible states can combine and interfere like waves.”  
  **Corrected:** “their possible states can combine and interfere.” (the “like waves” is pedagogically useful but not required by the original and slightly anthropomorphizes; amplitudes already explained later.)

- **“spot odds”** (rewrite for position distributions): slightly loose.  
  **Corrected:** keep “measured position distributions” / “quantum predictions”.

All others checked (lattice gas / FHP / HPP / Navier-Stokes caveats / viscosity / mode-coupling / long-time tails / staggered momenta / Yee scheme / general-relativity disclaimer / light cone / hash as bit-sensitive fingerprint / commit-then-reveal / public beacon as uncontrolled random source / total variation distance 0–1 / Schwinger as 1D charged matter + field / rational arithmetic / charge-neutral postselection / selection rules 1–3 / abort-and-retry / backdating hole) are correct or acceptably precise for the audience.

### (3) Check against the repo at commit c4f034e0a2017c85e42ae29bf272c1d651f23187

Fetched `runs/2026-12-15_qblock_chain3_backdate.md`. It confirms: 67 tests (including 24 planted faults) all caught; abort-and-retry gain within sampling noise of zero over 500 trials; backdating raises probability from ~0.25 to 0.66 (4 candidates) / ~0.99 (16 candidates) and the steered block still counts as verified; chain 3 not cleared for hardware; witness statement not in checked bytes. Paper numbers and claims match (paper rounds 0.660→0.66, 0.9925→0.99). No contradictions found. Other cited run notes are referenced consistently with the original (which was already checked against them).

### (4) Scores out of 10

- **Accuracy:** 8  
- **Honesty about limits:** 9  
- **Readability for a first-time reader:** 9  
- **Whole-paper score if these sections replaced the current ones in v1.0.7:** 8  

**Exactly what a 9 still needs:** Restore the precise “How to read this” evidence definitions and five status words; keep every original claim sentence (especially coherence limits, registered-failure wording, and “not yet / open / simulation-only”); mark or move the new movie analogy and worked examples so they cannot be read as additional claims; have a domain expert sign off on every added parenthetical (Bell’s is the closest to oversimplification); confirm the full set of run notes still match after any further edits.

### (5) Corrected sentences from (1) and (2) as one list in document order

1. Restore the full header and italic “How to read this” paragraph exactly, including the five status words and CI/registered distinction.  
2. We are building quantum contracts that allow a quantum processor's measurements to contribute to the simulation.  
3. Every tick has a state fingerprint. … A ledger with audit rules…  
4. Ordinary particles in a classical simulation have definite states. Quantum particles behave differently: before measurement, their possible states can combine and interfere.  
5. Bell's theorem establishes that local hidden-variable theories cannot reproduce every quantum correlation under its stated assumptions, including independence of measurement settings and locality of outcomes.  
6. (Restore original precise sentences on what the position tests do/do not establish about coherence, and the exact Kingston failure wording.)  
7. Keep original rule/chain/backdating sentences; any analogy after them.  

(The remaining added definitions can stay as clearly marked parentheticals if the goal is first-time readability; the core claim sentences above should match the original.)
