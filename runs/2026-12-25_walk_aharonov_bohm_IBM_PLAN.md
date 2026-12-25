# IBM feasibility · TC-AB-1 · PLAN ONLY

**2026-12-25 · No submission, device selection or hardware result.**
Start with the two-qubit circuit for all 12 [registered inputs](2026-12-25_walk_aharonov_bohm_REGISTRATION.md).
Its second qubit temporarily records the path and must be cleared for interference.

| Circuit | Qubits | CX count / CX depth | Logical depth before measurement |
|---|---:|---:|---:|
| Fringe control | 1 | 0 / 0 | p + 3 + δ |
| Coherent path and output | 2 | 3 / 3 | p + 6 + δ |
| Coordinates of the two active paths | 7 | 18 / 18 | max(1,p) + 30 + δ |

These are constructive schedules before native decomposition. Count X, H, Rx, Ry, Rz, S, S†, Z
and CX as one layer each when serial. δ is 0 for f = 0 and 1 otherwise. Preparation depth p
is 0 for X (start in zero), 1 for Y (Rx(π/2)), and 2 for K (Ry(2 atan(1/√2)) then Rz(−3π/4)).
This prepares (u,v) up to normalization and global phase. The K rotations need physical calibration.

**Fringe.** Apply H to the prepared arm qubit a. Its zero branch goes counterclockwise.
Apply S^(−f) on a, equivalently I, S†, Z or S in flux order. This supplies (1,i^(−f)),
equal to the link phases (i^f,1) up to a global phase. X then H puts the incoming arms
in E,N order and mixes. Read 0 as D+ and 1 as D−.

**Coherent path.** After H copy the arm label coherently by CX(a,s) into a zero side qubit.
Apply the phase on s at tick 7. Repeat CX at tick 8 to erase the path. After X and H on a
use a third CX to label the detector. Read (a,s) as 00 or 11. Retain disagreements.
A useful control omits erasure and measures a alone after mixing, predicting equal probabilities.

**Coordinates.** Replace s with two three-bit registers encoding x,y by Gray code
`g(j) = j XOR (j >> 1)`. Initialize both at g(2). For ticks 1–4, branch zero advances x and
branch one advances y. Swap roles for ticks 5–8. Both arrive at g(6), clearing path information.
Use the phase on a at tick 7. After X,H advance x for output zero and y for one.
Each hop flips one known bit per candidate coordinate. Apply X to the zero-branch target,
then CX from a to each target. Nine such triples plus H,X,H give depth 30 before phase
and preparation. This compiles the occupied paths only. None of these circuits updates EM.

**Feasibility.** All fit the [Heron r2 qubit count](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/processor-types).
One connected pair suffices for the first two. The coordinate circuit couples a to six targets.
Defer it pending [target-specific routing](https://quantum.cloud.ibm.com/docs/en/qiskit/represent-quantum-computers)
and noise estimates. Before any job, verify ideal outputs, freeze compilation, shot counts,
controls, failure criteria and evidence rules, then obtain separate approval.
