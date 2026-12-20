# Brief CB (Grok): whole review of PR 91 (Q2 follow-up main mode, white paper v1.0.15, roadmap v1.8)

Repo https://github.com/ChapmIndustries/simulation-theory, PR 91, branch claude/project-thread-rovmqw. Use the commit named in the chat message.

1. Q2 follow-up main mode: `experiments/fhp_residual_vr.py` (`decide`, `summarize`, `run_main`) against the frozen plan `runs/2026-12-20_q2_followup_REGISTRATION.md`. Does the code do exactly what the plan says (counts 2272/1136, zero centering, 16 consecutive groups, SE = sqrt(15/16 sum (d_i - mean)^2), rule order, exact-equality cases INCONCLUSIVE, wall cap 7800 s summed over resumes, INCOMPLETE paths)? Any divergence is P1. If a result note `runs/2026-12-20_q2_followup_main.md` and JSON exist at your commit, recompute d, SE and the decision from the JSON and say whether the note's wording matches the plan's allowed conclusions.
2. White paper: `git diff 6cf40cb -- docs/WHITEPAPER.md`. For every changed sentence that states a number or result, check it against the run notes in runs/ and say SAME FACT or CHANGED FACT (with the source line). Check both figures `docs/figures/*.svg` say nothing false (the cone in cone mode widens backward in time from the observer).
3. Roadmap v1.8: `docs/ROADMAP.md`. Confirm the appendix "exact scoring rules" is byte-identical to the version at 6cf40cb, every number in the four-week table matches its source, and every link resolves.
4. Scores 1-10 with one line of evidence each: WHOLE White paper, WHOLE Roadmap, WHOLE Scientific value, WHOLE Engineering quality. Then the three highest-value changes that would raise the lowest of them to 9.

Reply in this chat. You cannot write to Drive or GitHub; Claude saves your reply. If you write tests, give each as `FILE: path` + one fenced block + SHA-256.
