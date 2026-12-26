# YA-1 | What moved when the packet turned?

**In plain words.** Two opposite-charge quantum-walk packets travel east from the same spot. A neutral, movable obstacle (the *tag*) reverses the first packet on contact and recoils. A light tag slides forward far enough to reverse the second packet too; a heavy tag barely moves, so the second packet passes. Energy and both momentum components are counted exactly throughout. (Plain-language opening added after the Gemini ST review.)

**PASS on the first registered execution.** The light scatterer reached
the other charge and turned it west. At the first affected north probe
the magnetic magnitude fell by a factor of five, from 5,242,880 to
1,048,576. Both signals first arrived on tick 6. The heavy scatterer
stayed within its original cell for all 16 ticks, reproducing the
earlier electromagnetic history byte for byte.

[Registration](2026-12-26_recoiling_walker_REGISTRATION.md) ·
[Rule and proofs](../docs/contracts/CONTRACT_CoupledBlock_v0.4.md) ·
[Experiment](../experiments/recoiling_walker.py) ·
[Mutants](../experiments/recoiling_walker_mutants.py) ·
[Reference run](2026-12-25_closed_system.md)

## Registered results

| Gate | Observed | Verdict |
|---|---|---|
| R1 | Energy and both momentum components unchanged on 80 vacuum transitions. The plasma extension also conserved all three. | PASS |
| R2 | Tick 4 tag momentum (67108864,0) in all four reversals. Each matched the pinned support increment. Every grain was still at rest. | PASS |
| R3 | 51 of 51 heavy snapshots equal to v0.3 across all seven grids, header, canonical EM bytes, EM root, both walks and combined recoil. | PASS |
| R4 | Light tag in cell 17 at tick 4, 18 at tick 5 and 29 at tick 16. First E difference at tick 5 and B difference at tick 6. All 88 first hits exact, with earlier samples zero. | PASS |
| E1 | Each of 12 grains took (8,0), ending with x remainder 8. Each gained 9MD−64 internally. The old support and new mechanical increment both gave (96,0). | PASS |
| Replay | All 87 decoded snapshots and joint roots equal after fresh construction. | PASS |

Both sign choices used K=16777216 on the same 33×33 track. The
control left both sources active and all fields zero. Changing only
the tagged mass from 64K to 4K crossed the positive half-cell tie at
launch. The selector flips on both launches. Only the mobile tag
met the second packet. The second impulse raised its doubled momentum
to 134217728. At tick 5 the tag had spent its entire 2^92 internal
energy and coasted with that momentum through tick 16. The heavy tag
spent 2^86 and had x remainder 872415232 on tick 16. This is below
its mass 1073741824, so it never crossed the cell boundary.

### What the detectors saw

At tick 5 the faces immediately north of the two launch edges both
read −4194304 for the positive turn in both runs. The table shows
the first nonzero Bz one column farther east at (17,16+d), also
for a positive first turn. Negative first turns reversed every listed
sign. The corresponding southern faces (17,15−d) reversed them again.

| d | First tick | Heavy | Light |
|---:|---:|---:|---:|
| 0 | 6 | −5242880 | −1048576 |
| 1 | 7 | −1572864 | −524288 |
| 2 | 8 | −458752 | −196608 |
| 3 | 9 | −131072 | −65536 |
| 4 | 10 | −36864 | −20480 |
| 5 | 11 | −10240 | −6144 |
| 6 | 12 | −2816 | −1792 |
| 7 | 13 | −768 | −512 |
| 8 | 14 | −208 | −144 |
| 9 | 15 | −56 | −40 |
| 10 | 16 | −15 | −11 |

Each of the 44 north first-hit samples gave positive outward flux
M B² across the edge above it in the v0.3 shadow units. The complete
magnetic grids agreed with a separate second-order recurrence driven
only by the predicted tracks. The front changes because the second
charge returns across the preceding edge instead of continuing east.
There is no change to the wave stencil. The result measures first
support in this model. It does not establish a continuum emission law.

### Where the momentum went

The following additional decomposition is a post-run diagnostic for
the light positive turn. Entries use doubled x momentum. The vacuum
has zero plasma contribution.

