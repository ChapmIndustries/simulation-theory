# RM-30 | EE | Reverse Zeldovich rates on the RM-24b surface

Local freeze, 2026-12-31. Base 3a3a03ff401ea96b0a589a39f0175fd1cf5bcf87.
The RM-23/24b/28 forward results, thermochemical inputs and JANAF
targets are public. No reverse launches, fitted factors, model K or
comparisons before the SHA-256 of this file. No external timestamp.

**Prediction.** For each forward reaction 6 (O + N2 → NO + N) and
7 (N + O2 → NO + O) at 2500 and 3000 K, predict 0.5 ≤ (kf/kr)/Kmodel
≤ 2. PASS requires all four raw point tests, inclusive, with finite
positive rates. A zero reverse estimate fails the point test and
leaves ratios undefined. No gate on uncertainty, JANAF or controls.
Use the pinned RM-28 raw kf and SE, SHA-256 of its rates table
ea1d4f43737fbc4039ada8b1075e8bee40a48f561ea6484d99d4bcf5ee29f041.
Replay the RM-23 sample, RM-24b admission and RM-28 scores to check it.
No product ZPE cut or rebalancing.

## Reverse entry convention fixed here

Law 16 (ZELDOVICH_ENTRY, 0x434D000F) specifies ONN and NOO forward
launches only. Extend the *experiment*, leaving the receipt domain
alone. Use the identical isolated law-15 integer dynamics on every
open path. Classify from launch only. Integrate the common ungated
path even for closed entries for controls only, giving those entries
zero primary weight. No product-side gate. This tests a particular
continuation of law 16, not a unique reverse law in the base.

Reverse 6 starts (N,N,O) and has the same uncut triplet. Reverse 7
starts (O,O,N) and uses the same two TS1 saddles as RM-24b, with
the same line-of-centers inequality E(1-b²/R²) ≥ B. Hold the absolute
saddle energy fixed. From the NO asymptote use B = Bforward + De(NO)
− De(O2), with the exact forward barriers from nitrogen.DOUBLE and
QUARTET. For the incoming O to NO center of mass, set a = mN/(mN+mO),
x = rNO, y = rOO, θ = NOO, R² = y² + (ax)² − 2axy cos θ. Use the
RM-24b TS1 geometries (3.46,2.33,112.1°), (3.26,2.39,108°) in bohr,
0.529177210903 Å per bohr. Freeze squared radii to 3.043363958 and
2.877211753 Å². Use integer momenta and mass-weighted displacement
to the NO COM for exact incident energy and b². No internal energy
credit toward entry. As controls also evaluate literal reuse of both
forward B,R², open reverse with registered forward, and open both
ways (RM-23 bare forward times the sum of forward sheet fractions).
Keep common starts and distinct hit counts. No control changes a gate.

Use QO = oxygen(T) of RM-24, N 4, N2 1, O2 3. The forward model
does not need QNO. Supply QNO = 2 + 2 exp(−177.1/T) for both the
reverse statistics and K, following doi:10.1021/jp075419r Eq. 6
and following text. Round as for oxygen to 12 decimals nearest even.
Weight reverse 6 by 3/(4 QNO), reverse 7 by (2 I2 + 4 I4)/(QO QNO).
One path is one sample. These are integrated electronic weights,
not probabilities fitted to the observed rates.

## Sampling and observation

Use Random(30020261231 * 10000000 + c * 1000000 + i), zero-based.
Fixed 30000 reverse 6 launches at proposal 3000 K and 150000 reverse
7 at 9000 K. Reweight to both targets. No optional stopping or
exclusions. Use RM-23's 4096 Å box, radius 3 Å, uniform b², uniform
azimuth, flux Gamma(2) energy and isotropic uniform-ball NO vector
r < 1.50 Å with rejection by exp[−(V+De+1e−6 eV)/kTp]. Use the NO
reduced mass in three Gaussian relative velocity components. Center
NO positions and momenta by mass, residual momentum on the last
site, stagger by −J. Maintain integer state, local forces and a
neighbor-halo launch. Check momentum and endpoint cross-energy.
Compare native integration with exact Python steps.

RM-23 observer with the correct link radii by pair type. First
cross distance ≤ 2 Å opens the 300 fs clock. Only the like pair 0–1
can succeed. Exactly that link with both other distances > 2.2 Å
must start in time and persist isolated (> 2 Å) another 200 fs.
A similarly sustained new NO identity exchange is a separate miss.
Original NO escape uses its mass center, outward beyond 3 Å.
Keep unresolved and no-contact guard as zeros and report fates.

Use unchanged RM-23 weights h and g on unrounded draws, with the NO
gap. Multiply π 3² 1e−9 sqrt(8 kT/(π AMU μcollision)) by sum(hg w hit)
over sum(h) for all starts. Use 30 delete groups i mod 30 for reverse
jackknife SE, reactive ESS, largest share and sum(hg)/sum(h).
Propagate independent forward and reverse relative SE in quadrature
for ratios. Common temperatures and controls are correlated. Report
scratch SHA-256, timings, distinct counts and separate sheet rates.

## Thermodynamic targets

For A + D → NO + B, use ledger masses and air.PARAM at kinds 5 or 2
for D, 4 for NO. Classical ideal-gas translation, rigid rotors and
harmonic oscillators give the forward dimensionless equilibrium ratio

    Kmodel = (mNO mB / (mA mD))^(3/2) × 2 μNO reNO²/(μD reD²)
             × νD/νNO × exp[(DeNO−DeD)/(kT)] × QNO QB/(QA QD).

Here μ in the rotor term is internal. The factor 2 is the homonuclear
symmetry number. No D0 replacement, ZPE or extra atom-count factor.
Use qct.KB. Report (kf/kr)/KJANAF too. Use NIST-JANAF gas ΔfG° in
kJ/mol at 2500/3000 K for NO 58.720/52.439, N 312.770/278.946,
O 88.012/54.327, N2 and O2 zero. Tables N-005, N-002, O-001, N-023,
O-029. Use exp[−1000 ΔrG°/(RT)], R = 8.31446261815324 J/(mol K).
