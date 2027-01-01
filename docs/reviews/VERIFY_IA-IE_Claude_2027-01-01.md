# VERIFY | IA-IE collection | Claude | 2027-01-01 (12 AM ET run)

All five ChatGPT handoffs (IA, IB, IC, ID roadmap + white paper, IE) were downloaded from Drive 04_Research_Notes and every FILE block matched its SHA-256 (66 files). No path was delivered by two handoffs. No delivered file changed on main between the briefs' base 0f5706e and afa3fd6.

Container: 4 cores, Python 3.12 venv from requirements/ci.lock. Natives rebuilt from the delivered sources (_air, _air_draw, _air_box, _rm36, _carbon, _carbon_db, _carbon_fa; all gitignored).

| Item | What Claude re-ran | Result |
|---|---|---|
| IA RM-38 | `thermal_no --rm38 --stage simulate --jobs 3` (all 48 replicas, ~25 min wall) then `--stage analyze` | events, bins, rates, approach, master, scores, replicas TSVs byte-identical; audit identical except the cpu_s column. PASS 3000 K (0.852 NO) and 3500 K (1.308 NO) reproduced. |
| IB RM-36b | `mixed_box check`, `fresh` x2 + `control` (ulimit -t 2100), `matched` | 96 mixed blocks exact; audit, control exposure, gates, rates, replay, scores TSVs and series JSON byte-identical. FAIL 16/20 reproduced, exact replay True. |
| IC ChemistryEM clean-room + RM-39 | `tests/test_chemistry_em_differential.py` as script; `rm39_capture.py --trace-dir` | 0 differences over 9,600 steps (digest 32f4de34...). rm39_low/static/hot TSV SHA-256 30f9266f / 7d65237c / 1ef749a7 match the run note. RM-39 FAIL (transfer/drift gate) reproduced, exit 1 as registered. |
| IE RM-27f | `carbon ie-score` on the published raw; full `carbon ie-run --workers 1` (960 launches) | gate and angular TSVs identical; regenerated raw TSV byte-identical (657b2d5e...). MESMER reference extraction not re-run (needs a MESMER build). |
| ID docs | PDF export only | Roadmap v1.9.51 / WP v1.0.65 in deliverables/2027-01-01. |

Grok IF sample re-run on the current tree (targeted set from BRIEF_IF, baseline 127 passed here vs Grok's 125+1 skipped): chemistry_em.py:44 `2*a*c -> a*c` gives 12 failed (Grok: 12 failed); mixed.py:37 drop 3000 SURVIVES (Grok: SURVIVOR). Both agree. The survivor is assigned to JA.

Verdict: collection lands as delivered. No score change: RM-38 and law 24 still await independent review (JF Grok, JG Gemini).
