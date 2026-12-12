# Output of experiments/quantum_bootstrap_coverage.py (full mode), 2026-12-12; discussion in runs/2026-12-12_walk_hardware_run.md

# Bootstrap coverage at the boundary S = 0 (2000 replications per row, 8192 shots, 1000 resamples)

| t | boundary direction | false-pass at 95.0% bound | false-pass at 99.0% bound | false-pass at 99.5% bound | false-pass at 99.8% bound |
|---|---|---|---|---|---|
| 3 | mix-classical | 0.0270 | 0.0035 | 0.0025 | 0.0010 |
| 3 | mix-uniform | 0.0540 | 0.0110 | 0.0055 | 0.0030 |
| 3 | mix-reachable | 0.0500 | 0.0100 | 0.0060 | 0.0045 |
| 3 | mix-flip | 0.0465 | 0.0105 | 0.0050 | 0.0020 |
| 4 | mix-classical | 0.0385 | 0.0055 | 0.0035 | 0.0020 |
| 4 | mix-uniform | 0.0100 | 0.0015 | 0.0005 | 0.0000 |
| 4 | mix-reachable | 0.0560 | 0.0130 | 0.0070 | 0.0030 |
| 4 | mix-flip | 0.0475 | 0.0120 | 0.0065 | 0.0040 |
| 5 | mix-classical | 0.0180 | 0.0030 | 0.0015 | 0.0010 |
| 5 | mix-uniform | 0.0075 | 0.0005 | 0.0000 | 0.0000 |
| 5 | mix-reachable | 0.0400 | 0.0080 | 0.0045 | 0.0020 |
| 5 | mix-flip | 0.0460 | 0.0090 | 0.0045 | 0.0010 |
| 6 | mix-classical | 0.0420 | 0.0075 | 0.0045 | 0.0025 |
| 6 | mix-uniform | 0.0230 | 0.0045 | 0.0020 | 0.0010 |
| 6 | mix-reachable | 0.0440 | 0.0100 | 0.0065 | 0.0040 |
| 6 | mix-flip | 0.0440 | 0.0075 | 0.0045 | 0.0025 |
| 7 | mix-classical | 0.0465 | 0.0095 | 0.0030 | 0.0015 |
| 7 | mix-uniform | 0.0305 | 0.0055 | 0.0030 | 0.0010 |
| 7 | mix-reachable | 0.0285 | 0.0050 | 0.0040 | 0.0030 |
| 7 | mix-flip | 0.0470 | 0.0070 | 0.0040 | 0.0015 |

Worst per-circuit false-pass rate: 95.0% bound 0.0560, 99.0% bound 0.0130, 99.5% bound 0.0070, 99.8% bound 0.0045 (budget 0.01 per circuit).  19 s
