# DF | XB-7 magnetic transport | ERRATA and reproduction notes

## What was frozen

The brief is at 1ab2003b3253f9da137523714466b4148aace666. The two registrations and
the production comparison use commit 2f6725f0679158ffbfb5686d784880f0686308b7.
Before the reference freeze the only project sources used beyond the brief
were these two LF files under runs/.

- 2026-12-26_walk_landau7_REGISTRATION.md
  SHA-256 609a54a2465e6607343dbcf87af7226ff3b78534193a595eb4f6f4631a13594b
- 2026-12-26_walk_landau7_coefficients_REGISTRATION.md
  SHA-256 10d9d0fad72de72bd87114cf1058d09bc480599058a64e1ffe726829e4da76e5

The local freeze record for impl/walk_magnetic_ref.py was written on
26 December 2026 at 20:18:09 EST, before opening the production module or
any walk_landau7 experiment. Its SHA-256 is
1ab20243ef77b7517b9af6efa148f0f597791da9fc7328becd45a3c051f10519.
The comparison uses those same bytes. This is a local record of order,
without an external timestamp authority. The subsequent production read
gave SHA-256 71c1e6bbc5c1d83861f02b62994ff5efe7390f7350c73f1c895ba835d63f7dd5
for src/simtheory/contracts/walk_magnetic.py.

## How to read the two rules

These are the choices needed to turn the prose into the local state map.
They leave both registrations intact.

H uses rule 0x52500004 and G uses 0x52500005.

1. **Coordinates and memory order.** X and Y are signed integers from -q/2
   through q/2-1. East and north add one to X and Y respectively. Wrap each
   coordinate separately. The registration gives physical directions but no
   storage order. Use keys (X,Y) and slots E,N,W,S. The comparison adapter
   maps these to production indices [slot,Y+q/2,X+q/2,power]. Omitted sites
   have all coefficients zero.
2. **Which channel moves.** Read the four incident slots at one sender and
   compute all four outgoing amplitudes from that same slice. H applies
   (E+N,E-N,W+S,W-S) and preserves the travel label. For G, read
   "sum(all)-2 times each channel" as one sum minus twice the individual
   slot, in agreement with the reflection 2VV* - I after division by two.
   First travel along that outgoing direction. Only G changes the receiving
   label, to its opposite. Reversing the displacement changes the law.
3. **Which phase to apply.** The ket moving forward acquires z raised to
   the positive-tail exponent. The backward hop uses its conjugate at the
   corresponding positive tail. In A, a vertical edge has exponent pX
   independent of Y. In B, a horizontal edge has exponent -pY independent
   of X. Thus pX times dy or -pY times dx evaluated at the sender works
   in either sense, even at a seam. The oriented E,N,W,S loop gives +p.
   This shortcut is specific to these uniform gauges.
4. **Frame versus links.** Launch data are expressed in A. Multiply each
   initial channel by z^(-pXY) once to prepare B. The signed tile choice
   changes seam exponents only by multiples of q. Propagate both charts
   independently. Applying the frame again at every tick would drive B
   with the wrong history. The production adapter uses gauge 0 for A and
   1 for B, with the production frame used for B genesis and observation.
5. **Coefficient ring.** Read the polynomial relation as a quotient of
   Z[T] by (T^(q/2)+1), with z the class of T. Use ascending coefficients.
   A half turn negates a coefficient and a whole turn preserves it, also
   for negative exponents. At q=4 this is Gaussian integer arithmetic.
   At larger q, i is z^(q/4) and two ordinary rational components cannot
   represent every required phase. No tangent, numerical root or floating
   arithmetic enters a step. The XB-7C correction concerns coefficients
   of the spectral polynomial. It leaves the transport ring unchanged.
6. **Divisors and normalization.** Store raw numerators and the square of
   the common positive divisor. With initial common denominator d the
   square is d^2 times 2^t for H or 4^t for G. This works even at q=4 on
   odd H ticks. No common factors are cancelled, and no state is normalized
   to unit probability between steps. A common initial spinor scale such
   as the 1/2 in V delta can be stripped for a linear comparison. Arbitrary
   rational inputs are cleared exactly once. The production differential
   uses plain integer launch vectors with d=1. It compares absolute signs,
   phases and scales, without fitting any of them away.
7. **Flux and domain.** One count p=1 gives 1/q of a turn per face. The
   one-quantum identity uses p=q, equivalent to zero phase on every edge.
   Retain p as supplied, reduce only the phase action. For the reference,
   the uniform count is a parameter supplied to each local hop. Production
   constructs and checks the static LatticeEM snapshot. No field evolves
   as part of the spinor step. Fraction inputs and signed p are extra
   reference capabilities. The differential uses the shared range 0..q.
   Reject empty launches, non-centred coordinates and inexact coefficients
   at the reference boundary. No equivalence of invalid-input APIs is claimed.
