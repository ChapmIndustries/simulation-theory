# ChatGPT on pull request 64: quantum block contract, white-paper edits, scores (2026-12-14)

Saved by Claude from the chat https://chatgpt.com/c/6b1fecb8-9b74-83e9-9c5d-cd66e4f9849c (model label GPT-6.2,
commit 147868e). ChatGPT states that it did a partial static review and ran nothing.

## How it was used (Claude)

- **Scores:** white paper 8.9, roadmap 9.2, whole-repository engineering 9.2, quantum 8.2 now and 9.0 only if the
  quantum block is implemented, independently verified AND a hardware receipt advances the state.
- **Deliverable 1, the contract:** saved as `docs/contracts/CONTRACT_QuantumBlock_v0.1.md` with its own two
  arithmetic corrections applied, and implemented the same run (`src/simtheory/quantum/qblock.py`).
- **Deliverable 2, 40 exact OLD/NEW pairs: NOT DELIVERED.** ChatGPT gave 44 edits by location with new
  plain-language wording and a note of which evidence to keep, saying it could not certify verbatim pairs. Edits
  1 to 23 are verbatim below; edits 24 to 44 (forcing, worked collision, light wave, gravity, Bell, quantum
  cellular rules, advantage, walk claim, quantum records, audits, challenge window, economics, checking cost,
  collusion, light-cone cost, observer theorem, skin eviction, Ethereum cost, hardware capacity, novelty) follow
  the same pattern and remain in the chat. They go into white paper v1.0.5 by hand.
- **Appendix E, reproduce three results in an afternoon:** a skeleton with freeze notes instead of tested
  commands. The commands have to be run here before publication.
- **Findings:** P1-WP64-01 the white paper still calls the phase-sensitive hardware run pending (stale: Fez
  passed, Kingston failed). P2-RM64-03 split the quantum milestone into registered hardware runs,
  measurement-driven state advance, independent verification, larger-scale advantage. P2-ENG64-02 composite
  faults (answered this run by 17 single-field faults). P2-ENG64-03 and 04 the overflow and self-test survivors
  need direct tests. P2-ENG64-07 checkpoint and settlement coverage (checkpoints answered this run).
  P1-ENG63-01 closed on the documented evidence.
- **Diagnostic registration for Kingston (contract section 15):** draft only; needs the original witness circuit
  copied into a manifest before it can be frozen.

## The reply after the contract, verbatim up to edit 23

Contract review notes

There are three deliberate design decisions here that Claude and Chris should approve before freezing it.

First, this is a hybrid measured quantum automaton, not a coherent quantum blockchain. Second, it uses charge neutrality as its conservation law instead of pretending the existing lattice-gas mass and momentum balances are interchangeable with quantum charge. Third, it does not invent a cryptographic guarantee of hardware authenticity.

The contract is a proposal, not a frozen implementation specification. The exact original Kingston witness circuit, its shot-count-dependent inference rule and the provider's enforceable QPU limits still require verification before either registration is frozen.

The diagnostic also distinguishes successful diagnosis from successful recovery. Discovering why Kingston fails would be scientifically useful even if Kingston continues to fail.

Conditional quantum dimension scores
Previous assessment
8.2/10
Both experiments succeed
9.0/10
Both experiments fail
8.2/10

Current quantum dimension

8.2

Successful hardware integration and witness recovery

9.0

Both fail, results honestly retained

8.2

The 9.0 scenario assumes the implementation, independent verification and actual state advancement are demonstrated, not just that two hardware histograms pass statistical tests.

The integration criterion itself would rise from 6.2 to approximately 9.0 in that scenario. A hardware failure would prevent the project from claiming that increase, but would not erase the already demonstrated quantum-walk results.

Arithmetic correction before saving the contract: in section 12, the synthetic fixture's total variation numerator is 72,800,000, giving TV approximately 0.00934 and 5*V = 364,000,000. The mean-particle gate's left-hand side is 27,200,000. Both illustrative gates still pass. Claude should incorporate these corrections directly.

Deliverable 2 — White-paper newcomer revision

Gemini's assessment identifies a presentation problem rather than a fundamental scientific credibility problem. Its scores were 7.5 for newcomer clarity, 9.0 for honesty, 5.5 for reproducibility as described and 8.5 for educational value.
GitHub

I agree with the underlying recommendation: the reader should understand the meaning of a result before encountering its measurement uncertainty, experimental identifier and technical explanation.

