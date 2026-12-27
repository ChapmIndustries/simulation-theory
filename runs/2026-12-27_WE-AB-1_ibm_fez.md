# WE-AB-1 | Gauge-walk Aharonov–Bohm switch on IBM Fez | result

**Science PASS (pattern PPP). Hardware claim, origin UNVERIFIED until a
second reader corroborates the provider record.**

| Item | Value |
|---|---|
| Registration | [2026-12-26_gauge_walk_hw_REGISTRATION.md](2026-12-26_gauge_walk_hw_REGISTRATION.md), SHA-256 `7a9226aa…7dc41` |
| Reviewed commit | `90a0dfe61d47e8d31225123b31b226ca23bab987` (main, PR 117) |
| Manifest | `67b40681…2982c` |
| Intent SHA-256 | `fd7ab73a229fbd1ec3dce74d73bf35ad9aa61634e8386e036bacbfad2b0314ad` (equals SHA-256 of the archived `intent.json`) |
| Backend / job | ibm_fez, `dco937ss3rfc73bhjf80`, one sub-job, 5 × 8192 shots |
| Submitted | 2026-12-26 23:18 ET from Chris's PC (Remote Control session; approvals typed by Claude at Chris's request, under his 2026-12-26 standing OK for hardware tests) |
| QPU time | 13 s reported (estimate 16.336 s, ceiling 20 s); 277 s of the 600 s budget left |
| Bundle | [2026-12-27_WE-AB-1_ibm_fez/](2026-12-27_WE-AB-1_ibm_fez/), hashes in `SHA256SUMS` |

## What happened during submission

The live submit returned the job ID and then stopped with
`INVALID usage pending` and exit 2 (HOLD), because IBM had not yet posted
the usage figure. As the runbook requires, nothing was resubmitted. Two
later read-only collections (`read-dxvpfk60`, `read-unqs8joh`) returned
byte-identical raw results (SHA-256 `6bc104ba…e68f`); the first saw usage
0 s, the second 13 s. The log is kept in full in the bundle (Windows user folder name redacted to `<user>`; the log is not hash-pinned).

## Independent offline verification (cloud container, 2026-12-27 00:10 ET)

Clean checkout of main at `90a0dfe`, Python 3.12, the pinned NumPy 2.3.5,
Qiskit 2.6.3, Aer 0.18.4, runtime 0.52.1, qasm3-import 0.6.0:

    PYTHONPATH=src python experiments/walk_gauge_hardware.py \
      --verify job.json --job dco937ss3rfc73bhjf80 \
      --intent fd7ab73a229fbd1ec3dce74d73bf35ad9aa61634e8386e036bacbfad2b0314ad

    ibm_fez | HARDWARE CLAIM / ORIGIN UNVERIFIED | dco937ss3rfc73bhjf80 | QPU s 13
      X_0 n0=8093 n1=99 T=99/8192 U=31/2048 B=1799/51200 PASS
      X_pi n0=368 n1=7824 T=23/512 U=13/256 B=453/6400 PASS
      single_0 n0=4415 n1=3777 T=319/8192 U=221/4096 B=7573/102400 PASS
      all0 n0=8121 n1=71
      all1 n0=238 n1=7954
      contrast=7725/8192 pattern=PPP science=PASS
    EXIT 0

The PC run and this re-run agree.

## Reading

- With zero enclosed flux the packet leaves by detector D+ in 98.8 % of
  shots (ideal 100 %); with flux π it leaves by D− in 95.5 % (ideal 100 %).
  Changing only the link phases switches the exit, as the integer contract
  predicts. Contrast 7725/8192 = 0.943 against the registered noise-model
  expectation of about 0.84: better than predicted, within the pass bands.
- The one-arm control is balanced within its band (4415 vs 3777; readout
  bias towards 0 is visible in all0/all1 too, 71 and 238 flips).

## Limits (say these with the result)

- The registered circuit compiles the walk to **one qubit** (which arm is
  occupied), with **zero two-qubit gates**, depth ≤ 11. It is a faithful
  hardware run of the contract's interferometer, not evidence of a quantum
  advantage or of many-qubit coherence.
- One job, one backend, one calibration. No repeat on Kingston yet.
- Origin is unverified: a second person or agent should compare the job's
  provider record (inputs, shots, charge, history) with this bundle.

## Next

Independent provider-record corroboration (hand-off), a Kingston repeat
inside the remaining budget only if a reviewer asks for it, and a
multi-qubit (position-register) walk as the step towards quantum 9.
