# XB-9f | Can a tapered pulse from the one-way walker transport energy far away?

KB, 28 December 2026 ET. Experimental base f8d30727eb78858c7890cf6c59139f738e202e5b.
Hash these bytes locally before any new history, miniature or fault. Verify
the digest at entry. One scheduled data set, no seeds, exclusions, retiming,
replacements, changing gates or trying alternative envelopes. Source generation
can be checkpointed before writing the receiver. Checkpoint reuse must bind
the source bytes to their recorded digest. Report any interruption or defect.

## Diagnosis and intervention

XB-9e stays FAIL. The corrected q=4 flux excess 1.064718375 − 1.000434825
equals a loss of 0.064283550 in the intervening field, with zero work.
It fell from 0.048054071 to 0.016229480 between successive halves. The
static subtraction leaves dynamical storage. A steady reactive field alone
would repeat after four periods. A departing start transient, slowly moving
dispersive content and changing reactive energy cannot be separated by
those endpoints. Even the outer axis was only 3.85 carrier wavelengths out.
Use a much larger common window starting at rest. Score independent final
storage, propagation time and frequency content. Use the XB-9c walker again,
not the prescribed ring. Several things change, so this cannot isolate a
single remedy for any previous failure.

## Frozen input and three loads

Use the unmodified rule 0x52500008, Radiator(16,192,0,False), gauge A,
one-way, with packet(16, angles(1,16)) in the central 16 square, d0 =
1099510193681. Use 79 transitions (about four turns), including all ports.
Require the native audits, fixed links, K/d constant, scaling of beta,
zero outer two layers of all dynamic arrays and a match of the first 39
steps including t=0 to the XB-9d ledger digest 92626572702825e558f9971a028339fc55b9a7045491e8d3a43d595d248feff6
(k,re,field,support,total, one decimal vector per LF). Require the full
native history to stay within 8+79=87 cells of centre. No feedback.

In an independent, initially empty excess Yee receiver, use q=m/512,
m=1,3,4. Evolve each load separately. The local unit current j_t is
native J numerator dotted with the 112-bit embedding midpoint, divided
by 4 d_t 2^112. Use that exact rational, with embedding interval
half-width checked <= 2^-96 per link. The experiment concerns this
fixed rational readout. Integer launch rounding is inherited. No floats
in either evolution or any decision.

    p_t = [t(80−t)]², w_t = p_t / 1600² for t=1..79, else 0
    J_t = q w_t j_t, U_t = sum through t of J, rho_t = −div U_t

The taper and its first derivative vanish at 0 and 80. It is a shutter
on crossings. The signed excess density is updated by continuity, never
by multiplying native density by w. Hold the final charge and keep all
fields after switch-off. This is an external drive, not a mechanical
energy loss test. No Poisson solve, global projection or detector feedback.

## Controls and domain

Run three additional histories at q=4/512.

* Matched mean uses J_t = q w_t sum_s(p_s j_s)/sum_s p_s during the
  drive. It has exactly the same U_79 and final density, the same envelope
  and no variation of spatial pattern. Require nonzero drive and exact
  matching. This is an additional temporal contrast, not a subtraction.
* Static control starts with E_i(x)=phi(x)−phi(x+i), rho=div E, b=0,
  J=0. Use phi=q(x+2y)/2048 on |x|,|y|<=212 and zero elsewhere.
  Require nonzero density, energy and detector fields at all radii,
  curl E=0 and exact stationarity.
* Longitudinal null uses J_t=q p_t grad(delta_0)/(4 sum_s p_s) with
  forward differences, initially empty. Require nonzero current,
  final central charge q, H_end=q²/8, E=−U, b=0 throughout.
  For both exact-zero controls require every side flux zero at every tick.
  Certified fixed points can be iterated by identity after checking a step.

All histories use a 2048 square centred on zero. From tick one allow
extent 87 even for the mean, 1 for the gradient, 213 for static, plus
stencil padding. Enforce 213+768+4=985 < 1024 before evolving. Source
bound 87+2 < 96. A Yee step increases maximum coordinate extent by at
most one. Use exact zero padding outside the causal support. Computing
only a detector's backward cone is allowed provided every retained read
has its full halo and no artificial edge can propagate to a measurement.
No periodic images can reach even the outer two layers.

## Evolution, balance and weak regime

C is the native forward curl, C* its adjoint, div backward. Use

    b_t=b_(t−1)−C E_(t−1)/4, E_t=E_(t−1)+C* b_t−J_t.

