# Brief BO (ChatGPT): Roadmap v1.7, a newcomer-first rewrite

Goal: raise the Roadmap score from 7 to 9. The last two fresh newcomer reads by
Gemini both scored the WHOLE roadmap 7 for the same reason: the plain-English
front half is good, but the dated plan tables and scoring paragraphs read like an
internal lab manual. Grok (engineering review) scored v1.6 a 9 on accuracy, so
the numbers are right; the problem is presentation.

Inputs (read at commit COMMIT from raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/...):
- docs/ROADMAP.md (v1.6, the file you rewrite)
- docs/ROADMAP_EVIDENCE.md (where history and technical detail already live)
- handoff/briefs/REVIEW_NewcomerTest_Roadmap_v1.6_Gemini_2026-12-20.txt (the
  newcomer review: 12 stumbles with rewrites, a checkability audit of every
  dated row, undefined terms, and a five-line verdict)
- runs/2026-12-20_dirty_set_REGISTRATION.md (the 2026-12-27 row is now registered)

Deliverables (paste each as `FILE: path` then one fenced block, then its SHA-256;
UTF-8, LF, one trailing newline):
1. docs/ROADMAP.md v1.7, complete file. Requirements:
   - Keep the opening, "Where we are today", phases and "What failed, in one place".
   - Apply all 12 of Gemini's rewrites or a better plain version of each.
   - Every dated row gets one plain "Why it matters" sentence tied to the
     project question ("Can you check a world without running all of it?").
   - Every row's pass rule must be checkable by a newcomer: say what artifact
     to open (file path) and what yes/no to look for. Apply Gemini's rewrites
     for the rows it marked "No" or "partially" (12-20, 12-22, 01-02, 01-08, 01-12).
   - Move every formula and statistical detail (Q2 window rule, Q4 limit
     sqrt(ln(...)), binomial catch ranges, QQ+QR+RQ+RR closure, the 6-of-16
     charge strings) into a new section "Appendix: exact scoring rules" at the
     end of the file, or into ROADMAP_EVIDENCE.md, keeping each one word for word
     so nothing registered changes. The main rows link to it.
   - Mark the 2026-12-20, 2026-12-22 and 2026-12-23 rows with their real
     outcomes: Q4 PASS (0 of 64 alarms, largest 0.63 of its limit), Q2
     INCONCLUSIVE as registered (largest residual difference 2.21 standard
     errors, below the 3 needed), and the explorer quiz done (24 questions,
     answer key pinned in tests). Do not invent any other result.
   - Define on first use: tick, pilot, exit 0 (say "finishes without an error"),
     nonfinite, collusion, p-value, 3,200 credits (relative to the deposit),
     independent reviewer (name the role: an agent that did not write the code).
   - Header: v1.7, 2026-12-20, "Changes since v1.6" list.
   - Main text (before the appendix) at most about 1,600 words.
2. docs/ROADMAP_EVIDENCE.md, complete file, only if you moved material into it.
3. A table: each of Gemini's 12 stumbles and 5 verdict items -> what you did.

Acceptance: every number in v1.7 appears in v1.6, ROADMAP_EVIDENCE.md or a run
note under runs/; no registered rule changes meaning; Claude will diff the
appendix rules against v1.6 word for word.

Do not: change any threshold, date or owner; add new experiments; save to Drive.
