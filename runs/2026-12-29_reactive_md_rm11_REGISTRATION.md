# RM-11 | Direct 0 K oxygen refit and one paired Ignited test

TA · 2026-12-29 · ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db
Local SHA-256 commitment before any calculation on the model, including
preparation, cuts, paths, tests or new minimizations. No external witness.
The base RM-10 results are known. No pilots, refitting to outcomes,
changing the census, excluding frames or extending trajectories on failure.
Disclose implementation repairs and retain failed commands. Budget 9000
process CPU seconds across all work. A missing result cannot pass.

## Model fixed for this trial

Use a distinct 0x434D0008 rule with the v0.6 scheduler, exact work checks
and v0.7 style posting in its own domain. Use integer Morse wells (ten
squarings as in v0.7), quintic outer tapers, depths HH 4478, OH 4411,
OO 5117/2789/2114 meV (bare/one H/opposite H arms). Centers in Å
0.74144, 0.96966, 1.20752/1.331/1.4518 respectively, inverse lengths
2.00, 2.30, 2.55 per Å. Switches (on,off) in Å (1.05,1.40),
(1.25,1.68), (1.60,2.00). Use the attractive fraction of each well
(clamped to one on its compressed side) for occupancy. Mix whole OO
wells by OH occupancies. Preserve the compressed core for blocked OO.
Use 104.5 degree bends (2 eV per squared cosine error), the v0.7 twist,
HOH bonus 691 meV, penalties for competing arms weighted by occupancy
products (two O at H 5000, mixed arms at H 4800, two H at H 5000,
two O at O 5800, three H at O 6500 meV). No thermostat or census input
to a force. No changes to existing rules.

## M, C and R | Predictions for isolated molecules

M. Predict six atomizations within 3% inclusive, each, using ATcT
1.222 gas 0 K formation enthalpies in J/mol from RM-10 (H 216034,
O 246844, H2 and O2 0, OH 37275, H2O -238905, HOO 15070, HOOH
-129423). Divide atom sum less molecule by 96485.3321233 for eV.
No ZPE addition. Use the lower energy of two opposite displaced starts
(±0.02 Å, ±2 degrees, ±6 degrees torsion, both peroxide hands) around
the centers above, torsion magnitude 113.7 degrees. Relax all internal
coordinates by coordinate descent, halving steps from 0.02 Å and 2
degrees 15 times, max 256 sweeps per scale. Require convergence, intended
strict chain, agreement to 1 micro-eV and positive central Hessian
(0.001 Å, 0.1 degree steps) at both starts. Fit check, no global claim.

C. Predict nondecreasing energy from the fitted minimum to 2.600 Å in
0.001 Å steps on each fixed-internal-coordinate stretch O2, H–OO, HO–O,
HOO–H and HO–OH, plus HH, OH, HO–H. Include the cutoff plateau. Use
rounded Cartesian edge vectors with no translation noise or allow at
most 1e-8 eV total drawdown from any previous maximum for rounding.
Tabulate turning points, including v0.7 as an ungated comparison.
Diagnose secondary basins separately from the outer 1.60 Å OO count cut.

R. Predict each forward maximum relative to separated reactants including
the entrance itself in [0,0.10] eV, consistent with barrierless or weak
minimum channels (Miller et al., doi:10.1016/j.pecs.2020.100886).
This is a model tolerance, not an experimental error. Evaluate both laws.
Use connected monotone minimum-maximum paths on two-coordinate grids,
0.02 and 0.01 Å maximum spacing, and interpolate selected segments to
at most 0.001 Å. Score the latter, finer grid with interpolation, in
integer energy units. Capture H+O2 varies forming OH from 2.4 Å and
OO to HO2. H+HO2 forms HOOH similarly then cleaves OO to 2.4 Å for
2 OH. Report inner exit separately. HO2+OH transfers H along an O–H–O
line with both OH distances varied, spectator internals interpolated
between isolated endpoints. Use intended channel geometries, check
separation. These constrained paths cannot establish global saddle
heights, spin branching, thermal activation energies or rate constants.

## B and P | RM-10 Ignited only

Use RM-10 registration 5594b1590510d049596cdee714c892a4408d90abe724a19386505ddc5f40a15f
for preparation, collisions, observations and band. Regenerate the
seed-281228 24 Å cube (256 H, 128 O) after 3072 v0.6 closed blocks,
verify checkpoint 43b87b3d5f19e7a257b282bace6cef1dd48180486a0b3ea84761911519e80765.
Replay Ignited v0.6 and v0.7 as historical controls, require their
published state, posting and sample digests. Run v0.8 on identical
positions, time reset, 2048 blocks (16384 fine ticks), 1500 K redraws
with seed 291231, R=16p−J at blocks 0,64,...,1984. Require matched
centered starts, exact heat and recoil accounting, all nine energy
samples per block in the inclusive ±0.1 eV band, every increment bound,
all inventory checks, and mean sampled T in [1350,1650] K per arm for B.
Use the original strict whole-component census before refresh every 16
blocks. Report all quarter sums, endpoints, peak, heat and roots.
Stop historical arms or preparation at the inherited 1800 CPU seconds
each, v0.8 at 3000 CPU seconds, all subject to the total budget.

P. Predict v0.8 mean HO2 strictly below 3 and mean H2O at least v0.6,
using exactly the final 64 frames (blocks 1040–2048). That is HO2
sum <192 and H2O sum >= the matched control (published 437). The
abstraction channel may drain HOO but faster capture could dominate.
Require M, C, R, B and P for overall PASS. Report failures unchanged.
One paired box, no claim of independent samples, equilibration or
quantitative kinetics.
