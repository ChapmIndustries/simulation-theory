# XB-1 | Uniform walk charge showed no plasma oscillation

2026-12-25 · CoupledBlock v0.2 · [Registration](2026-12-25_walk_plasma_REGISTRATION.md) · [Runner](../experiments/walk_plasma.py) · [Tests](../tests/test_walk_plasma.py)

**Plasma signature FAIL. Exact integer predictions, controls and replay PASS.**
A displacement left the field constant at all three densities. A small
current perturbation produced a four-tick oscillation. The same walk
motion persisted with either half of the coupling disabled. Multiplying
the density by nine multiplied the electric excursion by nine and left
the period unchanged. The dilute square-root law remains untested.

## What moved

The carrier was a plane wave on a periodic 4 by 4 square. Each site had
the same mobile charge and a pinned opposite charge. No ordinary plasma
particles were present. Uniform flow around this torus can leave all site
densities unchanged. We measured signed crossings on every edge and the
electric field that those crossings change. In the table, each frequency
pair gives predicted / measured fundamental angular frequency for both
the normalized x crossing v and Ex at full coupling, in radians per tick.
DC denotes no oscillation. D is the pure polarization offset, T is the
small current tilt, and A is the large phase response to a one-axis field.

| Walk charge per site | D | T | A | Peak Ex in T |
|---:|---|---|---|---:|
| 281492156579840 | DC / DC | π/2 / π/2 | π/4 / π/4 | 2199023255552 |
| 1125968626319360 | DC / DC | π/2 / π/2 | π/4 / π/4 | 8796093022208 |
| 2533429409218560 | DC / DC | π/2 / π/2 | π/4 / π/4 | 19791209299968 |

- **O and D.** The unperturbed controls stayed at zero field. With the
  smallest pure diagonal field (4,−4), every crossing imbalance was zero
  and the field remained (4,−4). The phase kick is already π/2. It moves
  the spin between quadrature states with equal channel weights.
- **T.** Starting at tick 1, v repeated (−128,0,128,0)/16385 eight times.
  The maximum cumulative x shift was 128/16385 of a cell. The integrated
  field repeated (peak,peak,0,0). With K=0 the same v persisted and the
  field vanished. With q=0 both v and the field matched the full run.
  This is the free coin's interband oscillation. The measured frequency
  ratios were 1:1:1. The registered square-root target was 1:2:3.
- **A.** The smaller projected field (4,0) gave the eight-tick crossing
  sequence (0,1,0,0,0,−1,0,0)/2 four times. The shape contains a third
  harmonic. It persisted with the probe on and K=0, while Ex stayed at
  4 in that control. At q=0 the crossing vanished. The initial field
  drives the relative phase. This arm was excluded from the plasma gate.
- **F.** The short stream–mix–mix test reversed the final crossing.
  With both couplings on, W v was (257,0,257) and Ex was
  (−1028,−1028,−2056). With K=0 or q=0, W v was (257,0,−257).
  The two control fields were (0,0,0) and (−1028,−1028,0) respectively.
  This establishes observable feedback on a different schedule. Three
  hops cannot establish a plasma period.

D resolved no common nonconstant period. T resolved all three, but none
of its three crossing records differed from either matched control.
Neither primary arm passed. A sharp electric line alone would have given
a false impression of a collective mode.

