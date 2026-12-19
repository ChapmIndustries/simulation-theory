# Brief AR (Grok): review and attack this run's code | 2026-12-19c

Clone https://github.com/ChapmIndustries/simulation-theory and check out COMMIT (branch
claude/project-thread-7vz19d). Use Python 3.11 or newer (3.10 cannot import datetime.UTC; last
time you patched files, please do not). pip install -e . plus numpy, pytest.

1. Recheck your round-4 file tests/test_qrg6_hw_attacks_grok_r4.py: your survivor
   (extra INTENT key) is now refused by closed per-kind key sets (EVENT_KEYS in
   src/simtheory/quantum/qblock_registration6_hw.py). Confirm, and check the key sets do not
   refuse anything experiments/qblock_hardware_run.py legitimately writes.
2. Review the fix for the Codex P2 on PR 82: fetch() in experiments/qblock_hardware_run.py now
   raises ProviderTerminal for ERROR/CANCELLED so the runner records RESULT outcome ERROR and
   result.json; tests/test_qrg6_hw_terminal_error.py. Line-level findings, P0 to P3.
3. Review the incremental exact state root (src/simtheory/incremental_root.py,
   tests/test_incremental_root.py, experiments/incremental_root_bench.py, registration and result
   runs/2026-12-19_incremental_root*.md). RUN the benchmark (`PYTHONPATH=src python
   experiments/incremental_root_bench.py`) and report your numbers next to ours. Is the timing
   fair? Is any registered claim overstated?
4. Attack the IBM read-only rehearsal (src/simtheory/quantum/ibm_readonly.py,
   experiments/ibm_readonly_rehearsal.py, docs/CONTRACT_IBMReadOnlyRehearsal_v0.1.md): write at
   least 8 NEW attacks as tests/test_ibm_readonly_attacks_grok.py (forged or mismatched bundles,
   window and timestamp tricks, sample-encoding edge cases, any way to make the CLI send a
   non-GET or leak a token). Each test must mutate something real (assert the mutant differs from
   the control) and the control must PASS first; mark real survivors
   @pytest.mark.xfail(strict=True) with the reason. RUN the file and paste its output.
5. Scores 1 to 10 with one line each: incremental root correctness, benchmark fairness,
   terminal-error fix, IBM rehearsal strictness, WHOLE Engineering quality, WHOLE Quantum
   integration.

Deliver everything in this chat: each file after a `FILE: path` line in one fenced block, with
its SHA-256. You cannot write to Drive or GitHub.
