# BC | UV regression checks and read-only WE-AB-4 preflight

30 December 2026. Brief 3086d90, source 2d8db97c21977fe142944b277604b79fa93eea67.
Freeze these LF bytes with SHA-256 before any BC test, mutant, calculation
or SDK run. This is a local record with known AA and UV reports, without a
trusted timestamp. No IBM calls, live credentials, jobs or ledger writes.

## Reproduction and acceptance

Use fresh processes for the seven UV targets on the base, then with the
additional assertions. Use pytest without native _qct or Qiskit for this
comparison. Run a clean control and one isolated substitution per process.
A detection requires a passing control and an assertion failure on the
changed law. Record both outcomes even if the original suite detects it.
The condensed UV note gives no patches. Use these literal edits.

* M5 and M6 change the constant default 1800 to 1801 and scheduled
  default 7500 to 7501 respectively. Check the no-argument laws against
  explicit RM5/RM7 inputs, including ledger binding and ramp boundaries.
* M8 changes the last argon DIAM 8 to 9. Exercise every pair index,
  distinguishing the public pair API from indexing in ordered frames.
* M9 changes HALO +100 to +101. Use a squared-distance lattice witness
  strictly between the old and new graph bounds and a nearby control.
* M10 adds one to the final rounded _term result, outside nearest.
  Expect existing anchor checks may already fail. Check a direct term
  and both zero paths. Probe the two early returns separately as extra
  variants, outside the six. Do not infer Grok's precise substitution.
* M13 changes the last spectator cutoff from 145 to 146. Compare the
  residual with the old law inside and in the newly admitted interval.

Expect all six to be detected after the change. Report deviations and
all skips. Run the package coverage gate (>=90%) with CI dependencies,
plus Ruff, mypy and isolated offline SDK tests. No law or frozen input edits.

## Hardware boundary

Only one prospective ibm_fez job. Verify the ZD registration, local
packet, three PASS decisions and twelve ordered logical/native exports
against the pinned manifest. Require [2,3,4], optimization 0, no routing,
seed 11 and exact wiring. Obtain valid current backend status, properties
and target on the live path only. Fail closed on missing data, faulty
active hardware, compilation drift or invalid timing. Use the registered
3,072 shots per circuit, default delay, three resets, all gates and
readouts in series, rounding each inclusive shot up to ps. Require each
<=400 microseconds. Both the 2 s serial model and the 2 s + 350 us per
execution shortcut must be <=15 s to pass the AA numerical screen.
Check 4 s worst-shot and 18.7456 s planning envelope separately. Retain
19 s execution and accepted-usage limits and the strict 20 s physical cap.

Predict pinned FakeFez exact exports, longest 261.304 us, serial
11.602260992 s and shortcut 14.9024 s. Exercise failures and arithmetic
without any service connection. A numerical GO qualifies for review only.
Keep launch on HOLD without independent one-subjob and overhead evidence,
physical and account budgets, reviewed implementation, witness and Chris's
explicit authorization. No preflight result grants permission to submit.
