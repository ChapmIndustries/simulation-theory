# Does the kernel's random-bit shortcut change the physics? Ledger hash against PRF, stress memory compared

Run 2026-12-12 (14:04 ET hourly run, Claude). Script `experiments/fhp_tie_source.py`; tests
`tests/test_fhp_tie_source.py`. First run preregistered in commit 625571b (seeds 700..731), about 14:17 to 14:32
ET, 14 min 43 s on 4 cores; raw values `runs/2026-12-12_fhp_tie_source.json`.

## First run (as printed)

```
L = 64, 32 runs per arm (seeds 700..731); ledger hash arm B 300000 ticks per run, kernel arm 3000000:
E0: c_B(0) = 0.25022 ± 0.00029 (exact 0.25)  ->  PASS
E1 nu64: ledger hash 0.7035 ± 0.0056; kernel 0.6976 ± 0.0016; difference +0.0058 ± 0.0058 (limit 0.01)  ->  DIFFERENT
E2 X = sum c(8..32): ledger hash 0.0673 ± 0.0031; kernel 0.0636 ± 0.0008; difference +0.0038 ± 0.0032 (limit 0.004)  ->  DIFFERENT
- slow transient on the ledger's own bits: X_B - Boltzmann (0.0377) = +0.0297 ± 0.0031: excludes 0
- lags 1..64 where the arms differ by more than the 95% interval: 12 of 64 (about 3 expected by chance); largest ratio 1.60 at lag 14
- c(1)/c(0): ledger hash 0.6835, kernel 0.6835 (Boltzmann 0.6836)
```

The registered verdict is DIFFERENT on both tests, each by about two standard errors. The replication below was
registered in the commit that first contains this paragraph, before any run on seeds 800..831.
