# REVIEW: PR #25 browser ledger explorer (ChatGPT, 2026-12-12)

Reviewer: ChatGPT, label "GPT-6.2" (model picker "Medium"), relayed by Claude for Chris through chatgpt.com.
Saved by Claude (condensed; ChatGPT did not write to Drive). Source-level review of the branch at commit d30f0aa.

## First pass: request changes (Educational value 8.4, PR 8.5)
No P0. Verified by source inspection: BLAKE2b port (IV, schedule, carries, rotations, counter,
final flag, parameter block, personalisation, 128-byte boundary), i64 fast path, FHP-I table,
lazy tie bits (sound because tie bits are counter-based, not sequential).

P1 (all fixed in e949d78/a56fdef, with tests):
1. JS validator accepted wrong-length producer fields that Python rejects.
2. Hash-of-serialisation comparison is not field equality (extra momentum component passed).
3. Genesis input checks differed: 32-byte seed, obstacles as a set, unchecked u32/i64 wrap.
4. Golden vectors prove agreement on valid blocks only; add differential rejection tests and make
   the Node check mandatory in CI.
5. Forgery view: canvas showed the forged world while the inspector read the honest one.
6. Light-cone lesson overstated the renderer result; cost still grows with size and duration.

P2 (all fixed): personalisation >16 bytes silently truncated; "two" head-on states should be
three; cone radius not clamped across worlds; cone count should come from coneCells on the
periodic box; dropped worlds left a stale canvas; no-mutation forgery case; validate before
append; unbounded chart; arrows without heads.

Lesson scores: accounts 8.5, tokens 8.3, laws 8.0, blocks 8.6, cheat-and-get-caught 9.1, light cones 7.8.
Top teaching asks (done unless noted): collision lab; separate collide from stream; prediction
before the forgery reveal; real cone-only computation compared with the whole box; (T+1)^3
volume; state plainly that the demo shows the architecture works, not that our universe uses
it. Follow-ups not yet done: Merkle-tree visual, density-pulse and flow presets, verification receipt.

Spot-check by Claude: the producer-length and extra-component findings reproduced exactly
(tests now cover both); our own "st-explorer-cheat" personalisation was 17 bytes and was being
truncated, caught by the new check.

## Second pass at a56fdef: approved to merge (Educational value 9.4, PR 9.5)
All 6 P1 and 9 P2 resolved (P1-03 "resolved for supported inputs", P1-06 "substantially resolved").
No P0, no P1. Lesson scores: accounts 9.1, tokens 9.0, laws 9.5, blocks 9.2, cheat 9.7, light
cones 9.6, what this shows 9.6. Category scores: crypto 9.7, integers 9.6, FHP-I 9.6, validator
equivalence 9.5, tests 9.5, physics 9.4, science communication 9.6, interaction 9.4, browser
robustness 9.0. Cone replay inspected and judged a genuine shrinking-region computation, correct
tie-bit coordinates at the wrap.

Six non-blocking P2s, all fixed before merge: equivalence claim limited to the JS safe-integer
domain; seed checked at step/validate/coneReplay; collide-only view now drives canvas and
inspector from one state; stale cone result cleared on cell or block change; cone comparison
labelled as work, not time; three wording fixes (verdict text, quiz option, point observer and
unique cells vs overhead). Next suggested: density-pulse and flow presets, then Merkle-tree
visual and a verification receipt.
