# WE-AB-2 | Can position coherence switch the exit? | 27 December 2026

**Frozen hardware registration for WE-AB-2 on ibm_fez.**
Base `f86e8c2043e01327e27598da114368f10250e0ab`. The EC rehearsal and
FE independent comparison are already public within the project. Their
local forecasts and decision thresholds are retained. They are prior
information for this hardware test. This freeze grants no launch authority.

Hash this file before submission

Use SHA-256 of UTF-8 with LF and final LF. Normalize Windows CRLF to LF.
Record this digest before any new reference calculation, compilation,
simulation or sampling. Archive the reviewed release commit and digest
with an independent witness before hardware access. A local hash alone
cannot establish when the text was fixed.

Two equal paths meet after six lattice steps. Flux inside the loop should
switch the exit. Moving it outside should restore the original exit under
the same device noise. Recording the path on a spare qubit should erase
the switch. Two more circuits look directly at the four position bits
halfway around the loop, before the paths meet.

## State and static geometry

Use [QuantumWalk v0.2](../docs/contracts/CONTRACT_QuantumWalk_v0.2.md).
Freeze a 12 by 10 LatticeEM vacuum at EM tick zero. Set bz[3][3] = f,
bz[3][8] = -f. For Outside move the positive face to bz[3][7].
Use f in quarter-turns, charge +1, Links.from_em, check the whole curl,
incident electric links, all faces touching the route and outputs, and
the snapshot root. A 3 by 3 square of faces is the smallest square with
an interior face touching no visited vertex. Its 12-site perimeter and
two distinct detectors fit four position bits. A 4- or 8-edge square
would put the flux against an arm.

Inject one real unit in E at (2,2). Mix E,N at ticks 1 and 7. At tick 4
swap E,N at (5,2) and (2,5). All other routes are identity. Use the
contract's integer step and check weight n0 times 2^mixes at every tick.
A goes east first, B north first. Read each oriented link, including
the exit hop. A minus B gives the counterclockwise loop sum modulo four over hops 1–6.
Only A picks up f in the inside gauge, on tick 5. At (5,5) the incoming
E,N values are 1 and i^f. Thus D+ and D- have Gaussian integer weights
|1 ± i^f|² over 4. For f = 0,1,2,3 predict (4,0), (2,2), (0,4), (2,2).
The outside loop gives (4,0). This test alone cannot resolve the sign of pi.

## Fixed code and shift

Physical order in the layout table is c,p0,p1,p2,p3,e. Read six classical
bits as e p3 p2 p1 p0 c, least significant c. Sites keep the same codes
at every tick. Codes 13 and 15 are unused. All unexpected outcomes count.
The path tag e starts at zero. The channel bit c distinguishes E=0,N=1
at injection, reunion and output. On disjoint arms the site and tick
identify the channel uniquely. Clear c reversibly there, so coherence
at tick 3 resides in position alone. Each shift below is a reversible
extension on the register of the specified contract hops on the reachable
modes. No claim is made for arbitrary off-path inputs or a general lattice
shift. Six of the eleven ordinary CX gates couple position bits directly.

| t | A site / code | B site / code | Ordered operations before mask | XOR mask |
|---|---|---|---|---|
| 0 | (2,2) / 0 | same | prepare zero | 0 |
| 1 | (3,2) / 2 | (2,3) / 3 | Hc, c→0, 0→c | 2 |
| 2 | (4,2) / 9 | (2,4) / 10 | 0→1 | 11 |
| 3 | (5,2) / 1 | (2,5) / 14 | 1→2, 2→3 | 8 |
| 4 | (5,3) / 12 | (3,5) / 11 | 2→3 | 13 |
| 5 | (5,4) / 4 | (4,5) / 5 | 1→2, 0→1 | 8 |
| 6 | (5,5) / 8 | same | 0→c, Xc, c→0 | 13 |
| 7 | D+ (6,5) / 6 | D- (5,6) / 7 | Hc, c→0 | 14 |

