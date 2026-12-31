# Archive: retired code and where to find it

Superseded designs are kept as evidence, not as live code. When a design is replaced, its modules, tests and
scripts leave the live tree in the same change that retires them, and this page records where the exact
code still lives. Results measured with retired code stay valid and stay attributed to that code.

## Snapshot of 19 December 2026 (cleanup PR 1)

**Snapshot commit:** `4df834e3325c83b444f16a06d3c370119848b2b9` on `main` (the merge of PR 83). Every file below is
byte for byte as it was there. Links in the white paper, the roadmap evidence file and the run notes point at
this commit and are marked `archived:`; `tests/test_docs_match.py` checks that each one is listed here and
exists in that commit.

The cleanup was checked first by independent audits from ChatGPT, Grok and Gemini (brief and plan v0.2 under
`handoff/briefs/`, 2026-12-19). ChatGPT regenerated the chain 5 and QRG6 golden files without the retired code
(byte for byte) and reproduced the registration-v1 schedule-grinding result from this snapshot.

### Reproduce from the snapshot

```
git fetch origin main
git worktree add --detach ../simulation-theory-2026-12-19 4df834e3325c83b444f16a06d3c370119848b2b9
cd ../simulation-theory-2026-12-19
PYTHONPATH=src python experiments/qblock_genesis_grind_v5.py      # for example
python -m pytest -q tests/test_qblock_chain4.py                    # for example
```

Do not copy a retired module back into the live tree to rerun it: a result produced by changed code is a new
experiment with its own run note.

### What was retired, and why

| Design | Retired files (snapshot paths) | Replaced by | Run note |
|---|---|---|---|
| Selection rule 2 (commit, then a beacon picks the successor from the committed histogram) | `src/simtheory/quantum/qblock_select2.py`, `tests/test_qblock_select2.py`, `experiments/qblock_steering_v2.py` | Rule 3, then chain 5's beacon schedule | `runs/2026-12-15_qblock_select2_audit_frozen_circuits.md` |
| QB-06 experimental auditor (frozen sidecars, reused job labels) | `src/simtheory/quantum/qblock_audit.py`, `tests/test_qblock_audit.py` | The frozen-circuit checks of `experiments/qblock_hardware_run.py`, which overlap in purpose; full equivalence with QB-06 is not claimed | `runs/2026-12-15_qblock_select2_audit_frozen_circuits.md` |
| Chain 2 (commit-then-reveal sandwich): a FAIL let the producer retry for free | `src/simtheory/quantum/qblock_chain2.py`, `tests/test_qblock_chain2.py`, `tests/test_qblock_chain2_mutants.py`, `experiments/qblock_chain2_golden.py`, `experiments/golden/qblock_chain2_golden.json`, `experiments/qblock_abort_retry.py`, `tests/test_qblock_abort_retry.py` | Chain 3 | `runs/2026-12-15_qblock_chain2_select3_abort_retry.md` |
| Selection rule 3 (successor drawn from the exact reference weights) | `src/simtheory/quantum/qblock_select3.py`, `tests/test_qblock_select3.py`, `experiments/qblock_steering_v3.py` | Chain 5's beacon schedule | `runs/2026-12-15_qblock_chain2_select3_abort_retry.md` |
| Chain 3 (forced successor on REVEAL and FAIL): commit time could be backdated | `src/simtheory/quantum/qblock_chain3.py`, `tests/test_qblock_chain3.py`, `tests/test_qblock_chain3_mutants.py`, `tests/test_qblock_chain3_review.py`, `experiments/qblock_chain3_golden.py`, `experiments/golden/qblock_chain3_golden.json`, `experiments/qblock_abort_retry_v3.py`, `experiments/qblock_backdate_v3.py`, `tests/test_qblock_backdate_v3.py` | Chain 4 | `runs/2026-12-15_qblock_chain3_backdate.md` |
| Chain 4 (witness receipts pin commit time): presigning and unchecked link fields | `src/simtheory/quantum/qblock_chain4.py`, `tests/test_qblock_chain4.py`, `tests/test_qblock_chain4_mutants.py`, `experiments/qblock_chain4_golden.py`, `experiments/golden/qblock_chain4_golden.json`, `experiments/qblock_backdate_v4.py`, `experiments/qblock_presign_v4.py`, `tests/test_qblock_presign_v4.py` | Chain 5 | `runs/2026-12-15_qblock_chain4_presign.md` |
| Registration v1 for chain 5 | `src/simtheory/quantum/qblock_registration.py`, `tests/test_qblock_registration.py`, `tests/test_qblock_registration_mutants.py`, `experiments/qblock_genesis_grind_v5.py`, `tests/test_qblock_genesis_grind_v5.py`, `experiments/qblock_steer_v7.py`, `tests/test_qblock_steer_v7.py` | QRG6 (`src/simtheory/quantum/qblock_registration6.py`) | `runs/2026-12-16_qblock_chain5_review_fixes.md`, `runs/2026-12-17_qblock_steer_v7.md` |