The [XB-2 proof](2026-12-26_walk_plasma2.md#what-is-ruled-out) shows why
the dilute limit was out of reach — the first mixer where feedback
changes a weight needs at least four local charge units of one sign,
the smooth uniform branch ends at 8/π (less than three per site), and
the field can shift relative path phases only in quarter turns.

## Why the dilute comparison stops here

For the selected coin branch the curvature with respect to
p=(kx−ky)/2 minus the link angle difference divided by two is +1.
Averaging the opposite pair drifts gives inverse mass 1/2 along the
unit diagonal. Keeping the coin response and the staggered Yee step
gives the uniform smooth-phase tangent equation at q=1

    4 sin²(ω/2) cos(ω) = π n / 16.

The transverse Yee term with c=1/2 vanishes for zero modulation
wavevector. The carrier itself has nonzero wavevector. The low root
has ω approximately sqrt(π n/16) at small n. The two real branches
merge at 8/π. None of the three densities has a real frequency on
this continuation. The three formal low-density examples in the
registration are analytic values only. No experimental frequency is
assigned to them. The integer evolution has no infinitesimal link kick.

The obstruction is stronger than a poor choice of observation window.
For a uniform coherent plane wave and uniform fields with these two
unrouted pairs, the source can affect the next transport and only then
a later interference. At mix r the differential current carries a
factor 4 K / 2^r. If T successive mixes are legal, every r through
T−2 therefore contributes a multiple of 16. Division by four in the
link update leaves a multiple of four quarter turns. Pairwise common
phases drop out of the next intensities. That explains the exact match
to source-off even though the fields changed substantially. In F the
first source comes from a stream before either mix, and this argument
does not apply.

**Three ticks of T, first density.** Take the [registered tilt](2026-12-25_walk_plasma_REGISTRATION.md#registered-rows-and-predictions)
with s=1, K=2³², q=1 and zero starting fields and links. Write
H = n × 128/16385 = 2⁴¹, the first peak in the table. The field at
the start of a tick sets the link phase for that hop.

1. **Tick 1.** The crossing v = −128/16385 gives (Jx,Jy) = (−H,H).
   Subtract those currents to get (Ex,Ey) = (H,−H). The difference
   Ex−Ey = 2⁴² is divisible by 16.
2. **Tick 2.** The relative link phase changes by −(Ex−Ey)/4 = −2⁴⁰
   quarter turns, exactly −2³⁸ full turns. This adds no relative phase
   compared with the source-off hop. With v = 0 the fields stay at (H,−H).
3. **Tick 3.** This mixer is the first that could see the tick-1 current
   through the intervening hop. It gives v = +128/16385, just as with
   the source off. The currents (H,−H) bring both fields back to zero.

These results concern the specified homogeneous schedule and observable.
They do not exclude other routing or nonuniform modes. The exact period
test can miss incommensurate motion, drift and periods longer than ten
ticks. At K=2^32 the 32nd mixer exhausts the scale. A 33rd mixer is
illegal even with common amplitude factors. More samples at this K
cannot reach a weak-field continuum limit. Any test of that limit would
need separately justified phase and charge resolution. The contract
checks signed work, without assigning a closed mechanical energy to the
externally prescribed walk or its fixed background.

## Reproduction record

Source snapshot dfe5e537db9f6ac7384b47ecdf3ab6af032477c1. GitHub comparison
with 1eab575c5c71449316b01ec64369f6e5aab40d2a showed only six added briefs.
The run used a local subset of that tree with relevant Git blob IDs
verified against GitHub. No contract, prior registration or transcript
was edited. Run from the repository root after installing the four files
verbatim in their listed paths. Preserve UTF-8 and LF, including the last
newline. The experiment uses only Python and the existing source tree.

    sha256sum runs/2026-12-25_walk_plasma_REGISTRATION.md
    PYTHONPATH=src python experiments/walk_plasma.py > XB.stdout
    sha256sum XB.stdout
    python -m pytest -q tests/test_walk_plasma.py

| Record | SHA-256 |
|---|---|
| Registration frozen before any XB dynamics | 21ba62facb1d7fdd0a59b7899f31528ea39732589a7325d97c8e20dd6518293e |
| Raw stdout, 2719 bytes, LF including final newline | 1bbce5e2a490559b763244a0c9676e254c4297903fffc2de5e83ef0c1bf306c4 |
| Concatenated raw joint roots | ac73892a01a2790fe397dd1c3b29a760ec386903374f659c63574994d7319a87 |

The registration was saved, committed in the local working copy, hashed
and announced in the conversation before the first trajectory. This is
a local order record, without an external timestamp service. The runner
checks the registration digest before injection. First run on CPython
3.12.16. A subsequent type-only edit annotated the variable-length
prediction tuple for mypy. Both the original and delivered runners
reproduced the same stdout on 3.12.16 and 3.13.5 (also under -O on
3.13.5). A successful exit means the registered outcomes reproduced,
including the negative plasma decision.

There were 39 histories and 1161 transitions plus a fresh replay of
each. The digest takes one 32-byte joint root per visited slice, including
genesis, once per replay pair, in stdout row order and increasing tick.
All 1200 snapshot pairs and roots agreed. All 1161 post-hop triples
(v,Ex,Ey) agreed exactly with a separate integer calculation using two
pair coherence vectors and the unwrapped relative link phase. The latter
is in the tests and uses neither the predicted words nor the lattice
update. These comparisons are deterministic and supply no statistical
confidence interval.

### Verification after the registered run

The 48 XB tests and 180 related tests passed together on CPython 3.12.16,
pytest 9.2.0, NumPy 2.3.5 for the existing EM tests. This was a targeted
run. The initial subset lacked earlier fixtures. I retrieved the missing
pinned files and reran all seven modules. Ruff and mypy passed on the
two new Python files.

    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_walk_plasma.py tests/test_backreaction.py tests/test_backreaction_oracle.py tests/test_coupled_block.py tests/test_lattice_em.py tests/test_quantum_walk.py tests/test_quantum_walk_gauge.py
    ruff check experiments/walk_plasma.py tests/test_walk_plasma.py
    MYPYPATH=src mypy --explicit-package-bases --follow-imports=silent experiments/walk_plasma.py tests/test_walk_plasma.py

Two test-only faults exercised the checks. Disabling the phase response
inside the actual advance while restoring the charge header left T
unchanged but flipped F's last sign. Adding four to each x current left
its divergence unchanged and was caught by the independent edge audit.
The tests also cover refusal past the legal mix budget, a changed
registration, a broken final cycle, invalid controls and a synthetic
positive frequency ladder. None of those fixtures enters the run.

## Captured stdout

Remove the four Markdown indentation spaces per line to recover the LF
text. Period columns give v then Ex in ticks. The final short rows show
all crossings times W and all Ex values instead.

    XB-1 registration_sha256=21ba62facb1d7fdd0a59b7899f31528ea39732589a7325d97c8e20dd6518293e
    integrity=PASS histories=39 steps=1161 replay=PASS
    roots_sha256=ac73892a01a2790fe397dd1c3b29a760ec386903374f659c63574994d7319a87
    arm s mode n predicted_P(v/Ex) observed_P(v/Ex) min_v max_v min_Ex max_Ex samples
    O 1 full 281492156579840 DC/DC DC/DC 0 0 0 0 PASS
    O 1 source-off 0 DC/DC DC/DC 0 0 0 0 PASS
    O 1 phase-off 281492156579840 DC/DC DC/DC 0 0 0 0 PASS
    O 2 full 1125968626319360 DC/DC DC/DC 0 0 0 0 PASS
    O 2 source-off 0 DC/DC DC/DC 0 0 0 0 PASS
    O 2 phase-off 1125968626319360 DC/DC DC/DC 0 0 0 0 PASS
    O 3 full 2533429409218560 DC/DC DC/DC 0 0 0 0 PASS
    O 3 source-off 0 DC/DC DC/DC 0 0 0 0 PASS
    O 3 phase-off 2533429409218560 DC/DC DC/DC 0 0 0 0 PASS
    D 1 full 281492156579840 DC/DC DC/DC 0 0 4 4 PASS
    D 1 source-off 0 DC/DC DC/DC 0 0 4 4 PASS
    D 1 phase-off 281492156579840 DC/DC DC/DC 0 0 4 4 PASS
    D 2 full 1125968626319360 DC/DC DC/DC 0 0 4 4 PASS
    D 2 source-off 0 DC/DC DC/DC 0 0 4 4 PASS
    D 2 phase-off 1125968626319360 DC/DC DC/DC 0 0 4 4 PASS
    D 3 full 2533429409218560 DC/DC DC/DC 0 0 4 4 PASS
    D 3 source-off 0 DC/DC DC/DC 0 0 4 4 PASS
    D 3 phase-off 2533429409218560 DC/DC DC/DC 0 0 4 4 PASS
    T 1 full 281492156579840 4/4 4/4 -128/16385 128/16385 0 2199023255552 PASS
    T 1 source-off 0 4/DC 4/DC -128/16385 128/16385 0 0 PASS
    T 1 phase-off 281492156579840 4/4 4/4 -128/16385 128/16385 0 2199023255552 PASS
    T 2 full 1125968626319360 4/4 4/4 -128/16385 128/16385 0 8796093022208 PASS
    T 2 source-off 0 4/DC 4/DC -128/16385 128/16385 0 0 PASS
    T 2 phase-off 1125968626319360 4/4 4/4 -128/16385 128/16385 0 8796093022208 PASS
    T 3 full 2533429409218560 4/4 4/4 -128/16385 128/16385 0 19791209299968 PASS
    T 3 source-off 0 4/DC 4/DC -128/16385 128/16385 0 0 PASS
    T 3 phase-off 2533429409218560 4/4 4/4 -128/16385 128/16385 0 19791209299968 PASS
    A 1 full 281492156579840 8/8 8/8 -1/2 1/2 -140746078289916 4 PASS
    A 1 source-off 0 8/DC 8/DC -1/2 1/2 4 4 PASS
    A 1 phase-off 281492156579840 DC/DC DC/DC 0 0 4 4 PASS
    A 2 full 1125968626319360 8/8 8/8 -1/2 1/2 -562984313159676 4 PASS
    A 2 source-off 0 8/DC 8/DC -1/2 1/2 4 4 PASS
    A 2 phase-off 1125968626319360 DC/DC DC/DC 0 0 4 4 PASS
    A 3 full 2533429409218560 8/8 8/8 -1/2 1/2 -1266714704609276 4 PASS
    A 3 source-off 0 8/DC 8/DC -1/2 1/2 4 4 PASS
    A 3 phase-off 2533429409218560 DC/DC DC/DC 0 0 4 4 PASS
    F 1 full 264200 Wv=257,0,257 Ex=-1028,-1028,-2056 PASS
    F 1 source-off 0 Wv=257,0,-257 Ex=0,0,0 PASS
    F 1 phase-off 264200 Wv=257,0,-257 Ex=-1028,-1028,0 PASS
    controls=PASS sensitivity=PASS exact_predictions=PASS
    signature_D=FAIL resolved=0/3 distinct=0/3 ordered=0 ratios=0
    signature_T=FAIL resolved=3/3 distinct=0/3 ordered=0 ratios=0
    plasma_signature=FAIL dilute_limit=INACCESSIBLE
