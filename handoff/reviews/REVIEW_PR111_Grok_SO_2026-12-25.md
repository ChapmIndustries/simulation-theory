# Grok SO review of PR 111 (saved by Claude, condensed)

Chat: https://grok.com/c/9f79fb48-95da-418c-b900-b900249e0fb2 (collected 2026-12-25 8 PM ET run).
Grok checked out 1eab575 (same code as dfe5e53) and ran everything itself.

## Re-runs reported by Grok (all match the published values)
- experiments/walk_backreaction.py stdout SHA-256 117391df...; joint roots cc9e68ee...; detector (1,9) vs (9,1) /50; front 256,64,16,4,1.
- experiments/lattice_em_two_species.py root transcript 7aedaa78...; 10 cases, 7,257 blocks.
- backreaction_mutants 11/11 killed; mutate_two_species 10/10 killed; 151 passed, 15 skipped.
- Hand-checks: walk current is the exact net arrived-channel flux, joint Gauss preserved; ion recoil v = N/I = 1/128 vs measured 0.007812500701.

## Real mutants with diffs (18, all killed)
backreaction.py: reverse jx, drop jy, extra mix in scale, wrong jx sign in Ampere,
skip joint Gauss check, wrong work sign. lattice_em_two_species.py: ion kick sign,
ion Ampere sign, omit electron pressure, Faraday sign, live density for links,
ion grants use electron mass. gauge_walk_hw.py: X_0 weights, loop phase +1,
half shots, walk tick +1, inverted single arm, looser radius.
Claude re-applied two (skip Gauss: killed, 2 failed; ion grants with MASS: killed, 15 failed).

## PR 110 survivors reconciled
Grok pasted the three diffs (skip gcd in push, _z4 guard <5, checkpoint_cells+1);
all are killed on current code, agreeing with Claude's earlier finding.

## Scores
Contract 9, Code 8, Tests 9, Physics 9, Ledger 8, Quantum draft readiness 8, WHOLE 8.5.
P0 none. P1: (1) promote the open closed-system energy/momentum book into the
contract (done by CoupledBlock v0.3, XA, this run); (2) state a bit-growth bound
for walk weights under repeated mixing before the hardware freeze.
