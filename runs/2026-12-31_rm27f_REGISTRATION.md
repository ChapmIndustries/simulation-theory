# RM-27f | Microcanonical HOCO* decay | IE | 2026-12-31

Local prospective freeze on 0f5706e345814574d52908c474a83f7cb6426ad9.
No external timestamp. I have read RM-27c–e context, inspected the
published inputs and begun building the reference software. No new
trajectory, state sampling, micro-rate extraction or scoring yet. I
predict FAIL on at least one total rate. No pilot, adaptation, model
fit or substitution of another reference after observing any data.

## External target

Use Blitz, Guy, Shannon & Seakins, J. Phys. Chem. A 129 (2025)
6437–6450, DOI 10.1021/acs.jpca.5c01814, Table 2 and supplementary
MESMER input DOI 10.1021/acs.jpca.5c01814.s002, file 55926925,
SHA-256 32f6a1f6c8019d4c005363ef15013d8b9538a94c38db5ec9063f46202fa8af0c.
Extract the forward microcanonical rates of the HOCO well into the two
irreversible sinks, R5 (OH + CO, 107.10 kJ/mol TS), R6 (H + CO2,
110.04, WKB). Use MESMER-code 1690b7c2744d17c9cacd3994717ef1f1e8fa6c3f.
Keep both RRKM reactions, rotor, Hessian, tunnelling, grain size
35 cm^-1 and energetic data. Replace optimization and experimental
conditions with a single simple calculation (He, 667 K, 30.9 Torr)
printing grain k_f(E). Fix adjustable bath parameters at input values.
Allow build/format fixes with disclosure. The bath sets up the grid.
Use only pre-collision micro-rates, *no* collisional redistribution,
thermal fit, fitted eigenvalue, or bath branching. Check with a second
bath setting (He, 800 K, 100 Torr). Reference values are new evaluations
of published ME data, not tabulated measurements. A missing, nonpositive,
unverified or inconsistent reference (over 1% change) blocks a PASS.

Bins are [35g,35(g+1)) cm^-1 above the well ground level at g = 315,
370, 425. Choose the printed reactant grain falling in each interval.
For its constant hazard master equation dP/dt = -(k5+k6)P, reference
k = k5+k6 in ps^-1 (multiply s^-1 by 1e-12), B = k6/(k5+k6).
The other branch is 1-B. Archive both channels and printed energies.
J is summed in this reference. No temperature or spin factor is applied.

## Fresh isolated HOCO*, never incoming thermal pairs

Use unchanged HOCO_PATH law 20, 0x434D0013. Simulate 320 independent
starts at each midpoint, seed = 27520261231*10^7 + 1000*g + i with
i in 0..319, Python Random. Align the separated OH+CO thresholds:
target internal energy in ledger eV = -15.86602142 + (35g+17.5)
× 0.00012398419843320026 - 104.62/96.48533212331002. Here the
first constant is the nominal classical sum of pair minima and 104.62
kJ/mol is the paper's Table 2 ATcT separation relative to HOCO.
This maps excitation above a common opening, not equal well depths.
No additional ZPE. Report also the classical excitation above the
nominal trans bottom (29.59 kcal/mol below OH+CO). Compare the ledger
energy at launch, with COM momentum exactly zero, against the target
within 0.0001 eV. Never migrate a trajectory between bins.

Sample the classical energy shell conditional on the fully switched
HOCO core, both torsional wells. In RM-27c coordinates draw r,s,h
uniform in the cubes of their lengths on [0.96,1.41], [1.01,1.499],
[0.71,1.099] Å. Draw c,d uniformly in [-1,1] and uniform azimuth
about v. Overall orientation is immaterial in the continuum, fix v
along x and u in the xy plane. Require C…H, O…O, terminal O…H at
least 1.611, 1.981, 1.651 Å. Round positions once to Q32 and check
the plateau. For K = target - potential > 0 accept with probability
(K/(target+17.2))^(7/2), invalidating an envelope breach. This is
the momentum-shell Jacobian for 12 minus 3 free components. Sample
isotropic mass-scaled Gaussian momenta projected off total translation,
rescale to the available kinetic energy, round with exact momentum
closure, subtract the half kick. Use the usual leapfrog energy check.
No filter by J or eventual outcome. Record initial orbital angular
momentum magnitude in hbar with synchronous momenta and report rates
and branching also in [0,40), [40,80), [80,infinity) as diagnostics.
No claim of a J-resolved reference.

## Endpoints and gates

Use RM-27d's exact four-site observer from tick 0, contact and HOCO ON
at launch. Follow through all recrossings until separated outgoing
OH+CO, retained H+CO2 (150 fs) or floor(8000 fs / dt) ticks. Count
each trajectory once. Let t be summed HOCO ON time in ps (all occupied
ticks × dt, including any observed terminal ON tick). Exclude free
flight and confirmation delay. Credit a decay only for a confirmed
exit. Timeouts contribute observed exposure and remain unresolved.
No extension. Effective decay k = confirmed exits / sum t, including
censored exposure, the constant-hazard likelihood estimate. Report
channel counts, k, exposure, first vs repeated spells, total ticks,
B among exits with Wilson 95% and all-resolutions bounds [H/N,(H+U)/N].
Check departure from a single rate descriptively by reporting the
fraction still unconfirmed at the deadline versus exp(-k_ref*8).
No assumption that ME occupancy equals a geometric observer exactly.

* Require model k / reference k in [1/3,3] inclusive in **all three**
  bins. No confirmed exits with positive exposure gives k = 0.
* In each bin require both complementary branching fractions within
  0.05 absolute of reference (five percentage points, a screening
  tolerance for a minor channel). PASS if the entire all-resolutions
  interval is inside, FAIL if disjoint, otherwise INCONCLUSIVE.
* A valid definite miss overrides unresolved comparisons. PASS only
  with all six passes and all integrity checks, else INCONCLUSIVE if
  no definite miss. These are fixed screening gates on estimates.
  Report uncertainties separately. They do not change the gates.

No changes to dynamics, locality, integer states or step size. Require
unique launches, exact net momentum, endpoint potential parity, energy
drift bound (native Q40 plus 12 rounding units) <= 0.1 eV and exact
rational endpoint delta within that bound. Invalid runs, incomplete
ensembles or a resource stop yield INCONCLUSIVE. Permit deterministic
replay for implementation corrections only, disclose any corrections.
Cross-check selected full trajectories with CARBON_REFERENCE. Cap the
experiment at 10,800 aggregate CPU seconds, with guard and headroom.
Report raw SHA-256, portable summary TSVs and reproduction instructions.
No revision of any earlier gate.
