# MB | Independent XB-11 replay | 2026-12-28c

Base 142ec5ecf7f95e6d93726ffbcd29a4f570aa220b. Brief at
df7f80e661592b1eb8e798a5d50daef9bdefaff4. Local registration SHA-256
d08516d7aeee6962c3eca14e2bd6687afeb1958042154f2b221edea46694d81e
binds the reference SHA-256
2d2e730129d36d393717b766712454e0e8e95be22dd9ebe6e7ff5f33dc0c2482.
Record 007 hashed the new reference. Record 008 hashed the registration
and reference before the first oracle import (009) or simulation (010).
This records local ordering. There is no third-party timestamp.

## Result

MB PASS. The reference and the pinned module agreed on all ten jobs,
including all 2,592 transitions and 2,602 slices. There were zero
differences over 361,668,214 state integers, 72,856 account coefficients
and 26,481,488 grid values. Both terminal digests matched the prior LA
record on all ten jobs. All scored guards stayed clear. The diagonal
jobs changed 69 and 35 link powers, so this comparison reaches active
feedback. The other eight jobs had no changes.

The earlier XB-11 optical score remains E PASS, S PASS, O FAIL, C PASS.
The original finite-source echo misses still count. This comparison
checks exact state evolution and account arithmetic. It neither repeats
the optical fits nor changes the outcome of the physical experiment.

## What was compared

The two engines receive freshly allocated copies of the same Gaussian
launch. The independent solver uses site-major (y,x,port,power) data,
constructs the midpoint sum before subtracting old momentum and encloses
the three irrational basis elements with integer square roots. The oracle
is accessed via Grid, start, step, balances and public state fields.
Neither side consumes a time series or a successor from the other.
The static geometry is regenerated from signed coordinates. Row symmetry
has one stored y and multiplicity N. A diagonal job evolves N² sites.
Backward differences of the forward curl reach at most one diagonal.
Neither guard outcomes nor integrated quantities enter any local update.

The checker accounts for 82 integers per stored cell and 15 scalars or
global coefficients per slice. These are the complete declared State
fields t,d,den,psi,rho,beta,j,links,k,e,b,a,p,charge,support,total.
It verifies order, keys, shapes and exact integer equality. In addition,
it compares six static entries per cell (bias, ion, active, paired) and
eight grid settings/derived scalars on every slice. Counts include
repeated values and zero coefficients. They count comparisons, not
independent samples. The five balances are K, S, field, bare kinetic
square and stagger. The sum of both kinetic terms and the total give
seven four-coefficient comparisons per slice. Some checks intentionally
overlap. The support entry is also part of State.

For D'=fD, d'=4d, the independent reference carries 4dK in k and
16D²S in support. Its work increment in next support units is
8(D'/d') sum j'·(fE_num+E'_num), with j'=d'J. It separately prices
the phase differences on changed links using the old outgoing coin
and opposite destination amplitudes. It checks 4d'L=k'-4k, then
subtracts 4(D'²/d') times that switch numerator. The genesis checksum
rescales by f². Each tick checks integer Gauss, continuity, norm,
curl, stock, net charge and flux, midpoint and local unreduced work,
and total energy. K is signed and the external support is explicit.
The imposed background can take momentum.

The schedule is the pinned LA registration, lines 40–52, 90–96 and
140–160, including both actual 2D launch patches. The 23 KA rows
come from its frozen input table (lines 38–62), plus the stationary
control (line 64). They are data. The runner contains no imported
preparation or spectral code. The uniform jobs cover the four pairs
of inverse density and inverse guide. C0,C3,C5 use t=0, u=1/4.
The vacuum width is zero. S and P use [-560,560). Each entry below
includes genesis. The Switches column counts individual link-power
changes over the trajectory. Guard reports the first guard hit. A dash means no hit.

Job  Steps  Switches  Guard  Terminal SHA-256 (reference = API = LA)
C0     512         0      -  35167337d6ad78e1ffceafb73ad565ab67cae0cd2729aa1c801e41371721b8f4
C3     512         0      -  801ca5830e7418df4958b4d9cfb7fc68c6e61e15d6a61ec25e25252bc4712311
C5     512         0      -  e2c2e00ee3a904a8772ffdd42925044a658a99e6519c4120e387d19016a555a6
O0      48        69      -  848eec5347dfeae3384071b4e396aa809e166cb976588efd03ae1e4325bb12c6
O1      48        35      -  eb9be97b88385468cc52b2ddb1ad4506f1a114a3e73929fa5108970c03d24ebb
S88    192         0      -  fd0ab25bfa1fa6080f27f5a855835d847b899c1b1c75384745f66902080a3d6c
S84    192         0      -  483b29fba312146e694b90ea0e5f1441fe78a3915603eb081f25cb816bba1755
S48    192         0      -  9d2209be4693ae54f3019f8c06049a43f0d587baca592d078fbae2e047168a7e
S44    192         0      -  20ff47c3cdc54dc9c841d7bfe6978ecc0bb3f9936fad7654d2e1d92c53576fc8
P      192         0      -  e95d3f35823eff8a0b79a5b1a34dcd071b5ec89f624d09d6023d69f5c3913e34