Numerals on arrows mean position bit indices. Each arrow is CX. Each mask
is one simultaneous X layer. Separate every listed operation and mask by
a full barrier. The swapped directions at tick 4 are implicit in the site
code until Xc at reunion. At a hop put the Z4 phase on a distinguishing
source bit after mixing and before movement. Use c at 1 and 7, p2 at 5
and p0 otherwise. Apply S to the power (exponent on bit 1 minus exponent
on bit 0) mod 4, omitting a common phase and using a separate layer for
a nonidentity gate. In this gauge the only such layer is Z on p2 for
inside pi. The builder receives the linked initial state, never a target.

At tick 3 predict (|0001> + |1110>)/sqrt(2) on position. For Tag0 and
TagPi add p3→e just after the tick-3 mask. Never touch e again before
readout. Tracing e removes the cross terms exactly on this two-path
subspace. Predict equal mass on the four (exit,tag) pairs, hence 4096
shots per exit. The integer reference propagates the two projected
branches separately and sums weights. Separately, Z dephasing on any one
position bit here gives the same ideal exit law when averaged over I,Z.
MidZ stops at tick 3. MidX also applies H on all four position bits in
one layer. Expect the two Z strings equally or all eight even-parity X
strings equally. Only the position marginal enters the midpoint scores.

## Readout barriers and export

Use QuantumCircuit(6, 6) with registers q and c. Apply each parallel
logical layer in increasing wire order. Measure wire j into bit j in
order from 0 through 5. The following rules fix the measurement boundary.

1. all0 has no gates or barriers before its six measurements.
2. all1 has one X on each wire and then six measurements. There is no
   barrier anywhere on either control, including after the X layer.
3. X0 through MidX end with the single full six-wire barrier of the last
   layer (final mask, tag CX or X-basis H layer as applicable), then
   measurement. Add no further barrier.

Use the pinned default qasm3.dumps including its final LF. Preserve both
texts and SHA-256 values in order. For Fez bind the ordered array of
[case, logical SHA-256, native SHA-256, 8192] rows as compact ASCII JSON
without a final newline. Fix its digest in the reviewed release from the
first audited local Fez build after this freeze. Verify it against a fresh
build and the historical production circuit convention before release.
Require byte identity with those nine pairs on live compilation. FE's
historical independent builder adds a redundant all1 barrier. Compare it
separately, keeping that implementation and its records unchanged.

## Compilation and batch

Use the repository hardware-plan dependencies, CPython 3.12, NumPy 2.3.5,
Qiskit 2.6.3, Aer 0.18.4, qiskit-ibm-runtime 0.52.1, qiskit-qasm3-import
0.6.0. Use the six wheel resource SHA-256 values (conf, props) already
fixed by gauge_packet.SNAPSHOTS at the base commit. No refresh.
Use each following ordered physical chain without routing or retries.
Layout choice used calibration only. Minimize the sum of the six readout
errors plus the five successive CZ errors weighted (5,2,2,2,1) over
simple bidirectional chains, then lexicographic physical tuple.

| Backend | c | p0 | p1 | p2 | p3 | e |
|---|---|---|---|---|---|---|
| fake_fez | 141 | 142 | 143 | 136 | 123 | 124 |
| fake_kingston | 152 | 151 | 150 | 149 | 148 | 147 |
| fake_torino | 36 | 29 | 28 | 27 | 17 | 8 |

Transpile with optimization 0, routing none, seed 11. Use H as
Rz(pi/2), SX, Rz(pi/2) up to global phase, CX as H CZ H on the target,
Z as Rz(pi). Count depth with final measurements and synchronized layers,
excluding barriers. Require the following on all three snapshots, including
the same physical measurement map and ordered CZ edges. Check logical and
native probabilities against all 64 bins within 1e-9 before noisy sampling.
Keep both OpenQASM 3 texts and their hashes, snapshot pins, full shot order,
raw histograms and the scoring result. Run AerSimulator.from_backend with
seed_simulator=2026, max_parallel_threads=1, one ordered memory batch per
snapshot, 8192 shots each. Use the default snapshot noise with no mitigation.

