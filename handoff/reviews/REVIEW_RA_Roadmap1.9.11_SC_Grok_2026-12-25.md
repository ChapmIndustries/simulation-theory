# REVIEW SC (Grok, chat https://grok.com/c/593674f4-e2cd-476f-952d-9ea17337f2f5), saved by Claude 2026-12-25

Reviewed commit 6626aea. Applied one real mutant per fix (A01 G1 gate, A03 journal binding, A06 git
provenance, A08 lazy qiskit imports, A04 preflight) and pasted the failing pytest output for each;
restored, 67 targeted tests pass. Verdict: all five fixes correct, tests are real killers.
Caveat (Claude): the A04 mutant output shows `ModuleNotFoundError: qiskit` in Grok's sandbox, so that
one kill is not cleanly attributable to the mutant.

New findings (no P0):
- P1 hardware.py `_source_commit`: Windows path normalisation (backslashes, drive-letter case) can make
  a clean checkout return "" (cannot authorize). Fix: normcase/normpath both sides, compare ls-files
  output after replace('\\','/'); add a Windows CI case.
- P2 schwinger_run.py journal lock: msvcrt.locking is advisory; document or use O_EXCL lock file.
- P2 fhp_tail_box.py `_require_g1`: add len(row) == 3 guard.

Scores: Roadmap v1.9.11 8.8 (clarity 9, honesty 9, next steps 8.5, matches repo 9). Engineering
WHOLE 8.7. For 9: Windows provenance fix tested on a Windows runner plus a concurrent-launch lock
test; roadmap freshness check in CI and a "current blocking items" box.
