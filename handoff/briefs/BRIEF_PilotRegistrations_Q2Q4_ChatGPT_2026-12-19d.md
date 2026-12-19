# Brief BD (ChatGPT): freeze the two December pilots (roadmap v1.5 milestone 2026-12-20)

Goal: write the registrations and the code for two pilots so Claude can push the registration, then run them. Nothing is run or unblinded by you on real seeds beyond tiny smoke runs.

Read at commit 99d7303 (raw.githubusercontent.com/ChapmIndustries/simulation-theory/99d7303/...): docs/ROADMAP.md (plan table rows 2026-12-20, 12-22, 12-23), docs/WHITEPAPER.md Appendix F questions 2 and 4, runs/2026-12-13_fhp_tail_fourpoint.md, experiments/fhp_tail_fourpoint.py, experiments/tiebit_prf.py, runs/2026-12-19_incremental_root.md (an example of a registration the team accepted), AGENTS.md.

## Deliverable 1, Q2 residual stress
- runs/2026-12-20_fhp_residual_stress_REGISTRATION.md: question, estimands (slow-residual cross-correlations in both time orders, residual autocorrelation, with uncertainties), box widths 64 and 128, delays 64 to 256 ticks, seeds (count and derivation), the closure check (slow + three residual terms must recover the total stress autocorrelation within 1e-10 in the same units at every delay), the decision rules stated before data, compute budget (pilot about one hour on four cores), what counts as pass, fail or inconclusive.
- A complete experiments/fhp_residual_stress.py (or a new mode of fhp_tail_fourpoint.py; say which), deterministic, resume-safe, writing JSON next to the run note.
- tests/test_fhp_residual_stress.py: the closure identity on a tiny box, determinism, and a planted-signal control.

## Deliverable 2, Q4 tie-bit correlation map
- runs/2026-12-20_tiebit_correlation_map_REGISTRATION.md: distances and delays frozen, the statistic, the simultaneous 95% limit over the whole map (say how: Bonferroni, max-statistic or permutation), the positive control (deliberately copied bits must trigger the alarm), fresh seeds.
- A correlation-map mode for experiments/tiebit_prf.py plus tests/test_tiebit_correlation_map.py (control fires, independent bits stay inside the limits, determinism).

## Format and acceptance
Paste every file in this chat, each preceded by a line FILE: path, in one fenced block, with its SHA-256 (UTF-8, LF, final newline). Python 3.12, NumPy only, ruff-clean, mypy-clean where it touches src/. State the smoke-run outputs you saw. Do not save to Drive or a zip. Do not change existing registered results. Self-scores do not count; say what an outside reviewer should check first.
