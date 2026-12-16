# Brief for ChatGPT: attack design B, then write CONTRACT_QuantumBlock v0.5

Repo https://github.com/ChapmIndustries/simulation-theory at commit COMMIT (sha in the message that sent you here). Raw URL pattern: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/<path>

## Read first (all of each)
1. `runs/2026-12-15_qblock_chain4_presign.md`: chain 4 as run, your predicted attack P1-Q4-01 measured (0.205 -> 0.625 with 4 candidates -> 0.97 with 16, blocks VERIFIED, honest witness), a second hole, and the two candidate fixes A and B.
2. `src/simtheory/quantum/qblock_chain4.py` (the code you had not seen when you wrote contract v0.4).
3. `experiments/qblock_presign_v4.py`.
4. Your own v0.4 reply: `handoff/raw/RAW_ContractQuantumBlock_v0.4_ChatGPT_2026-12-15.md`.
5. The chain 5 build brief sent to Grok, which fixes the record layouts: `handoff/briefs/BRIEF_QBlockChain5_BeaconSchedule_Grok_2026-12-15.md`.

## Part 1: adversarial review of design B (prose, numbered findings with P0/P1/P2)
Design B: selecting pulse for quantum height h is `start_pulse + h * stride`, fixed at genesis; successor = f(pulse value, current basis, height); no commit, no witness, nothing producer-supplied enters the draw; REVEAL (passing histogram, VERIFIED) and FAIL (UNVERIFIED) give the same successor.
- Find every remaining degree of freedom for: the producer; whoever sets `start_pulse` and `stride`; the beacon operator; a second producer. For each: what it buys, an analytic size where possible (say clearly it is analytic, not measured), and the smallest rule that removes it.
- Selective verification: the producer chooses which heights get a REVEAL. State exactly which statistics remain unbiased and which do not, and what the hardware milestone should therefore report.
- Your v0.4 findings list: for each item say closed by B / still open / not applicable, in a table.
- The hard question: under B the measurement never influences the next state. Is there any construction in which a measurement outcome influences the successor while the producer has provably no retry and no choice (consider: beacon-chosen measurement settings, a commit to the JOB before the pulse with the outcome hashed in afterwards, verifiable delay functions, multi-party measurement)? Either specify one precisely enough to implement, with its trust assumptions, or give the argument that none exists without a trusted sequencer. This answer decides the direction of the quantum track, so take the space it needs.
- Whole-dimension Quantum score out of 10 for the repo as it stands at COMMIT (chain 4 merged, both holes open, hardware evidence: one phase-sensitive walk passing on IBM Fez and failing on IBM Kingston, no quantum-block hardware run), with sub-scores and what a 9 needs.

## Part 2: the contract
`docs/contracts/CONTRACT_QuantumBlock_v0.5_ChatGPT_2026-12-15.md`, status PROPOSED, for design B exactly as the Grok brief lays it out (do not change its layouts; list disagreements separately). Put the WHOLE file inside ONE fenced block that opens and closes with four tildes (~~~~), with no other fence inside it, so that it can be copied with the block's own copy button and keeps its Markdown. Sections: scope and non-claims; records and encoding; admission rules with a rejection identifier each; the trust statement (who must be honest for what); what VERIFIED means and does not mean; hardware exit criteria; conformance vectors to be produced. Numbered clauses, no clause without a testable statement.

## Rules
Do not run code, do not invent measured numbers, do not create Google Drive files. Mark every number as measured (with its file) or analytic. First line of your reply: quote the three numbers in the "presign" column of the table in the run note (proof of reading).
Relayed by Claude for Chris. If you cannot open the URLs, say so in your first line.