| Order | Circuit | f | Logical depth | Native depth | CX / native CZ | Ideal scored counts of 8192 |
|---|---|---|---|---|---|---|
| 1 | X0 | 0 | 22 | 92 | 11 | 8192,0 |
| 2 | Xpi | 2 | 23 | 93 | 11 | 0,8192 |
| 3 | Outside | 2 outside | 22 | 92 | 11 | 8192,0 |
| 4 | Tag0 | 0 | 23 | 99 | 12 | 4096,4096 |
| 5 | TagPi | 2 | 24 | 100 | 12 | 4096,4096 |
| 6 | MidZ | 0 | 10 | 42 | 5 | 8192 in pair |
| 7 | MidX | 0 | 11 | 45 | 5 | 8192 even |
| 8 | all0 | — | 1 | 1 | 0 | 8192 correct |
| 9 | all1 | — | 2 | 2 | 0 | 8192 correct |

## Pre-run forecasts

For each circuit start with its ideal law and independently flip measured
bits using symmetric readout_error. With probability 1 minus the product
of (1 - CZ error) over all applied edges, replace that law by uniform
bits. This rough mean model ignores readout asymmetry, one-qubit errors,
relaxation and correlated faults. These are rounded expectations. The
actual seeded draws will differ. Pairs below are D+,D- counts, leaving
all other strings in the denominator. Predict all three local decisions
PASS. Report the largest absolute forecast error in counts for each
device. This diagnostic has no separate acceptance threshold.

| Snapshot | X0 | Xpi | Outside | Tag0 | TagPi | MidZ | MidX | all0 | all1 |
|---|---|---|---|---|---|---|---|---|---|
| fake_fez | 7728,9 | 9,7728 | 7728,9 | 3856,3856 | 3856,3856 | 7913 | 7960 | 7941 | 7941 |
| fake_kingston | 7797,5 | 5,7797 | 7797,5 | 3892,3892 | 3892,3892 | 7939 | 7969 | 7905 | 7905 |
| fake_torino | 7260,14 | 14,7260 | 7260,14 | 3618,3618 | 3618,3618 | 7541 | 7628 | 7515 | 7515 |

## One decision per snapshot

D+ requires (position,c)=(6,0), D- requires (7,1), summing over both
values of e. Never condition on a valid hit. Use the 14 table counts
divided by 8192, including the two six-bit readout checks. Let r=0.025.
Use exact arithmetic. All inequalities are strict. Define C=X0+ - Xpi+,
N=X0+ - Outside+, T=Tag0+ - TagPi+. Outside has identical gates to X0,
so N measures the apparent switch with noise and zero enclosed phase.
The flux-blind mean law gives C=0 even with a fixed detector bias.
The tag tests the coherence explanation with the same flux change.

- X0+, Xpi- and Outside+ each minus r must exceed 0.80.
- Each tagged exit frequency ± r must lie inside (0.35,0.60).
- C - 2r must exceed 0.70. Both |N| + 2r and |T| + 2r must be below 0.15.
- C - max(|N|,|T|) - 4r must exceed **0.55**. Report the excess over
  this threshold. This lower bound allows both contrasts to fluctuate.
- MidZ pair rate + MidX even rate - 1 - 2r must exceed 0.65.
  The pair projector commutes with the even X projector. Their intersection
  is the target plus superposition. With a common prepared state and trusted
  measurements their summed probabilities minus one lower-bound fidelity.
  An incoherent mixture scores at most 0.5 on that scale. Here this is a raw
  consistency check, without a calibrated entanglement certification.
- Each readout correct fraction minus r must exceed 0.80.

For independent shots within each circuit, Hoeffding and a union bound
over 42 events give error probability at most 84 exp(-2 × 8192 × r²)
< 0.0031. No independence between events is needed. This bounds sampling
error only. It cannot cover drift, model error or provenance. A miss is
FAIL. Missing data, wrong pins, bad compilation or inconsistent evidence
are INVALID. Require a Fez PASS, all outcomes reported, and byte-identical
fresh replays for rehearsal acceptance. No exclusions, tuning or rescues.
An exact seeded replay checks reproducibility, not independent replication.

## Time and scope

