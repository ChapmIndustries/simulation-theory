# CE | Matched Fez timing probe and 15 s decision

2026-12-30. Brief 6d2aa63, source f429d0f95e4fa380fa213f0b8a350442af391db9.
Freeze these UTF-8 bytes with final LF by SHA-256 before CE execution.
Local timestamp only. Prior AA/BC targets, historical run notes and
public documentation were visible. No IBM service, credentials, live
refresh, dry run or submission during development. No ledger changes.

## Minimum matched job

Use the ZD registration, packet, software and native manifest in
gauge_walk_hw4.py unchanged. Require the BC checks, exact 12 ordered
native exports (k2z through k6p, all0, all1), layout [2,3,4], no
parameters, routing none, optimization 0 and seed 11. One submission of
one list of 12 scalar PUBs to the pinned server_side.SamplerV2 in job
mode on ibm_fez, Heron r2. Exactly ONE shot each. This is the minimum
positive shot count retaining the complete instruction payload. Require
one subjob. Use initialized qubits, default backend repetition delay,
classified bits, no DD, twirling, mitigation, extra circuits or retries.
Set max_execution_time=2 and private=False for independent readback.
Never score or pool these samples. The 12 x 3072 experiment is separate
and cannot be sent by this script.

Predict the reported charge conditionally using the 100-shot 2 s Bell
observation in runs/2026-12-12_walk_hardware_ibm_fez.md. Treat 2 s as
a point, deduct 100 x 350 us and add W = max(12 x 350 us, sum(t_i)),
where t_i are the current BC inclusive shot estimates rounded up to ps.
Thus the matched low-shot forecast is 1.965 s + W, expected 1.9692 s.
Assumes transferable fixed cost and comparable shot costs. Payload,
calibration, software and reporting resolution can invalidate it.
IBM's separate default model gives 2 s + W, expected 2.0042 s. Never
round this down. No nonempty job meets 2 s under that baseline alone.
Do not infer a physical upper bound from either estimate or a timer.

For submission require independent evidence for one probe subjob and
a supported overhead estimate H. Require max(H, 1.965 s) + W <= 2 s.
With W=4.2 ms this requires H <= 1.9958 s. Without support for the
lower overhead, HOLD. The historical report alone is insufficient.
Pin the exact reviewed plan, source, calibration, Open instance and
external evidence by digest. Require explicit probe permission, a
witness, a separate physical budget and both project and account
capacity for at least 22 s (2 plus a protected 20) with concurrent
commitments covered. Confirm the current calibration is <=24 h old.
One exclusive durable intent before sending. Record the receipt. If
uncertain, reconcile out of band, never repeat. Collect only the same
receipted job. The witness must retain independent evidence and
reconcile any discrepancies. No assertion file authenticates itself.

## Conditional hw4 time decision

Use integer picoseconds. Require the same current audited plan and
calibration, provider identity, inputs, one classified three-bit sample
per PUB, one span covering all 12, DONE and complete, finite positive,
consistent final job.usage() and metrics charge U. Round U upward.
A single span is only a consistency check. Require independent
partition evidence for both shot counts. A single job ID, a backend
limit or a span cannot prove one billed subjob at either size.

Freeze nonnegative upper allowances E for metering shortfall and D for
any additional overhead or unmodelled work when transferring from the
probe to hw4. Include reporting precision, drift, extra loading and
shot-dependent effects. Require external justification for each,
including zero. Unknown values, an undocumented rounding assumption,
split, missing evidence, plan drift or any ambiguous result mean HOLD.

    B = max(36,864 x 350 us, 3,072 x sum(t_i))
    A = max(2 s, U + E + D)
    T = A + B

Use the entire probe charge as overhead, deduct no estimated work.
GO for the hw4 timing screen only if all evidence above passes, BC
passes, U <= 2 s, A <= 4 s, T <= 15 s and at least 20 s remain for
hw4. Equality passes. A charge above the probe target is a deviation
and HOLD. At B=12.9024 s the adjusted limit is 2.0976 s. At U=2 s,
E+D can be at most 97.6 ms. No post-hoc change of allowances or retry.
One observation supplies no statistical assurance or proof of transfer.

Launch remains HOLD until the ZD and AA gates are independently cleared,
including current timings <=400 us each, overhead <=4 s, one subjob,
physical <20 s, both budgets, 19 s option and acceptance limits,
reviewed release, independent witness and Chris's separate approval.

## Offline reproduction

Expect pinned FakeFez longest 261.304 us, serial 11.602260992 s,
shortcut 14.9024 s, numerical margin 0.0976 s, launch HOLD. Verify
with the real local SDK and run native-free tests with stubbed service,
including the one-picosecond boundary, drift, missing evidence, pending
usage, duplicates, ambiguous send and no accidental submission. Run
Ruff and mypy. Never infer live timing, allocation or authorization
from a local PASS.
