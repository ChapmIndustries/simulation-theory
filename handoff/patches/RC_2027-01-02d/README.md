# RC (ChatGPT, 2027-01-02d) files for PR 151

RC killed the QF survivors for RM-51 (P1) on PR 151. These three files replace/add on PR 151 head b556083
(RC's base was b1fdb71 + PC patch = f887380 for these paths; QC did not touch them, so copy them over as is):

- experiments/rm51.py (replace; stored as rm51.py.txt)
- tests/test_rm51.py (replace; stored as test_rm51.py.txt)
- runs/2027-01-02_rm51_verdicts.tsv (new)

SHA-256 of each body is in the RC handoff (Drive 04_Research_Notes/RC-handoff_ChatGPT_2027-01-02d.txt), all verified by Claude.
Then run: PYTHONPATH=src:. pytest -q tests/test_rm51.py
