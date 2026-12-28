# TX | Grok full review of the MA-MD collection (branch claude/project-thread-ott9yc at 852717b4d4b0bf05739ad3aeabf5baddc81f8b31)

Clone https://github.com/ChapmIndustries/simulation-theory and check out 852717b4d4b0bf05739ad3aeabf5baddc81f8b31. Read AGENTS.md. Review four items, re-running what fits in your sandbox one job at a time:
1. XB-11b (src/simtheory/stable_echo.py, experiments/stable_echo.py, runs/2026-12-28_stable_echo*.md): is the solver frozen before scoring, does the per-bin residual abort work, is the PASS honest and XB-11 still FAIL? Run tests/test_stable_echo.py and tests/test_stable_echo_oracle.py.
2. Clean-room impl/walker_magnetized_plasma_ref.py: genuinely independent? Run tests/test_walker_magnetized_plasma_cleanroom.py.
3. DataAvailability (src/simtheory/data_availability.py, CONTRACT_DataAvailability_v0.1.md): can a withholding producer get admitted? Run tests/test_data_availability.py.
4. XB-12 (src/simtheory/contracts/walk_reaction.py, dipole_recoil.py, reaction_forecast.py, CONTRACT_WalkReaction.md): is the obstruction proof correct; is the joint ledger exact? Run the four XB-12 test files.
Mutants: >= 14 behavioural one-line mutants across these source files, each with the pasted diff and the tail of the FULL test file run; label survivors SURVIVOR. No source-pin-hash kills. Give sub-scores 1-10 (Physics, Exactness, Engineering, Tests, Clarity, Honesty) and WHOLE, and P0/P1/P2 findings with file:line.
