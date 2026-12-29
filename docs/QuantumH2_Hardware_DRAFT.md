# QuantumH2 on ibm_fez | DRAFT | UNRUN

**No approval to submit.** This plan uses one physical qubit for the
whole experiment. No device snapshot, current availability, live timing,
calibration or measurement is asserted here. The
[registration](../runs/2026-12-29_quantum_h2_REGISTRATION.md) fixes the
logical experiment and noise forecast. Physical execution requires a
separate approved manifest before collecting data. The only compilation
tested in SD used a local synthetic target.

## Logical payload

Use [h2_draft.py](../src/simtheory/quantum/h2_draft.py) with Qiskit.
Each row specifies **two** circuits in the indicated order, each with a
fresh |0⟩, a single classical bit c[0] and 1,536 shots. Z applies Ry(θ)
and measures. X applies Ry(θ), then H, then measures. Both measure q[0]
into c[0]. There is no circuit for the identity. Angles below are displayed
in radians. Generate full binary64 values with settings().

|Å|Z name|X name|θ|
|---:|---|---|---:|
|0.40000|h2_00_Z|h2_00_X|−0.118855539760311|
|0.50000|h2_01_Z|h2_01_X|−0.143809242909528|
|0.60000|h2_02_Z|h2_02_X|−0.174056540100077|
|0.70000|h2_03_Z|h2_03_X|−0.209734573981757|
|0.74144|h2_04_Z|h2_04_X|−0.226152585255770|
|0.80000|h2_05_Z|h2_05_X|−0.251044663455641|
|0.90000|h2_06_Z|h2_06_X|−0.298400685190928|
|1.10000|h2_07_Z|h2_07_X|−0.413771384000410|
|1.40000|h2_08_Z|h2_08_X|−0.640649890709813|
|1.70000|h2_09_Z|h2_09_X|−0.901035053698650|
|2.00000|h2_10_Z|h2_10_X|−1.133140646895700|
|3.00000|h2_11_Z|h2_11_X|−1.495837921030654|

Offline payload construction with an already supplied local Qiskit
Target and a locked physical index is as follows.

    from simtheory.quantum import h2_draft as sd
    logical = sd.circuits()
    isa = sd.compile_offline(target, physical)
    pubs = [(circuit, None, sd.SHOTS) for circuit in isa]
    assert len(pubs) == 24

Keep one SamplerV2 job in ordinary job mode. Initialize for every shot.
Disable twirling, dynamical decoupling, extra calibration circuits, error
mitigation and automatic repeats. Use no adaptive optimization. For each
result in order, obtain the two raw counts from the single classical
register c, treat an absent binary outcome as zero only after verifying
a complete 1,536-shot record, and reject extra outcomes or registers.
Keep the original bit arrays and both counts. Bit 0 contributes +1.

## Timing and physical lock

The [public usage estimate][timing] allows about 2 s per sub-job plus
repetition delay and circuit duration per shot. The quick planning
assumption is 350 µs total per execution, for example 250 µs delay and
100 µs for initialization, gates and readout. These are estimates.
The 24 × 1,536 = 36,864 shots cost 12.9024 s at this rate. With overhead,
one sub-job costs **14.9024 QPU s**, two 16.9024 and three 18.9024.
Four would cost 20.9024 s and are forbidden. Queue time is separate.
SD consumed zero QPU seconds.

Before any later approved attempt, use a reviewed, dated ibm_fez snapshot.
Among working qubits supporting all compiled instructions, take the lowest
reported readout error breaking ties by smallest index, record the choice
once and never reselect on results. Freeze target digest, qubit, software
versions, compiled QPY bytes and hashes, options, job layout, counts
schema, shot budget, registration digest and operator approvals. Use
optimization level 0 and seed 29. Confirm the final measurement, sole
active physical wire, and equivalence of logical and compiled one-qubit
probabilities after removing idle wires. Recheck the duration including
reset, measurement, delay, overhead and any splitting. Use at least the
nominal 350 µs per shot in planning. Stop on an unknown bound, estimate
≥20 QPU s, unavailable backend, discrepancy or missing approval.
One attempt only. Never substitute a backend or add retries.

