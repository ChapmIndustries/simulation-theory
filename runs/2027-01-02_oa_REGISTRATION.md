# OA | Package migration and replication plan

Base 3870a0bd73f476bd6ca9c1f85c25b81e32265f14. Published targets are
known. This is a replication and software check. No physics fit or new
physics prediction. Keep NC law 30, its contract, registration files,
seed assignments, integer work checks and reported gates fixed.

Rebuild from source and replay the historical box inputs for laws 24
(draws 0–3) and 25 (0–7 and independent draw 4 repeat), plus 30 (0–11).
Use separate output directories. Check exact byte equality for NH's
12 source/geometry/lineage, 10 confirm and 9 NO paths tables. Repeat
the six NC beams, score, validate and regenerate the two sets of box
tables and exposure decomposition. Compare every byte to the NC Drive
blocks. Rebuild the NC historical regression manifest separately,
retaining its original subset definitions. Distinguish recomputing
that historical manifest from rerunning the unrelated RM-36f vacuum
beams. Attempt the latter matching batches if CPU permits. No copied
target counts as simulation evidence. Report mismatches, omissions,
CPU and SHA-256. No raw streams in the repository.

Test NF M9, M12, M13, M15 and M21 in isolated mutations. M9 lives
on the separate PR 151 head 61d08a3. Exercise it there. Require a clean
baseline and an assertion failure for each mutation. Check imports,
Ruff, mypy and native-free coverage (at least 90% on new source).
Inspect successive same-pair gap lengths on all eight RM-36f draws.
Test a 50 fs gap cap (the precursor lookback). If it alters any
registered output preserve the original algorithm, describe the
largest gap and report the sensitivity. Never retune a cap to a draw.

Limit aggregate computation to 14,400 CPU seconds including workers.
Prioritize the published tables, then extra validation. Do not change
a gate, replay definition or selection in response to the results.
