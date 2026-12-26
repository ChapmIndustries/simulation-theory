# XE-1 | Clean-room replay of CoupledBlock v0.2 | 2026-12-25

PASS. Both engines agree on every tested snapshot. That includes the links,
complex channel components, fields, populations, momenta, clocks, charge
metadata, static countercharge and all three root byte strings. There was
no counterexample to minimize.

## How to repeat

Use dfe5e537db9f6ac7384b47ecdf3ab6af032477c1. Save the six file bodies at
their indicated paths with LF endings, including the final LF in each hash.
Keep the existing source and WA-1 files byte-exact. From the root run

    PYTHONPATH=src python -m experiments.backreaction_differential

This checks the pins, compares every tick including genesis, repeats both
engines from injection, and checks the independently generated WA-1 stream
against the original runner. Use --index 0 through --index 2399 to print
one complete random input and repeat it. Use --mutants to run fault tests
in temporary directories. The remaining commands and gates are in
[the XE registration](2026-12-25_backreaction_ref_REGISTRATION.md).
The large random run is a separate command. Pytest samples the first and
last six indices and exercises the registered matrix and boundary cases.

## What was frozen and when

1. Read the XE brief and AGENTS.md first, then the administrative material
   in 01_Specs (Roadmap v1.7) and 00_CHANGELOG. Only the four contract
   documents listed below supplied the physics and encoding. Neither the
   implementation nor its tests, the earlier reference, the WA-1 registration
   or the project runners were read during engine development.
2. Wrote the complete standalone engine, made it read-only and recorded
   its SHA-256 before opening the production module or its tests. The
   reference tests were drafted separately from the same contract texts.
3. Only after that freeze, opened the project sources, tests, runner and
   WA-1 registration. Pinned the new XE-1 registration and then the generator
   and adapter before any XE execution. The two Git trees at the user pin
   and the brief's 1eab575c5c71449316b01ec64369f6e5aab40d2a differ only
   by six added briefs. The compared code, contracts and WA-1 are identical.
4. Ran the checks against those pinned files. Neither engine was patched
   to achieve agreement. The hashes below were recorded locally in order.
   This is a process record, with no claim of an external timestamp.

| Frozen file | SHA-256 |
|---|---|
| impl/backreaction_ref.py | b70d16bd284e87f5024c150e0851cce53c12f2ad17fd76e435a1018310732237 |
| runs/2026-12-25_backreaction_ref_REGISTRATION.md | c57bd69ec590cb414857794ce64249fab7a2dc5a5d32b9c23128ff37ed1d5490 |
| experiments/backreaction_differential.py | 7a7a7dc0121f8f1950ae784338d7b95b132aae2e81c87b03b0fb4c5b1a87730d |

## Observed agreement

Each count excludes replay. A snapshot contributes one EM root, one inner
v0.1 root and one v0.2 joint root to the comparison. A site transition
counts one vertex updated for one block.

| Inputs | Histories | Blocks | Snapshots | Site transitions | Root differences |
|---|---:|---:|---:|---:|---:|
| Random, six groups of 400 | 2,400 | 4,800 | 7,200 | 121,615 | 0 |
| WA-1 strips and packet, both gauges | 20 | 88 | 108 | 7,000 | 0 |
| Total | 2,420 | 4,888 | 7,308 | 128,615 | 0 |

All 21,924 root comparisons matched on the first pass and again on replay.
Within each engine the fresh replay reproduced every state and root.
The following SHA-256 values cover only the concatenated raw v0.2 roots,
ordered as in XE-1. Both engines agree on each input before accumulation.

| Group | SHA-256 |
|---|---|
| Random | f5b7cc60536795232748baff6f6a2fc1be2fa4ce69314d148a27d2fc76beefb1 |
| WA-1 | cc9e68ee9979e60fb83c37b1dfb9bd2ea6b9d861924ca90a78c04149d1b0d1f0 |

Random coverage included 1,209 lifted and 1,191 supplied connections,
989 negative, 1,048 positive and 363 zero source strengths, 2,396 mixing
layers and 4,798 layers with explicit routes. There were 19,080 exact
half ties and 7,985 link updates with 2|MF-Np'| > M. The latter counts
unambiguous clipping witnesses. A cap landing on the other side of an
exact tie could evade this count. Equality of F was checked on every edge.

