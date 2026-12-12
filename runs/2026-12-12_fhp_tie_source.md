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

## Replication (preregistered in e922281, seeds 800..831; about 14:34 to 14:52 ET, 18 min on 4 cores)

Raw values `runs/2026-12-12_fhp_tie_source_replication.json`. The ledger-hash arm now runs on
`experiments/c/fhp_kernel_ledger.c`, which includes the C ledger `impl/c/stledger.c` and calls its collision rule
and hash; the tests check it bit for bit against the Python engine with the full tie bits. It is 4.6 times
faster than arm B's engine, which paid for five times the ticks.

```
L = 64, 32 runs per arm (seeds 800..831); ledger hash arm C 1500000 ticks per run, kernel arm 3000000:
R-E0: c_B(0) = 0.25007 ± 0.00011 (exact 0.25)  ->  PASS
R-E1 nu64: ledger hash 0.6971 ± 0.0020; kernel 0.6985 ± 0.0017; difference -0.0014 ± 0.0026 (limit 0.01)  ->  SAME (no difference detected)
R-E2 X = sum c(8..32): ledger hash 0.0631 ± 0.0011; kernel 0.0643 ± 0.0010; difference -0.0012 ± 0.0015 (limit 0.004)  ->  SAME (no difference detected)
- slow transient on the ledger's own bits: X_B - Boltzmann (0.0377) = +0.0254 ± 0.0011: excludes 0
- lags 1..64 where the arms differ by more than the 95% interval: 0 of 64 (about 3 expected by chance); largest ratio 0.87 at lag 14
- c(1)/c(0): ledger hash 0.6835, kernel 0.6835 (Boltzmann 0.6836)
- pooled over both runs, nu64: ledger hash - kernel = -0.0001 ± 0.0023 (1.96 standard errors)
- pooled over both runs, X: ledger hash - kernel = -0.0003 ± 0.0013 (1.96 standard errors)
```

## Reading it (Claude, 2026-12-12, about 14:55 ET)

1. **By the rule fixed before the replication, the first run was a chance excursion and the kernel stands.** With
   five times the hashed ticks, both differences are inside their intervals and have the opposite sign to the
   first run (-0.0014 ± 0.0026 and -0.0012 ± 0.0015). Pooled, the Green-Kubo sum to lag 64 differs by -0.0001 ±
   0.0023 between the ledger's BLAKE2b bits and the kernel's PRF bits: no difference at a resolution of 0.3% of
   the viscosity. This is failure to find a difference at that resolution, not proof of identity.
2. **The first run is still reported as what it was**: a registered test that returned DIFFERENT. Two things make
   the chance reading reasonable besides the replication: its two statistics share most of their noise (nu64
   contains X), so it was one two-standard-error event, not two; and neighbouring lags of c(t) are strongly
   correlated, so "12 of 64 lags outside" is far fewer independent excursions than it looks. Neither argument was
   registered; the replication was.
3. **The slow non-Boltzmann transient is a property of the ledger's own gas.** On BLAKE2b tie bits the stress
   memory over lags 8..32 exceeds the Boltzmann value by +0.0254 ± 0.0011 (23 standard errors; first run +0.0297
   ± 0.0031). PR 32 had found this transient only on the PRF kernel. The first tick of memory, c(1)/c(0), is
   0.6835 on both and 0.6836 in theory.
4. **What this licenses.** PR 32's fluctuation numbers (Green-Kubo plateau near 0.700, the slow transient, the
   failed b = 2A prediction) were measured on PRF bits. Up to lag 64 and at L = 64 they now have a direct check
   against the ledger's bits. Longer lags and larger boxes are still covered only by the viscosity calibration K
   of PR 32. The C ledger-hash kernel makes larger checks affordable: 13,800 ticks per second per core at L = 64
   (about 57 million cell-ticks per second, a tenth of the PRF kernel).

## Limits

- L = 64 and lags up to 64 only. Both arms share the finite-size shift (nu64 = 0.698 here against 0.6995 at
  L = 256), which is why the comparison is between arms and not with the large-box value.
- The two arms of the replication share start states but nothing else; the first run and the replication share
  nothing.
- A difference below about 0.002 in the Green-Kubo sum would not have been seen.
- Build note: both registered runs used the C ledger-hash kernel built at -O3 (13,800 ticks per second per core).
  CI's compiler reports a false overflow warning at -O3 inside a ledger function this kernel does not call, so
  the script now builds at -O2 like the ledger's own tests (9,900 ticks per second). The states are bit for bit
  the same either way (tested against the Python engine at both levels locally, at -O2 and under the sanitizers
  in CI).
