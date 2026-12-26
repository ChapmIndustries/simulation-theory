# XA-1 | What reached the detector after the turn?

**PASS on the first registered run, 2026-12-25.** When the positive
packet turned west, the first magnetic sample north of the track was
−4,194,304. Turning the negative packet instead gave +4,194,304.
At every tested cut the first disturbance carried positive shadow
energy north, away from both packets. Letting both continue east left
every electric and magnetic value zero throughout the control.

[Brief](../handoff/briefs/BRIEF_XA_ClosedSystem_ChatGPT_2026-12-25.md) ·
[Contract and proof](../docs/contracts/CONTRACT_CoupledBlock_v0.3.md) ·
[Pre-registration](2026-12-25_closed_system_REGISTRATION.md) ·
[Experiment](../experiments/closed_system.py) ·
[Source edits](../experiments/closed_system_mutants.py)

## Two arrival times

On the 33 by 33 torus the opposite charges started together at (13,16).
They reached the defect at (16,16) on tick 3. On tick 4 the first two
electric links changed. Tick 5 produced the first magnetic pair. We
measured B on faces in columns 15 and 16, at transverse distance r from
the line of flight. Here are the actual north readings in either column
when the positive packet turned. Each south value was its negative.
Switching which charge turned reversed every field sign.

| r in cells | First tick | First Bz | Half-speed crossing tick | Bz at crossing |
|---:|---:|---:|---:|---:|
| 1/2 | 5 | −4194304 | 5 | −4194304 |
| 3/2 | 6 | −1048576 | 7 | −2359296 |
| 5/2 | 7 | −262144 | 9 | −1703936 |
| 7/2 | 8 | −65536 | 11 | −1386496 |
| 9/2 | 9 | −16384 | 13 | −1202688 |
| 11/2 | 10 | −4096 | 15 | −1075004 |
| 13/2 | 11 | −1024 | 17 | outside run |
| 15/2 | 12 | −256 | 19 | outside run |
| 17/2 | 13 | −64 | 21 | outside run |
| 19/2 | 14 | −16 | 23 | outside run |
| 21/2 | 15 | −4 | 25 | outside run |
| 23/2 | 16 | −1 | 27 | outside run |

All first hits agreed at zero tolerance. The right-hand tick column
gives the predicted time from the characteristic speed. Only six radii
crossed within the registered horizon. No extrapolated reading counted.
For example at 11/2 cells the first nonzero arrived **five ticks earlier**
than the half-speed crossing. Each additional row delays first support
one tick and divides that amplitude by four. The lattice stencil thus
rules out identifying 1/2 with the speed of first nonzero support.

The registered signed-moment radius advanced by exactly 1/2 cell per
tick on both turn histories. We checked the two integer moments at
n=t−4 from 1 to 12. In the positive-turn case at tick 16 they were
−201326592 and −28991029248, giving a squared radius of 36. This is
a measure of the projected time difference of B. A local peak or a
thresholded detector could follow another trajectory. An independent
second-order recurrence matched every magnetic grid. A binomial path
sum agreed at all 48 non-control crossing samples (six radii, two sides,
two columns, two signs).

At row 16+d the registered north flux at the first hit was
2M(4^12/4^(d+1))² in the contract's units for d=0 through 11.
Both signs gave 2^77 at d=0 and 2^33 at d=11. Earlier cut fluxes
were zero. The first flux uses the two initial transverse paths, with
no particle crossing the cut. The outer field reaches unit magnitude.
Further exact stepping would require divisibility by four. The worked
small-box test explicitly exercises rejection at that boundary.

The control has two active packets whose currents cancel locally.
A lone charge streaming uniformly need not have zero field. Reversal
breaks the cancellation and the charges continue to separate. The
experiment establishes an outward disturbance in this model. It does
not isolate an acceleration-only term, quantify far-field radiation or
test a continuum emission law.

## Energy and recoil

**Shadow energy** is the grid’s energy tally using values half a tick
apart, and in E1 it balances with the work accounts only if we count
the one electron each donor could send when asked for two.

Every snapshot passed joint Gauss and all three conserved totals. Every
transition passed the sitewise energy equation and both charge-continuity
checks. The four histories contributed 49 transitions, or 52,284 site
transitions, before replay. All 53 decoded snapshots and all 53 joint
roots agreed on a second construction from fresh inputs.

* At launch the field shadow rose by 2MK². Each walk's work balance
  changed by −MK². Recoil added 4K along x to compensate the coin's
  change in direction. The vacuum totals stayed (0,4K,0).
* In E1 each donor could supply one of the two requested eastward
  crossings. Ex rose from 4 to 5. The separate walk entries +36M and
  −36M cancelled. The plasma account gained 108M and the support took
  96 units of doubled x momentum. Using the requested flux in place of
  the granted flux would give the wrong exchange.
