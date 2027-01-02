# VERIFY QA-QE | Claude | 2027-01-02 8 AM run

All six ChatGPT handoff files from Drive (71 FILE blocks) SHA-256 OK. Base
33ca732. Only drift: QA's `chemistry_em_3d.py` and its test vs PR 159's Codex
fix a3f4828. Took QA's version (v0.2 law `EDGE_CURL` 0x454D000B pairs with
LatticeEM3D v0.2; v0.1 law 0x454D000A still rejects a v0.2 field with
"incompatible field law") and added `test_v01_ruleset_rejects_edge_curl_field`
so the Codex P2 stays covered.

Re-runs by Claude (Python 3.13, CI lock):
- QA RM-53 2D planar control: JSON sha256 7ac70181... label C, tick 293,
  identical to `runs/2027-01-02_rm53_planar.json`. The 28-launch 3D campaign
  (~3 CPU h) was not re-run.
- QE `python -m experiments.rm55_surface`: path, angles, wells TSVs
  byte-identical (10 s). Isolated/mixed-box streams (~4 CPU h) not re-run.
- QB/QE/QA targeted suites with native `_rm36.so`: 282 passed. ruff and
  mypy src clean.
- QC (law 32, base PR 151) applied on PR 151 head f887380 with no conflicts;
  34 targeted tests pass; stored as `handoff/patches/QC_2027-01-02c/`.

Verdicts: QA RM-53 PASS (3D capture window within 1.29x of prediction;
div B exactly zero). QB survivors killed, v0.1 div B grows 24 -> 203 over
5000 ticks while v0.2 stays 0. QC RM-54 FAIL (law 32 experimental; NH3+H
saddle 41.7 -> 14.4 vs 15.2 but only 5/8 saddles verified). QE RM-55 FAIL
(law 33 experimental; free-N budget still open). QD Roadmap v1.9.59 / WP
v1.0.73.
