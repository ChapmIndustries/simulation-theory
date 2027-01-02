# REVIEW NF | Grok | MB/MC collection (8016899) + MA/ME patch (7f1ba65)

Saved by Claude from https://grok.com/c/c775b70b-62e1-41e8-868b-f7e506100613 (condensed; full reply in the chat). Python 3.11.2.

## Scores (Correctness / Exactness / Engineering / Tests / Clarity / WHOLE)
- RM-36f: 8.5 / 9 / 8.5 / 7 / 8.5 / **8.5**
- RM-45: 9 / 9.5 / 9 / 8 / 8.5 / **8.5**
- Law 28 / RM-44: 6 / 9 / 8.5 / 6 / 9 / **7**
- RM-46: 6.5 / 9 / 8.5 / 7.5 / 8.5 / **7.5**

Reproduced: RM-44 TSV (cmp rc=0, all eight ATcT Hf(0 K) checked), RM-46 four TSVs (rc=0), RM-45 n=768 cases (trace/diag match), all five LF mutants now killed, RM-36f reference extents (max diff 0) and one full N+NO batch (340 hits, sha match).

## Findings
P0: none.

P1
1. `bond_order.py:248-250` (+`:112`): law 28 breaks HOCO. It keeps law 23's -2.9 eV correction fitted on the old pair kernel and adds a kernel 5.0 eV deeper. Relaxed trans-HOCO sits 160.9 kcal/mol below CO+OH (law 27: 29.6), 132.7 below H+CO2; peak force 0.02 -> 11.1 eV/A. Any mixed C/H/O box on law 28 would collect HOCO. Keep the old kernel on HOCO-like groups or refit.
2. `bond_order.py:115, :204`: diatomic-well blend makes spurious entry barriers: C+CO +1.53 eV, N+CO +1.39, H+CO +1.84; HCO 0.40 eV above H+CO.
3. `rm46_methane_path.py:303, :317`: RM-46 overall FAIL rests on one O event (1 hit, 5 timeouts; crediting one timeout flips it; P(hits<=1 | predicted) = 0.138); ref 14.08 kcal/mol at top of 10-14 range (12 would pass).
4. `runs/2027-01-01_rm46_REGISTRATION.md`: outcome known before registration (RM-41 barriers identical to 1e-5 kcal/mol): a confirmation, not a prospective test.

P2: frozen cut costs pass metastable HCO (`rm44.py:170-183`); Morse rescaling shortens C-N/C-C bonds (CH3NH2 1.307 A); pi capacity wasted by product of rationing ratios (C2N2 -13.7%); unit tests don't pin energies; stale rm44.py hash quoted in rm44.md:256; no law-28 contract doc; RM-45 contrast gate weak (3.22e-4 A diff at tick 1328, before the nominal return); no test of report_45 pass logic; within-episode gap unbounded in mixed_no (4.32 ps example); mixed_no energy split/gate/order untested; no law term proposed for fast free-N loss to N2.

## Mutants (targeted set: test_bond_order_valence, test_rm46_methane_path, test_mixed_no, test_rm45; baseline 50 passed)
21 run: 12 killed, 9 SURVIVORS: M1 bond_order SIGMA 3940->3600; M3 :129 drop s[f]; M5 :200 CO->CC; M7 :294 N-1->N; M9 rm46 :242 component split; M12 mixed_no :98 beta(2,1.5)->(1.5,2); M13 :465 rank order; M15 :358 gate 3->4; M21 rm39_capture :1524 LOW/4->LOW. (M1, M3, M5, M7 are killed by test_rm44 only through its hash pin.)