Equivalently, for zero start let A_t=sum_{s<=t} b_s, A_0=A_1=0.
Then E_t=C* A_t−U_t and
4 A_(t+1)=4 A_t−4 A_(t−1)+sum_nn A_t+C U_t.
Only nearest neighbours enter each substep. Reconstruct actual fields
on the cuts. Independently check against direct Yee stepping on the
drive or in miniature. Use unbounded integers and rational scales.

H is the sum over faces of sum_edges E²/4 + 2b² − b CE/2 at that
slice. At each driven tick check continuity, Gauss, zero net magnetic
flux and field work H_t−H_(t−1) = −sum_edges (E_t+E_(t−1))J_t/2.
Require exact constancy through free propagation by the update identity
and test each final square separately against its own integrated flux
and source work. For the three moving loads, mean and null require
2H <= 1/10000 throughout including release. Indeed ||C||<=sqrt(8)
gives H >= (1−1/sqrt(2))(||E||²/2+2||b||²), hence both |b| and
|E_i|/2 are bounded by sqrt(2H). Static separately must satisfy these
same pointwise 0.01 caps. Readouts are observers.

## Prospective gates

Score transitions 1..768 inclusive with no clipping. Use square faces
[-R,R)^2 at R=144,176,208. On each of 8R edges integrate signed outward
Poynting flux as in XB-9e. For +x use (E_y,old+E_y,new)(b_left+b_right)/4,
for +y the negative x-electric counterpart. Reverse on the opposite sides.
Use actual E without subtracting the residual Coulomb field.

The frozen carrier P=19.7378021 gives sin(omega/2)=sin(k/2)/2 on axis,
lambda=9.73973, v_g=cos(k/2)/(2 cos(omega/2))=0.48028533. The diagonal
wavelength is 9.82649. Require by design R >= 10 wavelengths, even at
the low end of the band 0.035..0.067 cycles/tick where the maximum is
14.257. These are carrier-band separations from the centre, not a
far-zone claim for DC or the whole spectrum. At the carrier the last
outer corner from centre is estimated near 79+613=692, leaving 76 ticks.
The tail and spatial extent can falsify that allowance.

For each of the three moving loads require all of the following.

1. Every integrated side strictly outward and I_R=sum sides > q²/200
   at each cut. Every pair a<z must satisfy |I_a−I_z| <= I_a/100.
   Thus the mean line fluence I_R/(8R) follows 1/R to 1% after radius
   compensation. Total flux itself is radius independent to that limit.
2. Measure H_z−H_a separately from endpoint fields. Require no sources
   in any annulus, zero work there and I_a−I_z=Delta H exactly.
   Require |Delta H| < I_a/200 for every pair. The initial annuli are
   empty. This stricter limit and item 1 are linked by conservation.
3. At fixed R require I_R/q² exactly equal across the three measured
   histories. This is a linearity check, not three independent trials.
4. For each cardinal shared magnetic sample B (sum of the two adjacent
   b values on that cut at tangential index 0) require nonzero sum B².
   Form tau=sum(t B_t²)/sum(B_t²) over the entire window. On each axis
   and every pair require tau_z−tau_a within 8% inclusive of
   (z−a)/0.48028533, i.e. 66.627 or 133.254 ticks. The allowance covers
   the several percent variation of group speed across the band plus
   finite-source and sampling effects. No peak search or phase modulo P.
5. Require pooled cardinal B power at each cut at least 50% in the
   carrier band. Zero-pad to 1024 and use positive bins 36..68 inclusive
   and their negatives. Sum doubled magnitudes squared across probes,
   divide by 1024 times the time-domain sum of squares. For reproducible
   scoring take cosine and sine as midpoint rationals from the contract
   cosine bounds at order 1024 and 64 bits (reduce symmetry first).
   At m=4 require strictly positive band power and the matched mean's
   absolute pooled band power <= 1/4 of the moving value at each cut.
   The broad band admits a four-turn taper. This tests temporal contrast
   despite matched endpoints, not the old rectangular-window gate.

PASS iff every required control, domain, integrity and science check holds.
Otherwise FAIL, identifying missing evidence separately from a physical
miss. Preserve all misses. Report timing, streams, exact hashes and at
least eight isolated faults with clean counterparts. Fault checks and
miniatures cannot change the verdict. A pass would support finite-radius
transport of a tapered replay only. No claim of asymptotic radiation,
damping, backreaction, unique cause or universality.
