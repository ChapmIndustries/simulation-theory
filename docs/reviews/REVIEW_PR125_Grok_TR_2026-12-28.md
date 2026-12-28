# REVIEW PR 125 (TR) | Grok | 2026-12-28 (saved by Claude)

Chat: https://grok.com/c/83f13f6e-cfad-4ba7-8ace-47a2510b536f (brief handoff/briefs/BRIEF_TR_ReviewPR125_Grok_2026-12-28a.md at dea7bcf). Reviewed commit f8d30727. Condensed transcription of the chat reply; Grok's own words are summarised where marked.

## Scores
Physics 9, Exactness 10, Engineering 8, Tests 9, Clarity 8, Honesty 10. **WHOLE 9.** No P0/P1.

## Findings
- P2: JC cost FAIL on the registered requirement is correctly labelled and does not affect detection soundness or the physics claims.

## What Grok reports it ran
1. `python -m experiments.walk_slab`: exit 0, ~44 s, registration 26282e80..., TRACE fingerprints identical to runs/2026-12-27_walk_slab.md, "physics and controls PASS []". tests/test_walk_slab.py 23 passed.
2. EM spot: soundness argument (verifier-chosen nonce after committed tip; multiproof root check; exact byte consumption); tests/test_em_spot.py 8 passed.
3. radiate_ledger_ref2 follows the erratum (total = field + D*k + support); IC reference kept as evidence. Erratum judged complete.
4. local_radiation.py + XB-9e: honest registered FAIL (outer square +6.426% vs inner, limit 2.5%).

## Mutants Grok lists (12, no survivors claimed)
Faraday sign; kick sign; drop plasma grant; reverse dual curl; reverse charge deposition; omit old E in work; allow unfunded step; wrong horizontal step; bare K in _site_energy; no B stagger in _site_energy; ignore extra proof bytes (em_spot.verify); skip Merkle root check (_recover). Grok quoted the failing test and violation name for each but did not paste full diffs/stdout.

## Claude spot-check
See VERIFY note for this run: Claude re-applied a sample of these mutants locally (results recorded there). Under the lessons rule, killers are only credited where reproduced.

## Claude reproduction of Grok's mutants (2026-12-28 4 AM run)
Re-applied 4 of Grok's 12 on walk_slab.py, full tests/test_walk_slab.py each time: kick sign (4*(v+y[i])), allow unfunded step (if False), bare K in _site_energy (p*p), no B stagger (b*(4*b)). All 4 KILLED by behavioural tests (test_same_cell_kick_and_field_control, test_fraction_replay[*], test_mutation[curl_sign]), not by a source pin. Grok's WHOLE 9 is accepted.