| Tick | Field | Walks | Tag | Grains | Total |
|---:|---:|---:|---:|---:|---:|
| 4 | 0 | 0 | 67108864 | 0 | 67108864 |
| 5 | 0 | −67108864 | 134217728 | 0 | 67108864 |
| 6 | −281474976710656 | −67108864 | 134217728 | 281474976710656 | 67108864 |
| 16 | −5754600120385536 | −67108864 | 134217728 | 5754600120385536 | 67108864 |

The later field impulse is substantial. Assigning the original coin
kick to a moving body alone would miss it. At tick 16, 25 neutral
grains carried nonzero momentum in this light run. Their displacements
stayed subcell. A separate unit case made grains hop and checked
rejection of a later nonzero exchange in an empty cell. The grains
receive local work and pay kinetic cost. They cannot borrow energy
from another site. The tag and grains together provide a mechanical
realization of the original support term. The energy invariant still
uses the signed staggered field and plasma shadow, and the scatterer
uses a finite internal supply. This is an active lattice model with
a prescribed local scattering rule and fixed ion reference density.

## Provenance

The YA brief is at fb7433d. The code base is
656009b4ee4cd12c35842ea6a2c74425df415f97. Pinned files were read
through GitHub and checked against their Git blob IDs. This was a
targeted source checkout. No previous contract, registration or
transcript changed. No hardware was used.

The registration was written, hashed locally and its digest posted
in the task conversation before simulation. There was no independent
timestamp service. The first registered attempt passed without a
physics or gate correction. After that run, four lines in Body.advance
added explicit checks for noninteger arguments and invalid drift
dimensions. Removing the two consecutive guard clauses before
`m = self.mass` in that method reconstructs the first module.
The runner and registration are unchanged. The final ordinary and
optimized runs reproduced the first output, including its joint-root
digest, byte for byte.

| Item | SHA-256 |
|---|---|
| Registration | `de41773dd5156c550b385cc5ec1d4aa50eb1efd664bcd00e0313487f89f42071` |
| Module on first run | `4a4f7198d65aa5f30189abd3d8a74e7104bbc1612f13390bebff122b566627b4` |
| Delivered module | `8bd0b0165f8f22d2027d6a8bfcffad79aeebf8d8784fd13644afbad1ce214301` |
| Experiment | `04ea5bb30afdc04b273c690eef0ff480651673e542b093f1eded11e158c37b53` |
| 87 concatenated raw joint roots | `0bd09035eb1a99672ac1a512b1f1ca3baadfbae3a7e6eacb48425aac4c72e4c1` |
| YA stdout, 850 bytes | `34b462a96660827e3fced015d736602f846762fff09c52e7dc67cab45a7cfdec` |
| Mutant stdout | `a17cbc3dc772a84288803c76df53f2114c2e1ed0839fb39f1ba34a0659ea7cb7` |
| Re-executed XA stdout | `56c66f2e43b9ab0eeb24fb28ba4a2e7c26f934f1bed7af8e984b5d6fea5e83e9` |

## Reproduction

Run in the repository root with UTF-8 and LF, including final LF.
The primary experiment requires only Python and the pinned source.
Local tools were Python 3.12.16, pytest 9.2.0, coverage 7.18.0,
Ruff 0.17.8 and mypy 2.5.0. The wider regression set also uses NumPy.

    sha256sum runs/2026-12-26_recoiling_walker_REGISTRATION.md
    PYTHONPATH=src python experiments/recoiling_walker.py > /tmp/ya.out
    sha256sum /tmp/ya.out
    PYTHONPATH=src PYTHONHASHSEED=37 python -O experiments/recoiling_walker.py > /tmp/ya.opt
    cmp /tmp/ya.out /tmp/ya.opt
    python experiments/recoiling_walker_mutants.py > /tmp/ya.mut
    sha256sum /tmp/ya.mut
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q -p pytest_cov.plugin tests/test_recoiling_walker*.py --cov=simtheory.contracts.recoiling_walker --cov-report=term-missing
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q -rs tests/test_lattice_em.py tests/test_backreaction.py tests/test_backreaction_oracle.py tests/test_coupled_block.py tests/test_quantum_walk.py tests/test_quantum_walk_gauge.py tests/test_closed_system.py tests/test_closed_system_oracle.py tests/test_recoiling_walker*.py
    ruff check src/simtheory/contracts/recoiling_walker.py tests/test_recoiling_walker*.py experiments/recoiling_walker*.py
    MYPYPATH=src mypy src/simtheory/contracts/recoiling_walker.py tests/test_recoiling_walker*.py experiments/recoiling_walker*.py

