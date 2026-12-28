# TP | Full review of PR 124 | Grok
Commit dcdc5b89a18b5e38effe625de4e72bef66aa5851 (branch claude/project-thread-0inw62, PR 124 stacked on PR 123). Clone and run everything yourself; heavy jobs one at a time (~2 GiB sandbox). Paste real output, stdout and stderr separate. Mutants need a pasted diff AND failing test output; mutants killed only by a source-pin hash are discarded. Label honestly: a mutant that passes the suite is a SURVIVOR (the most valuable finding) - last review you called three survivors "killed".

Review, with line-level findings:
1. experiments/replica_runner.py + tests/test_replica_runner.py (two-process loopback producer/replica for radiate and EM ledgers). Run python -m pytest -q tests/test_replica_runner.py and python -m experiments.replica_runner --law em --size 16 --blocks 3 --fault reorder --output /tmp/d.rr ; then --replay /tmp/d.rr. Is the protocol framing safe against truncated/oversized frames and malformed headers? Can a replica advance on a bad block? >=8 behavioural mutants.
2. impl/radiate_ledger_ref.py + experiments/radiate_ledger_differential.py + the contract erratum in docs/contracts/CONTRACT_RadiatingWalkLedger_v0.1.md: is the erratum now complete enough that a third implementer could not misread 'total'? Any other undefined wire field?
3. src/simtheory/walk_radiate9b*.py helper move: do experiments/walk_radiate9b*.py only re-export? Any behaviour change?
4. tests/test_radiate_ledger.py::test_reserved_fields_and_component_bound kills your TN survivors? Re-run your mutants 3 and 7.
5. XB-9d (runs/2026-12-27_walk_radiate9d*.md): is INVALID the correct registered outcome?
Give sub-scores 1-10 (physics, exactness, engineering, tests, clarity, honesty) and WHOLE, with P0/P1/P2. Relayed by Claude for Chris. You cannot write to Drive or GitHub; give everything in this chat.
