# WB | LatticeEM v0.5 | Mobile ions | 2026-12-25

**PASS on the registered domain.** At an ion/electron mass ratio of 16,
recoil raised the cold frequency from 0.355421201 to 0.366481963
radians per tick. The measured increment in 4 sin²(w/2) was
0.007812500701 against 1/128. Increasing the mass ratio to 64 cut the
increment to 0.001953125323 against 1/512. With electron pressure, a
neutral compression excited a lower ion-acoustic mode and a faster
charge mode at each of four wavelengths. The pressure-off control
stayed still.

## Protocol and provenance

The base is ChapmIndustries/simulation-theory at
`6b8edc21069a8dce43251e01bc271424b273ec96`. The parent named in the
brief is `58210bbbba24b0642fa096569dd662855e5d57fe`. The intervening
commit added only six briefs. The one change to an existing file is
the EM namespace entry in section 9 of `docs/SPEC_CORE_LEDGER.md`.
The rules and limitations are in `docs/contracts/CONTRACT_LatticeEM_v0.5.md`.
No existing registration changed. No hardware or external jobs.

The exact LF bytes of `runs/2026-12-25_two_species_REGISTRATION.md`
were hashed, committed to a local snapshot branch and saved before
any v0.5 evolution. The local freeze time was 17:14:24 UTC. The first
registered experiment started at 17:16:06 UTC. These are workspace
clock readings, without a public timestamp authority. No case, launch,
fit, threshold or measurement window changed. The runner checks the
digest before launch. SHA-256 values for the registration, contract
implementation and experiment as first run follow.

    db27e3e80229b78e8c5a1307042aec1121c412af1597bce07b5f677de9ee1ec5  runs/2026-12-25_two_species_REGISTRATION.md
    e673261082239e4e8145f006f3d07b41db5e5a99973591ade77ff7ba6a4a16e8  src/simtheory/contracts/lattice_em_two_species.py
    d9740d83fa9f8ef4c5d0f49ec33648698ca7a0949a69e884e01be03d871c9070  experiments/lattice_em_two_species.py

## Frequency measurements

N=M/8. The seven longitudinal runs used 12 by 3 boxes, 1,024 ticks
each. For cold rows the scalar observable is the initial spatial
pattern projected onto electron minus ion density. For pressure rows
the two densities are projected separately. A free two-component
recurrence fit uses all 1,023 interior triples with no repair, filter
or predicted frequency as input. Errors below use unrounded results.

| Case | Branch | Predicted rad/tick | Measured rad/tick | Absolute error |
|---|---|---:|---:|---:|
| C0 | cold fixed | 0.355421201690 | 0.355421200983 | 7.07e-10 |
| C16 | cold mobile | 0.366481962841 | 0.366481963133 | 2.91e-10 |
| C64 | cold mobile | 0.358217008995 | 0.358217008754 | 2.42e-10 |
| A1 | acoustic | 0.039859794330 | 0.039859795204 | 8.73e-10 |
| A1 | high | 0.408692496296 | 0.408692499142 | 2.85e-9 |
| A2 | acoustic | 0.062019855845 | 0.062019855951 | 1.06e-10 |
| A2 | high | 0.509442840279 | 0.509442839256 | 1.02e-9 |
| A3 | acoustic | 0.071931533979 | 0.071931534751 | 7.72e-10 |
| A3 | high | 0.624629730657 | 0.624629729440 | 1.22e-9 |
| A4 | acoustic | 0.076414320769 | 0.076414321895 | 1.13e-9 |
| A4 | high | 0.724226846283 | 0.724226846192 | 9.06e-11 |

The low frequency rises with wavenumber and stays below the corresponding
high frequency. Its identification follows from the small-k limit of the
derived low root and the fitted signed matrix. These four finite modes
do not independently measure an asymptotic sound speed.

