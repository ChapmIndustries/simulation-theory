# VERIFY NE, NH, NA/NB | Claude | 2027-01-01 8 PM ET run

- All seven ChatGPT handoff files from Drive (NA, NB, NC, NDr, NDw, NE, NH) extracted with every FILE block SHA-256 matching.
- NH (PR 156, 8ece3f8): ruff and mypy (227 files) clean. tests/test_mixed_core.py, test_mixed_no.py, test_mixed_sources.py, test_mixed_box.py and test_experiments_import.py pass (56). The 31 RM-36d/e/f tables were not re-run here; ChatGPT's log reports them byte-identical. CI is checking full-suite coverage.
- NE, RM-45b: registration SHA-256 dffe6c22... matches. `rm39_capture.py --rm45b --scalar` exits 0. `--rm45b --parallel --trace-dir` exits 1, as registered (pulse flag FAIL: dynamics True, inward True, pulse False). runs/2027-01-01_rm45b_cases.tsv came out **byte-identical** (SHA-256 59901350...). It took about 12 min wall on 4 cores.
- NA/NB on PR 151 head 61d08a3: `git am` of the 7f1ba65+MA/ME tree was checked equal to 61d08a3 for every file NA/NB touch. tests/test_rm47.py, test_bond_order_valence.py, test_bond_order_differential.py, test_rm44.py and test_experiments_import.py pass (46). RM-47 QCT was **not** re-run here.
- NC: not landed. experiments/nitrogen_competition.py imports experiments.mixed_box, mixed_sources and mixed_no, which breaks test_experiment_helpers_live_in_the_package on the NH layout. It went back to ChatGPT as OA.
- ND: docs replaced wholesale. The base files were unchanged since 8016899. PDFs are in the project deliverables folder.
