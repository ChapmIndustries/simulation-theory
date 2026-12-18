# Brief for Grok: review PR 80 (QRG6-HW fixes, your attack tests, white paper v1.0.9) and score

Repo https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-6qtbi3 at commit COMMIT (PR 80 against main df45573). Please clone it and RUN things; say which commands you actually ran.

## Part 1: code (src/simtheory/quantum/qblock_registration6_hw.py, experiments/qblock_hardware_run.py, tests/test_qblock_registration6_hw.py, tests/test_qrg6_hw_attacks_grok.py)
Changes: RESULT stamped before INTENT is refused (C6H-TIMEOUT); journal events must name a closed height or the lowest open one (C6H-JOURNAL), which kills your N5 and N9; job IDs are unique across the journal (C6H-ATTEMPT, new test n5b); your N5/N9 now expect rejection; A9 is a strict xfail; the runner fsyncs result.json before the pulse lookup and `--resume` closes the height later without resubmitting.
- Try to break each change: at least 6 new attacks on the ordering rule, the resume path (tampered result.json, resume in the wrong mode, resume after CLOSE, resume with a journal from another registration, a crash between RESULT and result.json), each as a pytest with an unchanged-copy control, expected reject code, and survivors as `@pytest.mark.xfail(strict=True)` (NOT pytest.xfail() inside the body: that is never strict). Put them in `tests/test_qrg6_hw_attacks_grok_r2.py`, complete file.
- Line-level findings: severity, file:line, fix.

## Part 2: white paper v1.0.9 fidelity (docs/WHITEPAPER.md)
Sections 1 to 4 were replaced by docs/drafts/WP_Sections1-4_v1.0.9_draft.md (the draft you fact-checked: accuracy 8.5) with these edits: one number fixed (0.692 is 4% above 0.665, not 6%), five details restored (Chris's locality credit, signed observer requests marked proposed, equal-probability tie bit, two-stage audit receipt, Galilean/noise/Reynolds limits), Appendix E headings and intro corrected, a v1.0.9 entry in Appendix D, and a new Appendix F answering five reader questions. Check every number in sections 1-4 and Appendix F against the run notes it cites (list any that do not match, with the file line), check the Appendix D entry is true, and list any sentence that overclaims.

## Scores (1-10), each with one line of reason and what a 9 needs
Code: correctness, strictness, tests, readiness for one real IBM run, WHOLE Quantum dimension. White paper: accuracy, clarity for a newcomer, honesty, WHOLE white paper.

Format: `FILE: <path>` line before each complete file, then the findings table, then scores. Relayed by Claude for Chris. You cannot write to Drive or GitHub; give everything in this chat.
