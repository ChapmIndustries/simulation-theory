# Running the integer walk experiments with less memory

Set `ST_WORKERS=1` to run a single case at a time in the calling
process. This avoids both a child process pool and the transfer of
large arrays between processes. It does not change mesh sizes, ticks,
checks, or the order of the printed results. The working set for a
single case and the results needed for the final report must still fit.
Start one command at a time on a small machine.

From the repository root on Linux or macOS, run

~~~sh
PYTHONPATH=src:. ST_WORKERS=1 python experiments/walk_radiate9.py
~~~

In PowerShell, use

~~~powershell
$env:PYTHONPATH = "src;."
$env:ST_WORKERS = "1"
python experiments/walk_radiate9.py
Remove-Item Env:ST_WORKERS
~~~

Leave the variable unset for the original defaults. Use a positive
decimal integer in ASCII, without a sign or surrounding spaces.
Empty, zero and malformed values raise an error. A larger value requests
parallel execution, capped at the limit in the table. The setting is
read when each runner starts its work. It does not set BLAS thread counts.

| Script under experiments/ | Default workers | Limit |
|---|---:|---:|
| walk_radiate9.py | 4 | 4 |
| walk_radiate9_mutants.py | 1 | one per edit (35) |
| walk_crossed_differential.py | 4 | one per case (9) |
| walk_crossed_ref_mutants.py | 1 | one per edit (24) |
| walk_instability.py | `min(9, os.cpu_count() or 1)` | 9 |

The two mutation checks already run serially by default. Selecting
one worker there mainly lets a single shell setting work across a batch.
The XB-9b replay command with the `report` argument reads completed
local cases synchronously. It never starts a pool or recomputes those
cases, regardless of the worker setting. Use only records produced
in your own fresh working directory.
