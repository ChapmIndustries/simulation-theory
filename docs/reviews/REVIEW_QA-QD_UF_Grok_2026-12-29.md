# UF | Grok review of the QA–QD collection (commit d17d673)

Saved by Claude from grok.com chat https://grok.com/c/65bdd8d5-7692-4ef0-b5b9-a17b0fe53c64 (condensed; diffs and summary lines verbatim).

Grok ran all listed test files at d17d673 under Python 3.11: `129 passed in 1.71s`.

Special checks: HeatBath joint energy exact over 200 ticks (0 mismatches); v0.4 8x `Subcycle.unstep` recovers the start exactly; v0.5 water harmonics 1649.4851 / 3832.9255 / 3944.2199 cm^-1 match the RM-6 note.

| | Delivery | Physics | Exactness | Engineering | Tests | Clarity | Honesty | WHOLE |
|---|---|---|---|---|---|---|---|---|
| A QA ReactiveMD v0.4 | 9 | 9 | 8 | 8 | 8 | 9 | 8.5 | 8.5 |
| B QB HeatBath v0.1 + RM-5 | 8 | 9 | 8 | 9 | 8 | 10 | | 8.7 |
| C QC v0.5 water draft | 8 | 8 | 7 | 7 | 7 | 9 | | 7.7 |
| D QD XB-16 momentum ledger | 8 | 8 | 8 | 8 | 7 | 9 | | 8.0 |

No P0. P1: `heat_bath.py:145` accumulated-defect tolerance stated in contract but not enforced in the law; `reactive_md_v04.py:123` increment bound loose (survivor A5). P2: RM-6 entry point heavy; `momentum_ledger.py` object-dtype meshes allocation-heavy; v0.5 still DRAFT.

## Mutants (17; 1 survivor)

A (tests/test_reactive_md_v04.py): endpoint band x2 `1 failed, 20 passed`; species/momentum check off `2 failed, 19 passed`; N=8->4 `11 failed, 10 passed`; genesis reference check off `1 failed, 20 passed`; **A5 increment bound x2 (`8 * abs(change) > FACTOR * bound * 2`) `21 passed` SURVIVOR**.
B (tests/test_heat_bath.py): joint energy check off `2 failed, 51 passed`; thermal scale <<64 -> <<63 `13 failed, 40 passed`; joint momentum check off `1 failed, 52 passed`; hit period halved `1 failed, 52 passed`.
C (tests/test_reactive_water5.py): KTT 703->700 `2 failed, 10 passed`; D 100872->100000 `3 failed, 9 passed`; R 95785->95700 `2 failed, 10 passed`; KRR 8460->8400 `2 failed, 10 passed`.
D (tests/test_momentum_ledger.py): y charge sign `7 failed, 31 passed`; forward roll reversed `13 failed, 25 passed`; back roll reversed `7 failed, 31 passed`; add off-by-one `9 failed, 29 passed`.