* The supplemental full-density test puts both moving packets and an
  active plasma current on the same box. A separate interference test
  changes only the counterpacket's first route. After the return, the
  positive packet's two detector weights swap from (9,1) to (1,9)
  out of 50. These checks were outside the registered physics gates.

This ledger closes by explicit signed exchanges. The stored work can be
negative and the support can absorb momentum. The rule still prescribes
the coins and fixes the ions. It supplies neither a positive walker
Hamiltonian nor the dynamics of a freely recoiling apparatus.

## Provenance and reproduction

Commit dfe5e537db9f6ac7384b47ecdf3ab6af032477c1 adds only five
briefs to 1eab575c5c71449316b01ec64369f6e5aab40d2a, the base in XA.
The earlier contracts and prior run files are unchanged. The
registration was written, hashed and its digest posted in the task
conversation before executing any XA dynamics. This was a local freeze
without an independent timestamp service. The first registered attempt
passed with no changes to the registration, module or runner. No
hardware job was submitted.

To reproduce the module and edited-source hashes, use the
[original source at cc75598](https://github.com/ChapmIndustries/simulation-theory/blob/cc755983685a16f9915fa4a287f4bc52e915da79/src/simtheory/contracts/closed_system.py).
A later comment in `_book` explains the local energy check and changes
the source bytes. The hashes below describe the original run.

| First run input | SHA-256 |
|---|---|
| Registration | `25fbc7ef13c5290a429b7ee51b6617383d724c531104b813fcaa87413e0f61ae` |
| Module | `8b21286b32ccda32142ce31963817dda250ef4bdac0a4ae77a8de59598a9a341` |
| Experiment | `7e07698db0675d2e0ab2b813e7c10e342b23aea5bf44ff2080efbcbc17193a5c` |

From the repository root, with the pinned CI dependencies available,
use LF line endings and run

    sha256sum runs/2026-12-25_closed_system_REGISTRATION.md
    PYTHONPATH=src python experiments/closed_system.py > /tmp/xa.out
    sha256sum /tmp/xa.out
    PYTHONPATH=src python -O experiments/closed_system.py > /tmp/xa.opt
    cmp /tmp/xa.out /tmp/xa.opt
    python experiments/closed_system_mutants.py
    python -m pytest -q tests/test_closed_system*.py --cov=simtheory.contracts.closed_system --cov-report=term-missing
    python -m pytest -q -rs tests/test_lattice_em*.py tests/test_coupled_block*.py tests/test_coupled_cone.py tests/test_plasma_work.py tests/test_em_*.py tests/test_quantum_walk*.py tests/test_backreaction*.py tests/test_closed_system*.py
    ruff check src tests experiments
    MYPYPATH=src mypy src experiments/closed_system*.py tests/test_closed_system*.py

The reference stdout SHA-256 is
`56c66f2e43b9ab0eeb24fb28ba4a2e7c26f934f1bed7af8e984b5d6fea5e83e9`.
The bytes below have no indentation in the actual output, with LF
after every line including the last. The inner digest hashes raw joint
roots in case order (+ turn, − turn, no turn, E1), increasing tick
including genesis, excluding replay. Both hashes are post-run fixtures.

    XA-1 registration SHA-256 25fbc7ef13c5290a429b7ee51b6617383d724c531104b813fcaa87413e0f61ae
    R1 s=+1 north x=16 first t=5..16 [-4194304, -1048576, -262144, -65536, -16384, -4096, -1024, -256, -64, -16, -4, -1]
    R1 s=+1 north x=16 n=1,3,5,7,9,11 [-4194304, -2359296, -1703936, -1386496, -1202688, -1075004]
    R1 s=-1 north x=16 first t=5..16 [4194304, 1048576, 262144, 65536, 16384, 4096, 1024, 256, 64, 16, 4, 1]
    R1 s=-1 north x=16 n=1,3,5,7,9,11 [4194304, 2359296, 1703936, 1386496, 1202688, 1075004]
    R1 s=0 both sources active, zero fields and accounts at all 17 ticks
    E1 Ex=5 Accounts(w_plus=154618822656, w_minus=-154618822656, plasma=463856467968, support_x=96, support_y=0)
    SHA-256 of 53 joint roots de523fcaaceb6670ce60d2c75b9c56d877d004780252c55926cce23c331af110
    PASS XA-1 | 4 histories | 49 transitions | 53 snapshots | exact replay

## Independent verification and mutation report

The [oracle](../tests/test_closed_system_oracle.py) builds face incidence
lists and directed edges. It scatters outgoing amplitudes and charge,
uses rational nearest-even grants, evolves its own state and assembles
root bytes independently. It computes recoil by differencing predicted
momenta. The implementation books recoil from local forces and coins.
The oracle matched 94 complete snapshots over 73 transitions. These
include all 53 registered snapshots, 16 seeded rectangular plasma cases
with competing grants and exact ties, and an eight-block mixed vacuum
history. Temporal phases, seams, both axes and both charge signs are
exercised. The [unit suite](../tests/test_closed_system.py) also checks
site-local failures hidden by global cancellation, overflow, gauge
covariance, account binding and rejection after a one-byte registration
edit in a temporary copy.

Python 3.12.16, pytest 9.2.0, NumPy 2.4.6 and coverage.py 7.18.0.
The listed 1,532 existing tests passed separately. The combined selection
passed 1,569 tests, with no skips or failures. All 37 XA tests passed,
covering 195 of 195 statements of the new contract. Ruff 0.16.9 passed
on src, tests and experiments. Mypy 2.4.1 passed on all 61 package files
plus the four new experiment and test files. The scope was the listed
physics suites, mutation checks and static analysis.

The mutation script checks the clean witnesses and writes one real
edit to a fresh source tree per trial. It requires pytest exit status 1,
one named test failure and no skips or collection errors in the XML.
A syntax error or missing test cannot count as a kill. Each digest is
SHA-256 of the edited module. The mutation stdout SHA-256 is
`f1010fc45b5ed3df5e9dd0db92f5b79bebce3ce3e6edef975f5694f579f0e1e1`.

    PASS 11 clean witnesses
    KILL countercharge sign | c7bb5ea3851f6b69906f7c7088a4a8420f3c44c181e7bac3f25713b6ec4fa27d | tests/test_closed_system.py::test_pair_and_reversal
    KILL suppress y source | 84c870adefcff100448611fc8eed2bbd82044dfce50645ea91bda7e35b3658b2 | tests/test_closed_system.py::test_circulating_y_current
    KILL ignore plasma x | bc85bd4524d3ea5797a663745f07c6c40926af21e3407866f23f00f7b2ca47f9 | tests/test_closed_system.py::test_mobile_charges_and_plasma_together
    KILL stale scale | e5373aad077544630a289363d16466fa6188a36b496cfaebd440a0f0a2a8e603 | tests/test_closed_system.py::test_interference_from_counterpacket_routing
    KILL omit temporal phase | 8980c85927fbf38300030a7aa3cd367cac718ae299327ca589c5dcd62229126a | tests/test_closed_system.py::test_time_dependent_gauge
    KILL Faraday sign | 1774afc873caf610e73cc5bdc593f336036a7d2de33ba17433d3498097649b9e | tests/test_closed_system.py::test_first_faces_and_terminal_sector
    KILL swap work shares | 7160cdfb29c365a0a8994088a9ea265bf4ab960298653c08b3bb8ce434423382 | tests/test_closed_system.py::test_limited_grant_and_separate_work
    KILL wrong grant sign | 52dfe0e67bda9127fdfcbd1a6bbcb0377efd04d073c5f2e2010ceefabae3ea38 | tests/test_closed_system.py::test_limited_grant_and_separate_work
    KILL old E only | 826ba5b33f6a33359de16a129edbd15271e1998a58a00c0acdf6f48a3e2e000a | tests/test_closed_system.py::test_pair_and_reversal
    KILL reverse inflow | ff1d1aa9c706b6d87dad9219564594d79ef9e6947075880827b79a283dd3fee5 | tests/test_closed_system.py::test_first_faces_and_terminal_sector
    KILL bypass local work | 93f5ccfcba594b6639e5e3c12697c26443f754ff297cd5a9a8433d07f5c61017 | tests/test_closed_system.py::test_reject_nonlocal_energy_cancellation
    KILL global Gauss only | 4eb4d0fe136250d06990326fdd22f30793a688809fc9f59cf441f2b9185321e7 | tests/test_closed_system.py::test_joint_gauss_is_pointwise
    KILL drop coin recoil | 821c9ac3f34ad2e4e2b5e132313b6c3090ddb79b68dd30a60ec1ef8ef5fa08e1 | tests/test_closed_system.py::test_pair_and_reversal
    KILL old magnetic force | 703a114a319ec156b74c1eb3cb0293d2433fb2d0e513006f563955427ab0b85c | tests/test_closed_system_oracle.py::test_random_plasma_and_codec[0]
    KILL omit electric force | 4feec798b9fb6c9b243040fe47ea906d9f8497770dec84808f484ebcb415c8c0 | tests/test_closed_system_oracle.py::test_random_plasma_and_codec[0]
    KILL forget work in root | f47bdd29f01fc4cc1c58c673aac34d23bdfb020ba36d36215aaab14336ab14f4 | tests/test_closed_system.py::test_import_and_root_bind_each_account
    KILL omit second walk | a11a2101624fb8e3c94aae7e8cfef52c9f5c919da29b51aeedd315e1da526a3b | tests/test_closed_system_oracle.py::test_random_plasma_and_codec[0]
    PASS 17 distinct source mutants killed
