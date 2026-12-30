# WE-AB-4 | Where does the walker return?

Registration SHA-256 `8cdd80038c933d0db18d7baca20484941835e35f9b9bcf9a3edc86be505ab081`

**Offline PASS on both noise models. Hardware remains on HOLD.**
After four steps with zero flux, the walker almost always reached
site 2 with coin 0. After six steps with pi flux, it almost always
returned to site 0 with the same coin. The weakest of the four
primary Wilson lower gaps was 0.653494, above 0.45. The dephased
walk with fitted global depolarization permits at most 0.125.
No IBM service was contacted. The experiment used zero QPU seconds.

[Decision for the next 20 seconds](2026-12-30_gauge_walk_hw4_GO_HOLD.md) · [Frozen prediction](2026-12-30_gauge_walk_hw4_REGISTRATION.md) · [All words, circuits and scores](quantum/2026-12-30_gauge_walk_hw4.json)

## Construction on an unchanged ledger contract

The [US review, point 4](../docs/reviews/REVIEW_RM16-18_hw3_US_Gemini_2026-12-30.md)
asked whether the device actually executes controlled shifts. We use a
four-site ring on the 4 × 4 periodic square of
[QuantumWalk v0.2](../docs/contracts/CONTRACT_QuantumWalk_v0.2.md).
Each ring edge has a bend, so two radius-one ticks make one coined
step. This lets the contract mix an existing pair of incoming channels
without inserting an extra permutation before its coin.

| j | Source | Positive intermediate | Destination | Positive link exponent after gauge change |
|---|---|---|---|---|
| 0 | (0,0) | (0,1) | (3,1) | 0 |
| 1 | (3,1) | (3,2) | (2,2) | d |
| 2 | (2,2) | (2,3) | (1,3) | 0 |
| 3 | (1,3) | (1,0) | (0,0) | d |

Write d=f/2 for the registered integer flux f in {0,2}. Opposite
magnetic faces sum to zero. The canonical lift places f on the last
edge. The gauge chi=d floor(y/2) moves the phases into the pattern
above. The product of the four positive factors is i^(2d), hence
+1 or −1. Each negative edge uses the conjugate of the positive
edge at the preceding site. The loop winds around both periodic
directions. Its phase depends on the lift's specified base cycles.
This is a static background, with magnetic faces incident on the
path. It cannot establish an isolated, field-free solenoid effect.

At the vertices, W and S label coin 0 and 1. The local Hadamard sum
takes N then W. Its difference takes E then S. A mixer doubles total
integer weight, while the turn and transport preserve it. Starting
in W at (0,0), dividing squared moduli by 2^k yields the exact word
probabilities after k steps. Both gauges agree at every tick after
applying the endpoint phase. Reversing each tick recovers its input.
The EM state stays at tick 0. The edge table and total norms are
preparation and audit data only.

For j=2a+b, a right shift carries b into a and a left shift borrows
1−b. Thus a' = a XOR b XOR c, b' = 1−b for output coin c.
The two CX gates control a from b and c. Before the shift, the link
exponent is d(b−c), checked against all eight directed paths.
Its pi implementation uses S on b and S† on c. The circuit retains
both position wires and both controls at every step, including
the low bit whose parity a fixed input makes predictable. One
logical step agrees up to one common phase on the entire eight-column
unitary. All basis injections through six steps also agree with an
independent integer recurrence using a signed crossing at the seam.

## What the three measured bits say

All shots enter scoring. Each case has 3,072 measurements. A word
cab has integer index 4c+2a+b. A zero or pi suffix below refers to
the flux. The primary observations are word 010 at step four and
000 at step six. The ideal distribution moves from one occupied
word to four at step four and from four to one at step six when
the phase changes. The position-only peak contrasts are 1/2.
Reading the coin as well raises both ideal contrasts to 3/4.

| Case | Word | Exact mean | Ideal sample | FakeFez | Fez L–U | FakeKingston | Kingston L–U |
|---|---|---:|---:|---:|---|---:|---|
| 2 zero | 000 | 768 | 762 | 754 | .2193–.2736 | 748 | .2174–.2716 |
| 2 pi | 000 | 768 | 762 | 764 | .2224–.2770 | 756 | .2199–.2743 |
| 3 zero | 101 | 1536 | 1531 | 1450 | .4407–.5036 | 1487 | .4526–.5156 |
| 3 pi | 101 | 0 | 0 | 15 | .0020–.0117 | 34 | .0061–.0199 |
| **4 zero** | 010 | 3072 | 3072 | **2904** | .9291–.9580 | **2940** | .9423–.9681 |
| 4 pi | 010 | 768 | 771 | 760 | .2212–.2756 | 749 | .2178–.2719 |
| 5 zero | 101 | 1536 | 1549 | 1445 | .4390–.5020 | 1469 | .4468–.5098 |
| 5 pi | 101 | 0 | 0 | 65 | .0138–.0323 | 24 | .0039–.0157 |
| 6 zero | 000 | 768 | 754 | 739 | .2146–.2685 | 744 | .2162–.2702 |
| **6 pi** | 000 | 3072 | 3072 | **2885** | .9222–.9526 | **2919** | .9346–.9622 |
| all0 | 000 | 3072 | 3072 | 3000 | .9649–.9844 | 2965 | .9516–.9750 |
| all1 | 111 | 3072 | 3072 | 2997 | .9638–.9836 | 2971 | .9539–.9767 |

