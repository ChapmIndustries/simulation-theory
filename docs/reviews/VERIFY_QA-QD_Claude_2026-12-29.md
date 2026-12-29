# VERIFY: QA-QD collection (Claude, 2026-12-29 4 AM ET)

Base 5c8f0ea; collected onto claude/project-thread-xes39n (PR 132 head ff3c9e3 + collection d17d673).
All 30 delivered files matched their SHA-256 lines. No base file changed between 5c8f0ea and ff3c9e3 except briefs and the PA-PD VERIFY note, so no 3-way merges.

## Re-runs (fresh container, Python 3.13, ci.lock venv)
| Item | Command | Result |
|---|---|---|
| QA RM-4 | experiments/reactive_md_rm4.py | JSON identical to the handoff after removing timing fields (`*_s`); PASS reproduced |
| QB RM-5 | experiments/rm5.py 291229 / 291230 | every census row identical except the CPU column; movie SHA 410175cd... matches; registered FAIL reproduced (20 / 22 waters vs forecast 128) |
| QC RM-6 | experiments/reactive_md_rm6.py | stdout SHA ee609c35... identical; PASS reproduced |
| QD XB-16 | xb16_momentum_ledger.py replay + score | replay stdout and score stdout byte-identical to the handoff (ledger e3445f3d..., 5352 box steps); score exits 1 because of the registered group-2 misses, as in the handoff |

New tests: 129 passed (test_reactive_md_v04, test_heat_bath, test_bath_forecast, test_reactive_water5, test_momentum_ledger). ruff and mypy src clean. Docs tests 6 passed, 2 skipped.

## Reviews collected
- Grok UD (PA-PD): A 8.8, B 8.7, C 8.2, D 8.5; 4 survivors (subcycle drift `>=`, reactive_fast HALO `<`, HALO margin, cell divisor). The divisor mutant makes cells larger, which only adds candidate pairs, so it looks equivalent; the HALO margin is the one-unit stencil margin and needs a boundary fixture. Sent to ChatGPT as RD.
- Gemini UE: WHOLE 8; RM-H2O FAIL is correct adiabatic-box physics at ~13,000 K, not a model defect; P0 local ledgered bath at 1,200-1,500 K (sent as RA).

No score change: the chemistry line still lacks a water-majority result and an outside review of QA-QD (UF/UG pending).