For each engine the runner independently feeds the declared State
fields, including scalars, into SHA-256 in C order. Each integer x has
a two-byte unsigned little-endian length (abs(x).bit_length()+8)//8
followed by that many signed little-endian bytes. This is the replay
convention in the XB-11 note lines 205–208 and KA note lines 177–180.
LA command 009 supplies ten external check values. The job identifies
the grid. The same serializer is used twice, with an independent
known-byte unit test and the ten stored targets. This does not define
or certify a consensus codec.

## Edges, controls and limits

All 20 additional N=16 trajectories agreed, with 104 transitions,
124 slices, 1,089,508 state integers, 3,472 account coefficients,
80,576 grid values and 20 matching terminal hashes. Six launches
at x=-8,-7,-6,5,6,7 first touched a guard at ticks 0,0,1,1,0,0.
For each geometry there were seven further probes with empty material,
a single layer, paired zero guide, north and south current, a full seam
and a Gaussian-integer launch. The seam and complex probes first reached
guards at ticks 0 and 5 respectively. These are deliberately periodic
edge cases. The public step accepts them, while the experimental guard
would exclude them from scored evidence. The remaining ten probes never
touched a guard. The axial single layer permits y motion. The diagonal
single layer has no conducting pairs.

The API rejects m=-4 and -8, inverse density zero, N=8 and intervals
that extend past the last signed layer. None of these rejections counts
as a matched trajectory. Empty material is length zero at valid inverse
density. The reference accepts signed m as a mathematical extension.
For both signs, F=diag(1,-1) gives FRF=-R. Tests compare its negative
kick with the reflected positive public kick on a sequence of states.
At the worked launch reversing the guide reverses p_x, retaining p_y.
As an additional test for m=-4 and -8, conjugate an axial Gaussian
packet and swap N/S ports. Through six ticks at fixed link powers the
positive oracle and negative reference correspond under that reflection.
The test checks the spinor, individual fields and balances, including
the signs of b, k and the initial checksum. This is a symmetry test
only. It supplies no evidence for signed API admission or the same
mapping after a phase switch.

All 42 tests passed. They cover both worked examples, charge signs,
the staggered field and support, real basis products, exact ties,
an irrational perturbation below 2^-100, a fresh post-hop overlap,
interface masks, two-step locality on prepared states, both guide
magnitudes and mixed integer types. A one-unit change to each of
the 16 declared fields separately triggered the comparison and altered
the digest. Independent one-unit changes to all five balance vectors
were also detected. The mutation tests use altered copies or substitute
a return value inside the test process. No project source is patched.

## Proposed clarifications to CONTRACT_WalkerMagnetizedPlasma_v0.1.md

* Lines 26–32. Specify [first,first+length) in signed layers, without
  wrapping the interval. Require -N/2 <= first < N/2 and
  0 <= length <= N/2-first for every interval, including empty ones. Empty
  material has length 0, full material starts at -N/2 and has length N.
  Compute the signed diagonal layer as ((x+y+N/2) mod N)-N/2.
  Apply periodic adjacency to both endpoints, including the full seam.
  The reference can also express wrapped subintervals. The comparator
  restricts itself to the public nonwrapping domain.
* Lines 34–36, 73–76 and 91–96. Specify that density and guide are
  inverse parameters. Vacuum uses an empty interval, never density=0.
  Use the paired magnetic formula only for m>0. At m=0 every active
  component uses f(P-U), including members of a pair. Substituting
  m=0 in the magnetic expression instead gives -a_u P. Label negative
  m as outside v0.1. Define DEN in line 76 as the v0.4 constant 4
  if that identification is intended. Give it a different name from
  the evolving XB-11 field denominator D.
* Lines 41–55, 65–72 and 88–89. State the storage convention in one
  place. Use E,N,W,S, multiply a positive hop by ζ^link and the reverse
  by its inverse. Round the physical excess A' to nearest even before
  adding the bias modulo 16. At genesis set j=0 and links=bias.
  At the successor store j=d'J, beta'=4 beta and total'=f² total.
  Here beta denotes the numerator of a physically fixed charge. Scale
  every reported balance by 16D², retaining k=4dK separately.
* Lines 98–101. Check the seven raw coefficients of the two degree-three
  coefficient-vector products summed at each active pair, before real
  basis reduction. For (p'-p+E) and (p'+p) use common numerator scales.
* Lines 103–111 and 138–159. Separate periodic state acceptance from
  the experimental guard. Specify outer two stored x/y index layers
  from genesis, no replicated y guard, and the extra signed layer guard
  for O. Exempt fixed ions and bias. Link the job inputs and record
  order/byte rules above beside the readout so that a clean-room reader
  can reproduce all ten terminal commitments without consulting code.

