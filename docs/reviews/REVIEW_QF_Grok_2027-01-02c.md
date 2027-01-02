# REVIEW QF | Grok | 2027-01-02c (condensed, saved by Claude)

Chat: https://grok.com/c/c6de54a4-408f-4c0b-8eed-8b999efefe02 . Brief
`handoff/briefs/BRIEF_QF_Grok_ReviewCollection_2027-01-02c.md`, review of
33ca732 (PR 159 base) vs 173dcc6 plus the PC patch. Grok's reply was about
6,000 words with pasted stdout; this file keeps the scores, findings and
mutant list. Claude has not yet re-run Grok's mutants.

| Component | Correctness | Tests | Docs-to-code | WHOLE |
|---|---|---|---|---|
| 3D EM v0.2 (RM-49b) | 9.5 | 8.5 | 9.5 | 9.0 |
| ChemistryEM3D / RM-50 | 7.0 | 6.0 | 8.5 | 7.0 |
| RM-52 | 9.0 | 5.5 | 9.0 | 8.0 |
| RM-51 | 9.0 | 5.5 | 9.0 | 8.0 |

Reproduced: all RM-49b and RM-50 hashes, all 7 RM-51 tables, RM-52 rate and
outcome tables; 135/136 RM-52 batch hashes (j0_14336.tsv differs, plausibly
libm last-digit; suggests quantising b_A and E_eV before hashing). No way
found to get nonzero div B out of v0.2 (fuzz over shapes, ties, 2^59 bound,
int64 extremes, views); patched clean-room oracle agreed on 1,024 v0.2 blocks.

## P0
None.

## P1
1. ChemistryEM3D self-force: gather reads only the home cell's links, so a
   lone off-centre ion gets up to 0.06 C, 3x the Coulomb force at two cells;
   an opposite pair at 1.25 cells repels. RM-50 is unaffected (symmetric pair
   inside one cell). Fix: restrict the domain or use momentum-conserving
   cloud-in-cell gather on cell-centred fields.
2. RM-52 hit labels and ternary sampler untested (survivors N2, N3, N5, N6, N8).
3. Nothing executes experiments/rm51.py under test (survivor P1: loosened gate
   prints PASS); targets read from the table; INCOMPLETE vs FAIL wording.
4. ChemistryEM3D root barely tested (survivors C10 labels, C25 inner EM root).
5. Model: NH3+H saddle is real at 41.7 kcal/mol (32/32 connected searches),
   imaginary frequency 8967i vs 1590i in the reference paper; very early TS.
6. Model: deep OH complexes (-30 to -52 kcal/mol) come from law 28; relaxed
   reaction energies CH3OH+H +7.4 vs -6.4, C2H6+NH2 +2.3 vs -7.0. Report
   reaction energies beside barriers.
7. Model: law 30 collinear H+NH -> N+H2 reverse barrier 1.73 eV (~10 kT at
   2000 K) explains RM-52's zero counts; H exchange through N costs 0.08 eV.

## P2
8. ChemistryEM3D downgraded a v0.2 inner state (already fixed in PR 159
   a3f4828; QA's v0.2 law 0x454D000B now pairs rulesets explicitly).
9. Clean-room oracle covers only v0.1.
10. v0.2 guard gaps: overflow test never has a lone negative extreme
    (survivor E7); ledger test damages only a Bz face (survivor L3).
11. Weak fields drift 2.5-4x more under v0.2 than v0.1 (disclosed).
12. ChemistryEM3D behaviours without assertions (survivors C3, C4, C7, C9, C17).
13. RM-50 momentum check adds little; rm50_mesh.cpp not exercised by pytest.
14. N+H2 "slow" verdict has a one-hit margin.
15. RM-52 batch j0_14336 hash not portable.
16. RM-51 bare asserts, empty `additional` table, default --dest overwrites evidence.

## Mutants
22 reported: 10 killed (E20, E2, E3, E4, L2, K1, C1, C19, N1, plus B4/A5
outside the count), 12 SURVIVORS: E7, L3, C3, C4, C7, C9, C10, C17, C25, N3,
N5, N6, plus N8, N2, P1 outside the 22. Diffs and witnesses are in the chat.
