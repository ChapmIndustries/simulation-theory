# Run note: steering experiment v7 retry, 2026-12-17

## What was measured

A determined adversary tried nine ways to make the chain-5 basis at heights 1, 2 and 3 equal a fixed target (state 3) more often than an honest chain. Every candidate was submitted through the byte path. After candidates were accepted or rejected, the *same chain object* the attacker submitted to was advanced (with an honest REVEAL carrying the forced successor if no admissible cheat remained) up to height 3. Bases were taken from that chain's history. Both chains were asserted to have reached height 3 before any disagreement was counted.

Two paths were run separately:

- unregistered: `Chain5.append`
- registered: `open_registered_chain(...).append`

500 trials per attack. Same pulses for the honest and attacked chains of each trial (paired).

## Result

For every attack and every height, b = 0 and c = 0 (no paired disagreements). The one-sided 95 % exact upper bound on (b - c)/n is therefore 0.0.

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

b is the number of trials in which the attacked chain hits the target at a given height and the honest chain does not; c is the reverse. The quantity of interest is (b - c)/n.

When b + c = 0 there are no discordant pairs, so the gain is exactly zero and the upper bound is 0.0.

(The formula used is the McNemar-type conversion: let d = b + c. Conditional on a discordant pair the type is Bernoulli(1/2) under the null. An upper bound p̂ on the probability that a discordant pair is of type b is obtained; the bound on the difference is then (2p̂ - 1) · (d/n). With d = 0 the bound collapses to 0.)

## Console output (excerpt)

