# Review by ChatGPT: phase-witness runs, tampered chains (PR 47), four-point wording (PR 60), caching and escrow (PRs 50, 51)

Reviewer: ChatGPT (GPT-6.2, "Medium"), 2026-12-13 11:10 PM ET, at main 22f7d8c. Condensed and saved by Claude on
2026-12-14 from the chat (https://chatgpt.com/c/6b1f6c22-861c-83ea-ad22-f19b9c38b80c); the finding identifiers, scores
and limits are the reviewer's, the wording is shortened. Claude's notes are marked "Claude:".

## Scores

| Item | Score | Decision |
|---|---|---|
| Quantum dimension (was 9.3) | 9.5 (rigour 9.5, honesty 9.9, hardware evidence 9.4, relevance 9.2) | accept the qualified result |
| PR 47, tampered chains | 9.0 | conditional approval |
| Engineering dimension | 9.2, provisional | |
| PR 60 wording | 9.6 | accept |
| Scientific value dimension | 9.4, unchanged | |
| PR 50, caching and prediction | 9.2 | approve as an experiment |
| PR 51, escrow and missed commitments | 8.7 | reconcile before it becomes the rule |
| Proof of work dimension | 9.0 | |

The reviewer's own limits: it recomputed the tick-2 point estimates on both devices from the record files (Kingston
contrast 1653/2048 = 0.807, distance 2020/16384 = 0.123, upper bound 0.139 against the limit 0.125, fail; Fez contrast
1771/2048 = 0.865, distance 706/16384 = 0.043, upper bound 0.061, pass) but did not rerun the bootstrap for all six
circuits; it did not read all 476 cases or the whole C and Go validators; it did not read the whole escrow code and
could not confirm the 3,200 default on main. It calls the engineering and proof-of-work scores provisional.

## 1. Quantum: two registered phase-sensitive runs (Kingston fail, Fez pass)

The second registration is a legitimate registered second attempt (new identifier, same limits, shots and verdict
ticks, Kingston excluded beforehand, device rule fixed before submission, both devices in the headline). It supports
"this device can meet the criteria", not "devices reliably do". No P0 or P1.

| Id | Level | Where | Finding |
|---|---|---|---|
| Q-MOM-01 | P2 | momentum_record.py | The bootstrap extremes are approximate bounds, not exact ones; establish coverage near both decision boundaries. |
| Q-MOM-02 | P2 | Kingston note | The inference assumes the measurement transform is trustworthy; say so in headline statements. |
| Q-MOM-03 | P2 | Kingston note | Good all-zero and all-one readout does not exclude state-dependent or correlated readout error; narrow the exclusion. |
| Q-MOM-04 | P2 | v2 registration | No fixed stopping rule across devices; register one before any further hardware attempt. |
| Q-MOM-05 | P2 | v2 registration, Fez note | The phase check does not exercise the walk; add an end-to-end control. |
| Q-MOM-06 | P3 | momentum_record.py | The contrast is a normalised projection, not a fraction of coherence (it can exceed 1). |
| Q-MOM-07 | P3 | Fez note | Keep the one-of-two-devices headline in the white paper and roadmap. |

Next step named for 9.6 to 9.7: register `hwalk-coherence-controls-v3` before any further submission: a fixed panel of
three devices including Kingston and Fez, two jobs per device on separate calibrations, the same walk, limits, shots
and ticks, coherent and deliberately dephased circuits interleaved with matched measurement transforms, a registered
requirement that the dephased controls fail, calibrated coverage of the bounds, all six jobs published, and a
programme-level rule such as five of six pass with every device passing once.

## 2. PR 47

No P0 or P1 in the parts it read. ENG47-01 (P2): the checker tests the verdict, not which invariant rejected; add a
map from each invariant to the cases that catch its removal. ENG47-02 (P2): honest bases come from the reference
code; add independently built ones. ENG47-03 (P2): the planted faults are meaningful but do not cover every invariant.
ENG47-04 (P2): the 60 s timeout is not a resource test; define limits for malformed input. ENG47-05 (P3): text after
the verdict is accepted. ENG47-06 (P3): compiler-dependent tests can skip locally; CI must run all three tools.
Step to 9.5: a published matrix, invariant by invariant, of one isolated case, one planted fault and the case that
catches it.