| Decision statistic | Gate | Ideal Aer | FakeFez | FakeKingston |
|---|---:|---:|---:|---:|
| Step 4 lower gap, zero − pi | > .45 | .716720 | .653494 | .670395 |
| Step 6 lower gap, pi − zero | > .45 | .722434 | .653667 | .664351 |
| Step 3 lower gap, zero − pi | > .25 | .462896 | .428992 | .432735 |
| Step 5 lower gap, zero − pi | > .25 | .468733 | .406712 | .431145 |
| Step 2 difference upper | < .12 | .054473 | .057643 | .056826 |
| Worst wrong-parity upper | < .12 | .003972 | .030367 | .021947 |
| Maximum eight-bin TV | < .18 | .016276 | .060872 | .049805 |
| Step 4 mixture upper | < .75 | .286259 | .315450 | .309601 |
| Smallest slack across gates | > 0 | .065527 | .062357 | .063174 |

Each lower gap is the high arm's lower Wilson endpoint minus the
other arm's upper one. The registered gates use z=3.5, outward
rounding to billionths and strict rational comparisons. The step-two
comparison is an upper bound on an absolute difference. The complete
packet includes all 8 bins, TV distances, intervals and signed slacks.
A row must also meet its individual ±0.20 interval band and TV <0.18,
with wrong-parity U <0.12 for a walk. The intervals are marginal,
assuming stationary independent shots. No exact simultaneous
confidence level or real-device success probability follows.

## What a fit can explain

The fits allow a separate replacement probability for every row.
For a template uniform on m words and D observations outside those
words, maximizing the binomial likelihood of missing the support gives
lambda = min(1, 8D/((8−m)n)). Both the inside and outside conditional
distributions are uniform, so this also maximizes the multinomial
likelihood. Every registered ideal template is uniform on its support.
The tests compare with bounds valid for all lambda, avoiding reliance
on a fitted point as though it were known.

* With complete dephasing, both positions at the allowed parity have
  both coin values equally likely after two or more steps. Leakage
  B fixes lambda at min(1, 2B/n). An allowed word then has probability
  1/4−lambda/8. No two fitted arms can differ by more than 1/8.
* Even preserving the zero-flux coherent template and allowing
  depolarization alone to stand in for flux fails if the step-six
  return exceeds 1/4 and the step-four mixture identity fails.
  For the latter, word 2 has probability 1−7 lambda/8 and wrong
  parity lambda/2. Their weighted sum with coefficient 7/4 is one.
* Adding global depolarization to the correct coherent walk asks a
  different question about noise. This family includes zero noise.
  At the two deterministic walk peaks, all seven wrong words should be
  equally likely conditional on error. Three have Hamming distance one.
  The registered secondary test pools just these two error sets.
  Its outcome cannot change the interference decision.

| Model and case | Fitted lambda | Fitted event rate | Measured rate | TV to fit |
|---|---:|---:|---:|---:|
| Fez dephased, 4 zero | .022786 | .247152 | .9453125 | .702230 |
| Kingston dephased, 4 zero | .016927 | .247884 | .9570313 | .713542 |
| Fez zero-flux template, 4 pi | .860119 | .247396 | .2473958 | .416713 |
| Kingston zero-flux template, 4 pi | .864211 | .243815 | .2438151 | .419736 |
| Fez either rival, 6 pi | .024089 | .246989 | .9391276 | .697184 |
| Kingston either rival, 6 pi | .020833 | .247396 | .9501953 | .707682 |

Step four shows why a fitted event alone can mislead. The zero-flux
template fits the pi event almost exactly, but demands about 43%
wrong parity. The observed fractions were just 41/3072 and 38/3072.
The weighted upper bounds in the table exclude its required value
of one. At step six, both rivals miss the pi return by about 70
percentage points. The lower bounds at both bright peaks exceed .75
on each device.

Even the correct coherent template with one global replacement
probability per row misses the noise pattern. One-bit errors account
for 257/355 on Fez and 254/285 on Kingston, with Wilson lower
endpoints .634486 and .809875. Both exceed 3/7. Ideal sampling
had no errors on these peaks, making that diagnostic inconclusive
as expected. This comparison concerns the shape of errors and
does not independently demonstrate coherence.

No comparison rules out all classical mechanisms or all device errors.
These are small Clifford circuits with efficient classical simulations.
Flux-dependent calibration errors, correlated readout or a programmed
classical sampler remain possible. The field has no dynamics or
backreaction. No molecule, binding energy or quantum advantage is tested.

## Runtime estimate for one hypothetical job

| Static model | Longest serial shot, µs | Target total with 2 s, rounded up | Independent per-gate upper, 2 s + grouped | All shots at worst, 4 s overhead |
|---|---:|---:|---:|---:|
| FakeFez | 261.304 | 11.602261 s | 11.602260992 s | 13.632710656 s |
| FakeKingston | 265.744 | 11.764439 s | 11.764438016 s | 13.796386816 s |

