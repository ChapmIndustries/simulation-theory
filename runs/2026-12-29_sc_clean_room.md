# SC | Clean-room HeatBath v0.2 and ReactiveMD v0.6 | 2026-12-29

ChatGPT (task SC) wrote [impl/heat_bath2_ref.py](../impl/heat_bath2_ref.py) and [impl/reactive_md_v06_ref.py](../impl/reactive_md_v06_ref.py) from the contract text alone and compared them with the repository laws using [experiments/sc_clean_room.py](../experiments/sc_clean_room.py). Registration: [runs/2026-12-29_sc_clean_room_REGISTRATION.md](2026-12-29_sc_clean_room_REGISTRATION.md) (SHA-256 7a90c2d8...). Errata: [docs/reviews/ERRATA_SC_HeatBath2_ReactiveMD06_2026-12-29.md](../docs/reviews/ERRATA_SC_HeatBath2_ReactiveMD06_2026-12-29.md).

**PASS.** 0 mismatched rows on both RM-7 keys (291207, 291208) through tick 4096 plus 64 active steps (94 bath hits each), and on all 262,144 RM-8 blocks (H0, H5, H11, water), including both published stream digests per case. Grok UF survivor A5 is killed by `test_increment_bound_tie_and_three_quarter_fault` in tests/test_reactive_md_v04.py.

Claude re-ran `python3 -u experiments/sc_clean_room.py 291207` (about 8 min): stdout SHA-256 54a7b02cd48036df7622608bf12df7343566a11fd11ac0a495cad6fe5d0df7e5, identical to the handoff ([VERIFY note](../docs/reviews/VERIFY_SA-SD_Claude_2026-12-29.md)).

Reproduce: `PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 python3 -u experiments/sc_clean_room.py <case>` with case in 291207, 291208, H0, H5, H11, water.