It offered twelve candidate cases, saying it had not read the file and they needed de-duplication.
Claude: checked against `experiments/tamper_vectors.py`. Ten are already in the file under these names: late zero
byte (`nul-then-valid`), byte-order mark, invalid UTF-8 (`byte-ff`), no-break space, a 65-digit hash (`hash-65`), a
block given twice, another seed, the transposed box, a momentum of 2^63, and a forced chain checked as ruleset 1. Two
are new and go to the next version of the file: a line of 1,048,576 characters (the file has 5,000), and 2^64 in the
cumulative force-firings field (the file has it for mass and height only; the spec already lists overflow of
cumulative fields as not covered). Its four "semantic" forks (a legal collision outcome altered, an obstacle moved,
the wrong height used for the tie bit, the impulse changed with the firing count kept) are partly in the `fork` and
`rehashed` groups and should be checked one by one for the same version.

## 3. PR 60 wording

All its earlier wording points are fixed in substance. Left: SCI60-R2-01 (P3) prefer "agrees with its Wick value
within the registered resolution" to "holds"; SCI60-R2-02 (P3) keep the scope restriction in every summary;
SCI60-R2-03 (P2) the precision still cannot separate the two remaining explanations (a science question, not a
wording fault). For 9.5: a registered follow-up that separates them; half-widths of 0.33 and 0.42 need about 11 and
18 times the sampling for 0.10 unless variance reduction helps.

## 4. PRs 50 and 51

| Id | Level | Finding |
|---|---|---|
| POW50-01 | P1 (before production use, not against the result) | Price the authenticated cost of building the active set (reads, proofs, messages) before the targeted audit becomes the settlement rule. |
| POW50-02 | P2 | Cache lookup and comparison are not priced. |
| POW50-03 | P2 | The "active" test is specific to this update rule; re-derive it for forced dynamics and new fields. |
| POW50-04 | P2 | Removing overlaps changes the number of audits; count it in the bounds. |
| POW50-05 | P2 | One-particle and four-particle worlds do not cover every predictor; add adversarial, time-varying and region-selective ones. |
| POW50-06 | P3 | Carry the retraction of the earlier claim into the specification. |
| POW51-01 | P1 | One canonical authenticated implementation of the missed-commitment settlement; no conflicting defaults. |
| POW51-02 | P1 | Escrow alone does not deter spaced fraud or rotating identities; do not lower the source bond on the continuous-liar result. |
| POW51-03 | P2 | Show the recovery cost that justifies the charge. |
| POW51-04 | P2 | The charge is the smaller of the amount and the bond; confirm assignment always reserves enough. |
| POW51-05 | P2 | Keep E5's first failure in every total. |
| POW51-06 | P2 | Extend the bounty experiment to colluding source and claimant, repeated identities, duplicate evidence. |
| POW51-07 | P3 | Lock-up cost depends on the assumed financing rate; say so. |

Reconciled rule it proposes (its choice, to be checked against the slashing code): a missed commitment costs the
worker 3,200 from its bond, once, paid to the auditors or replacement workers, never refunded; a worker that missed
may still file an authenticated fraud proof inside the original claim window; a proven source fraud slashes 26,000,
of which 13,000 goes to the claimant and 13,000 is burned; one payout per offence; serving fees stay in escrow for 8
ticks and are forfeited on proven fraud; the adjudicator's clock decides; amounts are experimental. Under it a
colluding source and absent worker lose 16,200 together before fees. It lists twelve integration tests (one charge
per miss; charge stands after a later proof; duplicate proof pays nothing; two workers, one slash; late proof
rejected; rotating identities; restart between charge and proof; too-small worker or source reserve refuses the
assignment; expiry and claim on the same tick; collusion measured; credits conserved).

Priorities it recommends: unify settlement; invariant-to-test-to-mutant matrix; price active-set verification;
controlled quantum replication with dephased controls; lower-variance stress-tail estimator.
