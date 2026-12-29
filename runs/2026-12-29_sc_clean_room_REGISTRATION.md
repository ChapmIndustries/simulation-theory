# SC | Independent transition and receipt replay

Local prospective seal, 2026-12-29. Baseline ffaf685384243d64abda939d0622c4246b387886.
The source of the brief is 537620599bf3a252bad7fe582c17efeb22850a16.
These are implementation checks. Existing RM-7 and RM-8 reports, targets and
the reported UF survivor are known. This is not a new chemistry forecast.

## Frozen contract-only modules

- 30f21f45a5a9f63b572ee1af643053984784493778dc575e30c30e42b9eb9586  impl/heat_bath2_ref.py
- 8da3454e760693cfb3f6c50e17c7d93b10dd163d6fe9dd337f3d1d3fc640b5f8  impl/reactive_md_v06_ref.py

These bytes were hashed before opening the implementations. Inputs for
the laws were the two named contracts and the v0.2 and v0.4 gas contracts
they incorporate. The layers share independently implemented gas arithmetic.
Freeze these two files throughout. Use a separate adapter for test fixtures,
hex conversion and iteration. Seal this file before any trajectory or test.

## Predictions and decision rules

1. RM-7. Use mixture_shell.genesis() and default HeatBath v0.2 with each
   seed 291207 and 291208. Use independent chains from the same tick-zero
   fixture. Compare complete gas, law and accounts, gas roots and ledger roots
   at genesis and every child through 4096 inclusive. Match registered
   ignition and switch gas roots. Hash consecutive raw gas and ledger
   digests separately, including genesis. Expect no hits through 4096.
   Separately continue both chains through 4160 for 64 active transitions
   each. Require a hit on each extended path and the same equality tests.
   Report counts and peak absolute signed defect. Apply the RM-7 0.96 eV
   screen (100 times peak numerator <= 96 times 4BU) descriptively to each
   prefix. Do not infer the result of a full-run science gate.
2. RM-8. For each of H0, H5, H11, water start with the registered tick-zero
   staggered fixture (chem_resolution.genesis at n=8), independently compute
   the cross reference and use 1/10 eV for hot H, 1/100000 eV for water.
   Compare genesis and 65536 consecutive blocks per case against the
   repository Python map (fast=False). Compare every child frame, policy,
   reference, state root, receipt parent, counts, nine A, eight H and
   posting root. Check the two published streams by SHA-256, first over
   consecutive raw child state digests, second over successive count bytes
   followed by raw posting digests. Neither includes genesis. Check inverse
   replay of the first 16 receipts per case. M384 and timing are out of scope.
3. Predict exact equality on every pair and published digest. Print every
   difference with case, index, and both roots. Continue separate chains
   without resynchronizing. An unexplained exception, rejection, missing
   row or truncated run cannot pass. Preserve failures, including tooling
   errors. No seed substitution, after-the-fact edits to the frozen laws
   or choice of a favorable backend. Auxiliary worked examples, sensitivity
   checks and API-domain probes are diagnostic, separate from the streams.
4. UF A5. Compare the complete v0.4 test module clean and with only the
   upper increment limit doubled, before and after adding a test. Expect
   both old suites green, amended clean green and amended mutant red only
   at the new test. Use a two-H pair with an erroneous zero drift at 3/4
   of a position unit and an admissible exact tie at 1/2. Preserve the
   true work identity and test the live inequality. A failure to import
   or collect never counts as detection.
5. Distinguish per-step law admission from accumulated experimental
   accuracy using the exact registered comparator. Do not change old laws.
   Keep total work under about 7200 CPU seconds. Report CPU use and any
   incomplete coverage. Run ruff and mypy on delivered Python files.