I cannot certify a complete 40-pair verbatim replacement patch against the portions of the source I retrieved. Rather than invent OLD passages or accidentally remove evidence, I have provided 44 location-based editing instructions. These are not a mechanically applicable patch. Claude should retain the original numerical evidence and citations when implementing them.

docs/reviews/REWRITE_Newcomer_WP_v1.0.4_ChatGPT_2026-12-14.md

Markdown
# Newcomer revision of the white paper

Author: ChatGPT
Date: 2026-12-14
Baseline: White paper v1.0.4
Commit: 147868e7028a1d81bebaa7aae5a327952158a449
Status: Editorial instructions; not a verified exact replacement patch

## Editorial rules

1. Explain the meaning before presenting the evidence.
2. Move important limitations into the claims they qualify.
3. Preserve every experimental number.
4. Preserve every registered failure.
5. Preserve uncertainty definitions and source references.
6. Do not make simulations sound like hardware demonstrations.
7. Do not make single-machine demonstrations sound distributed.
8. Do not turn an approximation into an exact physical law.
9. Move historical bookkeeping away from the introduction.
10. Do not introduce new scientific results through copyediting.

## A. Opening and navigation

### Edit 01 — Main title

OLD LOCATION: Opening heading.

NEW:

# Ledger Universe: building a universe one rule at a time

### Edit 02 — Opening metadata

OLD LOCATION: Version, author and approval history immediately
following the title.

NEW:

An educational physics simulator in which space is a collection
of accounts, matter is represented by balances, and each step
of time can be checked by another computer.

White paper v1.0.4 · December 13, 2026

RETAIN: Move the original authorship and complete approval history
to the version-history appendix without deleting any information.

### Edit 03 — Version chronology

OLD LOCATION: Opening paragraph listing earlier point releases,
reviews and numerical scores.

NEW:

This paper explains the design, what we have built, what our
experiments found, and what remains unfinished.

RETAIN: Move the complete original release chronology and review
references to the version-history appendix.

### Edit 04 — Merge status

OLD LOCATION: Opening status note about merged and closed PRs.

NEW:

The repository contains the latest code and experimental records.
The version-history appendix explains changes made since this
paper was written.

RETAIN: The entire dated merge-status note in that appendix.

### Edit 05 — Automatic testing

OLD LOCATION: Introduction to continuous integration.

NEW:

Some results are checked automatically whenever the code changes.
These are tests you can also run on your own computer.

The software-development name for this is continuous integration,
or CI.

### Edit 06 — Registration

OLD LOCATION: Introduction to registered experiments.

NEW:

For larger experiments, we publish our prediction and the rule
for deciding whether it passes before collecting the results.

This prevents us from changing the test to suit the answer.
Scientists call this preregistration.

RETAIN: Existing explanation of uncertainty intervals and run notes.

### Edit 07 — Navigation

OLD LOCATION: Opening explanation of sections 1 through 11.

NEW:

Start with section 1 for the whole idea in one page. Sections 2
through 8 explain how the simulator works. Section 9 separates
our results from our guesses, and section 11 explains what we
want to investigate next.

The glossary explains unfamiliar terms. The appendices contain
technical details, experimental histories and version changes.

RETAIN: References to section 9.5 and its four scientific questions.

### Edit 08 — Status vocabulary

OLD LOCATION: Opening five-status-word paragraph.

NEW:

We distinguish things we have demonstrated, predictions that
failed, results obtained only in simulations, tests whose rules
are already fixed, and questions that remain open.

These labels matter: a computer model of an experiment is not
the same thing as performing that experiment on physical hardware.

RETAIN: The five original labels, their precise definitions and
the convention for speculative statements.

## B. Core ideas and physical contracts

### Edit 09 — Cell accounts

OLD LOCATION: Section 1 introduction to accounts.

NEW:

Imagine dividing space into a grid. Each square or hexagon has
an address and a record of what it contains.

These records belong to the simulator, not to individual people.

### Edit 10 — Merkle commitments

OLD LOCATION: Section 1 description of block state commitments.

NEW:

After advancing time, the simulator produces a short digital
fingerprint of its new state. Changing the contents of a cell
normally changes that fingerprint.

TECHNICAL EVIDENCE: Retain the Merkle-root terminology, changed-cell
recording and distinction between box and cone modes.

### Edit 11 — Physical contracts

OLD LOCATION: Section 1 description of laws as pure functions.

NEW:

A physical law is a rule telling a cell how to change using
only the information it is allowed to read from nearby cells.

The same inputs must always produce the same result for the
deterministic rules described here.

### Edit 12 — Light cone

OLD LOCATION: Section 1 explanation of the speed limit.

