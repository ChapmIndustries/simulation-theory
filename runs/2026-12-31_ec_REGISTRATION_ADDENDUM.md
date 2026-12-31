# EC | Law 15 reference relocation and regression plan

31 December 2026. Base 3a3a03ff401ea96b0a589a39f0175fd1cf5bcf87.
This prospective engineering check uses known results. The addendum
applies to future replays only. Both original registrations and both
historical verdicts stand. There is no new blind comparison or fit.

## Pin changes

Use snapshot 8ca7460f88b832d4475a3c7854bc6b3858e4d163 for BE and
the original CB driver. SHA-256 digests below cover whole files.

| Object | SHA-256 |
| --- | --- |
| BE registration | d2a578f6dec4a4a8fbfc5761daa4a7410e22fc2f582a8df21ef4670875cc8f76 |
| CB registration | d70403bb8d594bbd7a2b8e1b96461c522ae8f6966e36d6afdbadd4cf5f3e758f |
| Blind zeldovich_ref.py at snapshot only | 8f56c7796bea7c03bd81374696a448217a00e0764aca665b8de4a50de065d34d |
| Corrected zeldovich_ref_v2.py at snapshot → live impl/zeldovich_ref.py unchanged | 132798901f6e95c85b0dfb00fbaa18a207520258422b538f2e37fbe02aef8be0 |
| BE path schedule | f451f2cd17267046cc4e69d61bc09a8c80dbcc5540e42c28cfa55d0f5b7dc516 |
| CB expected paths | 09a091a3146bb4fba46eab2e61a0c8e61ac982cce686ecc87028ee490b6ef477 |

The old mixed geometry hashes include the retired blind and diagnostic
answers. Preserve that check at the snapshot. For the live driver,
derive the two input pins from the unedited snapshot generators before
editing the driver. Hash ASCII repr(g) plus LF per geometry, in order,
including repeats. Compare both engines directly on all 8,192 random
and 173 fixed geometries. Require exact V, every J, zero net kick and
all six knot tables. Run experiments/zeldovich_differential.py with
--erratum on the same 120 BE paths through the archived stop, including
both endpoints. Keep the CB frame, momentum, energy, observer, history
and output checks. Require zero differences and byte-identical CB TSV.

## Other gates

* Regenerate RM-23 from its original 90,000 and 30,000 launches, replay
  the product endpoints and score RM-24, RM-24b and RM-28 without any
  change of seeds, schedule, law or estimator. Require exact raw and
  endpoint hashes from RM-28 and byte equality of all 12 summary TSVs
  with the base. No selective reruns or sample exclusions.
* Run the DF eight-file set without native extensions on clean and
  singly mutated copies before and after adding regression tests.
  Require each edit to fail its own native-free witness on the new
  tree and the clean suite to pass. M1 changes work at the upper grid
  bound, where rejection must skip an exact off-grid evaluation.
  Monotonicity means no Boolean difference is expected. M4 must allow
  a drift of exactly Q and reject a larger norm. M11 must accept
  zero radius and reject a negative one. Baseline outcomes are open.
* Require Ruff and mypy for the live reference, driver and changed
  tests. No src change is planned. Measure native-free coverage for
  simtheory against 90% and report the three mutation targets separately.
  Record missing evidence as incomplete and any gate miss explicitly.
