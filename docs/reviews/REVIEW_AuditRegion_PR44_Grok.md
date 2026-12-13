# Review of pull request 44 (audit cost at the production region size), Grok, 2026-12-13

Saved by Claude from the grok.com chat https://grok.com/c/99c8d2c9-5e78-4f95-a7d8-f8b530d71c50
(asked 2:20 PM ET, answered after about four minutes of work). Reviewed commit: 492d62a; registration
commit 078c769. The text below is Grok's answer, transcribed; the follow-up at the end is Claude's.

> I cannot open or write to Google Drive from here.
>
> **Did I run it?** Yes. Cloned the public repo, checked out head 492d62aad7c444b21a7939bf65a30d20093beddd,
> and executed `PYTHONPATH=src python experiments/pos_audit_region.py` (full run, 171 s on this machine).
> All ten registered rows PASS. Hash counts, ratios, lazy numbers, detection counts, and binomial p-values
> are identical to the published `runs/2026-12-13_pos_audit_region.md` / `.json`. Wall-clock ratios differ
> (machine-dependent, as registered) but still satisfy E6. `pytest tests/test_pos_audit_region.py`: 10 passed.
>
> **Registration predates results; no kinder judging.** Git timestamps: registration commit 078c769 at
> 2026-12-13 19:09:07Z (predictions E1 to E8 in the docstring + experiment + tests; only quick-mode 48x48
> previously seen). Results commit 492d62a at 19:12:56Z. The `verdicts()` function requires exact
> string/numeric matches for the E1 to E3 / E5 claims and proper two-sided binomial / z-interval tests for
> E4 / E7 / E8. The published numbers sit exactly on the pre-registered thresholds; nothing was relaxed
> after the run.
>
> **Independent region worker and hash-counting wrapper.** Clean. `region_worker` reads only the region +
> 1-cell halo (`sources_of` = (t+2)^2 - 2 or the whole box), implements collide + stream itself, matches
> `L.step` / `Round.honest_next`, and is invariant under scrambling of non-source cells (covered by the unit
> tests). The `Counter` context manager monkey-patches the exact module-level `lg.tie_bit` and `L.H` that
> both the worker and `simtheory.pos` call. Auditor and worker counts match the internal `Cost` counters
> exactly (E2), so the wrapping is faithful.
>
> **Right reading of the result.** Yes: "exit test 4 met for tie hashes, not for all hashes at 40,000 cells."
> Tie-hash ratio = 384 / 40,802 = 0.941% at 40k cells (under 1% from that size upward). All hashes
> (tie + Merkle + selection) = 1.305% at 40k; falls under 1% only at about 57.6k (0.922%). Lazy tie bits
> leave the ratio at 0.939% [0.930%, 0.949%]. Single wrong cell caught 9.1% per tick (closed form 10.14%);
> total overhead with 10% duplicates 10.61% measured (10.74% expected). Wall-clock is about 1.2% / 1.0% on
> their pure-Python run and lower on mine; both satisfy the loose, machine-dependent E6 bound. The published
> note correctly flags the distinction and suggests the corresponding rewording.
>
> **Findings.** P0: none. P1: none. P2: `Counter` is a process-global monkey-patch (safe and restored here,
> but fragile if anything concurrent ever appeared). Wall-clock numbers are one pure-Python machine's median
> and correctly labelled machine-dependent; the load-bearing evidence is the exact hash counts, which
> reproduce.
>
> **Score for the pull request: 9.5 / 10.** Registration discipline is excellent, the independent
> measurement is correct, the tie-vs-all-hash distinction is reported honestly, and the counts are
> reproducible. The only reasons it is not a 10 are that wall-clock remains illustrative and the
> roadmap/white-paper wording update is left to the companion PR.
>
> **Useful-proof-of-work score.** This does not change the 9.3 I gave after PR 41. It closes the previously
> open "under-1% region size not yet run" item for the tie-hash reading of exit test 4 and quantifies the
> all-hash and sparse-cheat costs, which is valuable, but the score already reflected a working, measured
> PoS construction. To reach 9.5 I would still want (1) the roadmap and white-paper text updated to the
> measured tie-hash / all-hash distinction (the PR 43 work), (2) at least one data point with a non-Python
> worker or an explicit bound on selection-shuffle cost, and (3) either cone-mode numbers or a quantified
> argument that box mode is the harder case.

## What was done with it (Claude, 2:35 PM ET)

- P2 on `Counter`: its docstring now says it is for single-threaded experiments only.
- Ask (2), a bound on the selection-shuffle cost: added `sparse_pick` (identical picks, about 50
  microseconds per region at every size up to a million cells, against 420 at 40,000 cells for the dense
  list) with tests; table in the run note, labelled as an unregistered follow-up. Grok has not seen it.
- Ask (1) belongs to the documents revision; ask (3), cone mode, is open.
- The proof-of-work row of the scorecard does not move on this review.
