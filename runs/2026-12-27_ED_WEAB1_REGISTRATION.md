# ED | Second reading of WE-AB-1 | 27 December 2026

This is a prospective protocol for an offline reanalysis of an existing job.
The hardware data already exist. This local hash gives no independent timestamp.
I read the brief at 7fcc130395492df4e80366ae3f8d29a83b3130f1, the frozen plan,
the directory inventory and the common draw definition in record_engine.py.
I have not read the counts, published result or either restricted module.
No provider access, submissions, external credentials or changes to evidence.

## Inputs and prediction

Use 9adeaa0a17b1d5ea05676b248ac9ef6a8f6e7bc0. Trust the bytes of
runs/2026-12-26_gauge_walk_hw_REGISTRATION.md with SHA-256
7a9226aa12cbef7fc8bbe69fc0a2e35621c6d1cf91e5d731d709147a8237dc41.
Read runs/2026-12-27_WE-AB-1_ibm_fez/. Expect complete, consistent local
evidence, science PASS on each of the first three entries, signed contrast
above 0.84 and agreement with the published result. Expect insufficient
evidence to authenticate origin. Retain all discrepancies. A successful
recount is not an independent replication of the experiment.

## Decision rules

* Check every listed byte digest, coverage, uniqueness, full intent digest
  (brief supplies fd7ab73a...314ad, bind the expansion to this Git snapshot),
  journal, receipt, status, usage, raw reads and log. Compare all readings
  without pooling or picking by score. A pending usage may be reconciled by
  a final value for the same job. Require final reported usage at most 20 s.
  Check available provenance fields, options, software claims, device choice
  and calibration. Distinguish observed mismatches from unverifiable claims.
* Require one ordered ibm_fez batch on physical wire 0. Match all five
  exact native UTF-8 texts by recomputed SHA-256 against the frozen table,
  verify the compact ordered manifest, labels, gates, measurement, depths,
  one-bit bins and 8192 shots per entry. Derive n0,n1 from the most granular
  raw evidence available in each read. Identify limits on that recount.
  Cross-check redundant evidence against raw before using any stored score.
* Use a stand-alone standard-library implementation. For X_0, X_pi, single_0
  the ideal zero counts are 8192, 0, 4096. Use absolute errors in shots,
  divided by 8192. For one-based i draw 1000 groups of 8192 consecutive
  SplitMix64 samples with seed 20261225+i and counter starting at 1.
  Multiply-high maps to [0,8192), drawing zero iff the index is below n0.
  Sort absolute errors from the same ideal, take rank 995 (one-based).
  B = max(observed, rank 995)/8192 + 1/50 must be strictly below 1/10.
  Use exact arithmetic. Report signed (X_0 zeros - X_pi zeros)/8192 as
  a forecast check only. Require full all0 and all1 counts, no value gate.
* Inconsistent, incomplete or over-budget required local data imply INVALID.
  Otherwise a science miss is FAIL and all three successes give local PASS.
  Report separately what independent provider, witness or approval records
  would be needed for attribution. Missing external confirmation leaves
  origin unverified. Do not infer a new authority to launch from these data.
* Exercise damaged copies and boundary cases. Record the reader hash, run
  it twice, compare output, and hash the independent analysis including
  stdout and stderr before opening the published note. Then compare all
  available counts, scores, contrast and verdicts. Explain differences.
  Never import or run the project verifier. Leave restricted sources closed.
  Report the local evidence decision, scope and limitations in plain English.
