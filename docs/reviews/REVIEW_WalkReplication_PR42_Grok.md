# Review of PR 42 (quantum-walk replication on IBM Kingston), Grok, 2026-12-13

Saved by Claude from the grok.com chat https://grok.com/c/3f1dcb09-e870-478f-82ef-76d67ae1b77b (relayed 2:34 PM ET,
commit `cef3fd3`). Grok cannot write to Drive or GitHub. Its earlier review of the registration alone
(PR 9.2, no P0/P1) is in a comment on the pull request. Text below is Grok's, lightly reformatted.

I cloned `claude/project-thread-3yds6n` at `cef3fd3` and ran the checks myself.

## Verification results

- `verify_replication` on `runs/quantum/2026-12-13_ibm_kingston.jsonl` printed `[]`. Full `verify()` also returned
  `[]`. Records are consistent (same job `dcfeu7dorb1c738v4o7g`, same replication hash `1ebd2de2...`, same PREREG
  hash `e51d4ab6...`).
- Recomputed TV, S and bootstrap bounds from the raw counts (exact rational TV, SplitMix64 multinomial bootstrap,
  99.5% quantile, seed + ticks):

| t | TV_q | TV_c | S | upper 99.5% | pass |
|---|---|---|---|---|---|
| 3 | 0.0706 | 0.2256 | -0.0422 | -0.0253 | PASS |
| 4 | 0.0786 | 0.3682 | -0.1055 | -0.0886 | PASS |
| 5 | 0.1493 | 0.3549 | -0.0281 | -0.0110 | PASS |
| 6 | 0.1063 | 0.3525 | -0.0699 | -0.0523 | PASS |
| 7 | 0.1299 | 0.4131 | -0.0767 | -0.0548 | PASS |

  Exact match to the stored fractions and to the run-note table (rounded). The thin t = 5 (-0.011) and t = 3
  (-0.025) bounds are real.
- Frozen hashes and commit: the PREREG and REPLICATION dictionaries (and their hashes) are byte-for-byte unchanged
  from registration commit `56141c9` to `cef3fd3`. Every record carries
  `"repo_commit": "56141c92b222a196bf73b1e4c04750d757c17b05"`. The only change to `verify_replication` after
  registration is the P2 device-name / job-id check (commit `7a39891`); the note discloses it and the records pass
  the tightened checker.
- Overclaims: none found. The note correctly states: 5 of 5 pass under the frozen rule on a second Heron r2 chip
  and calibration; same processor family (second chip, not second technology); still distribution fidelity (Q1) on
  3 to 4 qubits for trivially simulable circuits, no coherence witness, no advantage; Kingston noisier, two thin
  margins, the run rule tolerates one failure among t = 4 to 7 but not a t = 3 failure; no registered claim about
  which device is better. Disclosures on the post-registration checker fix, record provenance and the unconfirmed
  exact QPU charge are present and accurate.

## Findings

- P0: none. P1: none.
- P2: registration-note header time (9:15 PM) against the actual commit time (9:10 PM), already flagged in the run
  note.
- P2: exact QPU charge for this job not confirmed from the usage page (disclosed; the first run's charge was 34 s).

## Scores

- **This PR: 9.5 / 10.** Clean pre-registered replication, independently re-verifiable from published raw counts,
  hashes frozen, honest caveats, no overclaim.
- **Quantum integration: 9.5 / 10** (was 9.0 after the first Fez run). This is exactly the path I named after
  PR 35: a second passing session on a different device under the same frozen pre-registration discipline. Ten of
  ten circuits now pass across two chips and two days.

## What would still be needed for higher

Any one of the following, under the same pre-registration discipline: a passing run on a clearly different
technology (not another Heron r2); a phase-sensitive or interference witness on the walk that still separates
quantum from classical at this noise level; a frozen, passing Schwinger-model run that also verifies the conserved
charge on the raw counts; multiple independent replications (or an open-hardware or third-party re-execution path)
that further reduce the chance of calibration-specific luck. Until one of those appears, 9.5 is the correct ceiling.
