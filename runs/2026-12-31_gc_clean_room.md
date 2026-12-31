# GC | Can another implementation reproduce law 21?

**PASS.** The two implementations agreed on every one of the 320 randomized
local configurations and 64 published mirror trajectories. All 65,856
block comparisons were accepted, with zero differences. All 20 one-line
mutants were killed. No implementation erratum is indicated by this run.

[Registration](2026-12-31_gc_clean_room_REGISTRATION.md) SHA-256
`61f1f09ad5b0e33b0f6fa291c2a4c999d694cb883a0bfb7a09255f8afc087025`.
This was a local prospective hash, without an external timestamp. The
specifier knew the [RM-31 result](2026-12-31_rm31.md). The order was
registration, contract, separate implementation from the text, hash freeze,
then differential execution. Mutation tests ran independently after the
registration and before the differential comparison.

## What was independent

The specifier read law 21, nitrogen, carbon, blocks, bend and subcycle.
The reference author worked in a separate context without the production
source, test suite or earlier implementation. Inputs were AGENTS, the
[contract](../docs/contracts/CONTRACT_ZeldovichSaddle_v0.1.md), three
wording clarifications and a Python interface list. The clarifications
specified the scalar potential return, units of J and the distinction
between a three-edge path bound and the number of neighbors. They
preceded comparison and changed no formula. The reference runs in
isolated Python with no site packages. It builds its own Decimal knots,
stores Hermite coefficients, finds edges within local halos by combinations,
computes neighborhood norms from endpoint sums, and accumulates the
integer energy numerator directly. The production side uses a cell search,
set unions and rational energy. Each computes all three digest layers.

The two paths share the RM-31 launch sampler only for preparing the
published inputs, plus Python's standard arithmetic and hash primitives.
The driver copies the initial immutable integer fields. From that point the
two engines compute their own kicks, steps, policies, energies, states and
receipts. The driver uses exact equality, including the original archived
start and return roots. Injecting a one-unit error into the fifth receipt
sample makes the driver fail even if the endpoint agrees.

| Frozen item | SHA-256 |
| --- | --- |
| Contract | `78bf8be364bbc8874db15573834e50297a5f2d56bd1312c9defdeed00e1db0f6` |
| `impl/zeldovich_saddle_ref.py` | `15f9394c60e47c8a29bc104998e0f334b06245cd82eeccf7d00196c7cc7403a3` |
| `src/simtheory/contracts/reactive_md/zeldovich_saddle.py` | `d6a8698f5a8d729a40ca1bd0278d57e92b1fb4d202a1e6b3176df9bfffe66b3b` |
| RM-31 input mirror table | `9f9f8e94fcbc762583cbabae6651f82d6e313eaadfe5a150dba1a5c738380fb3` |
| `experiments/zeldovich.py` for this run | `1be69b9733659a33d37ccd0332003044c1b6ada0306831f4b44b93314022a104` |

## Registered comparisons

Each local frame used seed 210031000+i, i=0 through 319. Every frame
entered one block with band 1/10 eV. There was no selection or replacement.
The comparisons cover Q59 potential, all integer kicks, sorted bonds,
exact total energy, atom fields, policy, frame and boundary digests, block
decision, parent, counts, nine energy numerators and receipt digest.

| Local panel | Accepted / 64 | Positive saddle energy at launch | At least 4 cells per axis | Edge crosses a seam |
| --- | ---: | ---: | ---: | ---: |
| Windows | 64 | 64 | 30 | 34 |
| Switch edges | 64 | 14 | 32 | 36 |
| Competition | 64 | 64 | 24 | 43 |
| Separated clusters | 64 | 64 | 64 | 33 |
| Controls | 64 | 0 | 29 | 10 |
| Total | 320 | 206 | 179 | 156 |

The last two columns describe the indexed input geometry after the run.
An edge crosses a seam when wrapping changes a displacement component.
Forty controls had no candidate edges. The clusters panel used two
separated neighborhoods in a 70 Å cube. Competition frames have two N
arms and H/O/N competition for the attraction denominator.

