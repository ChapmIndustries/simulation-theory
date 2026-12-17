# Brief: steering experiment v7, retry (Grok), 2026-12-17

Repo: https://github.com/ChapmIndustries/simulation-theory, commit `a075778bf9016cc9f9ce70c3c138883990d0e6e2`. Original brief: `handoff/briefs/BRIEF_QBlockSteer_v7_Grok_2026-12-16c.md` (read it in full; it still applies).

## Why your earlier v7 cannot be used
`handoff/raw/RAW_QBlockSteer_v7b_Grok_2026-12-17.md`, function `run_attack`: after the bad candidates are rejected it
calls `advance_honest(honest_chain(trial), trial, 3)` and returns THOSE bases as the attacked result. The gain is then
zero by construction and measures nothing. Your other chat looped on "Acknowledged" and delivered nothing.

## What is required
1. The attacked chain is the chain object the attacker submitted to. After its candidates are accepted or rejected,
   the attacker itself advances THAT chain (an honest step if it has no admissible cheat left) up to height 3.
   Record its bases. Never rebuild a fresh chain for the result.
2. Assert in the code that both chains reached height 3 before counting disagreements.
3. Gain bound: paired. Count, per height, trials where attacked hits the target and honest does not (b) and the reverse (c);
   report b, c, and a one-sided 95 % exact upper bound on (b - c)/n from the paired (McNemar-type) counts. Explain the formula.
4. Run both paths: unregistered `Chain5.append` and registered `open_registered_chain(...).append`, and report them separately.
   If they agree to every digit, show WHY (which check rejected each candidate in each path).
5. 500 trials per attack minimum (2,000 if time allows). Paste the real console output and the JSON.

## Deliverable
Complete files each after `FILE: path`: `experiments/qblock_steer_v7.py`, `tests/test_qblock_steer_v7.py`,
`runs/2026-12-17_qblock_steer_v7.md`. Run everything you deliver; mark anything not run as NOT RUN.