| Gate | Worst observation | Required |
|---|---:|---:|
| Absolute frequency error, rad/tick | 2.846e-9 | <= 2e-6 |
| Cold ion increment error | 7.010e-10 | <= 2e-6 |
| Warm matrix entry error | 2.327e-9 | <= 2e-6 |
| Relative fit residual | 2.332e-6 | <= 2e-4 |
| Warm Gram determinant / diagonal product, minimum | 0.06282 | > 1e-4 |
| Raw relative shadow drift, spectral rows | 3.259e-6 | <= 2e-4 |
| Caps, spectral rows | 0 | 0 |

## Exact checks, controls and limitations

All 7,257 proposed blocks passed the local update checks, nonnegativity,
separate token totals, exact preservation of the full Gauss grid,
matter impulse, integer shadow balance, and state and root replay.
Every spectral row kept 19,327,352,832 tokens per species, identical
rows, zero transverse components and zero Gauss error. C0 agreed with
the seven v0.2 planes and clock at all 1,025 states. A separate 40-step
nonuniform test compares the fixed sentinel and a finite ion mass of
2^64-1 with v0.2. That finite mass accumulates momentum without a
crossing over the test horizon.

* Z held the A2 compression for 64 ticks at K=0 with every plane
  unchanged. H started and stayed zero, so relative drift is undefined.
* D changed B and both inventories on all 24 ticks with no caps and
  zero Gauss error. Its first matter impulse was
  (-61572181393408, 26388077740032), exactly the predicted pressure
  impulse on the nonuniform reference support.
* L spent three electrons and five ions. The two grant vectors were
  (2,1,0,0) and (2,2,1,0). All three electron caps and both ion caps
  were counted. The nonzero Gauss grid was preserved. H rose by
  137438953472 in integer units, exactly 206158430208 of electron
  work plus -68719476736 of ion work. That is a 0.7353% change.
  The drift gate applies to spectral rows only.

Independent code in `tests/test_two_species_oracle.py` uses flat arrays,
plaquette boundary scatter, Fraction rounding, a sorted transfer queue
and its own root packing. It checks 144 transitions across twelve seeded
cases against all ten planes. Its optional full replay shares the launch
data, so it cannot detect a common error in genesis. The two solvers
agree on the SHA-256 of 7,267 concatenated raw 32-byte roots, including
genesis for each case in order C0,C16,C64,A1,A2,A3,A4,Z,D,L.

    7aedaa780b566af33f896dbd02118fe902308ad83f3acc52c97e696480f57257

The result is about this linear fluid law at the registered sizes,
amplitudes, masses and durations. The ions have no thermal term. Ion
motion alone does not create a sound branch. The equilibrium density
is fixed, there is no advective momentum transport, and the v0.4
magnetic force is absent. Small signals can be quantization dominated.
Donor exhaustion can produce large work defects. This experiment
neither validates general nonlinear plasma dynamics nor enables this
box law in the EM chain.

## Reproduction

From the repository root with Python 3.11+ and the project test
dependencies, run the following. The production experiment uses the
standard library. The independent replay also imports pytest.

    PYTHONPATH=src python experiments/lattice_em_two_species.py
    PYTHONPATH=src:. python tests/test_two_species_oracle.py
    python tests/mutate_two_species.py
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_lattice_em*.py tests/test_two_species_oracle.py tests/test_plasma_work.py tests/test_em_*.py tests/test_coupled*.py tests/test_experiments_import.py
    python -m pytest -q tests/test_docs_match.py::test_every_experiment_has_a_run_note_or_ci_step
    python -m pytest -q tests/test_lattice_em_two_species.py tests/test_two_species_oracle.py --cov=simtheory.contracts.lattice_em_two_species --cov-report=term-missing
    ruff check src tests experiments
    mypy --no-incremental src
    MYPYPATH=src mypy --no-incremental experiments/lattice_em_two_species.py

