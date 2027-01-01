# VERIFY MA-ME (Claude, 2027-01-01 4 PM ET run)

All six ChatGPT handoffs (MA, MB, MC, MD roadmap, MD whitepaper, ME) were found in Drive 04_Research_Notes; 53 FILE blocks, every SHA-256 matches.

## MB RM-36f (this branch, base b6c2c1d; no delivered existing file drifted)
- Built experiments/_rm36.so, `mixed_box fluxcheck` (96 activated blocks exact), replicated all 8 law-25 boxes (3 in parallel, ~6-7 CPU min each), `mixed_no paths`.
- 9/9 tables written by `paths` are byte-identical to the delivered runs/2027-01-01_rm36f_*.tsv (balance, draws, endings, events, free, n2, nitrogen, receipts, routes). QCT shot tables (qct, batches, address, marks) not re-run.
- tests/test_mixed_no.py and the other MB/MC targeted tests: 59 passed; ruff clean.

## MC RM-45 (this branch)
- Full `rm39_capture.py --rm45 --trace-dir` re-run started serially; see the PR thread / next run log for the final decisions (expected primary False, centered True, contrast True). Partial output matched the centered case hash 6ee27a8d... before the cut.

## MD
Roadmap v1.9.55 and WP v1.0.69 replace docs/ROADMAP.md and docs/WHITEPAPER.md wholesale (base file unchanged since b6c2c1d). PDFs in project deliverables/2027-01-01.

## MA and ME (PR 151 base, NOT applied here)
- Applied on PR 151 head 7f1ba65 (MA's and ME's base 55ac744 + LB/LE is an ancestor in content). MA's experiments/rm43.py only changed LAW_HASH, which 7f1ba65 already moved: kept 7f1ba65's version. reactive_md/__init__.py: added the one bond_order import line.
- rm44.py and rm46_methane_path.py pinned valence.py at acff9c53 (pre-merge); moved to the merged file e26f6a48 as in 7f1ba65 (docstring/frame-root spelling only). tests/test_rm44.py undoes the move before checking the registered source digest 884787f6.
- RM-44 re-run: rm44.tsv byte-identical; law 28 panel 8/8 MAPE 4.588832372 max 13.731774881 PASS; law 27 1/8 FAIL.
- RM-46 re-run (--workers 2): all 4 TSVs byte-identical; RM-46 FAIL.
- 61 targeted tests pass (1 skipped), ruff clean, mypy src clean.
- Stored as handoff/patches/MA-ME_2027-01-01d/0001-land-MA-ME-on-PR151-7f1ba65.patch (`git am` on 7f1ba65); the methane thread was asked to land it in PR 151.