8. **Scope of the controls.** The q=4 rational frame comparison to the
   earlier transport law is an XB-7 control. It supplies no extra time
   update for H or G. DF tests the two external-field walks in their two
   specified charts. The magnetic WS line is a stress case. The separate
   exact ballistic test uses zero and a full turn. No orbit, band, feedback
   or closed-system energy verdict follows from DF.

## Coverage and counting

The brief leaves the number of ticks and preparations open beyond a
minimum of six launches. For every q, rule and gauge, the p=1 set uses
nine distinct inputs. Centre E, equal ports and the WS diagonal run for
2q ticks. The three seam basis launches N, W, S, the (1,i,0,0) centre,
a five-site input and a dense tile run for q+2 ticks. The five-site
input uses every power and signed integers wider than 64 bits. Repeat it for
q/2+1 ticks at p=0,q,2,3 and additionally 5,7 when within range.

| q | Cases per rule per gauge | Ticks per rule per gauge | All post-tick comparisons |
|---|---:|---:|---:|
| 4 | 13 | 72 | 288 |
| 8 | 15 | 138 | 552 |
| 16 | 15 | 258 | 1,032 |
| 32 | 15 | 498 | 1,992 |

Each transition is one comparison after one tick of one rule in one
gauge on one launch. A difference is one unequal state, irrespective of
the number of bad entries. Each check covers 4 q^2 (q/2) coefficients,
including zeros, plus the exact divisor and clock. This gives 139,603,968 post-tick
coefficient positions. The 232 initial states count separately. There
are 2,048 additional production B versus transformed A checks including
genesis. The reference uses local sparse sends and the production code
uses dense gathers. Each side advances its own state.

Each mutant is a single substitution in a separate in-memory copy of
the frozen source. Every mutant starts from a clean initial state.
Only the step changes, so an initialization error cannot earn credit.
Run the same comparison on q=8, p=1, both gauges, using the five-site
input. Stop each mutant at its first bad slice. Exceptions abort the run.
Eighteen mutants change coefficients and two change only the squared
divisor. One fault starts on tick five. Mutant trials are excluded from the clean totals.

## Reproduction

Use a checkout at the data pin with the four new files overlaid, LF
endings, and the NumPy extra. Commands run from the repository root
under CPython 3.12.16, NumPy 2.3.5 and pytest 9.2.0.

    export PYTHONPATH=src LC_ALL=C.UTF-8
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
    python experiments/walk_magnetic_differential.py
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_walk_magnetic_ref.py

The differential checks both plan digests and the reference digest at
entry. The test suite checks signed powers, every plaquette including
seams, exact polynomial norms, independent frame arithmetic, sector
support, ballistic transport, zero versus whole-turn flux, locality and
detection of a transient single-entry error. The pytest duration may vary. The exit status of
the differential is nonzero on any clean mismatch or surviving mutant.

## Legacy stdout check

The replays used a separate working directory with the pinned scripts,
dependencies, registrations and run notes. All 33 source blobs were
checked against their Git object IDs. DF adds four files and changes
no existing file. None of the earlier runners imports the new code.

Run each of the five scripts below with Python, and separately run its
_mutants.py companion. Also run experiments/walk_landau7_feedback.py.
Capture stdout as bytes, keeping stderr separate. The comparison uses
the same environment as above plus BLIS_NUM_THREADS=1,
VECLIB_MAXIMUM_THREADS=1, PYTHONDONTWRITEBYTECODE=1 and PYTHONUNBUFFERED=1.

| Script under experiments/ | Expected stdout under runs/ |
|---|---|
| walk_plasma3.py | 2026-12-26_walk_plasma3.md |
| walk_plasma4.py | 2026-12-26_walk_plasma4.md |
| walk_light5.py | 2026-12-26_walk_light5.md |
| walk_light6.py | 2026-12-26_walk_light6.md |
| walk_landau7.py | 2026-12-26_walk_landau7.md |

For XB-3, XB-4 and XB-7 strip the four Markdown indentation spaces
from each code line. For XB-5 and XB-6 take the content between the
tilde fences. Select the unique block matching the original byte count
and SHA-256 for that runner, preserving the final LF. Compare captured
bytes directly with that block. The replay log reports IDENTICAL only
for an exact match with zero exit status and empty stderr. XB7B is
the feedback pilot. These records are separate from the DF comparison.
