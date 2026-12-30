# ZD | WE-AB-4 | A four-site ring with a resolved coin

30 December 2026. Base 57b241126e53f1f7e0f75f55c16b1c4213eb9d1b.
Freeze these UTF-8 bytes with final LF by SHA-256 before running the
contract, any circuit, compilation, timing estimate from gates or sampling.
Only existing studies, package metadata and static calibration JSON were
consulted for design. No IBM service, live mode, refresh or launch authority.

## Dynamics fixed in advance

Use v0.1 EMState.vacuum(4,4) at tick zero with bz[3][0]=f and
bz[1][3]=-f for f=0,2. Use v0.2 Links.from_em and charge +1.
The four ring sites are R(j)=(-j,j) modulo 4. A positive edge goes
north then west, a negative one east then south on the same staircase
in reverse. Its winding is (-1,+1) on a torus. The positive exponents
from the canonical lift are (0,0,0,f). The horizontal and vertical base
cycles are fixed by the lift. No claim of a field-free contractible loop.
With chi(x,y)=(f/2) floor(y/2), they become (0,d,0,d), d=f/2.
Check every curl, both orientations, sum f modulo 4, unchanged EM root,
and full gauge covariance at every tick. Do not advance the EM clock.

Inject W=1 at R(0). W,S are the incoming coin 0,1. One ring step
is two ordinary GaugeWalk.step calls. Mix and route (3,2,0,1) at the
R sites, sending the W+S sum north and W-S difference east. At all
intermediate sites route (2,3,1,0) without mixing, sending N west and
E south. Verify support, weight 2^mixes and inverse at each tick.
Use exact integer channel weights at 2k ticks for every k=2..6.
Global sums, state roots and comparisons are audits only.

Qubits 0,1 store low b and high a of j, qubit 2 is c. In each step
H(c), apply the actual oriented edge exponent d(b-c) via S(b), Sdg(c)
when d=1, CX(b,a), CX(c,a), X(b), barrier on all three. This maps
j to j+1 for c=0 and j-1 for c=1. No elision for a known input.
Measure every wire i to c[i]. Interpret printed cab as 4c+2a+b.
Readout controls use no walk and prepare 000 or X on all three.
Use default QuantumCircuit(3,3), one ordered batch, 3072 shots each.
The table gives the ideal histogram for words 0 through 7, including
zeros, followed by the event word whose Wilson interval is scored.

| Case | Counts | Word |
|---|---|---|
| k2z | 768 0 768 0 768 0 768 0 | 0 |
| k2p | 768 0 768 0 768 0 768 0 | 0 |
| k3z | 0 1536 0 0 0 1536 0 0 | 5 |
| k3p | 0 1536 0 1536 0 0 0 0 | 5 |
| k4z | 0 0 3072 0 0 0 0 0 | 2 |
| k4p | 768 0 768 0 768 0 768 0 | 2 |
| k5z | 0 0 0 1536 0 1536 0 0 | 5 |
| k5p | 0 0 0 1536 0 0 0 1536 | 5 |
| k6z | 768 0 768 0 768 0 768 0 | 0 |
| k6p | 3072 0 0 0 0 0 0 0 | 0 |
| all0 | 3072 0 0 0 0 0 0 0 | 0 |
| all1 | 0 0 0 0 0 0 0 3072 | 7 |

Here z means zero and p means pi. Ideal counts are expectations,
never sampled forecasts. The coin-resolved population at site 2
peaks at k=4 for zero flux. The return to site 0 with coin 0 peaks
at k=6 for pi. The two signed advantages are both 3/4 ideally.

## Decision and fitted alternatives

For k successes in n trials use z=7/2 and Wilson endpoints
(2k+z² ± z sqrt(z²+4k(n-k)/n))/(2(n+z²)). Floor L and ceil U
outwards to billionths exactly. Compare fractions strictly. Require
every gate in each model separately, including ideal Aer.

* All 12 event intervals lie inside ideal event probability ±0.20.
  For each row require empirical eight-bin total variation from the
  ideal <0.18 and U for wrong position parity <0.12 in each walk.
* Require L(k4z)-U(k4p)>0.45 and L(k6p)-U(k6z)>0.45. Also
  L(k3z)-U(k3p)>0.25 and L(k5z)-U(k5p)>0.25. Require both
  L(k4z) and L(k6p)>0.75. Require max(U(k2z)-L(k2p),
  U(k2p)-L(k2z))<0.12. No pooling across devices or depths.
