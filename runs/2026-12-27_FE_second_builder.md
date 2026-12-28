# FE | WE-AB-2 second builder | 27 December 2026

**PASS for the registered local comparison.** Both constructions switch
the output from D+ to D− under inside π, restore D+ outside, and split
the two tagged outputs evenly. The two midpoint checks see the expected
pair and even parity. Every one of the 42 rounded mean forecasts agrees
with the draft and the packet. All three simulator decisions pass.
The one structural difference is a final synchronization on all1.

**NO-GO for freezing the hardware text verbatim.** The draft suffices
to reproduce the scored experiment. It leaves the final barrier on
the all1 control unspecified. The independent all1 has a final full barrier
and production has none. Both choices obey the stated depth, CZ count,
readout and ideal law. The extra barrier changes the exported text.
Adopt the production convention explicitly in a new revision and bind
the QASM and calibration hashes before a witnessed freeze. Keep the
existing rehearsal draft intact. This result conveys no permission to
submit a job.

## What was independent

Base 2688319f0f1e4514d2fa229800e6a20cd03a5aea. I fetched the required
files at the pinned commit, with matching Git blob IDs. The only project
texts used before the freeze were the named WE-AB-2 draft and QuantumWalk
v0.2 contract, beyond the brief. Public table predictions were known.
The registration, circuit builder and supplementary note are committed
by SHA-256 in the handoff. Local filesystem times on 27 December in
Eastern time provide the following sequence, without an external witness.

| Time | Event |
|---|---|
| 04:18:08 | FE registration digest recorded |
| 04:19:14 | Independent builder digest recorded |
| 04:19:21 | Exact run started and the two production files obtained |
| 04:19:39 | First production dry run started |
| 04:20:28 | Supplementary barrier comparison registered after source inspection |
| 04:21:23 | Separate FE noisy batch process started |

The original builder remains unchanged. It constructs the phase using
source-bit differences of oriented link exponents. For the closed loop
only the first six hops enter. The seventh hop reads each output link.
A sparse integer gate simulation and a separate coordinate walk agree on
all reachable probabilities. The tagged calculation uses disjoint sectors.
The four-bit Walsh transform checks MidX. Calibration and EM root encoding
were consulted after the freeze. The root comparison uses the published
LatticeEM byte convention on FE fields, so the encoding is a shared input.
The noise model and SDK are shared. Repeated seeded draws cannot serve as
independent experimental evidence.

The production program checks both statevectors before sampling. For
the supplementary FE run, the integer circuit and path checks preceded
sampling. The separate FE floating statevector audit ran after the
supplementary batch process had started. No samples were replaced. Both
commands are recorded below. The packaged --sample entry point performs
this audit first on future runs. No IBM service, account, hardware job or
real calibration refresh was used. No historical file or transcript was
modified. The historical XB, DB and EA workflows were outside this check
and were not rerun.

## Observations

The first three numeric columns are the signed switch, outside-control
and tag-control contrasts. Gap is C − max(|N|, |T|) − 4r. Excess subtracts
0.55 from that gap. Mid is the guarded midpoint statistic. The last column
is the largest count discrepancy, with its sign, relative to the rounded
mean. All decision inequalities used exact fractions.

| Snapshot | C | N | T | Gap | Excess | Mid | Largest residual |
|---|---:|---:|---:|---:|---:|---:|---|
| fake_fez | 0.917847 | -0.000732 | 0.009033 | 0.808813 | 0.258813 | 0.883594 | Xpi− -115 |
| fake_kingston | 0.931274 | 0.000000 | 0.007202 | 0.824072 | 0.274072 | 0.884082 | X0+ -102, Outside+ -102 |
| fake_torino | 0.853271 | -0.002686 | 0.009033 | 0.744238 | 0.194238 | 0.796436 | Xpi− -157 |

All 27 circuit instances agree on logical and native depth, ordered
entanglers, readout wires, exact 64-bin ideal laws and their scores.
The largest absolute probability error in 3,456 logical and native
bin checks is below 4.45 × 10⁻¹⁶. Each layout is the unique minimizer
of the specified cost. Of the 54 comparisons of exported texts, 48
match byte for byte. The remaining six are the logical and native all1
comparisons on the three devices. The comparison log shows every changed
line and both hashes. The extra barrier is redundant for the ideal
unitary, costs no counted depth and produced zero changes in the 221,184
paired six-bit observations. This does not predict how a physical
scheduler would treat that barrier.