Each of 6, 7, −6, −7 used indices 0 through 15 in the original launch
order. Each engine advanced 512 blocks, reflected centered momentum at
tick 4096, and advanced another 512 blocks at the same 1/100 eV band.
A reflection maps the clock to 8192−t. Stored history serves only to
check equality of reflected frames, policies and state roots and reversal
of the nine-energy vectors. No undo or state restoration drove the return.

All 64 returned to the published genesis and return roots. The mirror
panel compared 65,536 receipts and 32,832 reflected boundaries, including
the turn and the final reflection. Within each implementation 32,768
return vectors matched the reversed outbound vectors. Including local
cases, the two sides compared 592,704 integer energy entries at 526,848
fine advances per engine. The energy count includes shared endpoints.
Neither side rejected a registered block.

Six mirrors had a positive barrier at an outbound boundary. These were
indices 1, 3, 12 in channel 7 and 1, 3, 15 in channel −7. They match the
archived exposure flags. The other 58 returns check integration and commitment
symmetry with limited direct evidence about the barrier. This is why
the 206 exposed local starts and analytic mutation witnesses matter.

The [summary table](2026-12-31_gc_clean_room_summary.tsv) has SHA-256
`4420cef01b139b9e8aecb3198987a06578a4bba75912fdeee937d80ad88f0d5c`. Its panel hashes commit ordered raw digests. For a local
case append genesis root and ASCII A followed by receipt root, or ASCII R
if both reject. For a mirror append genesis root, 512 outbound receipt
roots, turn root after flip, 512 return receipt roots and fully reflected
return root. Hash each resulting byte stream with SHA-256. Local exposure
is measured at launch and mirror exposure at outbound block boundaries.
Neither measurement affects acceptance.

## Supplemental checks

The contract's second seam example makes a compact interoperability
vector. Use N,O,O in that order with both radii 7Q/4, zero initial p,
tick zero and a 1/100 eV band. Both engines obtained V = −917037278483185664,
no bonds and x kicks (1618575180, 460867507, −2079442687), other components
zero. The first block commits the following digests.

| Object | Root |
| --- | --- |
| Genesis | `904a0035d4480f74c8338df36e4f9b9c3660da090f9754b179e8610a518550bd` |
| Child | `b30256223701af58fb418058c1ba8d0b21a3fde72b8403da90d0703febb4df7f` |
| Receipt | `59a05237efdc2bb0895b078a1273e479ba669a1ea064d66744af0f029b10a229` |

`tests/test_zeldovich_saddle_ref.py` checks the worked examples, radial
values and slopes at 7,212 distances across six kinds, 225 barrier pairs,
signed tie rounding, coincident atoms, zero rows, seam and long-chain
ownership, replay, inverse steps, malformed receipts and rejection guards.
A follow-up test uses the law-15 one-unit cutoff witness across a seam.
An extra unit of squared separation removes a zero-attraction edge and
changes one kick by one unit. A second follow-up checks a non-genesis
boundary exactly on the allowed band and one numerator over. These are
diagnostics outside the registered panel.

## Mutation evidence

The runner in `tests/test_zeldovich_mutations.py` compiled the original
source and each independent replacement in a fresh in-memory module. All
six checks passed on the control. All 20 mutants failed assertions on the
first scoring pass. No survivor needed a new test. A later comment and
formatting cleanup produced identical scoring stdout, SHA-256
`bfb944692e06eec64e358722ce8a222d3505cc1c3bf7b95d64c13d556777f13b`.
The handoff records every changed expression, source line and failing
assertion. One sufficient witness per mutant is listed below.

