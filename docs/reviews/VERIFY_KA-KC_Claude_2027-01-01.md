# VERIFY KA-KC | Claude | 2027-01-01 8 AM run

Collection of the 4 AM run handoffs onto branch claude/project-thread-9wlnzt (base rhkp68 = PR 153 head 974a1ee).

- Transfer: KA 26, KB 16, KC 8, KD 2, KE 3 FILE blocks, all SHA-256 OK (extract: body + LF).
- Base drift: brief base 54eac60. No delivered code path changed between 54eac60 and 974a1ee. docs/ROADMAP.md and docs/WHITEPAPER.md did (JD v1.9.52 / v1.0.66); KD v1.9.53 / v1.0.67 already records JA-JE and is a superset of the RM list, so it replaces them wholesale.
- KE targets PR 151 (law 27), so it is stored as text in handoff/patches/KE_valence_clean_room_2027-01-01b/; the methane thread landed it in PR 151 (55ac744).
- Lint/tests: ruff and mypy clean on the new modules; 124 passed, 33 skipped on test_mixed_sources, test_hoco_reference, test_rm39_capture, test_hoco_escape, test_carbon_observer, test_chemistry_em (natives built).

## Re-runs on this container (4 cores)
- RM-36d (KA): built _rm36, replicated the four law-25 boxes from receipts, ran mixed_sources + observe + join. All 12 tables byte-identical to runs/ (episodes, events, exposure, geometry0-3, lineage, occupants, reference, replay, routes). QCT probes, followup and tail not re-run.
- RM-27h (KB): built _escape/_escape_ref, kb-run 2,880 trajectories (--workers 4): raw TSV byte-identical; kb-score gate, sensitivity, angular byte-identical; "RM-27h rates PASS".
- RM-40 (KC): --rm40 --parallel. All 48 seeded head-on launch hashes and the coarse and half-grid case hashes match runs/2027-01-01_rm40_cases.tsv (55 published hashes matched; the other 9 printed hashes are internal mesh/scalar-agreement digests not published). Finest grid (dx/4) too: all 58 published hashes match, tick and fluence ratio rows identical to runs/2027-01-01_rm40_ratios.tsv, 32/48 captured, "RM-40 numerical panel PASS". Total ~6,500 CPU s here.

Verdict: KA, KB, KC reproduce byte for byte. No score change (Gemini KG WHOLE 6.0-7.5 keeps the chemistry dimensions below 9; reviews of RM-36d/27h/40 are LF/LG).
