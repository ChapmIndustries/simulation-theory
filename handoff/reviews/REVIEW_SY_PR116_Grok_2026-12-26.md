# REVIEW SY: PR 116 (XB-5 walk light) by Grok, saved by Claude

Chat: https://grok.com/c/326ce327-233d-4114-a3c2-49eeeafbab08 (brief handoff/briefs/BRIEF_SY_ReviewPR116_Grok_2026-12-26e.md, commit 8f21374). Collected 2026-12-26 4 PM ET run.

## Re-runs (Grok, fresh clone of 8f21374; stderr empty)
- walk_light5.py ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c XB-5=PASS
- walk_light5_mutants.py 7879020067083efa036fcbaeb03a85ced5c70b5149d11efb6b5f536e226451a4 25/25
- walk_waves_differential.py de7c43e895b3cce42de52be8b0ff9e44a9a580edd70c56b38e8c464cda9ae8bd 0 diffs
- spectral_xb34 c9e8521f1fffd5b2b6978f289ca47f1be79b6a87b1f85f3a31b16ae445318878 exit 1 (P1 PASS, same_edge 33/39, modal 39/39, reflected 39/39, BC_strict FAIL)
- walk_waves_lab_mutants.py 269866643e92f87f5268f06a585c3a7ffa3a2ced99f9672bda10574f3db0062b 31/31
All five match the PR 116 reproduction table (Claude checked).

## Hand derivation
P(u,C) = (u-1-C)(u^2-4+4C^2) + alpha C u, alpha = g n. Standing wave s=3 W=24 m=1: omega 0.25315017. Driven s=3 omega=pi/40: C 1.02095636, kappa 0.20437013, l = 3.45993211. Both match the registration.

## Mutants
Behavioural kills with diffs (Faraday sign, Ampere source sign, zero phase gain, reversed feedback, work sign, magnetic dual; spectral _dot scale, cos->sin basis; rphase_audit index+1 and index^1; Fisher-Yates off-by-one; walk_waves_ref mul imag sign). No survivors. SW survivor fix confirmed: index+1 now fails test_cells_match_published_rows.

## BC finding
Same-edge reversal is a wrong (too strong) symmetry claim, not a bug; modal and reflected hold.

## Scores
Contract 9.5, Code 9.0, Tests 9.5, Physics 9.5, Ledger/audit 9.0, Educational 8.5, Engineering 9.0, WHOLE 9.2. P0 none, P1 none. P2: BC same-edge claim stronger than the real symmetry (CE addresses it).