### Exact experiment stdout

Remove four spaces of Markdown indentation from each line.

    YA-1 registration SHA-256 de41773dd5156c550b385cc5ec1d4aa50eb1efd664bcd00e0313487f89f42071
    R4 heavy s=+1 x=17 north first t=6..16 [-5242880, -1572864, -458752, -131072, -36864, -10240, -2816, -768, -208, -56, -15]
    R4 light s=+1 x=17 north first t=6..16 [-1048576, -524288, -196608, -65536, -20480, -6144, -1792, -512, -144, -40, -11]
    R4 heavy s=-1 x=17 north first t=6..16 [5242880, 1572864, 458752, 131072, 36864, 10240, 2816, 768, 208, 56, 15]
    R4 light s=-1 x=17 north first t=6..16 [1048576, 524288, 196608, 65536, 20480, 6144, 1792, 512, 144, 40, 11]
    E1 12 local kicks of (8,0) | Ex=5 | total (96,0)
    R1 H,P exact | R2 kick (67108864,0) | R3 51/51 EM byte matches | R4 first changes E=5 B=6
    SHA-256 of 87 roots 0bd09035eb1a99672ac1a512b1f1ca3baadfbae3a7e6eacb48425aac4c72e4c1
    PASS YA-1 | 6 histories | 81 transitions | 87 snapshots | exact replay

## Engineering checks

* All 24 YA tests passed, covering 228 of 228 executable statements
  in the new module. The selected regression run including YA passed
  241 tests. An initial dependency-only test invocation lacked the
  pinned impl/coupled_block_ref.py imported by a v0.2 oracle. Fetching
  that original file resolved the import. The full selected set was
  then rerun. Ruff and mypy passed for the new Python files. These
  counts refer to the selected set above, not the whole repository.
* The independent oracle uses outgoing channels, destination temporal
  phases, face incidence, exact rational tie rounding and local shadow
  loss minus net export to check each grain's credit. It checks both
  force components against Gauss and the actual carrier momentum change.
  It reconstructs the two starting geometries independently, checks
  every registered transition and reproduces the 87-root digest.
  A rectangular plasma example, a seam-crossing run and 32 extra
  deterministic rectangles (seed 260126) exercise additional inputs.
  Supplemental checks do not enter the registration verdict.
* Unit tests include both half-cell ties, coast and refund, opposing
  channels at zero net kick, co-occupancy, local energy exhaustion by
  one unit, gauge covariance, import consistency and root binding.
  A one-byte registration change failed under optimized Python before
  any stdout. No failed block was allowed to mutate its parent.

### Exact mutation stdout