Two published results were measured with registration v1 and stay attributed to it: the registered column of
the schedule-grinding experiment (`runs/2026-12-16_qblock_chain5_review_fixes.md`) and the registered arm of
steering v7 (`runs/2026-12-17_qblock_steer_v7.md`). A rerun against QRG6 would be a new experiment.

### Kept on purpose

- `src/simtheory/quantum/qblock.py`: chain 5 builds on it, and the Go v0.1 verifier checks it.
- `experiments/qblock_steering.py`, `experiments/qblock_steer_v5.py`, `experiments/qblock_steer_v6.py` and
  `tests/test_qblock_steering.py`, `tests/test_qblock_steer_v6.py`: they exercise the current code.
- `experiments/golden/nist_beacon_chain2_pulses_2066072_2066091.json`: "chain2" there names a NIST beacon
  chain, not the retired quantum chain 2. Four current files use it.
- At that cleanup, every run note and result file under `runs/`. The later Schwinger retirement is listed below.

## Frozen benchmark baseline (20 December 2026)

`experiments/_root_v1.py` was a byte-identical copy of `src/simtheory/incremental_root.py` at
`4df834e3325c83b444f16a06d3c370119848b2b9` (SHA-256 `b06dafcc…dfee8`), kept as the "v1 scan" baseline for
`experiments/sparse_root_bench.py`. It left the live tree in PR 92 (Codex review, AGENTS.md "Replace, don't pile
up"); the benchmark now reads that file from git at the pinned commit and checks its SHA-256. The registered
sparse-root run (`runs/2026-12-20_sparse_root.md`) used the copy, so its numbers stay attributed to that
identical code.

## Schwinger bootstrap draft (PR 104 review)

**Snapshot commit:** `0315e2546d1b20243378f26db353bfbd2b9b391d` is the last replay point for the draft.
The two 12 December passes were Aer simulations of calibration snapshots. They belong to the
bootstrap rule, which never qualified for hardware. The registered [Kingston run](../runs/2026-12-23_schwinger_v1_ibm_kingston.md)
used the finite-sample rule and failed at tick 4. Its records and calibration remain in the live tree.

| Design | Retired files (snapshot paths) | Replaced by | Run note |
|---|---|---|---|
| Schwinger bootstrap draft | `src/simtheory/quantum/schwinger_record.py`, `tests/test_schwinger_record.py`, `runs/quantum/2026-12-12_schwinger_fake_fez.jsonl`, `runs/quantum/2026-12-12_schwinger_fake_torino.jsonl` | `src/simtheory/quantum/schwinger_v1.py` | `runs/2026-12-12_schwinger_plan.md` |

The snapshot also holds the draft rows of `tests/test_record_characterization.py`, the draft verdict test
in `tests/test_schwinger_v1.py` and the original record writer and boundary trials in
`experiments/schwinger_plan.py`. The live plan retains the exact tables, half-field comparison and
six-site exploration. The walk calibration files used by the draft remain available.

To verify the two archived records without Qiskit, run these commands from a clone with history.

```sh
git worktree add --detach ../schwinger-bootstrap 0315e2546d1b20243378f26db353bfbd2b9b391d
cd ../schwinger-bootstrap
python -m pytest -q tests/test_schwinger_record.py
```

## Pre-erratum radiate-ledger reference (PR 125)

**Snapshot commit:** `619e31e92b0d99883e39e80b979e3bb9572bd4d0` holds both files byte for byte.
IC's clean-room reference was written before the contract defined the wire `total`; it encodes H+DK without
the support account, so its [primary comparison failed](../runs/2026-12-27_radiate_ledger_cleanroom.md) on every
successor. That FAIL stays attributed to this code. JB's `impl/radiate_ledger_ref2.py` follows the corrected
contract and matches every root ([run note](../runs/2026-12-27_radiate_ledger_cleanroom2.md)).

| Design | Retired files (snapshot paths) | Replaced by | Run note |
|---|---|---|---|
| IC pre-erratum reference | `impl/radiate_ledger_ref.py`, `experiments/radiate_ledger_differential.py` | `impl/radiate_ledger_ref2.py` | `runs/2026-12-27_radiate_ledger_cleanroom.md` |

```sh
git worktree add --detach ../radiate-ic 619e31e92b0d99883e39e80b979e3bb9572bd4d0
cd ../radiate-ic
PYTHONPATH=src:. python -u -m experiments.radiate_ledger_differential --workers 7   # exit 1 expected
```

## Chemistry laws on 29 December 2026

**Snapshot commit:** `ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db`

The ledger domains, parameter order, initial states and registered seeds are unchanged.
The RM-1 registration names the old file and remains sealed. Its Python import still works
through the package initializer. No frozen code imports the retired versioned paths.
There are no compatibility shims. Published results belong to the code used for each run.

| Design | Retired files (snapshot paths) | Current law |
|---|---|---|
| Original array API | `src/simtheory/contracts/reactive_md.py` | [`BOND_ORDER`](../src/simtheory/contracts/reactive_md/__init__.py) |
| Eight synchronized steps | `src/simtheory/contracts/reactive_md_v04.py`, `tests/test_reactive_md_v04.py` | [`SYNCHRONIZED`](../src/simtheory/contracts/reactive_md/blocks.py) |
| Certified free flight | `src/simtheory/contracts/reactive_md_v06.py`, `tests/test_reactive_md_v06.py` | [`ADAPTIVE`](../src/simtheory/contracts/reactive_md/blocks.py) |
| Peroxide coordination | `src/simtheory/contracts/reactive_md_v07.py`, `tests/test_reactive_md_v07.py` | [`PEROXIDE`](../src/simtheory/contracts/reactive_md/blocks.py) |
| Scheduled collisions | `src/simtheory/contracts/heat_bath2.py`, `tests/test_heat_bath2.py` | [`RM7`](../src/simtheory/contracts/heat_bath.py) |
| Matched starting states and gates | `src/simtheory/rm9_bath.py` | [`RM9`](../src/simtheory/contracts/heat_bath.py) |
| Single-temperature peroxide forecast | `src/simtheory/bath_forecast2.py`, `tests/test_bath_forecast2.py` | [`RM7`](../src/simtheory/bath_forecast.py) |
| Two-temperature forecast | `src/simtheory/bath_forecast3.py`, `tests/test_bath_forecast3.py` | [`RM9`](../src/simtheory/bath_forecast.py) |

The fixed-temperature law and its forecast remain available as `RM5` in their respective modules.
The shared [heat-bath tests](../tests/test_heat_bath.py) and [forecast tests](../tests/test_bath_forecast.py)
exercise both prior models. The ReactiveMD suites are organized by
[synchronized](../tests/test_reactive_md_synchronized.py),
[adaptive](../tests/test_reactive_md_adaptive.py) and
[peroxide](../tests/test_reactive_md_peroxide.py) behavior.
The peroxide force corrections live in [coordination.py](../src/simtheory/contracts/reactive_md/coordination.py).
Select a forecast with `python -m simtheory.bath_forecast rm5`, `rm7` or `rm9` in a scratch checkout
with the registration present and the target JSON absent.

For historical commands, use the snapshot above. The preserved source includes
[`archived: src/simtheory/contracts/reactive_md.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/contracts/reactive_md.py),
[`archived: src/simtheory/contracts/reactive_md_v04.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/contracts/reactive_md_v04.py),
[`archived: tests/test_reactive_md_v04.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/tests/test_reactive_md_v04.py),
[`archived: src/simtheory/contracts/reactive_md_v06.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/contracts/reactive_md_v06.py),
[`archived: tests/test_reactive_md_v06.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/tests/test_reactive_md_v06.py),
[`archived: src/simtheory/contracts/reactive_md_v07.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/contracts/reactive_md_v07.py),
[`archived: tests/test_reactive_md_v07.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/tests/test_reactive_md_v07.py),
[`archived: src/simtheory/contracts/heat_bath2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/contracts/heat_bath2.py),
[`archived: tests/test_heat_bath2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/tests/test_heat_bath2.py),
[`archived: src/simtheory/rm9_bath.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/rm9_bath.py),
[`archived: src/simtheory/bath_forecast2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/bath_forecast2.py),
[`archived: tests/test_bath_forecast2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/tests/test_bath_forecast2.py),
[`archived: src/simtheory/bath_forecast3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/bath_forecast3.py),
[`archived: tests/test_bath_forecast3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/tests/test_bath_forecast3.py).

## Pre-erratum Zeldovich reference (PR 144)

**Snapshot commit:** `8ca7460f88b832d4475a3c7854bc6b3858e4d163` holds the four original files.

The [blind BE comparison](../runs/2026-12-30_be.md) failed on 550 random geometries and 33 paths.
That result belongs to the original reference. The [CB replay](../runs/2026-12-30_cb.md) used the
[clarified rules](drafts/PROPOSAL_NITROGEN_ZELDOVICH.md#erratum-2026-12-30) and passed. EC moved
the corrected bytes to the original name. The [addendum](../runs/2026-12-31_ec_REGISTRATION_ADDENDUM.md)
specifies which hashes apply. The production law and RM-23 result are unchanged.

| Design | Retired files (snapshot paths) | Replaced by | Run note |
|---|---|---|---|
| BE blind implementation | `impl/zeldovich_ref.py` | Corrected CB implementation at the same path | `runs/2026-12-30_be.md` |
| CB temporary filename | `impl/zeldovich_ref_v2.py` | `impl/zeldovich_ref.py` | `runs/2026-12-30_cb.md` |
| BE driver and tests | `experiments/zeldovich_differential.py`, `tests/test_zeldovich_ref.py` | CB replay and corrected witnesses at the same paths | `runs/2026-12-30_cb.md` |

Use the snapshot for the default blind geometry comparison, mixed stream hashes, staged and
bit-mask diagnostics, --paths and --observe, the observer clock tests and assertions of blind
disagreement. The live driver retains --erratum, the two ordered input panels and the 120-path
replay. The migrated tests check the same boundary geometries and exchange tick directly.

```sh
git worktree add --detach ../zeldovich-be 8ca7460f88b832d4475a3c7854bc6b3858e4d163
cd ../zeldovich-be
export PYTHONPATH=src:.
g++ -std=c++17 -O3 -march=native -fPIC -shared experiments/zeldovich.cpp -o experiments/_air.so
python -m experiments.zeldovich_differential
python -m experiments.zeldovich_differential --paths ../be.tsv --workers 8
python -m experiments.zeldovich_differential --observe ../observer.tsv --workers 4
python -m experiments.zeldovich_differential --erratum ../cb.tsv --workers 4
python -m pytest -q tests/test_zeldovich_ref.py
```