For WA-1, both media and both q signs gave detector weights (1,9) over
50 with feedback and (9,1) over 50 without it. The origin B at tick 4
was -11q and zero respectively. The advancing front gave 256,64,16,4,1,
with U6/M = 6,291,456. Control front and energy stayed zero. The two
gauges agreed after the specified change of basis. All 54 zero-source
snapshots matched the one-way v0.1 control. Distinct root domains were
checked on those controls. Both engines refused the sourced seventh
packet hop without changing the tick-6 state.

The reference scatters departing charge before the spatial phase, whereas
the project gathers arriving intensities. XE compares J on every positive
edge and infers the project's effective F from its fields and J. It checks
the work sum against the change in the project's shadow energy. A uniform
ring test distinguishes circulation from no current even though both have
zero divergence. An opposite pair cancels on a shared edge.


## Regression and fault checks

CPython 3.12.16, pytest 9.2.0, NumPy 2.3.5 for existing array regressions.
All five XE-1 commands exited zero on their first runs. The 11 named test
files yielded 1,316 passes, no skips or failures, including 39 new XE tests.
One third-party warning concerned the AnyIO pytest plugin's deprecated
CallSpec2 import. Ruff 0.17.8 passed on all four new Python files. The
project files used locally matched their Git blob IDs at the pinned commit.

The unchanged WA script passed seven distinct clean witnesses and caught
11/11 edits. XE ran 26 clean cases before loading any modified copy.
Each of its eight single edits was detected on random index 0, seed
1480916992. Seven edits overlap the WA set by edited file SHA-256. The
two suites therefore exercised 12 distinct modified files in all.

| Edited project rule in XE | First observed disagreement |
|---|---|
| Sign of electric term | t=1 rejected on link curl |
| Remove temporal source rotation | t=1 real W component at (0,0) was 3 instead of -3 |
| Use unmixed charge scale | t=1 rejected on local continuity |
| Substitute W for S in reverse current | t=1 rejected on local continuity |
| Drop electron flux from Ex | t=1 rejected on joint Gauss |
| Add the southern B instead of subtracting | t=1 rejected on work |
| Encode K as zero | t=0 joint root |
| Encode every beta as zero | t=0 joint root |

Five detections were unexpected rejections by the edited project. Three
were actual data differences on accepted snapshots. The two commitment
edits left the decoded snapshot unchanged. The fault harness loads edits
in separate modules after verifying clean files. No import, collection or
digest errors were counted. These checks measure sensitivity to those
specific faults only.

## Ambiguities and decisions from the contract text

Line numbers are one-based at the user pin, including blank lines. C2 is
[CoupledBlock v0.2](../docs/contracts/CONTRACT_CoupledBlock_v0.2.md),
C1 is [CoupledBlock v0.1](../docs/contracts/CONTRACT_CoupledBlock_v0.1.md),
Q is [QuantumWalk v0.2](../docs/contracts/CONTRACT_QuantumWalk_v0.2.md) and
EM is [LatticeEM v0.2](../docs/contracts/CONTRACT_LatticeEM_v0.2.md).
Some choices below are open API details. Others require following a
cross-reference or deciding which version controls a shared rule.

1. **Vacuum and ruleset.** C2 L17-24, L142-146 and L183-194 use the
   seven-grid state even for a vacuum. EM L14-19 also calls the five-grid
   constructor a vacuum. I used 0x454D0002 with seven grids everywhere,
   including zero-momentum planes and zero populations for vacuum.
2. **Coordinate and direction conventions.** C2 L21-28 and Q L23-29,
   L64-80 distinguish coordinates from storage. I used x+1 for east,
   y+1 for north, wrapping each dimension independently, and [y][x] for
   all exposed planes. Direction 2 or 3 retains that label on arrival
   while reading the negative positive-edge exponent at its destination.
3. **Maps, empties and mutability.** C2 L30-35, L52-57 and L142-146
   specify some Python containers but leave others open. C1 L24-27 and
   Q L64-68 allow absent sites. I accept ordinary dicts keyed by (x,y)
   at injection and for routes, tuple coins of tuple pairs, immutable
   tuple rows for links, beta and supplied T, and list rows in list EM
   planes. I expand missing coins to four zero pairs, freeze EM values
   internally and return fresh lists. Explicit zero coins hash as absent
   sites. This reference accepts a narrower adapter surface than production,
   which also permits general mappings and some other temporal sequences.
4. **Initial links versus gauge selection.** C2 L30-33, C1 L33-39 and Q
   L43-60 leave many compatible connections. I preserve supplied links
   exactly. When omitted I scan Ay east and then Ax north on x=W-1 from
   zero base windings. Validate all faces including the last seam. Reject
   incompatible flux. Never lift again while stepping or loading a checkpoint.