NEW:

Imagine ripples spreading across a pond. A distant part of the
pond cannot respond until a ripple has had time to reach it.

Our grid has a similar limit on how far information can travel
during one tick.

RETAIN: The one-cell-per-tick bound and the distinction between
the maximum signal speed and measured wave speeds.

### Edit 13 — Useful computation

OLD LOCATION: Section 1 mining explanation.

NEW:

Instead of assigning computers an unrelated puzzle, we ask
them to calculate the next state of part of the simulated world.

Other computers can check selected pieces of their work.

RETAIN: Commitment order, recomputation, duplication, hardware
reference and the separate costs of verification.

### Edit 14 — Fluid realism

OLD LOCATION: Section 4.1 discussion of fluid equations.

NEW CLAIM:

Our lattice gas reproduces several measured features of fluid
flow, including sound propagation and selected viscosity
predictions, but it also has measured lattice artifacts and
failed predictions for long-wavelength and stress behaviour.

RETAIN: The original equations, qualifications, named models,
measurements and references as the evidence following this claim.

### Edit 15 — Collision and streaming

OLD LOCATION: Section 4.1 explanation of the update operation.

NEW:

Each tick has two parts. Particles first meet and change
direction according to the collision rules. Then they travel
to neighbouring cells.

TECHNICAL DETAIL: These two operations are called collision
and streaming.

RETAIN: All existing collision and direction conventions.

### Edit 16 — Sound-speed evidence

OLD LOCATION: Section 4.1 sound-speed discussion.

NEW:

Sound in this model travels at almost exactly the predicted
speed under the conditions we tested.

EVIDENCE: Retain the complete numerical comparison, directional
spread, density and small-amplitude limitations.

### Edit 17 — Viscosity

OLD LOCATION: Section 4.1 viscosity results.

NEW:

The gas resists changes in motion slightly more than the
textbook calculation predicts.

EVIDENCE: Retain the measured and predicted viscosities,
uncertainties, long-wavelength values and contract tolerance.

The reason for the remaining excess is not yet known.

### Edit 18 — Direction dependence

OLD LOCATION: Section 4.1 viscosity anisotropy result.

NEW:

The direction of a wave relative to the grid changes the
measured viscosity. We calculated that difference before
measuring it.

EVIDENCE: Retain the full measured and predicted difference.

### Edit 19 — Independent viscosity measurement

OLD LOCATION: Section 4.1 comparison of shear-wave and channel
measurements.

NEW:

A second way of measuring viscosity eventually agreed with
the first, although an earlier registered comparison failed.

EVIDENCE: Retain the original results, failed comparison,
uncertainties and registered follow-up.

### Edit 20 — Failed growth prediction

OLD LOCATION: Section 4.1 logarithmic viscosity-growth result.

NEW:

We predicted how viscosity would increase for longer waves.
The registered experiments did not support that prediction.

EVIDENCE: Retain every original growth-rate estimate, uncertainty
and wavelength-doubling result.

### Edit 21 — Extra conserved quantities

OLD LOCATION: Section 4.1 staggered momenta.

NEW:

Our grid accidentally preserves three additional quantities
that ordinary fluid models do not preserve in this way.

Their behaviour matched our registered prediction.

EVIDENCE: Retain the nine cases, tolerance and predicted and
measured directional diffusion ratios.

### Edit 22 — Stress memory

OLD LOCATION: Section 4.1 slow stress-correlation claim.

NEW CLAIM:

We detected the predicted slow memory of stress in one box,
but its measured dependence on box size was smaller than
predicted.

EVIDENCE: Retain every original ratio, uncertainty, box size,
registered failure and joint-test probability.

### Edit 23 — Meaning of the stress failure

OLD LOCATION: Section 4.1 interpretation of the measured
propagator test.

NEW:

The theoretical formula predicts too much long-lived stress
memory, even when we replace some of its theoretical ingredients
with quantities measured in our own gas.

We do not yet know which remaining assumption is responsible.

TECHNICAL EVIDENCE: Retain the complete registered conclusion,
including the approximation used, possible missing contributions,
shared data and limitations of the box comparisons.

### Edit 24 — Forcing as part of the chain

OLD LOCATION: Section 4.1 forcing ruleset and replay results.

NEW:

We can push the gas with a force that is part of the simulator's
rules. A validator can independently check when that force acted
and how much momentum it supplied.

EVIDENCE: Retain the ruleset number, force parameters, invariant,
number and length of chains, implementation names, tip hashes
and rejection of forged forcing.

### Edit 25 — Worked collision example
