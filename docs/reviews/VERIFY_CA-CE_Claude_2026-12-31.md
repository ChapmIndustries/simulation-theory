# VERIFY | CA-CE collection | Claude | 2026-12-31 (12 AM ET run)

Base f429d0f (briefs 6d2aa63). All five ChatGPT handoffs (CA, CB, CC, CD-roadmap, CD-whitepaper, CE) extracted with every FILE block SHA-256 OK (41 files). No delivered path changed between f429d0f and 7aa4880. One overlap: src/simtheory/contracts/reactive_md/nitrogen.py edited by CC (law 15/18 shared Morse builder, Frame identity) and CA (RM-26 surface draws, appended); `git merge-file` merged cleanly.

Re-runs on the merged tree (Python 3.13, 4 cores):
- RM-27 (CC): `experiments.carbon statics/run/score`, 40,000 launches, 3 workers: raw TSV SHA-256 817b737c... identical to the run note; all six tables (statics, rates, gate, impact, lifetimes, durations) byte-identical; FAIL {1000: 30.67x, 1500: 16.53x, 2000: 11.08x}.
- RM-26 (CA): `experiments.thermal_no` (Python bath): combined audit, series and rates tables byte-identical to runs/2026-12-30_rm26_*.tsv; both temperatures FAIL (zero NO; unresolvable by design).
- Targeted tests: 343 passed, 2 skipped (carbon, carbon_observer, thermal_no, zeldovich, zeldovich_ref, ac_campaign, hw4_preflight, heat_bath, air_statistics, experiments_import); docs_match + rm22 20 passed. ruff clean on changed files, mypy src clean (211 files).
- Not re-run here: CB's 120-path clean-room replay (its tests pass) and CE's live paths (no IBM contact by design).

Reviews saved: docs/reviews/REVIEW_BA-BE_Collection_CF_Grok_2026-12-30.md (WHOLE 8.6 / 8.2 / 7.8, survivors M1, M4, M6, M7, M8, M11 -> DC), docs/reviews/REVIEW_RM24-25_CG_Gemini_2026-12-30.md (RM-24/24b WHOLE 7, conditional pass; RM-25 WHOLE 6; accept H+HO2 as classical limit after one diagnostic).