The selected suites cover all pinned lattice EM tests, the plasma
work tests, EM cone and ledger, coupled block and cone, WB and imports
of the experiments present in the local snapshot. The first run of this
selection on Python 3.12.16, pytest 9.2.0 and NumPy 2.3.5 passed 1,413
tests after restoring the unmodified v0.3 registration fixture missing
from the initial checkout. That omission had caused two baseline
FileNotFoundErrors. The new tests passed 37 cases and covered 219/224
solver statements (98%) in the locked environment. The documentation
check passed with this run note present. The local snapshot includes all
57 pre-existing Python package files plus WB and the relevant experiment
and test files. Tests outside this selection were not run.

An extra check with mypy 2.5.0 and NumPy 2.3.5 flagged the same existing
index annotation in fhp_closure.py line 135 with and without WB. The
project lock in requirements/ci.lock (mypy 2.4.1, NumPy 2.4.6, Ruff
0.16.9) passed the package check on all 58 source files and Ruff on the
snapshot. The experiment also passed mypy. Repeating the selected
suites under the lock, this time including the documentation check,
gave 1,414 passes in 85.11 seconds. The same ten mutants were killed
with identical output. No unrelated source was changed.

## Mutation evidence

`tests/mutate_two_species.py` copies the unmodified dependency files
and the same witness tests into a fresh directory per process. It runs
a clean control, then replaces exactly one fragment of production source
for each mutant and runs the witness with pytest. It requires an
assertion failure in the JUnit report and rejects skips, process errors
and unchanged or duplicate edits. No hash mismatch is a witness.
The short hashes below are the first twelve hex characters of SHA-256
of the mutated Python source.

An initial attempt at the live-density case used a zero-inventory
neighbour. That version of the law rejected the state during validation.
This did not count as an assertion kill. The final positive-stock test
keeps both endpoints active and separates two grants from one. This
strengthened a witness without altering any registered numerical case.
The final matrix killed all ten source mutants, including the sign of
the ion kick, use of the electron mass for ions, and omission of the
electron pressure kick. The other seven change the ion sign in Ampere,
omit ion arrivals, use moving density, floor y requests, spend the
wrong inventory, reverse Faraday, or use pre-kick ion momentum.

    PASS unmodified witnesses
    KILLED ion-sign 530804b33c2f test_uniform_current (1 failed)
    KILLED ion-mass d216c1f30ba6 test_uniform_current (1 failed)
    KILLED no-pressure 028ad9afc429 test_warm_compression (1 failed)
    KILLED ampere-sign 5aea6d00b2e5 test_uniform_current (1 failed)
    KILLED no-ion-arrival 1274eedd1b99 test_no_new_arrivals_spent (1 failed)
    KILLED live-density 0be21686aa62 test_transport_uses_equilibrium (1 failed)
    KILLED floor-grant d81ba2d805a4 test_ion_ties_and_wrap (3 failed)
    KILLED wrong-budget 5a4a189358ba test_two_donor_budgets (1 failed)
    KILLED faraday-sign e8d9c9898ad6 test_fixed_and_very_heavy_projection (1 failed)
    KILLED stale-ion-kick 8289fbf26630 test_uniform_current (1 failed)
    PASS 10 distinct mutants killed

## First registered stdout

