# AB | RationalPhaseWalk v0.1 differential registration

2026-12-26 | Prospective | Code base fb12df0a005284cd353db5a992cd7148b448b2d1

Freeze this LF-terminated UTF-8 file and record its SHA-256 before any
trajectory or test. No reference to the production module or XB-3 runner
until the independent implementation has been completed and hashed.
Use only the v0.1 contract and XB-3 registration for that implementation.
Check their raw SHA-256 and this registration's SHA-256 in the comparison
runner together with the frozen reference and pinned production source.
Do not change those input files. No hardware.

## Deterministic comparisons

1. Use XB-3 order, (Q,p) = (2^30,17), (2^31,17), (2^30,18), then
   s = 1,2,3, then mode = 0,1,2, time fastest. Compare all 27 pairs
   at t=0..1024 inclusive. Predict 27,648 transitions and 27,675 pairs
   of states. Per side SHA-256 the concatenated raw 32-byte state roots
   in this order, one per state. The two streams must agree.
2. Independently start each of 270 seeded pairs from injection, using the
   same parameter nesting, then one inclusive randint(lo,hi) stop per
   stratum, in order. Use a single Python random.Random(0x41425F5250573031)
   with no other draws. Strata are 1..8, 9..16, 17..24, 25..32, 33..48,
   49..64, 65..96, 97..128, 129..256, then 1025..1057 for Q=2^30
   or 257..512 for Q=2^31. Include t=0 and the stop. The schedule alone
   (no dynamics) gives 37,135 transitions, 37,405 state pairs and 279
   transitions beyond tick 1024. Predict equality of the two separate
   seeded root-stream digests as in part 1. Schedule SHA-256, ASCII
   decimal "s Q p mode stop" with single spaces and LF after each row,
   is bc185ae8330615b16ed977390aad6d30b3a971861b1ec5b0c7c382a1c44b428e.
   These are distinct history specifications with overlapping prefixes.
   There are only 27 possible injections. No new initial states, external
   kicks, randomized intermediate states or claims of independent samples.

## Predictions and decision

Predict zero unequal integers, errors, missing samples or differing roots.
Replay once on each side from scratch per row. No side may initialize or
advance the other. At every slice compare settings, clocks, L, B, U, V,
W, I, every signed real and imaginary channel numerator, derived weights,
charges, probe currents, opposite fields and reconstructed carrier values.
Compare independent st-rphase-v01 digests. Test the signed kick and bin,
arrival and field laws using these exact identities (x positive east,
y positive north). Let C=s² 2^(p-8), B=2^(p+t)L², rho=C sum(weights),
beta=-s² B/64, j=C times forward head minus reverse tail weights.

- h=V-355 U (h=V for mode 2), a=nearest-even(Q h/(904 B)),
  |a|<=Q/256, D=4Q²+a², f=2D². Require L'=DL, B'=fB, V'=fh,
  bit_length(L)=1+t(2 log2 Q+2), norm=4·2^t L², jx=-jy.
- At every site require div(U,-U)-rho-beta=0. On every transition
  require rho'-f rho+div j'=0. Divergence subtracts the west and south
  incoming edge numerators from the two outgoing ones. No continuity
  observation at genesis. Use actual oriented edges, including the seam.
- With A=j' except A=(0,0) in mode 1, require E'=f E-A on both axes
  in numerator units. Require W'=f²W+(fU+U')Ax, W+U²=(B/2^p)²,
  I'=f(I+jx)-jx', I+jx=0. Controls retain E at its injected physical
  value. Mode 2 retains zero kick, link and current.
- Check the published genesis vector, first bins (-3217,-6434,-1608
  for connected settings and zero for mode 2), zero first current and
  v2=-(4Q²-a1²)4Qa1/(4Q²+a1²)², where v=jx/rho. Check rounding ties,
  the bin bounds and storage limits. Exercise failures by deliberately
  perturbing the comparison and source-pin checks in isolated tests.

PASS only if both complete suites meet all counts, pins, pointwise
equalities and zero-residual gates, and tests pass. Report first failure
with its case, tick and quantity, identify any specification ambiguity
and keep any invalid result visible. No replacement rows, tolerance or
post hoc gate changes. Record raw deterministic stdout SHA-256. This
tests agreement on the registered trajectories, not a new measurement
of XB-3 restoration, its period estimates or a claim outside this sector.
