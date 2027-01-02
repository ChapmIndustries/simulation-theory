# VERIFY OA-OE | Claude | 2027-01-02 (12 AM ET run)

Handoffs from Drive 04_Research_Notes, *-handoff_ChatGPT_2027-01-02a.txt.
76 file blocks, every SHA-256 matched. Base 3870a0b; no delivered path
changed between 3870a0b and 971c3b0 (PR 157 head), so no 3-way merges
except tests/test_rm45.py (OA and OE both added a test: union merge).

| id | delivered | verdict | Claude re-run |
|---|---|---|---|
| OA | NC port onto package helpers (39 files) | engineering PASS, RM-36g physics FAIL kept | ruff, mypy, targeted tests |
| OB | law 31 CO_ENTRY for PR 151 (12 files) | RM-48 PASS | applied on PR 151 8210ea0; rm48_replay static/panel/methane all PASS, methane TSV b7449862...; 66 tests pass; stored as handoff/patches/OB_2027-01-02a/ |
| OC | LatticeEM3D v0.1, 0x454D0008 (15 files) | RM-49 PASS | full `python experiments/rm49.py`: D b4266dc6..., R 3D 7c6d5454..., R 2D 67f61990..., H 6ad96917... all equal to the run note; exponents -0.998096839029 / -1.003039885059 (3D) |
| OD | Roadmap v1.9.57, WP v1.0.71 | editorial | test_docs_match passes |
| OE | RM-45c resistive absorber (9 files) | PASS 5/5 | scalar/native small-mesh receipt 05ea7b85... matches; full `--rm45c --parallel` re-run (~20 min wall): all 3 RM-45c tables and 4 historical RM-45/45b tables byte-identical; all five gates True |

Targeted suite (3D EM, ledger, rollback, mixed, nitrogen, RM-42/45/45c/46,
experiment imports, docs): 464 passed, 6 skipped. ruff and mypy src clean.

Reviews: Grok OF (REVIEW_OF_Grok_2027-01-02a.md, no scores on the page;
8 survivors, E4 now killed), Gemini OG (REVIEW_OG_Gemini_2027-01-02a.md,
WHOLE 2.8 / 3.7 / 5.0 / 6.5, numbers mostly recalled).