## Registered predictions

This is a hypothetical independent channel with fixed parameters, not a
calibration of Fez. After each ideal circuit mix the state with 0.4%
maximally mixed state, then independently flip the classical result with
probability 1.25%. The combined visibility is 0.9711. With d = hypot(z,x),
the two zero probabilities are (1−0.9711 a/d)/2 for a = z,x. Keep I0
unchanged. For each basis use m = 2 n₀/1536 − 1. The estimated energy is
I0 + z mZ + x mX. Its expectation is I0 − 0.9711 d and the standard
deviation in Eh is the square root of the sum of
4 a² p₀(1−p₀)/1536 for the two independent batches.

The table gives total means in Eh, potentials relative to the **ideal**
two-atom reference in eV, one standard deviation from shots in eV, and
inclusive accepted zero counts. The intervals use full precision.

|Å|p₀ Z|p₀ X|mean Eh|mean V eV|SD eV|Z zeros|X zeros|
|---:|---:|---:|---:|---:|---:|---:|---:|
|0.40000|0.98212444|0.44242547|−0.87405306|1.608482|0.277711|1491–1523|620–740|
|0.50000|0.98053779|0.43041386|−1.02110627|−2.393039|0.252039|1488–1521|602–721|
|0.60000|0.97821352|0.41591293|−1.08729395|−4.194098|0.232928|1484–1519|580–699|
|0.70000|0.97490976|0.39890835|−1.11134263|−4.848496|0.219472|1477–1515|554–672|
|0.74144|0.97318611|0.39112525|−1.11390392|−4.918192|0.215246|1474–1513|542–660|
|0.80000|0.97032968|0.37938161|−1.11266872|−4.884580|0.210354|1469–1509|525–642|
|0.90000|0.96409252|0.35725221|−1.10182670|−4.589554|0.204219|1457–1502|491–607|
|1.10000|0.94457492|0.30477719|−1.06458556|−3.576171|0.196203|1422–1477|413–524|
|1.40000|0.88926907|0.20977871|−1.00468498|−1.946193|0.181356|1327–1403|274–372|
|1.70000|0.80142888|0.11934342|−0.96250300|−0.798363|0.152157|1182–1278|145–223|
|2.00000|0.70578447|0.06021420|−0.94037269|−0.196167|0.114956|1029–1138|65–122|
|3.00000|0.53636198|0.01581346|−0.92496028|0.223226|0.054119|764–884|11–41|

The identity stays fixed as the measured part shrinks. This raises each
mean by 0.0289 d Eh. At 3 Å the predicted mean relative potential is
positive even though the ideal curve remains slightly negative. At
0.74144 Å the noise bias happens to move the result closer to the
empirical depth. This would be error cancellation. Neighbouring means near
the well differ by less than their shot noise, so these settings do not
resolve the minimum precisely.

## Verdict rule

Check authorization, unique job identity, backend, physical record,
circuit correspondence, settings and shot counts before scoring. Save
the original provider record and attempt log even on failure. Invalid
records are INVALID. No job is UNRUN. The helper check_counts accepts
ordered Counts(name, zero, one) records and checks the **numerical** gate
only. It cannot authenticate a job. For valid records use the inverse
binomial CDF endpoints at 0.05/48 and 1−0.05/48. A miss in any of the
24 settings is FAIL. Otherwise PASS. The per-tail choice bounds family
false rejection by 5% under the model. No second test on the 12 means,
post-selection, atom recalibration or channel refit is permitted.
A pass establishes compatibility with this model and shot count only.
Drift, coherent offsets and asymmetric readout can invalidate the model.

[timing]: https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/estimate-job-run-time