A second execution gave byte-identical stdout. Its SHA-256 with LF endings
is `162fda0c90573afcd41f846dfd46d999c4920cedec38bebdaaac6ff62b7f26bd`.

    registration SHA-256 db27e3e80229b78e8c5a1307042aec1121c412af1597bce07b5f677de9ee1ec5
    C0 blocks=1024 changed(B,e,i)=0,1024,0 caps(e,i)=0,0 max_abs_dH=8336829787687354368 max_rel_dH=1.684956e-06
      Bfit=((0.12499999950780818,),) Gram_ratio=1 residual=5.369835e-07
      w_pred=0.355421201690224 w_fit=0.355421200983021 abs_error=7.072021e-10
    C16 blocks=1024 changed(B,e,i)=0,1024,1024 caps(e,i)=0,0 max_abs_dH=136571874556476653568 max_rel_dH=1.725158e-06
      Bfit=((0.13281250020876062,),) Gram_ratio=1 residual=6.833628e-07
      w_pred=0.366481962841491 w_fit=0.366481963132785 abs_error=2.912939e-10
      delta_s=0.007812500700952 target=0.007812500000000 abs_error=7.009524e-10
    C64 blocks=1024 changed(B,e,i)=0,1024,1024 caps(e,i)=0,0 max_abs_dH=614010794635897602048 max_rel_dH=1.939026e-06
      Bfit=((0.12695312483062124,),) Gram_ratio=1 residual=6.837051e-07
      w_pred=0.358217008995336 w_fit=0.358217008753784 abs_error=2.415521e-10
      delta_s=0.001953125322813 target=0.001953125000000 abs_error=3.228131e-10
    A1 blocks=1024 changed(B,e,i)=0,1024,1023 caps(e,i)=0,0 max_abs_dH=69128589706505748480 max_rel_dH=3.258914e-06
      Bfit=((0.1584936494582035, -0.12500000034085107), (-0.007812502327171945, 0.007812501927271688)) Gram_ratio=0.062820862 residual=2.331656e-06
      w_pred=0.039859794330287 w_fit=0.039859795203726 abs_error=8.734385e-10
      w_pred=0.408692496296201 w_fit=0.408692499142095 abs_error=2.845895e-09
      max_matrix_error=2.327172e-09
    A2 blocks=1024 changed(B,e,i)=0,1024,1023 caps(e,i)=0,0 max_abs_dH=254680044904881586176 max_rel_dH=3.217085e-06
      Bfit=((0.24999999835578882, -0.12499999902898928), (-0.007812501281009973, 0.007812500659538963)) Gram_ratio=0.49949665 residual=7.600810e-07
      w_pred=0.062019855845215 w_fit=0.062019855951178 abs_error=1.059632e-10
      w_pred=0.509442840278640 w_fit=0.509442839255649 abs_error=1.022992e-09
      max_matrix_error=1.644211e-09
    A3 blocks=1024 changed(B,e,i)=0,1024,1023 caps(e,i)=0,0 max_abs_dH=256156580234831855616 max_rel_dH=1.617868e-06
      Bfit=((0.37499999861068745, -0.12499999970964154), (-0.007812499883387598, 0.007812500076099235)) Gram_ratio=0.81395894 residual=3.873807e-07
      w_pred=0.071931533978937 w_fit=0.071931534750721 abs_error=7.717843e-10
      w_pred=0.624629730657207 w_fit=0.624629729439563 abs_error=1.217644e-09
      max_matrix_error=1.389312e-09
    A4 blocks=1024 changed(B,e,i)=0,1024,1023 caps(e,i)=0,0 max_abs_dH=213931230817916289024 max_rel_dH=9.007839e-07
      Bfit=((0.4999999998210575, -0.12500000000434427), (-0.007812500227148208, 0.007812500230847761)) Gram_ratio=0.91481463 residual=2.330929e-07
      w_pred=0.076414320769236 w_fit=0.076414321895240 abs_error=1.126004e-09
      w_pred=0.724226846282890 w_fit=0.724226846192321 abs_error=9.056822e-11
      max_matrix_error=2.308478e-10
    Z blocks=64 changed(B,e,i)=0,0,0 caps(e,i)=0,0 max_abs_dH=0 max_rel_dH=undefined
    D blocks=24 changed(B,e,i)=24,24,24 caps(e,i)=0,0 max_abs_dH=1138475463711129600 max_rel_dH=1.900319e-06
    L blocks=1 changed(B,e,i)=0,1,1 caps(e,i)=3,2 max_abs_dH=137438953472 max_rel_dH=7.352941e-03
    root transcript SHA-256 7aedaa780b566af33f896dbd02118fe902308ad83f3acc52c97e696480f57257
    PASS 10 numerical cases, 7257 blocks. Test and mutation gates are separate.
