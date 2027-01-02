# REVIEW OF | Grok | 2027-01-02a (saved by Claude)

Chat: https://grok.com/c/b609fe24-6bd7-407c-b08e-d8bf07d3d30a . Brief
handoff/briefs/BRIEF_OF_Grok_ReviewCollection_2027-01-02a.md (04ef740).
Scope: NE + NH collection (8ece3f8, 3870a0b) and the NA/NB patch for PR 151
(law 29 ABSTRACTION, CONTRACT_BondOrderValence_v0.1).

The chat page now shows only the second half of Grok's reply (it opens
with "Correction: the last line above is a transcription error"). The
first half, including any sub-scores and WHOLE, is not on the page.
No scores are recorded for OF. Summarised below by Claude; numbers copied.

## Independent checks reported by Grok
- NB clean-room differential on patched 61d08a3: RM43 50 cases, RM44 50,
  random 4096, supplement 163: 0 differing cases; production and
  reference digests equal in each. Reference coverage 99% (10 missed
  lines are input validation). Grok's own pair kernel from the contract
  text: 0 mismatches / 1540. NB mutant runner M01-M24: all 24 failure
  counts match NB's report.
- Out-of-domain DIFFs between production and reference (odd box, box
  28Q, x outside box, reversed edge): validation differs, not physics.
- Law 28 vs law 29 probes: rigid CH4..HO2 min -1.35 vs -5.96 kcal/mol;
  collinear C+CO / N+CO / H+CO interior maxima 2.214 / 2.022 / 2.318 eV
  on BOTH laws (entry barriers remain; OB's law 31 addresses this).

## Mutants: 22 run, 14 killed, 8 SURVIVOR, 0 UNRUN
Sets: A abstraction.py (test_rm47 minus the source-pin test), B
mixed_box_core / mixed_sources_core (6 mixed test files, 79 passed),
E rm39_capture.py (test_rm45b, 7 passed), N bond_order.py (25 passed).

| id | edit | result |
|---|---|---|
| A1 MEV -1191->-1190 | | killed 3 |
| A2 vacant = ONE | | killed 2 |
| A3 extra y in peak | | killed 3 |
| A4 drop _switch(others) | abstraction.py:66 | SURVIVOR (only source pin) |
| A5 sp[c] not in (C,2) | :50 | SURVIVOR (only source pin) |
| A6 drop ids= | :74 | SURVIVOR (only source pin) |
| A7 kick N-1 -> N | :124 | SURVIVOR (only source pin) |
| B1 abs(defect) | mixed_box_core:162 | killed 1 |
| B2 2*dot -> dot | :64 | killed 5 |
| B3 z*z/4 -> /2 | :211 | killed 2 |
| B4 swap a,z in rel | :194 | SURVIVOR |
| B5 ceil -> floor | mixed_sources_core:128 | killed 2 |
| B6 return True | :107 | killed 2 |
| B7 10*max_residual -> max_residual | :290 | SURVIVOR |
| E1 frame -> trial | rm39_capture:1666 | killed 1 |
| E2 sum(applied) -> applied[0] | :775 | killed 1 |
| E3 P_SCALE-1 -> P_SCALE//2 | :1655 | killed 1 |
| E4 closed < LOW/4 -> LOW | :1808 | SURVIVOR (= NF M21; OA/OE tests added) |
| E5 6*z*z -> 8*z*z | :1726 | SURVIVOR |
| N1 kick N-1 -> N | bond_order:294 | killed only by pinned ledger vector |
| N2 nearest(...,2)->4 | :189 | killed 1 |
| N3 2*a>n -> 3*a>n | :186 | killed 1 |

Witnesses Grok supplied for the survivors (ready to become tests):
A4 collinear C,H,O,H at x=0,1.06,2.60,4.15 A; A5 collinear N,H,H at
0,1.04,2.40 A; A6 N-O 1.15 A with ids making one sheet 6; A7 genesis
momenta equal 16p+7J; B4 H at origin p=(-2,0,0), C at 6 A p=(-10,0,0),
outgoing(f,(0,),4.0) true; B7 fixture max_residual=2, den=10 must raise
drift; E4 +0.2 meV drift on a passing case fails dynamics; E5
line_echo(80) with BOXES=(80,), WIDTH=8, RADIUS=4, END_45B=200.

Claude: E4 is now killed by OA's and OE's new test_rm45 tests (same
edit as NF M21). A4-A7, B4, B7, E5 handed on in the next brief.
