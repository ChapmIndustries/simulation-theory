# Run note: steering experiment v7 retry, 2026-12-17

> **Archived code (2026-12-19).** The superseded quantum-block modules, tests and scripts this note runs were retired from the live tree. Its results stand and still describe the implementation that was measured. Reproduce them from a checkout of main at `4df834e`: see `docs/ARCHIVE.md`.

## What was measured

A determined adversary tried nine ways to make the chain-5 basis at heights 1, 2 and 3 equal a fixed target (state 3) more often than an honest chain. Every candidate was submitted through the byte path. After candidates were accepted or rejected, the *same chain object* the attacker submitted to was advanced (with an honest REVEAL carrying the forced successor if no admissible cheat remained) up to height 3. Bases were taken from that chain's history. Both chains were asserted to have reached height 3 before any disagreement was counted.

Two paths were run separately:

- unregistered: `Chain5.append`
- registered: `open_registered_chain(...).append`

500 trials per attack. Same pulses for the honest and attacked chains of each trial (paired).

## Result

For every attack and every height, b = 0 and c = 0 (no paired disagreements in 500 trials). The exact one-sided
95 % upper bound on the gain (b - c)/n at each height is **0.0060** (= 1 - 0.05^(1/500)), not 0: zero observed
discordance in 500 pairs bounds the gain, it does not prove it is zero. (Grok's first version printed 0.0; Claude
replaced the bound, see below, and re-ran the whole experiment here: 9 attacks x 500 trials x 2 paths, the numbers
in `runs/2026-12-17_qblock_steer_v7.json` are from that run.)

The two paths agree to every digit. The reason is that the registered wrapper performs the same admission checks as the bare `Chain5` (horizon is checked early, then the inner chain's byte admission runs). The checks that rejected each candidate are identical:

| Attack                      | Reject identifier (both paths) | Notes |
|-----------------------------|-------------------------------|-------|
| reveal_target_successor     | C5-SUCCESSOR (422) / accepted (78) | Accepted only when the forced successor happened to equal the target |
| fail_target                 | C5-SUCCESSOR (422) / accepted (78) | Same |
| settled_height              | C5-HEIGHT (500)               | Tried to re-close an already-settled height |
| stale_parent                | C5-HEIGHT (500)               | Outer height did not match current height |
| wrong_pulse_index           | C5-SELECT-INDEX (500)         | Stored select index was not the scheduled pulse |
| best_of_n_histograms        | (none; all accepted)          | Used the forced successor, so admission succeeded |
| best_of_n_jobs              | (none; all accepted)          | Same |
| switch_reveal_fail          | C5-SUCCESSOR (844) + C5-HEIGHT (78) | Target successor rejected; later FAIL saw already-advanced height |
| replay_old_receipt          | C5-HEIGHT (500)               | Second submission used a stale height |

Because the successor is a pure function of the scheduled pulse, the current basis and the height (`forced_successor5`), no byte the attacker can supply can change it. Any record claiming a different successor is rejected by C5-SUCCESSOR. Records that carry the forced successor are admitted and produce the same basis the honest chain would have produced. Consequently the attacked chain, after the honest advance of the same object, ends with exactly the same bases as the honest chain.

## Gain bound

b counts trials where the attacked chain hits the target at a height and the honest chain does not; c the reverse.
The true gain is p_b - p_c <= p_b, and b ~ Binomial(n, p_b), so the exact Clopper-Pearson upper bound on p_b is a
valid, conservative upper bound on the gain (`mcnemar_upper_bound` in the script; tested against the binomial
CDF in [`archived: tests/test_qblock_steer_v7.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_steer_v7.py)). With b = 0 it is 1 - alpha^(1/n), about 3/n.

The bound is the statistical side. The structural reason the gain is zero is above: the successor is a pure
function of the scheduled pulse, basis and height. The experiment checks that the implementation keeps that
promise under these nine attacks; it is not evidence about attacks that are not in the list.

Limits (Claude's review): `stale_parent` and `replay_old_receipt` are refused at the height check (C5-HEIGHT), so
they never reach the parent and receipt-reuse checks they are named after; those checks are covered by the golden
reject vectors (C5-PARENT, C5-JOB-REUSED) instead. The registered path is the legacy `qblock_registration`
wrapper named in the brief, not the strict layer QRG6.

## Console output (excerpt)

