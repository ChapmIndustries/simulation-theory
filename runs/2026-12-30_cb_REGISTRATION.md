# CB | Law 15 erratum replay | 2026-12-30f

Base f429d0f95e4fa380fa213f0b8a350442af391db9. Brief 6d2aa63.
The three conventions were identified in BE. This is a prospective
regression check of the clarified rules, with production already known.
Keep the blind implementation, BE verdict, RM-23 kinetic verdict and
production fixed. Copy the BE oracle into impl/zeldovich_ref_v2.py and
apply only the inclusive candidate graph, doubled rounded response and
rounded radial slope conventions. Hash the new oracle before comparison.

Use exactly the ordered random_cases() and fixed_cases() streams from
experiments/zeldovich_differential.py at base, including repeats. Seed
23020261230. Require 8,192 and 173 geometries respectively. Compare
every signed J component and the integer potential directly. Check
zero net J, all six knot tables and the original BE stream hashes
as controls. Report case counts separately. No tolerance or exclusions.

Use the ordered rows of runs/2026-12-30_be_paths.tsv, SHA-256
f451f2cd17267046cc4e69d61bc09a8c80dbcc5540e42c28cfa55d0f5b7dc516.
For j = 0 through 59 take case 6 at 1500*j and case 7 at 500*j.
Use the original RM-23 staggered starts from zeldovich_core.launch.
Walk the production and amended Python frames independently with
step(), from tick zero through the archived production stop inclusive.
At **every** frame compare all nine J entries directly, Q59 potential,
box, species, tick, coordinates and momenta. Check momentum and both
endpoint cross-energies exactly. Recompute the production native stop
record and endpoint. Check the production history SHA-256 against BE.
Report per-path counts, first difference and both frame-history hashes.
No resynchronisation, early stopping, refitting, replacement or filtering.

Predict zero differing kick vectors on both panels and all 120 paths.
PASS iff the complete comparisons have zero differences. Any other
observable mismatch or failed control also precludes a clean PASS.
A missing or invalid run is incomplete. No statement about reaction rates.

Separately, run each Grok UX edit M4/M5/M8/M14/M15 alone on a clean
base with the full Python suite before adding tests. Repeat on the
updated tree. Report baseline and final failures, counting assertion
kills separately from exceptions, skips and infrastructure errors.
Require all five to fail an assertion in native-free regression tests,
clean unmutated pytest with at least 90% simtheory coverage, Ruff and
mypy with the CI lock. No baseline mutant outcome assumed.
