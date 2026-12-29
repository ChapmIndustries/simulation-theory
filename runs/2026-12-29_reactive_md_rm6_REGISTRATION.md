# RM-6 | Water local force field and atomization | QC | 2026-12-29

Prospective check of an explicit calibration. Base 5c8f0ea85220430b4f74cada02fbdcf71232685d.
Freeze this LF file and the two code hashes before any potential, derivative,
spectrum, dynamics or mutant evaluation here. No refits, alternate masses,
replacement starts, gate changes or selective reruns. Retain every outcome.

- src/simtheory/contracts/reactive_bend.py SHA-256 b23040a9bcf770aa3cb5615c8a4e44bcded6469e858c1db6f375bbfc15544976
- src/simtheory/contracts/reactive_water5.py SHA-256 29c264f87fe60fd0d162a91c9fa879d8497f5953d61c9028f12b2fcf2ec960d9

The second hash freezes the entire correction and integrator. Centre
0.95785 Å, cos = -0.25038, D = 10.0872 eV. CVRQD valence constants
(rr, rr', theta-theta, r-theta) = (8.460, -0.103, 0.703, 0.258)
in aJ with Å and radians. Subtract the OH Hermite value and its first
two Taylor derivatives around that radius, using bounded stretches
d/(1+(d/0.24)^2). Blend in the new angle and coupling once per H pair
on O, with both OH switches and complements for every other O-centred
edge. All shifts hit the full switches. No new effect in a diatomic.

## Decisions

Predict PASS iff all G1–G5 hold. Thresholds are inclusive except where
strictly indicated. Compare unrounded values. Both minima must pass
G1–G3 at every specified resolution. No averaging of starts or grids.

1. G1. Put O at (8,8,8) Å in a periodic 16 Å cube, H offsets (x,±y,0).
   Start (0.70,0.70) and (0.45,0.90) Å, nearest lattice. Search the
   eight neighbours with stride Q/16, take the lexicographically first
   lowest strictly improving (energy,x,y) and otherwise halve through
   stride 1. Then refine by steepest strictly decreasing single-coordinate
   ±1 lattice moves of all nine Cartesian coordinates until none lower
   the energy. Use lexicographic energy and position ties. Cap each
   search at 4096 iterations, failure on exhaustion. Require both OH
   distances within 0.002 Å of 0.9578, angle within 0.2° of 104.4776°,
   two OH bonds only, maximum component kick ≤100 integers and energy
   strictly below collinear opposite arms at 0.95785 Å. Check stability
   against asymmetric motion in G2. This tests a local minimum.
2. G2. Central 9x9 Cartesian energy Hessian, diagonal three-point,
   mixed four-corner, h = Q/2048, Q/4096 and Q/8192. Difference the
   actual integer energies before conversion. Divide by square roots
   of mass products using M/1024 amu (M_H=1032, M_O=16383). Convert
   signed square roots by 1/(2 pi c sqrt(Cm)), c=2.99792458e-5 cm/fs,
   Cm=1.66053906660e-17/1.602176634e-19. Six smallest sorted signed
   frequencies must have absolute values <20 cm^-1. Last three must
   be positive and dominated in order by r* delta-theta, (dr1+dr2)/sqrt(2),
   (dr1-dr2)/sqrt(2), using analytic internal-coordinate derivatives on
   mass-unweighted eigenvectors. Require each within 1% of experimental
   harmonic values (omega2,omega1,omega3)=(1649,3832,3943) cm^-1 and
   stretch splitting within 10 cm^-1 of 111. Fundamental values excluded.
3. G3. Put H offsets at (±4,0,0) Å. Require zero potential and impulses
   there, and absolute error ≤0.05 eV on (F_atoms-F_min)/U relative to
   10.0872 eV. Use the bottom of the potential well with all three atoms
   separated. No vibrational energy in either model endpoint.
4. G4. Compare v0.5 and v0.2 integer potential, every impulse component
   and bonds with exact equality for HH, HO, OH, OO. For each ordered
   case, use all radii k/200 Å, k=0..420, nearest lattice, plus offsets
   -1,0,+1 lattice along x, with first atom at zero and second wrapped
   at negative displacement. Also 256 independent three-component
   offsets uniform on integers [-2Q,2Q], one Python Random(6629)
   stream in that pair order. No exceptions allowed.
5. G5. From the first refined minimum displace the first H by (+0.004,
   +0.002,0) Å rounded, zero incoming momenta. Take 512 raw v0.2-sized
   steps under v0.5. Require exact species and total momentum, every
   cross-energy increment within the inherited rational bound, all
   endpoints within 1e-5 eV of genesis including both ends, identical
   checked block result and exact 512-step inverse with identical root.

Report-only controls use the first minimum and middle grid. Compare the
Wilson internal-coordinate spectrum from the published force constants
and actual ledger masses. Remove just the stretch cross constant in
that analytic calculation. Compare full v0.2 at its own relaxed geometry.
Scan one arm and both arms outwards at fixed angle, r* through 2.0 Å
in steps of 0.001 Å plus the endpoint, and report any downward intervals
larger than 1e-9 eV. These controls do not replace the Cartesian gates.
Require a clean test control and at least ten distinct assertion-killed
single mutations for engineering acceptance, separate from RM-6.

## Reference choices

NIST CCCBDB neutral H2O experimental harmonic column and equilibrium geometry
https://cccbdb.nist.gov/compvibs3x.asp?basis=14&casno=7732185&charge=0&method=6
https://cccbdb.nist.gov/expgeom2x.asp?casno=7732185

NIST-JANAF gas 0 K, 2(216.035)+246.790-(-238.921) kJ/mol, divided by
96.48533212331 kJ/mol per eV, plus 4638.3 cm^-1 times
0.0001239841984332 eV cm, rounded to four decimal places.
https://janaf.nist.gov/tables/H-001.html
https://janaf.nist.gov/tables/O-001.html
https://janaf.nist.gov/tables/H-064.html
CVRQD constants and anharmonic zero-point energy as quoted by Császár
et al., JQSRT 111 (2010), section 3.1, DOI 10.1016/j.jqsrt.2010.02.009.
These inputs make RM-6 a calibration and implementation check.
