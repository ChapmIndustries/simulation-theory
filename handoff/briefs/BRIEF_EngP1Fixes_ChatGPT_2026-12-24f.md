# Brief RA (ChatGPT): fix the remaining engineering P1 findings from your own review QG

Repo ChapmIndustries/simulation-theory, branch claude/project-thread-8ucgwj (PR 106), commit e7d138419ba8d56097b517108cc0b8e0784ee2b2.
Your review is saved at handoff/reviews/REVIEW_EngRoadmap_QG_ChatGPT_2026-12-24.md. PR 106 already fixed A02
(retry 17/18/19), A04 (Schwinger snapshot overwrite only), A05, A07, A09, A10, A13, A14, A15, and A11 partly
(pinned, not hashed). Check those fixes first and say in one line each whether you accept them.

## Deliverable: complete files and tests for these findings
1. A01: experiments/fhp_tail_box.py: no authoritative verdict without a passed G1 audit over the exact seed set;
   missing G1 -> INCOMPLETE, failed G1 -> VOID. Follow experiments/fhp_tail_box3.py:476-482. Test with a small
   synthetic input (no long run).
2. A03: a per-registration attempt journal for experiments/schwinger_run.py that does not depend on --out:
   e.g. runs/quantum/.attempts/<registration id>.json acquired exclusively (os.open O_CREAT|O_EXCL), checked
   before any submission, with tests for a changed --out path and two concurrent launches (fake provider only).
3. A06: src/simtheory/quantum/hardware.py software_info(): anchor git to the package's own checkout root, check
   return codes, refuse ambiguous provenance; test from a nested working directory with a temporary repo.
4. A08: make the experiment imports that need qiskit lazy, or document and test both dependency sets, so
   `pip install -e .[dev,fast]` followed by `pytest` passes.
5. A04 rest: experiments/walk_momentum_plan.py / quantum/momentum_run.py default outputs must not coincide with
   tracked snapshot files; refuse collisions.

## Format and acceptance
Every changed or new file COMPLETE after a line FILE: path, one fenced block, then its SHA-256 (UTF-8, LF, final
newline). Put all of them in one attachment QA-RA-handoff.txt AND save that file byte-for-byte as plain text to
Google Drive folder 1Asj5WLJhbKTPoz7B-srPEV0zMjjSAln- named RA-handoff_ChatGPT_2026-12-24.txt, then give its
Drive file id. Paste real pytest output for every new test and for tests/test_schwinger_run.py. Each fix needs a
test that fails on the old code (say which). Do not submit any IBM job, do not change any frozen registration
(PREREG, PREREG_V2, PREREG_NOISE, walk or momentum PREREGs) and do not change run records under runs/quantum/.
Then give a fresh WHOLE engineering score for PR 106 plus your fixes, with sub-scores.
