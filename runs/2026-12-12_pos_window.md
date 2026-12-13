# A claim window on the tick clock: reserves, late claims, withdrawal

Registered 2026-12-12 at 8:32 PM ET (commit f1fe72c) before its first run, with no dry run. Predictions and pass
rule: docstring of `experiments/pos_window.py`. Code: `WindowedCourt` in `src/simtheory/pos_wire.py`. Follows
`runs/2026-12-12_pos_procs.md` (same pull request).

**What was asked.** Grok's review of PR 41, third point of what a 9.5 still needs: "a real tick-clock claim
window and bond withdrawal during the window (still modelled as release before or after)". The run notes of
PR 40 and PR 41 listed the same as not modelled.

**What was built.** A court whose assignments stay open for W ticks after their own tick, refuses claims after
that, and lets a source withdraw only the part of its bond that no open assignment reserves. The run uses
consecutive real ticks of one chain (each with its own parent layer and job) and one court for the whole run;
source and worker are separate processes as before.

**Result in one line.** All four rows passed on the first run (248 ticks); a repeat gave the same output. The
tables are the repeat's.


## Q1. Serving every tick with a window of 4 ticks (reserve 26000 per job, 40 ticks)

| case | source bond | ticks assigned | ticks refused | honest roots, paid | worker profit on served ticks | |
|---|---|---|---|---|---|---|
| (a) | 130000 | 40/40 | none | 40 | +980 to +1004; ticks that differ from 6000 - 3200 - c_t: 0 | pass |
| (b) | 104000 | 32/40 | [4, 9, 14, 19, 24, 29, 34, 39] | 32 | +980 to +1001; ticks that differ from 6000 - 3200 - c_t: 0 | pass |

## Q2. Claims filed d ticks after the lie (window 4; 168 ticks, 21 lies, worker killed each time)

| d | claims | accepted | verdicts | repaid each | source's books each |
|---|---|---|---|---|---|
| 0 | 3 | 3 | ['lie'] | [20000] | [-26000] |
| 1 | 3 | 3 | ['lie'] | [20000] | [-26000] |
| 2 | 3 | 3 | ['lie'] | [20000] | [-26000] |
| 3 | 3 | 3 | ['lie'] | [20000] | [-26000] |
| 4 | 3 | 3 | ['lie'] | [20000] | [-26000] |
| 5 | 3 | 0 | ['no-open-assignment'] | [0] | [0] |
| 6 | 3 | 0 | ['no-open-assignment'] | [0] | [0] |

- Receipts recovered by a new process 21 of 21; dead worker slashed for the missed commitment 21 of 21; honest ticks with the honest root and paid 147 of 147; worker profit on them +978 to +1002, ticks that differ from 6000 - 3200 - c_t: 0. pass.

## Q3. The lying source asks for its whole bond back straight after each lie

- Received at tick 0: 174000 (predicted 174000); at the other 20 lie ticks: [70000] (predicted 70000 each).
- Bond left equals the amount reserved after every withdrawal: True. Claims with d <= 4 still paid: 15 of 15. pass.

All rows passed: **True**. Runtime 12 s.

## Reading it (Claude, 2026-12-12, 8:34 PM ET)

1. **Collateral scales with the window (Q1).** A source that serves one job per tick with a reserve r and a
   window of W ticks needs (W + 1) r bonded. With one reserve less it is refused every fifth tick, exactly as
   counted. This is the "collateral" term of PR 41's economics with the factor made concrete: the carrying cost
   per job is interest x r x (W + 1).
2. **The window is a hard edge (Q2).** Claims filed 0 to 4 ticks after the lie were paid 15 of 15 times; filed
   5 or 6 ticks after, 0 of 6, and the liar lost nothing. A worker that can be offline for longer than the
   window is not protected. Choosing W is a trade between that and the source's capital in point 1.
3. **A liar cannot pull its reserve out in time (Q3).** Asking for the whole bond straight after each lie
   returned exactly the unreserved part (174,000 at the first tick, 70,000 at the other twenty) and left the
   bond equal to the reserves to the credit; every claim inside the window was still paid in full.
4. **A correction to PR 41's cost figure.** "The reference worker's work is 1804 + h" holds for the single layer
   the earlier benches replay. Over consecutive layers it varies by a few tens of credits (profit +978 to
   +1,004 here) because lazy tie bits depend on the state. This was noticed while writing the registration, so
   the prediction was stated as "equal to the in-process worker's work on the same layer", and that held on
   all 219 honest ticks.

## Limits

- Ticks are the unit of the window; nothing ties a tick to real time here. One job per tick, one source, one
  machine. The source's top-up to its bond target each tick is done by the script.
- An unserved tick (Q1b) is simply skipped; reassigning the job to another source is not modelled.
- The three per-delay claims are the same event repeated on different layers, so "15 of 15" is a check of the
  rule, not a statistical estimate.