## Reproduction

Run at the pinned base with the five delivered files added. Python
3.12.16, NumPy 2.3.5 and pytest 9.2.0 were used here. From the root

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    sha256sum runs/2026-12-28_walker_magnetized_plasma_cleanroom_REGISTRATION.md impl/walker_magnetized_plasma_ref.py
    python -u -m experiments.walker_magnetized_plasma_cleanroom --workers 9
    python -m pytest -q --tb=line tests/test_walker_magnetized_plasma_cleanroom.py

One worker is sufficient. Worker completion order can vary. The runner
checks both pins and exits nonzero on a scored mismatch, incomplete job,
guard violation in a scored job, failed target or probe disagreement.
The tests include extra domain and signed controls. The first checkout
attempt failed certificate verification. A TLS-verified codeload ZIP
with the full base ID as its comment was used directly via zipimport.
No TLS exception, remote repository write, live quantum service or hardware call.

The initial setup lacked pytest. Record 004 installed it. The first
adapter checked every value, shape, header and terminal target (015,
016). For the final adapter I added strict checks inside object arrays,
avoided mixed signed/unsigned promotion, restricted the interval and
reported worker completions as they arrived. The reference and job
inputs were unchanged. Record 027 repeats all 30 trajectories with
the delivered runner. Rows agree by job across the two passes.
Record 030 was an auxiliary input inventory. Its last print statement
used the oracle's field name first for the reference Box.start and
raised AttributeError. Record 031 corrected that print and lists every
launch norm. Neither command supplied data to the comparisons.
Record 032 ran the delivered tests. Record 048 is a packaging-only
assertion failure. The log parser compared text "None" to the Python
object None. Comparing it to the literal string verified the 10 probe
guard hits. No results or project code changed during that correction.
 The full unrelated repository
suite was outside this assignment.

## Source and file inventory

Human-readable project inputs and why they were opened

* handoff/briefs/BRIEF_MB_CleanRoomWalkerPlasma_ChatGPT_2026-12-28c.md
  at df7f80e661592b1eb8e798a5d50daef9bdefaff4, then AGENTS.md
  and the following project files at the named base.
* Drive 00_CHANGELOG (top) and 01_Specs/SPEC_Roadmap_v1.7_Claude_2026-12-20
  for project procedure. They supplied no rule or oracle values.
* docs/contracts/CONTRACT_WalkerMagnetizedPlasma_v0.1.md
* docs/contracts/CONTRACT_GroverSlab_v0.1.md
* docs/contracts/CONTRACT_LatticeEM_v0.4.md
* docs/contracts/CONTRACT_RadiatingWalkLedger_v0.1.md (XB-9 conventions)
* src/simtheory/contracts/walk_radiate.py, the expressly allowed frozen
  XB-9 contract. Selected docstrings, quantization, crossing, shift and
  call convention only. No target formula was extracted from XB-11 code.

After the freeze, the following supplied inputs and digest conventions

* runs/2026-12-28_walker_magnetized_plasma_REGISTRATION.md
* runs/2026-12-28_grover_slab_REGISTRATION.md (KA launch data)
* runs/2026-12-28_walker_magnetized_plasma.md (counts, digest convention
  and location of the previous results)
* runs/2026-12-28_grover_slab.md (terminal byte convention)
* Drive 04_Research_Notes/LA-handoff_ChatGPT_2026-12-28b.txt, filtered
  for record boundaries and digest strings, specifically command 009
  stdout. No code block from that file was used as an implementation.

Runtime checks read /proc/stat and /proc/loadavg. The codeload archive base.zip was indexed by filename. The Python
interpreter loaded these members under src/simtheory/ for public API
calls. These imports are distinct from reading implementation text.

    __init__.py
    contracts/__init__.py
    contracts/lattice_em.py
    contracts/rational_phase_walk.py
    contracts/walk_waves.py
    contracts/walk_magnetic.py
    contracts/walk_radiate.py
    contracts/walker_magnetized_plasma.py

The last module was executed only as the required black box. Its
public signatures, attributes, results and exceptions were observed.
No source listing, inspection of function bodies, disassembly or
original experiment/test execution. No optics or diagonal-echo module
was needed. No frozen file was modified. This delivery leaves the
repository and the shared changelog untouched.

New project files opened are exactly the five FILE entries in this
handoff. Scratch consisted of base.zip, setup/000.{cmd,out,err,rc},
logs/001 through 048 with the same four extensions, the assembled
handoff and the transient packaging checksum delivery.sha256. Pytest created only
its ordinary local .mb_cache metadata (.gitignore, CACHEDIR.TAG,
README.md, v/cache/nodeids). Two cgroup metadata paths in record 000
were absent. Directory/filename listings are not source reads. This
inventory excludes runtime internals of the OS, tools and installed
Python packages. Full command streams follow the file blocks.