The program sums the target durations in series for each actual
circuit, with default repetition delay, three resets, every physical
gate and three measurements. It rounds each shot up to ps. The
independent check reads the pinned wheel JSON directly with the
standard library. The respective largest reset, readout, X/SX and
CZ durations on layout [2,3,4] in ns are (1584,1560,24,84) and
(2312,2280,32,68). Both snapshots give 250,000 ns repetition
delay and zero-duration RZ. Each step has five SX, one X and two
CZ operations. The two CX decompositions each cost two of the SX.
The 10 walks take 40 steps in total, plus three X for all1.
The independent calculation therefore uses

    A = 250000 + 3(reset + readout)
    B = 6(single) + 2(CZ)
    longest = A + 6B
    total_ns = 2000000000 + 3072(12A + 40B + 3(single))

The project baseline is 2 + 36,864 × 0.000350 = 14.9024 s.
The separate conditional limit is 4 + 36,864 × 0.000400 =
18.7456 s on a single subjob. Never sum two candidate devices
into this budget. A 19 s execution option or after-the-fact usage
gate cannot enforce an actual billed ceiling. Independent assurance
of timing, overhead and allocation is missing. Keep hardware on HOLD.

## Reproduction and custody

Base `57b241126e53f1f7e0f75f55c16b1c4213eb9d1b`, brief `e540394`.
The repository clone failed certificate validation. The GitHub ZIP
over verified HTTPS identified that full commit in its archive comment.
The freeze is local, without independent timestamping. The first
audited exports of both targets produced the same manifest. It was
pinned in the module before shot sampling. Both runs used independent
Python processes with the same seed. Replay checks reproducibility
and contributes no extra statistical observations.

* Ordered manifest SHA-256 `89f5bd267fc212a55bd887867e52d4ee2bf680253990caa9cd35c26858ece270`
* Packet with LF SHA-256 `fb484f0e1c55021fcc83b9c89c2f90247762ae6d58bea4fb3964fe1a8eefc6da`
* Compact CLI bytes before LF SHA-256 `ee5d84e9178ed48245e836768a9130b87481663e938ea2231d6cba3b2841ad2f`
* replayable() projection SHA-256 `89193cdf7c0a18087f5cd2e00c9b62a91f1da00a634315143f21a633a9f40853`

Use CPython 3.12.16, NumPy 2.3.5, Qiskit 2.6.3, Aer 0.18.4,
qiskit-ibm-runtime 0.53.0 and qiskit-qasm3-import 0.6.0 from
the project's existing optional dependencies. The standard offline
Aer density-matrix simulations use the native Fez compilation for
the ideal batch and each device's own calibration for the two noisy
batches. No snapshot refresh. Snapshot dates are 2025-02-26 for Fez
and 2026-04-15 for Kingston. They do not describe current devices.
Use a checkout containing all delivered files and fresh output paths.

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 QISKIT_NUM_PROCS=1 QISKIT_PARALLEL=FALSE
    python -m simtheory.quantum.gauge_walk_hw4 --frozen
    python -m simtheory.quantum.gauge_walk_hw4 --rehearse ../one.json
    python -m simtheory.quantum.gauge_walk_hw4 --rehearse ../two.json
    cmp ../one.json ../two.json
    python -m simtheory.quantum.gauge_walk_hw4 --verify ../two.json
    python -m pytest -q tests/test_gauge_walk_hw4.py
    ruff check src tests experiments
    mypy src tests/test_gauge_walk_hw4.py

The frozen and verify paths need no quantum SDK. The unit tests use
at most Qiskit core. Full rehearsal also uses the optional packages.
One octal digit in each words string preserves one classified cab
outcome, including leading zeros. There is no live command.
Verification checks internal consistency and equality with the
pinned local evidence. It cannot establish provider provenance.

Both fresh processes returned byte-identical 169,192-byte compact
packets, including all 110,592 ordered outcomes. The LF in the repo
adds one byte. A separate standard-library check rebuilt event and
parity limits at 70-digit decimal precision, gate decisions, error
distances, export hashes and pulse counts. The CLI accepted the
second packet against the pinned first one. All logical and native
circuits and QASM3 reimports passed the 1e−9 absolute probability
test. Native depths for steps 2–6 were 29, 43, 57, 71 and 85 on
both targets, with 4, 6, 8, 10 and 12 CZ gates respectively.
Identical export strings share a parse within one rehearsal.

All 34 hw4 tests passed with Aer, Runtime and the QASM parser blocked.
The final combined walk suite passed 72 tests. A separate overlapping
run including LatticeEM passed 103 with the eight packet-dependent
tests deselected while the record was pending. Ruff passed on src,
tests and experiments. Mypy passed on 173 files including the new
tests. The command appendix records intermediate failures. A test
fixture removed a classical register when setting up a bad readout,
a loop closure needed an explicit binding, and a mock timing map
needed a variable-length tuple key annotation. All were corrected.
The scheduled faulthandler stack prints labelled “Timeout” show
where long-running parser and simulator calls spent time. They did
not terminate the runs.
