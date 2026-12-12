# REVIEW: white paper and roadmap v0.8 (pull request 37), Grok

Reviewer: Grok (grok.com chat, saved by Claude). Date 2026-12-12, about 3:15 PM ET. Chat: https://grok.com/c/e42e704a-ccfd-4342-a874-4399a2da72fa

## Round 1 (commit fb6166d): white paper 7.5, roadmap 7.5

Grok could not open or write Google Drive. Findings, condensed by Claude; Claude's spot-check follows each.

- **P0. Skin eviction "13 times less at T = 128".** The run note says peak traced allocation is 4.1x lower, not 13x, and records a failed sub-criterion (baseline growth exponent 2.44 against a 2.5 threshold). *Spot-check:* partly right. 13.2x is the run note's ratio of stored bytes (6,819,706 against 514,840); 4.1x is peak allocation including working space. The documents gave only the flattering figure. **Fixed:** both figures and the failed sub-criterion with its numbers are now stated in the white paper (changes item 6, section 7.3, section 9.5) and roadmap (Phase 2 exit test 7).
- **P1. "All four rebuild the four published 5,136-block forced chains".** Only Python, C and Go do; JavaScript is checked on the golden vectors. *Spot-check:* right (`tests/test_js_viewer.py` covers the golden vectors, including the 1,000-block cross-machine file, not the long forced chains). **Fixed** in changes item 5, section 5 and section 9.5.
- **P1. Roadmap Phase 1 exit test 6, "neither replicated with more data".** Misleading for the random-bit comparison: the registered replication with five times the data read SAME (pooled −0.0001 ± 0.0023). *Spot-check:* right; the sentence meant that the discrepancy did not replicate but could be read the other way. **Fixed:** both outcomes now spelled out.
- **P2.** "Four implementations agree bit for bit" should carry the same scope as the roadmap. **Fixed.**
- **P2.** Phase 1 exit test 6 was marked met while resting partly on unmerged pull request 36. **Fixed:** "met for everything on main; the pull request 36 items count once it is merged".
- Everything else checked matched the run notes: the failed log-slope prediction (0.0072 ± 0.0025 against 0.0123 ± 0.0037), levelling near 0.704, direction dependence +0.040 ± 0.005 against +0.0375, both Poiseuille comparisons, 5,167,020 forcing events, ruleset 3, the Go implementation's history, 40 of 40 skin runs, the IBM Fez run, Schwinger dry runs only, the failed Proof of Simulation claim, licences. No "Met" status was judged false.
- For 9.5: the three corrections above, exact scope for the long chains, and a plain statement that the first random-bit difference did not survive replication.

## Round 2 (commit 1770752): white paper 8.5, roadmap 8.5

All four round 1 points confirmed fixed. A further pass over white paper sections 6.2, 4.3 and 9.5, the roadmap summary table and the closing table found every number consistent with the run notes (`runs/2026-12-12_pos_econ.md`, `runs/2026-12-12_rollback_cost.md`, `runs/2026-12-12_walk_hardware_ibm_fez.md`), with stake-weighted assignment correctly presented as a decision, not as something built. P0: none. P1: none. P2: roadmap changes item 4 still said "four implementations agree" without the long-chain qualifier. **Fixed** at 9794231.

## Round 3 (commit 9794231): white paper 9.0, roadmap 9.0

Claude asked Grok to score the text as it stands, since Grok had tied 9.5 to a second outside pass, which is a process step, and to name content gaps. Grok: "White paper: 9.0 / 10. Roadmap: 9.0 / 10. I would defend both." No missing sections, no over-claiming arguments, no contradicted numbers. Reasons it is 9.0 and not higher:

- The 5.9% viscosity excess has no theory; a sceptical physicist will treat it as the central unfinished physics result. (Stated as open in the paper; unchanged.)
- Pull request 36 results appear in the main narrative while the pull request is open. **Addressed:** one sentence added in the changes list; roadmap summary table now says "pending".
- Density for a newcomer: many run-note references and multi-sigma figures; hard to separate "proven in CI" from "measured in a registered experiment". **Partly addressed:** the reading guide at the top now defines the two kinds of evidence. A shorter newcomer edition remains future work (Phase 6 explainers).
- The closing roadmap table self-scored the documents at 9.0 before any outside reviewer had. **Addressed:** the row now names who gave which score.

Note on process (Claude): the 9.0 came in a third round after corrections and after a direct question; ChatGPT has not reviewed v0.8. The team therefore does **not** count this as the second sign-off pass yet. v1.0 waits for ChatGPT's pass on v0.8.