Production stores the rounded forecasts as constants. FE instead
propagates the ideal law through six bit-flip channels, then applies the
CZ survival product including repeated edges. The computed means agree
after rounding. The model underestimates wrong-exit counts for X0, Xpi
and Outside on all three snapshots. For example, Fez Xpi had 109 D+
events against a prediction of 9. This is a model diagnostic. A pass
does not validate the mean model as a calibrated hardware error model.

The exact local replay compared complete packet bytes, including shot
order, the two QASM strings per circuit, all hashes, raw counts, timings
and decision records. Both fresh production directories have these files.

| Snapshot | Bytes | SHA-256 of the entire JSON file |
|---|---:|---|
| fake_fez | 479456 | 516b836eb24690ac57299c888e9893e90fe2ccbe27fb6c8cca7a4c1682ddd648 |
| fake_kingston | 479437 | f85993bfe7930b6e3a6007d8dd523c5b7b05b6f49457ec9b2bfc901cb9e96f13 |
| fake_torino | 477845 | 2002374d307a51896dc1429a8bded6dfffd569db5ab3afc6b4fbeab2d2609ed6 |

The seven walk circuits use these tick-zero EM roots.

| Cases | Root |
|---|---|
| X0, Tag0, MidZ, MidX | f2324d10b74eb6200f5d84c7004adac6e0765d1fb4fc4a8d0cdafb2a58d4c79e |
| Xpi, TagPi | b7ebfdec6255a1ff740853f4a7c0e74431ac21901698703681a1f4564827dbd1 |
| Outside | b853ed33a749289aa640b23be1f0cc1b052c072d84206a925b1ac15a7a727bb2 |

The two remaining circuits have null roots. The planning maximum is
27.8048 seconds for a single future batch on each candidate, below the
40-second ceiling. Actual QPU use is zero. Live calibration, allocation,
one-job feasibility, enforceable cap, a witnessed freeze and explicit
authorization remain separate gates.

## Proposed wording for the next draft

1. Use QuantumCircuit(6, 6) with default registers q and c, in the stated
   wire order. Emit gates within each logical mask or parallel H layer in
   increasing wire order. End each nonempty walk layer with a six-wire
   barrier, including the final mask, tag or midpoint basis layer. On the
   controls, prepare zero or apply X to every wire in one parallel layer.
   Put no barrier on either control. Measure wire j into classical bit j
   for j from 0 through 5. Export both circuits with the pinned default
   qasm3.dumps, retaining physical wire indices and the final newline.
2. Define the closed holonomy over hops 1–6 and list the exit links
   separately. Bind the tick-zero roots and the six snapshot hashes.
   Use target["measure"][(q,)].error for each bit and target["cz"][(u,v)].error
   once per applied CZ, preserving its original control,target order.
   Round only final expected scores, nearest integer with ties to even.
   Compute residuals as observed counts minus those rounded expectations.
3. Pin the complete software record including the Python patch release
   for exact JSON bytes. Use canonical compact sorted-key ASCII JSON with
   no trailing newline and compare the entire saved file. The seeded
   local reproducibility check cannot be required of a physical draw.

## Reproduction

Place the listed project files at the base commit. Use CPython 3.12.16,
NumPy 2.3.5, Qiskit 2.6.3, Aer 0.18.4, qiskit-ibm-runtime 0.52.1 and
qiskit-qasm3-import 0.6.0. The recorded pytest version is 9.2.0.
Use a fresh work directory under the repository root. The following
shell settings applied to the recorded commands.

    export PYTHONPATH=src:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
    export RAYON_NUM_THREADS=1 QISKIT_PARALLEL=FALSE QISKIT_NUM_PROCS=1
    export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1

Run the exact builder, the two production --dry-run commands into
distinct new directories, then the three --verify commands. Run the
layout check (`python experiments/weab2_layout_check.py`). For an audited FE batch in a single invocation use

    python experiments/weab2_compare.py --sample work/fe

This combines the two separately logged FE steps with the floating check
first. Run the test and comparison commands as logged. The optional
integration test edits temporary copies only. It exercises a changed
tag sector preserving ideal scores, a wrong readout X, a forecast change
and an order-only shot swap preserving histograms. The paired check
detects the swap even when two identical altered packets are supplied.
The full production --verify checks remain necessary for a seeded replay.
Generated packets and shot files can be regenerated by these commands.
The transcript includes separate exact stream hashes. An empty block
means zero bytes. All file-block hashes include the final LF.
