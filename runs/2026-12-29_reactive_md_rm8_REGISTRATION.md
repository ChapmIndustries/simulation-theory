# RM-8 | Local substeps for ReactiveMD v0.6

RB · 2026-12-29 · base d17d6736d990cbc0e51366a867e35a068f46c80a.
Local prospective registration. Hash these LF bytes before any new execution.
The existing RM-4 measurements are known. The mixture under this rule is new.

## Forecast and scope

I predict a joint PASS on all of the following gates. The speed forecast
concerns the delivered implementation against the repository v0.4 fast
path. It includes an optional native exact-integer backend. The speed
attributable to changing clocks alone is an open question.

* Use the v0.4 staggered frame, time, potential, impulses and audit.
  At the block start set s=Q/8. Both endpoints of any pair at distance
  <= its species cutoff + one coordinate unit + 2s take eight steps.
  So does an atom whose extrapolated free displacement 8D exceeds s
  in Euclidean norm, D=nearest_even(R/(128M)) componentwise.
  All others take one exact free flight of 8D. Do not pass a maximum
  along a graph. Check the safety certificate through snapshot eight.
  On exceeding s use actual local geometry to check omitted contacts.
  Any such contact inside or on the species stencil rejects the block.
  No change of counts after scheduling. No softened force.
* G1. Use chem_resolution.genesis(case, 8) for H0, H5, H11 and water,
  each for 65,536 complete blocks. M384 is mixture_shell.genesis()
  (seed 281228, 24 Å periodic box, 128 H2 and 64 O2, no bath), lifted
  by Subcycle.start at eight, for 16,384 complete blocks. No tuning,
  alternate seeds, omitted trajectories or truncation after seeing data.
  Use v0.4 State.genesis with fixed absolute band 1/10 eV for each
  hot case including M384, 1/100000 eV for the single perturbed water.
  Admit every block, including every interior energy and final endpoint.
  Require all v0.4 increment identities, rounding bounds and conservation
  checks. Each posting must carry the recomputable schedule.
* G2. For every case require exact agreement with both the Python rule
  and v0.4 over the first 16 blocks (physical states, nine numerators,
  eight bounds, also schedules between adaptive paths), and undo those
  blocks exactly. Match all four historical RM-4 SHA-256 digests of
  concatenated raw v0.4 child roots. On M384 require both counts to
  occur. Test mixed and all-eight equivalence, remote independence and
  rejection of forged postings. Timing replays must agree on all physical
  receipts and reproduce their original segment endpoints.
* G3. Compute unscaled whole-system cross-energy span and signed last
  eighth mean minus first eighth mean. Use both the block-start grid
  and the eight starts per block, excluding only the final endpoint on
  each grid. Use exact integer comparisons. H0, H5, H11 and M384 must
  each satisfy span <= 0.100 eV AND absolute shift <= 0.010 eV on both
  grids. The single water requires <= 0.000010 and <= 0.000001 eV.
  No per-atom division. Do not use the looser RM-H2O limits.
* G4. In the M384 process after its trajectory, replay 32 contiguous
  blocks starting at each multiple of 2048 from 0 through 14336. Same
  saved starts and warmed tables, sequential, single-threaded. Compare
  unmodified reactive_md_v04.audit_block(fast=True) with v0.6 audit_block
  using compiled integer acceleration. Time the full admission calls
  and appending their receipts via perf_counter_ns. Exclude setup,
  subsequent hashing for reports and comparison. Alternate order, v0.4
  first in even-numbered segments starting with segment zero. Include
  every segment. Require sum(t04) >= 3 sum(t06). This samples the run,
  it does not time the full historical experiment. Avoid concurrent
  experiment workers during timing. Also replay the same segments with
  the v0.6 backend and all clocks forced to eight as an off-ledger
  diagnostic. Require physical equality. No speed threshold on this
  diagnostic. Report both ratios even if the speed prediction fails.
* G5. Require focused pytest, at least 12 independent behavioural mutants
  killed, ruff and mypy on new Python sources. If a gate fails, report
  it. Disclose implementation repairs and distinguish any later rerun
  from a first outcome. Preserve raw measurements.

Wall times, elapsed CPU, occupancy, extrema, per-window timings and
root digests are diagnostics unless explicitly gated above. This tests
a numerical rule and implementation on specified fixtures. No claim
about chemical yields, validator consensus deployment or universal
collision resolution follows from a pass.