5. **Two charges.** C2 L37-46 and C1 L129-135 separate the example K=8q
   from the domain. I allow independent signed int64 q and K, including
   zero, retain both unreduced in commitments and reduce phase exponents
   only modulo four. I use Q L66-68's default q=1 and require K explicitly.
   A nonzero K must divide down exactly even if every local weight is even.
   K=0 requires no shift or nonzero-charge mix limit.
6. **Countercharge and a resumed state.** C2 L47-57 and L123-129.
   I check beta=-K w0 per vertex only at injection, with no redistribution
   to plasma grids. Later I check type, range, sign, multiples, total and
   joint Gauss. Those conditions cannot attest to the original sites.
   An arbitrary checkpoint needs trusted-history replay for that claim.
7. **Layer and temporal input.** C2 L61-76 and Q L70-80 do not spell out
   a common Python constructor. I use a bool mix flag, identity at omitted
   route sites, four distinct plain integer indices and zero for omitted
   T. Validate routes even at unoccupied sites. Entry d picks the source
   channel for output d. The permutation acts after mixing. The scheduled
   route map is external input and the harness copies it for each call.
8. **Timing and divisibility.** C1 L49-66 infers a kick from the one-way
   successor. EM L70 rounds a curl. C2 L66-76 and L99-109 instead select
   the old-field sector. I test every old component, also on insulating
   edges and in controls, and use old E directly. Accept a valid result
   outside the next sector, refusing only the next attempted step.
9. **Current construction.** C2 L77-86 permits sender or arrival data.
   I sum outgoing squared magnitudes with the new scale and orientation
   on the shared positive edge. A spatial phase preserves that magnitude.
   Opposite flows cancel. I check continuity pointwise before updating E.
10. **Grant order and sign.** C2 L87-97 is terse about negative requests.
    From EM L66-89 I used signed nearest-even rounding, consuming only
    positive entries of (rx,ry,-rx_left,-ry_down) from old donor stock
    in order. A refusal leaves the kicked momentum intact. Electrons
    contribute +F to E and -div F to neg. The walker contributes -J to E.
11. **Gauss law after injection.** C1 L111-115 and EM L106-109 preserve the
    bare residual in their own models. C2 L123-129 overrides this audit.
    I require the full joint residual to vanish, allowing the bare residual
    to equal rho+beta. I compare edges separately because circulation is
    invisible to a divergence check.
12. **Width of stored versus temporary values.** C2 L142-149, C1 L129-135
    and EM L34-36, L48-54, L110-116. I use unsigned 64-bit clocks, dimensions,
    m and positive n0 with m<=t. Amplitude components exclude -2^63.
    Other signed fields retain that endpoint. A bit-length check precedes
    any large norm shift. Only stored outputs require representability.
    In particular I form the complete Ampere sum before range validation.
    I reject booleans in integer data. Exception classes and wording are
    local implementation details. Rejection and parent integrity are tested.
13. **What the nested root means.** C2 L131-145, C1 L124-140 and EM L110-116.
    I hash the current sourced EM and walk snapshot in the v0.1 domain.
    I do not run a one-way transition to derive this inner root. The EM
    body is plane-major, the walk body interleaves links and channels per
    site, and beta is dense. All three layers use raw 32-byte digests,
    little-endian fields and the specified separate personalizations.
14. **Gauge and replay.** C2 L151-156 and C1 L91-107. I keep the chosen
    representative, rotating sources by qT and including grad T in the
    updated links, including seams. I check transformed channels and links
    across gauges and exact roots only within a representative. The ordered
    schedule must be supplied separately for replay.
15. **Energy and impulse.** C2 L158-179 and EM L123-151 use different
    diagnostics. I check the single-slice U change against the two signed
    work terms, also when donors run out, and p'-p=-E on conductors.
    There is no closed walker-plus-support energy or momentum requirement
    in this externally routed model.
16. **Worked schedules.** C2 L183-194 abbreviates the masks and initial
    phases. I took absent fields, momenta and T as zero, chose the default
    lift and unit east packets with q=1, and used a global reversal
    (2,3,0,1) on tick 2, both pairs mixed on tick 3, identity elsewhere.
    I treated full density as pos=neg=M. After freeze, WA-1 supplied the
    complete additional charge signs, gauges, controls and targets.

This is an independent implementation check over finite histories. It
does not establish equality on all inputs, public API interchangeability,
or physical validity outside the stated model.
