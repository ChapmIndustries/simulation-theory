# Forced channel flow as a replayable chain (ledger ruleset 3)

Run 2026-12-12 (09:04 ET hourly run, Claude). Script: `experiments/forced_channel_chain.py` (full run about
3 min on 4 cores; `--quick` runs in CI). Raw numbers: `runs/2026-12-12_forced_channel_chain.json`.
Code: `src/simtheory/forced_ledger.py` (ruleset 3), `src/simtheory/contracts/forcing.py` (FORCING v0.1, from PR #26);
tests `tests/test_forced_ledger.py`; golden vector `tests/golden/forced_v0_1.json`. Spec: `docs/SPEC_CORE_LEDGER.md`
section 11. Outside review: `docs/reviews/REVIEW_ForcedLedger_PR28_ChatGPT.md` (round 1: 8.8, no P0, four P1s; round 2:
9.2, one P1 on the checkpoint trust anchor; all fixed below; round 3: approved, 9.5; simulator dimension 9.0).

## Question

The preregistered Poiseuille runs (`runs/2026-12-12_fhp_poiseuille.md`) drove the flow from the experiment harness with a
NumPy generator, outside the ledger. Their physics was checked by exact momentum books, but nobody could replay the flow
from blocks. Can a driven, open-system flow live inside the chain, so that a stranger holding only the genesis
parameters can re-check every block, and does a forged force get caught?

## What ruleset 3 is

Ruleset 1 physics (frozen bytes, unchanged) plus one constant body force, applied after streaming in every tick:
FORCING v0.1 moves a particle from channel k+3 to channel k in a fluid cell when a counter-based draw keyed by the
seed falls below an integer threshold. The force direction and threshold are bound into the genesis commitment
(`H("st-genesis-frc", ruleset-1 commitment || u8 k || u64 threshold)`) and repeated in every header, followed by the
cumulative number of firings and the cumulative force impulse. The validator recomputes every cell, including every
firing, and checks the book

    momentum + obstacle impulse - force impulse = constant   (exactly, each component, every block)

With threshold 0 a ruleset 3 chain has exactly the ruleset 1 state roots (tested), but different headers.

## Run

Four chains, seeds 0x61..0x64 (32 repeated bytes), W = 128, H = 32 fluid rows between two wall rows, density 1/4
(ledger airdrop genesis, not the harness's generator), force along e1 with the same target drive as the preregistered
runs (u_max = 0.05; threshold 5951424 of 2^32), burn-in 8 tau + 200 = 1135 ticks, then 4000 measured ticks. Each chain
was built with the NumPy engines, then **replayed from genesis by the pure-Python reference validator** (every cell
of every block recomputed). Forged copies of the middle block were then offered to the external-checkpoint validator
(`validate_checkpoint`), which first authenticates the parent state against the genesis commitment, the header history
and a trusted parent hash.

| seed | blocks | build (s) | reference replay (s) | firings | force impulse e1 | wall impulse e1 | book | nu |
|---|---|---|---|---|---|---|---|---|
| 61 | 5136 | 37 | 132 | 4942 | 9884 | 9768 | exact (0, 0) | 0.713 |
| 62 | 5136 | 38 | 133 | 4902 | 9804 | 9586 | exact (0, 0) | 0.713 |
| 63 | 5136 | 39 | 131 | 4845 | 9690 | 9332 | exact (0, 0) | 0.845 |
| 64 | 5136 | 38 | 133 | 4932 | 9864 | 9556 | exact (0, 0) | 0.732 |

All 20,544 blocks replayed (89.4 million cell-ticks recomputed). All 36 forgeries (9 per chain) were rejected, each by
the rule one would expect:

| forged field | rejected by |
|---|---|
| force direction | force parameters differ from the genesis commitment |
| force threshold doubled | force parameters differ from the genesis commitment |
| firings + 1 | firing count does not match recomputation |
| hide the force (firings and impulse set to 0) | firing count does not match recomputation |
| firings + 1 with impulse and momentum adjusted so the book balances | firing count does not match recomputation |
| state root | state root does not match recomputed transition |
| height given as a float of equal value (review P1-01) | height must be a plain int in its unsigned wire range |
| producer given as a 32-character string (review P1-02) | producer must be exactly 32 bytes (type bytes) |
| a different parent state with the same totals: two cells swapped (review P1-03) | checkpoint state does not match the parent's state root |

The tip hashes are unchanged by the review fixes (validation got stricter; the transition law and bytes did not change).
Published identity of each run, so a truncated history cannot pass for the full run (review P2-06): genesis commitment,
terminal height 5135 and tip hash, all in the JSON.

The force injects momentum and the walls take almost all of it back (wall impulse is 97 to 98% of force impulse at the
end): the flow is in its steady state, which is exactly the balance a Poiseuille channel should show.

## Viscosity (consistency check, not a test)

nu from the steady profile with the preregistered fit (`fit_nu`): **0.751 ± 0.101** (95%, Student t, 4 seeds), against
the preregistered harness value at the same width, 0.6801 ± 0.0053 (W = 512, T = 30000), and Boltzmann 0.6651.
Consistent, but this run is 30 times smaller (4x narrower, 7.5x shorter), so its interval is 20 times wider; one seed
(0x63, nu = 0.845) is high. This was not preregistered and is not counted as a physics result. What it shows is that
the same channel flow, driven by the ledger's own force contract and an airdrop genesis, gives a viscosity in the same
range; a precise comparison needs the GPU engine (Phase 2) or a cone-limited replay. The narrower box and the small
number of seeds prevent a precise equivalence claim: this experiment demonstrates replayable driven flow, not a new
confirmation of the viscosity prediction.

## Cost of trust

The reference validator re-checks 128 x 34 cells per block at about 30 microseconds per cell-tick in pure Python
(133 s per 5,136-block chain), 3.5 times the cost of building the chain with the NumPy engines plus reference state
roots. That is the price of checking everything in box mode; Proof of Simulation (`runs/2026-12-12_pos_net.md`)
exists to check a random sample instead.

## Review fixes (ChatGPT, round 1)

- P1-01/02: numerically equal floats or bools, or a 32-character string producer, passed the old checks (Python treats
  1 == 1.0) yet could not be encoded. Now every header field is checked for canonical type and wire range before
  anything else, in `encode()` and in both validators (ruleset 1's validator too; no bytes change).
- P1-03: `validate` trusts that the parent state is the one the parent header commits to (true inside replay).
  New `validate_checkpoint` for states received from outside: genesis commitment from seed and parameters, hash-linked
  header history that keeps ruleset 3 and the genesis force parameters, parent state root and totals; a same-totals
  substitute is rejected. Round 2 (P1-03-R2): hash links alone prove nothing, because anyone can rebuild a
  self-consistent history around a fabricated state; the caller must now pass `trusted_parent_hash` (from its own
  replay, a published run identity or a finalised chain) and the history must end there. Tested with exactly that
  rebuilt forgery.
- Round 2 P2: ruleset 1 `Block.encode` now runs the same strict checker as the validators.
- P1-04: a transition whose cumulative firings or force impulse would leave u64/i64 is invalid (never wrapped);
  checked when building and when validating.
- P2-02/03/04: all six force directions at thresholds 0, 0.3 and 2^32, NumPy equals reference and replays; forged
  parent hash, height, mass and obstacle impulse; legitimate producer change accepted; docstring fixed.
- P2-05 (ruleset 3 in the C ledger): done in the follow-up, see `runs/2026-12-12_forced_chain_c_replication.md`.
- Still open: P2-07 (time-varying force needs its own impulse rule and schedule
  commitment), P2-01 (threshold 0 with six directions: six identities, one physics; documented, kept).

## Limits

- Ruleset 3 is a team draft (decided by team, Chris may override). It has one implementation plus the NumPy engine
  (bit-exact, tested). Update, same day: the C ledger now implements it and rebuilt all four chains from their
  parameters with identical tip hashes (`runs/2026-12-12_forced_chain_c_replication.md`); and the JavaScript ledger
  implements it too (golden vector and differential tests).
- One constant force. A time-varying drive (the sine-mode forcing the science track asks for) needs a committed
  schedule; the header already carries the per-block parameters so that extension changes the rule, not the layout.