* Fit the phase-blind rival independently per walk row. Completely
  randomize the relative phases after each shift. Fair classical
  hops at k>=2 give four equally likely reachable words. Global
  depolarization replaces the word with a uniform word with probability
  lambda in [0,1]. Fit by full multinomial likelihood, lambda_hat =
  min(1,2B/n) where B counts wrong parity. Report fitted event rate
  and TV. An allowed word has probability 1/4-lambda/8. Require both
  bright lower endpoints to beat the entire family maximum 1/4 by
  >0.50 and both primary lower gaps to beat its maximum gap 1/8.
* Also fit a flux-blind coherent zero-flux template plus uniform
  replacement separately to each pi row. For uniform ideal support
  size m, D observations off that support, the constrained MLE is
  min(1,8D/((8-m)n)). Report rates and TV. At k=6 even zero
  depolarization only permits 1/4 on word 0, subject to the same
  >0.50 excess gate. At k=4 any such model has Pr(2)+7Pr(odd)/4=1.
  Require U(k4p)+7U(odd,k4p)/4<0.75. Both null tests use all shots.

A different question is whether global depolarization describes the
noise *on top of the correct coherent walk*. Fit by the same support
formula to each correct template. This family includes the ideal.
As a separate diagnostic pool only errors on k4z and k6p. Conditional
on error the fraction at Hamming distance one must be 3/7 even with
different mixing rates. Predict Wilson L>3/7 for each noisy batch,
inconclusive if no errors. Record the result independently. This
diagnostic cannot award or veto a walk PASS and is inapplicable as
a demanded separation on ideal data. No mitigation, filtering of
primary counts, alternate layouts, second draws, parameter tuning or
post-hoc rescue. Wilson limits are marginal score intervals under
stationary independent shots, with no exact joint coverage claim.

## Freeze, timing and recommendation rule

Use CPython 3.12, numpy 2.3.5, qiskit 2.6.3, qiskit-aer 0.18.4,
qiskit-ibm-runtime 0.53.0 and qiskit-qasm3-import 0.6.0.
Wheel config and property SHA-256 pairs, in order

    fake_fez
    74e356537d86a2d6ca057a954556e5d140f2aeeca6c447a71a5710af6d45093f
    7657d388bba0530c0c3cb7ebbb55d4f66c7cf5d21f81e55b4f97aaaf804b8693
    fake_kingston
    9947a3cf6902267afae47341b101029945d731b342ca88a1411c9ad11bfe8361
    0ab157926fb5002a58ef1f5a240ffbe1adaf7facbebfb0f184f86d289785efa5

Use initial_layout=[2,3,4] on both local fake targets. Choose this
common connected triple from static calibration before evaluation.
Optimization 0, routing none, seed_transpiler 11. Require the two
native CZ edges per step in order, no other active wires, literal
measurement map, and absolute probability errors <=1e-9 for all
eight words on logical, native and both QASM3 reimports. Pin the
first audited ordered manifests in source before any sampling.
Each is SHA-256 of compact JSON rows [case,logical SHA-256,native
SHA-256,3072] in table order, hashing exact qasm3.dumps bytes.

Run a single ideal Aer batch on the Fez compilation, then separately
AerSimulator.from_backend on FakeFez and FakeKingston, density_matrix,
memory=True, seed_simulator=20261230, max_parallel_threads=1.
Archive all ordered three-bit words losslessly and check histograms,
QASM and scores. Repeat in a fresh process for replay only. Require
identical replayable() including raw order, ignoring only the CPython
patch. Predict walk PASS for all three. A complete miss of any required
gate means FAIL. Broken pins, evidence or replay mean INVALID/HOLD.

Compare one candidate job on Fez only with hw3. No split or second
backend. Use 2 s + 36,864 × 350 us baseline. Independently sum target
times serially including default repetition delay, three resets, all
gates and all measurements, rounding each shot up to ps. Require
each <=400 us, valid durations and both estimates <=4 s + 36,864 ×
400 us = 18.7456 s. Also check by a separate worst-case pulse count
from snapshot durations. Cap any future execution option and accepted
usage at 19 s. A timer cannot enforce the physical cap. Prefer hw4
for review only if qualified. HOLD any actual job absent independent
assurance of one subjob, overhead <=4 s, live timing, physical <20 s,
both budgets, frozen circuits, reviewed implementation, independent
witness and explicit permission. No service checks under this task.
