# Brief CF (ChatGPT): white paper v1.0.16 patch (newcomer reading level, sparse-root result, Q2 history)

Repo https://github.com/ChapmIndustries/simulation-theory at the commit named in the chat message; read every file from raw.githubusercontent.com at that commit.

Inputs:
- `docs/WHITEPAPER.md` (v1.0.15).
- Gemini's fresh newcomer read: `handoff/briefs/REVIEW_NewcomerTest_WP_v1.0.15_Gemini_2026-12-20.md` (16 stumbles with rewrites; WHOLE 8, clarity 7). Its three main complaints: uneven reading level (sections 4.3.1, 5, 6.2, 7.3 drop into protocol and statistics shorthand), statistical bookkeeping in the main text, and "missing diagrams" (that last one is a Drive-conversion problem on our side: the SVGs exist in docs/figures; do not act on it beyond keeping the figure links).
- Grok's PR 91 review asked that the original Q2 hint (2.21 SE) and the follow-up that did not reproduce it be cross-linked in one place.
- New registered result: `runs/2026-12-20_sparse_root.md` (sparse-index root: correctness PASS, speed FAIL, 3.6% slower).
- Draft only, no result yet: `docs/research/excess_viscosity_v0.1.md` and `runs/2026-12-20_excess_viscosity_REGISTRATION_DRAFT.md`.

Deliverable: ONE unified diff against `docs/WHITEPAPER.md` that `git apply --check` accepts at that commit, as `FILE: handoff/patches/WP_v1.0.16.patch` then one fenced block, with its SHA-256 (UTF-8, LF, one trailing newline). It must:
1. Fix each of Gemini's 16 stumbles (use its rewrite or a better one). After the diff, list them 1-16 with the new wording's first words.
2. In 4.3.1, 5, 6.2 and 7.3 put one plain-language sentence before any statistic (what was tested, what happened, what it means); move confidence-bound and exponent bookkeeping to the matching appendix and link to it. Do not drop any number from the paper: moved, not deleted.
3. Add the sparse-root result in one or two plain sentences where the dirty-set result is described (it is the second bookkeeping speed-up that failed; hashing dominates).
4. Put the original residual-stress hint and its non-reproduction side by side in one place.
5. Mention the excess-viscosity work only as a registered-but-not-yet-run prediction (pair-correlation calculation predicts 0.6979 at 64 ticks), clearly labeled as not a result.
6. Header v1.0.16; add a "Changes since v1.0.15" entry in Appendix D.
Also list every sentence in the diff that states a number, with its source file.

Acceptance: `git apply --check` passes; `python -m pytest -q tests/test_docs_match.py` passes (relative links resolve; retired files are only cited as `archived:` links); no number changes value.
Do not: edit any other file, invent results, or save to Drive. Relayed by Claude for Chris.