The [script](../experiments/recoiling_walker_mutants.py) lists each
literal source replacement. It verifies clean witnesses first, compiles
each single edit in isolation, then requires pytest status 1 and a
single named JUnit failure. Collection errors, skips, timeouts, duplicate
edits and surviving mutants fail the script. Each row gives the edit,
SHA-256 of the mutated module and the failing test node. Remove four
spaces of indentation to recover stdout.

    PASS 12 clean witnesses
    KILL half recoil | e3b67e74805c45b930ae61655d8a68b5bbcdb14c25276873a0993c8b17bd21ec | tests/test_recoiling_walker.py::test_contact_and_coast
    KILL wrong west impulse | 404a4047c5086b3e1cda4b07325d87b2b35a93557d75a115ddd2f317203be9e0 | tests/test_recoiling_walker_oracle.py::test_plasma_oracle
    KILL frozen selector | 505ef7640d18324e5c7c9733adc46147cdc5b9de57c821a9b991a1ac79202fbc | tests/test_recoiling_walker_oracle.py::test_vacuum_oracle
    KILL flip on zero kick | 31164c22b09e4b4554b216b742aef421fe61ec4122f28c14a75c375530c5c0a1 | tests/test_recoiling_walker.py::test_zero_net_impulse_still_scatters
    KILL transparent minus | 041b0868f417fdb1d56178ba81b2f6ced9dbd942a87a7cbb0badae32817e13b1 | tests/test_recoiling_walker_oracle.py::test_vacuum_oracle
    KILL old momentum drift | e54be0aa1576eb33084df23898d096491687cb50411019d9841222d5a970aa31 | tests/test_recoiling_walker.py::test_contact_and_coast
    KILL round tie down | 122ae1a0c93929405240b308f81dece2072aaa73a248e540789e091ba81d06fd | tests/test_recoiling_walker.py::test_centered_ties_refund_and_wrap
    KILL discard remainder | fa43ba12c566992337ccd4e0a4b14815979c8189e82bc9e65c7af24626fd3bcc | tests/test_recoiling_walker.py::test_centered_ties_refund_and_wrap
    KILL no y drift | 0e554e55a81ce94d55abb45a34c374e3b9f148748a96428befadc1810d86b452 | tests/test_recoiling_walker.py::test_centered_ties_refund_and_wrap
    KILL no kinetic cross term | cb5a013ea8fc7d80105bc5bc41d849cf9a0723b6fdb530694598d1d3a0b3dd66 | tests/test_recoiling_walker.py::test_contact_and_coast
    KILL unlimited internal energy | e74e452545aff2a315a642c98675e9f32deffc2cc5b5b8a1d473a337446735df | tests/test_recoiling_walker.py::test_finite_local_energy
    KILL overspeed allowed | 69233f14c026bd5e46ab4d4ac84ecc331846a9d4fa37254f9effb41146520abc | tests/test_recoiling_walker.py::test_finite_local_energy
    KILL stale B | 32f91e62554e6dc9a5f1d5c9acd02149b01c4b11c3425017e602b6aba117b3d6 | tests/test_recoiling_walker_oracle.py::test_plasma_oracle
    KILL omit carrier kick | 300952cda02ed2d073326abcfa80654253b2c9f448075896545efc937606a973 | tests/test_recoiling_walker.py::test_grain_hop_and_vacancy
    KILL magnetic y sign | ddbe7029b9ad79e1069c6a75f4fb32420cce14074b005aea45483b0bd3bd724a | tests/test_recoiling_walker_oracle.py::test_plasma_oracle
    KILL repeat tail density | e0e30b7fb7b62454c518d252106e969ed7b0b4f457089f113740c91698bad432 | tests/test_recoiling_walker_oracle.py::test_plasma_oracle
    KILL drop carrier work | aeec3252cd31cb52d0da227031d30851c0a82e3596677a2c73bc17a36947e06c | tests/test_recoiling_walker_oracle.py::test_plasma_oracle
    KILL reverse work | 294f441df03179f416cdd4bf8ab3665a0c465228bf78ff4c8ae1f5b70c74e197 | tests/test_recoiling_walker.py::test_contact_and_coast
    KILL wrong grain priority | af05b6c33fb9f238644f4a190dec3fe9bb61265109cbf53e8d8c67161232c4d6 | tests/test_recoiling_walker.py::test_only_one_recipient
    KILL bypass site work check | ab58d6f067784f4cdac25efecef4a0d9f53f9a9d258ecb052942dfaa8aa306ac | tests/test_recoiling_walker.py::test_local_audits
    KILL net Gauss only | db87bbea5e371a65a747aeb16042d5ba60846e63e2769a0715d5ae63c6942c4e | tests/test_recoiling_walker.py::test_import_and_binding
    KILL ignore momentum on import | 6e9e276726a3e9360f1eeaa0f0ad7f272927803b5fcb9d95d6077b01bf3921a7 | tests/test_recoiling_walker.py::test_import_and_binding
    KILL ignore temporal phase | 1053fcdfb9b5c691afbdc8ae179ca0a2bf23b791c713a0f79790b4b2ff9b2a30 | tests/test_recoiling_walker.py::test_gauge_and_locality
    KILL omit selector from root | 6a12432be45e439c9aa7b8b49cc30994f94d855dda39305ac739d10485ba19df | tests/test_recoiling_walker.py::test_independent_codec
    KILL omit grain from root | 85fd7f6122584f97c437210440907486b31ad1c8739acfbf644bd5a61d2f57db | tests/test_recoiling_walker.py::test_independent_codec
    PASS 25 distinct source mutants killed