Use one job on one backend, 9 × 8192 = 73728 shots. Use WE-AB-1's
one-subjob planning rule, 2 + 0.00035 × 73728 = 27.8048 QPU seconds.
Also compute 2 plus 8192 times the sum over circuits of default repetition
delay plus serial reset, gate and measurement durations on these wires.
Round serial time upward to microseconds and take the larger estimate.
Stop if timing is missing, a split is expected or the estimate exceeds
**40 s of the previous 277 s balance**. Recheck actual availability.
A service timer can lag. Do not launch if the ceiling cannot be ensured.

## Release, one attempt and abort rules

1. From the root use PYTHONPATH including src and the root. Use one
   thread each for OMP, OpenBLAS, Rayon and Qiskit. Run
   `python experiments/walk_gauge_hardware2.py --dry-run NEW_DIR` twice
   in separate new directories. Verify each local packet offline with
   `python experiments/walk_gauge_hardware2.py --verify NEW_DIR/fake_fez.json`
   or the corresponding filename. Require the registered local acceptance,
   FE comparison and tests before release. No cloud rehearsal. The six
   installed calibration hashes apply only to local snapshots.
2. Require clean, tracked, independently reviewed source at an exact Git
   commit, witnessed freeze and separate explicit approval for this job.
   Use interactive `--live REVIEWED_COMMIT` only on the designated PC.
   Take the token from QISKIT_IBM_TOKEN or a local key-file path. Never
   print it or include credentials in evidence. Use only operational,
   active, nonsimulated ibm_fez, Heron revision 2 or later, with the
   frozen Fez chain (141,142,143,136,123,124). No reselection, routing,
   tuning, substituted backend, wire, gate or shot count.
3. Refresh backend configuration, target and properties. Require matching
   backend identity, an offset-aware properties last_update_date no more
   than 24 hours old at the UTC check and never in the future, operational
   wires, both directions of the five CZ links, and a valid fault check
   on each circuit. Preserve the full properties snapshot. Check the
   actual layout, measurements, gate order, ideal laws, exports, durations
   and advertised limits. Stop for missing or inconsistent evidence.
   Verify the backend-bound billing instance and at least 40 s remaining
   against the smallest applicable allocation or limit less consumption.
   Require separate confirmation of one-subjob feasibility and budget.
4. Reserve a fixed, exclusive home journal before sending. An existing
   reservation, including an empty one, prohibits another attempt.
   Persist and externally witness the intent, including source, software,
   registration, circuits, calibration, instance digest, allocation,
   estimate and options. Require typed approval bound to that digest.
   Recheck source, availability, freshness, calibration, circuit identity,
   timing and sufficient allocation on the same instance before sending.
   Stop on drift or uncertainty. Make one server_side.SamplerV2 call in
   job mode, nine ordered scalar PUBs, 8192 classified shots each,
   initialization on, default repetition, no twirling, decoupling or
   mitigation, private false for recoverable inputs, max_execution_time
   40 seconds. Disable submission retries and redirects. No retry,
   cancellation, rescue or replacement under any outcome.
5. Save and independently witness the job ID immediately. Preserve raw
   RuntimeEncoder returns before scoring, status and charged seconds,
   including partial returns and pending usage. On failure, lost response
   or missing ID, hold and reconcile provider history. Only read-only
   `--collect` for the same witnessed ID and intent may recover a pending
   return. Keep earlier reads. Never interpret zero or absent usage as
   a free run. Report overruns and treat them as INVALID.
6. For offline `--verify` require independent job ID and intent digest,
   consistent source and plan, sampler identity, correct backend, instance
   and submitted PUBs, DONE, finite positive usage at most 40 s and nine
   complete six-bit c registers. Reconstruct shot order and all 64 bins
   from raw evidence. Require agreement with the saved rows. Recompute
   the same strict inequalities and report all nine results. Predict a
   hardware PASS. Compare counts to the fixed fake_fez means only as a
   diagnostic. The 14 hardware events alone have union bound
   28 exp(-2 × 8192 × r²) under the stated assumptions. A valid miss
   is FAIL. Inconsistent or incomplete evidence is INVALID. Do not
   demand seeded replay of hardware. Any hardware claim remains origin
   unverified until an independent reader reconciles provider history,
   inputs, usage, samples and the external witness record.

This compiled, classically tractable static-background test cannot
establish physical magnetic transport, backreaction, advantage, general
hardware performance or a theory of the universe.
