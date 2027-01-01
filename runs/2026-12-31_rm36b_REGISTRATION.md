# RM-36b | screen oxygen transfer from an O–O arm

IB • 31 December 2026 • physics base 0f5706e, brief archive 9570f3b.
Local freeze before implementing or trying law 24 or drawing any fresh
box. Diagnostic registrations and law-23 results are known. At 2000 K
CO + O2 yielded 17/1024 and CO + HO2 yielded 15/512 separated products.
Both lower Wilson bounds exceed 3× literature. CO + O had 160/1024
instantaneous contacts but zero continuous 200 fs successes. CO + OH
had no separated product. Do not use the latter nulls to infer good
rates or impose a fitted atomic spin probability.

## One new law

SCREENED_OXIDATION (24), 0x434D0017, st-chem-v23. Extend mixed.py.
Keep law 23 unchanged. Add only the following scalar and its derivatives
on distinct O(i)–C(c)···O(j)–O(k) paths, once per directed path,
inside the existing 2.52 Å neighbor graph. No switching on a census.
With r = r_cj, s = r_ci and t = r_jk, add

    H [1 − (4r − 9)^2]^3 W(s) W(t)   for 2 < r < 2.5 Å, else 0.

H = 2.068 eV to nearest Q40, the 24000 K slope scale of the evaluated
CO + O2 rate, rounded to meV. W is 1 below 1.5 Å, 0 at 2 Å and above,
with law 21's falling quintic in between. First evaluate law 21's
barrier(r−0.5, s, H), then multiply value and first two slopes by W(t),
and the original value by W'(t) for the third slope. Project each term
as in mixed._pulse. No new state. The barrier is outside the 2 Å
carbon attraction to avoid confounding its height with that well.
This is a single experimental O–O screen. It may overblock HO2 or
double count competing paths. It does not implement nonadiabatic
crossings. Isolated CO + O and CO + OH lack a third oxygen and must
be unchanged in dynamics. No parameter sweeps or retries by outcome.

## Test

* Same 18 Å, 226-atom, 2000 K box, ordered inventories, placement
  algorithm, marks, clock, sampling, exact ledgers, drift, RK4
  reference (including retention) and sensitivities as
  2026-12-31_rm36_REGISTRATION.md, SHA-256
  1673efefd3cad27ba179be4000a3701b400073f725f555a6c23a47d932258613.
  Use 362231 for grid and axes, 362232 for Andersen contact and
  362233 + ID for the N marks. Run one law-24 primary, byte replay
  in a fresh process, and a matched law-23 control for diagnosis.
  Require identical paired initial x, p and J after the bath.
* Audit the immutable species vector each eight-phase block,
  H/O/N/C = 67/103/32/24, momentum and recoil exact, gas + bath
  + signed work account exact, peak absolute drift <= 0.1 eV.
  Native-free law is authoritative. Check native differential blocks,
  forces, potential and bonds at bath boundaries, and replay hashes
  (audit, census, metadata, graph, starts). Require RK4 refinement
  difference <= 1e-6 over all scored times and reference species.
* Score all twelve original species/time cells at ticks 262144,
  524288, 786432. Add CO2 and OH at 32768, 65536, 131072, 196608.
  Use the identical inclusive rule throughout, half to double for
  expectation >=10, otherwise equal-tail Poisson quantiles .025
  and .975. Do not add rates to the primary reference.
* Report forward N + O2 candidates even at zero. Require separated
  N and O2 with fixed IDs for >=5 fs in the prior 50 fs then
  isolated NO and the free partner O, no outside links intervening.
  Count once per entrance. Show model exposure, with no statistical
  claim from one box. This is the reporting option for the N gate.
* PASS requires all 20 cells, ledger and numerical gates and the N
  report. Completed count or physical miss is FAIL. Incomplete,
  nonreplaying or unverified runs are INCONCLUSIVE. Predict a lower
  final CO2 count than matched law 23, with at least one count miss
  still possible from free oxygen and bath stabilization.
* Repeat all four incident ensembles of the QCT registration using
  common draws. Predict fewer O2 and HO2 exits, identical O and OH
  outcomes except roots. Nulls cannot resolve literature-scale
  kinetics. These comparisons are diagnostic, with no vote on the
  box gates. Export the 4096-phase explorer grid. Use trace labels as
  in the original diagnostic. No raw trajectory archive in the repo.
* Overall cap 14400 CPU s inclusive of earlier work (about 3930 s).
  Limit each box to 2100 CPU s, paired collision sweep to 3000 s,
  retain the balance for validation and handoff. No seed selection.
