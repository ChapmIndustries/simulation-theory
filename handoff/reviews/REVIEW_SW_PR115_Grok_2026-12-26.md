# REVIEW SW | PR 115 | Grok | 2026-12-26 (saved by Claude)

Chat: https://grok.com/c/799dee4c-0b0a-4c81-9cdc-c990e7648284 (reviewed commit cf13eee).

Re-runs (Grok, real execution): walk_plasma4 e52ef87b, walk_plasma4_mutants 1647cc5d (24/24),
rational_phase_walk_differential 3c27bf16 (0 diffs), rphase_ledger_chain 4a38e862. All match.
Hand-derived XB-4 slow-root periods 37.502794 / 37.800196 / 35.932426 / 28.960818 (match brackets).
AC detection probability recomputed: (16/1000) x (4/16) = 1/250.

12 real mutants with diffs: 11 killed by assertion. ONE SURVIVOR: rphase_audit.cell index byte
`bytes([index])` -> `bytes([index+1])` passes test_rphase_audit, test_rphase_ledger and
test_rphase_publication (the independent crosscheck() there runs only standalone, not under pytest).

Sub-scores: contract 9.5, code 9.0, tests 8.5, physics 9.5, ledger/audit 9.0, educational 9.0. WHOLE 9.1.
P1: rphase_audit.py:64 cell index byte not pinned. P2: none.

Claude follow-up (2026-12-26 12 PM run): added tests/test_rphase_audit.py::test_cells_match_published_rows,
which compares production rows for heights 1-3 with the SHA-pinned rows.hex and checks one cell record
against an independent `pack("<QB")` layout. Re-applied Grok's mutant: the new test fails; restored: passes.
