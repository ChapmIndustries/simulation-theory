# RM-45c | Offset square with a resistive termination

OE, wave 2027-01-02a. Base 3870a0bd73f476bd6ca9c1f85c25b81e32265f14.
Freeze this file by local SHA-256 before any preparation, run or test.
No external timestamp. Prior evidence is RM-42, RM-45, RM-45b and NF,
including the failed 6.13% normal pulse and early contrast at 1328.
No pilot, tuning, replacement, clock or law change. Budget 14,400 aggregate
CPU seconds including replays and checks. Preserve all historical tables.

## Boundary and dynamics

Use a new option named resistive. Keep the n-1 magnetic cuts on both
axes, B'=0 there. Elsewhere use the ordinary integer vacuum Faraday step.
Replace the sponge with a tangential surface current on each physical
perimeter link (no through-link). For old e=E-E_initial and unloaded
Ampere increment v, set J=nearest_even(4(2e+v)/19), E'=E+v-J.
This approximates admittance Y=8/15 times midpoint e. At each vertex
store the surface charge change -div J separately. All interactions are
local. Keep the full signed support impulse, including surface charge,
current and cut defect. Book actual heat J(e+e') and signed reference
work 2 J E_initial separately, in the usual field units. Their sum is
the load work. No inference from missing energy. Keep Yee work, Gauss,
continuity, momentum, detector, kinetic and 0.1 eV live checks. Compare
accelerated and independent scalar receipts and states on a small mesh.

Use precisely the RM-45b biased HH pair, headings, nearest 0.350 meV
launch, 7 angstrom spacing, 6n preparation, SUBCYCLE32 planar impulses,
both passes, radius 24, all n=768,1152,1536. Each must finish ticks
0..4000, peak initial |curl|/R < 1e-7, RM-40 capture on 0..720, first
outer turn exactly 293, outgoing signed fluence there >0.350 meV, no
saddle recrossing after the first inner turn, a further outer turn in
[2n,2n+720], positive heat, and peak absolute closed drift <=0.010 meV
at every boundary. Closed means delta(K+V+Hfield) plus both load accounts.
Keep rejection as failure. Record drift before adding the accounts too.

## Reflection

1. Repeat the exact RM-45b line pulse, two offset ends, initial E=0,
   B=2^28 max(0,256-(j-n/2)^2)^2, identical 4002 padding on each side
   for the periodic vacuum reference, and all ticks 0..4000. For each n
   require peak positive staggered energy of field differences in the
   central 49 plaquettes divided by full launch energy <=2%.
2. Separately require reflected energy <=2% at normal and <=5% at
   45 degrees throughout the main pulse band, and for the full weighted
   pulse at each angle. Straight face, vacuum Yee dispersion, fixed
   temporal frequency between angles. Parameter k is the axial vacuum
   wavenumber. Use 0<k<=0.5 rad/cell including the limiting low-frequency
   response, spanning the main lobe. Prove a continuous bound for the
   unrounded load and report the spectral weight covered. Integrate all
   0<k<pi including sidelobes with the squared discrete transform of the
   launch B, uniform midpoint grids 4096 and 8192 (both must pass).
   Use the reflected/incident normal power ratio for a single propagating
   mode. These linear diagnostics are separate from integer ledger runs.
3. Also require <=5% in an integer oblique wave test. Use a straight face
   at j=0, periodic i of period 256. At launch a diagonal train toward
   -j with m=i+j, B profile 2^28 max(0,256-m^2/2)^2 in centered periodic
   coordinates, omitting the spatial mean (static mode). Use the incoming
   Yee branch Ex=-Ey, round initial fields to integers. Keep all harmonics.
   Subtract a matched vacuum evolution before measuring return. At j=32
   sum over the full transverse period and steps 513..1024. Require
   positive incident flux and absolute net scattered normal flux divided
   by incident flux <=5%. Use a domain deep enough to exclude any other
   return by stencil reach. Report this finite train separately from
   single-mode bounds. No frequency selection after the run.

Diagnose original straight-face reflection via the same linear spectrum,
varying grade and width separately. Compare original integer and unrounded
normal pulses at n=768, and check integer amplitude sensitivity. Separate
propagating power from evanescence. These are descriptive controls only.

## Historical controls and contrast

Recompute all three RM-45 summary TSVs and the RM-45b cases TSV. Require
byte equality to the archive including failed rows. Identical preparations
and exact prefixes may be shared. Keep the original decisions. Additionally
on that same n=768 periodic versus centered pair require every aligned
tick 0..2256, and max absolute separation difference on [1536,2256]
strictly greater than both 1e-6 angstrom and ten times the maximum on
[0,1535]. Report the earlier maximum, tick 1328, and late maximum.
This is a contrast check, not an echo amplitude. Test the actual report_45
pass logic including the strict LOW/4 drift boundary and NF mutant M21.

Report all components independently. Overall PASS requires every numerical
gate, preservation and the strengthened contrast. Keep summary TSVs only
in the tree. Hash the full traces. No claim of permanent or 3D capture.
