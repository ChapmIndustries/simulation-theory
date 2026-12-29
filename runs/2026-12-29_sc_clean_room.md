# SC | Can a second program reproduce the bath and the adaptive steps?

**PASS for the six specified histories.** The independent implementations reported zero differences in the two RM-7 prefixes and the four RM-8 state and receipt streams. This is an implementation check. [RM-7 still failed its water forecast](2026-12-29_rm7.md).

## Record and scope

The source for these results is the SC handoff of 29 December 2026, commands 20–25. The repository records the decision in [ada99f7](https://github.com/ChapmIndustries/simulation-theory/commit/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db). The TE documentation pass checked the recorded outputs without rerunning the trajectories. The [local plan](2026-12-29_sc_clean_room_REGISTRATION.md) has SHA-256 `7a90c2d8f9852f77769d6eabb9131acc8cee9c8ebd48f6cfa93d33d063c46406`. It pins both reference programs. The original RM-7 and RM-8 results were known when SC set its comparison rules.

- **HeatBath v0.2.** Both programs started from the same 384-atom input and advanced independently. For each key the gas and ledger matched from tick zero through 4,096, before any bath hits. The extra 64 transitions through tick 4,160 exercised the active bath. Each key had 94 hits. The keys produced different gas and ledger roots, and each matched its own reference. The peak absolute accumulated correction was about 0.190166 eV in each prefix. This cannot certify the complete run.
- **ReactiveMD v0.6.** The reference and the repository Python verifier matched at genesis and on 65,536 blocks each for H0, H5, H11 and water. All 262,144 child states and receipts agreed, including the schedules and posting roots. Both [published digests](2026-12-29_reactive_md_rm8.md#schedule-and-equivalence) matched for each case. Inverse checks covered the first 16 receipts per case. SC did not test M384 or the native timing comparison.

## Reproduce the comparison

Use the repository root and the development and fast dependencies. The [comparison runner](../experiments/sc_clean_room.py) takes one case at a time. SC used Python 3.12. The table gives SHA-256 of the full original standard output for each command. Exit codes were zero and standard error was empty.

```sh
export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1
for case_id in 291207 291208 H0 H5 H11 water
do
    python3 -u experiments/sc_clean_room.py "$case_id" > "sc-$case_id.txt" || exit 1
    sha256sum "sc-$case_id.txt"
done
```

| SC command | Case | Bytes | SHA-256 of stdout |
| ---: | --- | ---: | --- |
| 20 | 291207 | 1491 | `54a7b02cd48036df7622608bf12df7343566a11fd11ac0a495cad6fe5d0df7e5` |
| 21 | 291208 | 1491 | `db89a15a6a8f1d1cce7178e5f948811127b6b0ac7a24c94d42f245337d2f614c` |
| 22 | H0 | 1358 | `28ac7559e68205a6de1979e85b4b4fa5d1358ee227c74eb0a134a639e3005c28` |
| 23 | H5 | 1358 | `ce0a3ac5874b8040b70b0883593a35aad9dfeb69874381ab8ab6df76d2796172` |
| 24 | H11 | 1365 | `ea9d3c97da5c7a05415da3b8c9bc55cea1bdf48caba7ba87eb28a2c38e9485ed` |
| 25 | water | 1374 | `289690ec64d5daacec77ec58fa03099e0f2b2d4106d1c7497dd7765cfbaab1c3` |

## What remains outside the comparison

The [interoperability notes](../docs/reviews/ERRATA_SC_HeatBath2_ReactiveMD06_2026-12-29.md) record an empty-input disagreement on a separate probe. The reference requires a nonempty gas, while some repository entry points accept an empty one. The notes also distinguish the bath’s exact per-step accounts from the experiment’s independent limit on peak accumulated error.

For [UF’s A5 change](../docs/reviews/REVIEW_QA-QD_UF_Grok_2026-12-29.md), doubling the allowed increment passed all 21 original tests. The [new boundary test](../tests/test_reactive_md_synchronized.py) admits the exact half-unit tie and exposes an erroneous three-quarter-unit drift. SC reported 22 passes on the clean file and one failure with 21 passes after that single change. No transition law changed.

Claude re-ran `python3 -u experiments/sc_clean_room.py 291207` (about 8 min) at the SA-SD collection: stdout SHA-256 54a7b02cd48036df7622608bf12df7343566a11fd11ac0a495cad6fe5d0df7e5, identical to the handoff ([VERIFY note](../docs/reviews/VERIFY_SA-SD_Claude_2026-12-29.md)). Reproduce: `PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 python3 -u experiments/sc_clean_room.py <case>` with case in 291207, 291208, H0, H5, H11, water.
