# How much simulated noise can the four-site test tolerate?

**FROZEN, 24 December 2026** (status-only commit after two outside reads: Grok
freeze, Gemini freeze with three wording edits, applied; the file keeps its draft
name so links stay valid). The control is `schwinger-n4-noise-v1`. No control result is claimed here. The Kingston
hardware v1 failure and the earlier Fez and Torino snapshot rehearsals were
already known. This control leaves both hardware registrations unchanged.

## What we will compare

A classical computer will simulate four saved IBM calibrations in order
(Fez, Torino, Marrakesh, Kingston). Each uses its own circuit layout and Aer
noise model. The table will show the calibration's average reported error
over the CZ gates actually used, counting repeated gates each time. These
models also include other errors, so their averages do not put them on the
single-error curve below.

We then keep the compiled Fez circuits fixed and replace all snapshot noise
with one effect. After each two-qubit CZ gate, the pair is replaced by the
maximally mixed state with probability 4r/3, where r is the average two-qubit gate
error (exact for a two-qubit depolarizing channel; the one-qubit factor would differ). We test 0.002,
0.004 and 0.008 in order, with ideal readout and single-qubit gates. Each
batch starts with simulator seed 2026. The transpiler seed is 11.

**Primary answer.** Report the lowest tested r with a verified FAIL, or NONE
if all three pass. Report all seven rows, including any later PASS; the four calibration snapshots
are descriptive only and do not enter the primary answer. Missing
or invalid data prevent a decision. A failure at the first point gives no
lower passing point. One seeded run per setting cannot locate a continuous
threshold or estimate how often a device would pass.

## What counts as agreement

Each model gets six science circuits at ticks 2 through 7, then an all-zero
and an all-one readout check per tick on the same qubits. Each circuit gets
16,384 shots. We keep measured charge-zero shots for scoring and report the
rest. Discarding more than half at any tick fails that tick.

A PASS requires all 17 hardware tests with their original allowances for
finite samples. At all six ticks we check particle density and the distance
to the predicted distribution. At ticks 3 through 7 we also check that the
prediction beats the model with the electric field removed. A FAIL means at
least one condition was not met. The shot-noise bound applies per model under
independent, identically distributed shots. It gives no joint guarantee
across the seven rows.

A PASS shows that the retained outcomes met the rule under this simulation.
It cannot identify the underlying quantum operations or establish device
fidelity. A simulated FAIL can show that a modeled error suffices for a miss
in this run. It cannot explain the Kingston miss by itself. A snapshot is
a model of a past calibration. Neither outcome is a hardware result.

## Reproduction

Use an editable install with the hardware-plan extras, Qiskit 2.6.3, IBM
Runtime 0.52.1, Aer 0.18.4 and qiskit-qasm3-import 0.6.0. Run
`python experiments/schwinger_noise_run.py --dry-run` for a separate 64-shot
Fez smoke test. Add `--out` with a new directory to retain its files.

Only after freeze, from a clean commit, run
`python experiments/schwinger_noise_run.py --out runs/quantum/schwinger-n4-noise-v1`.
Keep every JSONL chain, calibration or channel description, and state file.
The runner checks the saved counts, links and circuit texts before reporting.
Preserve partial files on interruption and report the interruption. Do not
selectively repeat models or change seeds.