| ID | Single change | Killing check |
| --- | --- | --- |
| M01 | Raise N–O lower limit to 25/16 | ridge |
| M02 | Lower N–O upper limit to 31/16 | ridge |
| M03 | Lower O–O cutoff to 31/16 | taper |
| M04 | Extend O–O plateau to 25/16 | taper |
| M05 | Increase HEIGHT by one Q40 unit | ridge |
| M06 | Square the radial shape instead of cubing it | ridge |
| M07 | Change radial derivative coefficient to −23 | ridge |
| M08 | Change tail constant to 11 | taper |
| M09 | Floor Q40 products | ridge |
| M10 | Keep first N–O arm only | center_energy |
| M11 | Change complement branch point to 1/4 | taper |
| M12 | Use t on both halves of the folded tail | near_cutoff |
| M13 | Halve the O–O derivative | taper |
| M14 | Charge the first O in the sorted edge | center_energy |
| M15 | Keep only the first center | center_energy |
| M16 | Reverse projected impulse sign | projected_impulses |
| M17 | Add the partner impulse | projected_impulses |
| M18 | Double projection divisor | projected_impulses |
| M19 | Shift energy by 18 bits | center_energy |
| M20 | Reflect with one kick | reverse_centered |

Shifting the four window edges inward by 1/16 Å changes behavior.
Changing only strictness at a zero-valued endpoint can leave an equivalent
law. The tiny-tail check uses s=2Q−1024, where the folded square rounds
to zero. M12 instead gives 604731395276 in Q40 energy.

## Reproduction

Base `0ab0d45339e46bd02bf667bee81b1cb6ed9f0f5c`. Git transport failed
certificate verification. The TLS-verified archive's ZIP comment matches
the full commit. Its SHA-256 is
`085900db02ecf0bc7db91e8fe75fa054ed0280276a6ccae25eadff5885c6411b`.
No production law, historical registration or native library changed.
Use Linux, Python 3.12.16, pytest 9.2.0, Ruff 0.17.8 and mypy 2.5.0.
Run from the repository root with a new prefix because save uses exclusive
creation. The experiment needs no compiled extension.

    export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=src:.
    out=$(mktemp -d)
    python3 experiments/zeldovich.py rm31-clean --workers 7 --prefix "$out/gc"
    cmp "$out/gc_summary.tsv" runs/2026-12-31_gc_clean_room_summary.tsv
    python3 tests/test_zeldovich_mutations.py
    python3 -m pytest -q -rs tests/test_zeldovich_saddle_ref.py tests/test_zeldovich_mutations.py tests/test_zeldovich_saddle.py tests/test_zeldovich.py
    python3 -m pytest -q tests/test_docs_match.py -k 'every_file_the_docs_cite_exists or every_experiment_has_a_run_note_or_ci_step'
    python3 -m ruff check experiments/zeldovich.py impl/zeldovich_saddle_ref.py tests/test_zeldovich_saddle_ref.py tests/test_zeldovich_mutations.py
    python3 -m mypy --explicit-package-bases experiments/zeldovich.py impl/zeldovich_saddle_ref.py tests/test_zeldovich_saddle_ref.py tests/test_zeldovich_mutations.py

On the final native-free tree 59 tests passed and six existing
accelerator tests skipped. Branch coverage with coverage.py 7.18.1
reached 100% on both law modules (production 89 statements, 28 branches,
reference 412 statements, 140 branches). The initial coverage check
measured 95% on the reference. Three supplemental tests then exercised
the zero-norm case, input and type guards, and an injected momentum
error while energy stayed within tolerance. No engine or campaign code
changed. Ruff and mypy passed on all four delivered Python files.

A separate scratch copy made before those last three tests used the
optional C++ kernel (g++ 14.2.0, C++17, -O3, -Wall -Wextra -Werror -fPIC
-shared). All 134 tests passed there, including the six
skipped above. It ran the four modules in the first pytest command plus
`tests/test_rm31.py`, `tests/test_rm30.py`, `tests/test_rm28.py` and
`tests/test_air_statistics.py`. The registered comparison never loaded
the accelerator. These are scoped checks. The full repository suite
was outside this experiment.

**Interpretation.** Accept the independent replication for the registered
domain. Reversal is a sensitive check of arithmetic and state commitments,
but an incorrect potential can also be reversible. The two implementations
could share a specification error. The data support consistency of the
integer law on this panel. The RM-31 N + O₂ forward slope discrepancy
(about 47% steeper than its reference) remains open. No kinetic rates
were refitted or newly measured here.
