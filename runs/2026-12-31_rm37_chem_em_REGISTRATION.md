# RM-37 | HE | Longitudinal plasma mode with moving chemistry ions

Prospective local registration, 2026-12-31, base ee0b5fa95f5b8e8b7d1e8f92cdcea9592817777c.
Hash before implementation, pilots, fixtures, tests or measurement. No independent
timestamp. Predict PASS in BOTH rows. No sampling, fitting, gate changes, retries
with altered parameters, or exclusions. Cap 3 CPU-hours. A resource stop or
missing trajectory is INCONCLUSIVE. An audit rejection, failed gate or missing
crossing on a completed attempt is FAIL. Other demonstrations are unscored.

## Physics and units

CHEMISTRY_EM, draft EM box 0x454D0006 after the two-fluid 0x454D0005.
Planar ReactiveMD v0.2 (reactive_bend, Q=2^32 per Å, U=2^59 per eV,
M_H=1032, M_O=16383) with stationary charge labels in atom order.
Square Yee cells of side A=7Q, one tick per MD kick. Each sign carries
R=2D² integer tokens, D=7·2^24 subdivisions per side. Floor each in-cell
position to subdivisions. Bilinear deposition. Current is the mean of the
two axis-ordered paths between deposits. E,R use the same units. Use the
v0.1 Yee vacuum curls with this current only. Energy scale g=49 eV for
one squared normalized field unit before the factor 1/2. Electric impulse
is nearest-even of sign·2Ug/(A R) times the old link field linearly
interpolated across the transverse coordinate. No magnetic kick or bath.
These are model units and formal charge labels, with no ion-specific
short-range refit. No claim of matching laboratory frequencies.

## Genesis and independent prediction

Each run starts at tick 0 on a 4×4 torus. Use x as longitudinal for
H+ / H−, y for H+ / O−. In row-major cell order place the positive
then negative carrier with zero incoming momenta, z=0. For longitudinal
cell index i use s_i=(+1,+1,−1,−1)[i]. Set the longitudinal link
to s_i R/8 and the other field components to zero. Within each cell
the sign q=±1 has longitudinal coordinate (1/2−q s_i/16)A and
transverse coordinate A/4 for + or 3A/4 for −. Support momentum zero.
Run exactly 4096 ticks per row.

Transverse separation 3.5 Å keeps the two signs outside the chemical
cutoff. In the ideal continuous-position limit before any cell crossing,
each longitudinal link sees J/R equal to the change in relative displacement
in cell units. A positive and a negative displacement give opposite signed
contributions. Gauss holds initially because the relative offset is −s_i/8.
Eliminating both momenta from the cold linear equations gives

    ω² = 2 U g / A² (1/M_H + 1/M_negative) = (1/M_H + 1/M_negative)/16.
    T0 = 2π / ω     (ticks, continuous time)
    E[n+1] − 2E[n] + E[n−1] = −ω² E[n]     (ideal discrete time)

The first expression, independent of response measurements, is the target.
The second predicts a small time-discretization shift, with no correction
allowed in scoring. Only the final period comparison uses floating point.

## All gates inclusive

* For the longitudinal link at (0,0), count downward crossings E[n]>0,
  E[n+1]≤0. Interpolate as n+E[n]/(E[n]−E[n+1]). Require at least
  five crossings and |((last−first)/(count−1))/T0−1| ≤ 0.001 in each row.
* Independently reconstruct both token grids from atoms. Require zero nodal
  Gauss residual, continuity, invariant per-sign total 16R, unchanged species
  and labels, zero total matter momentum and zero support recoil, no crossed
  cell, zero short-range potential, transverse E and B throughout. Require
  a nonzero current and a change of net nodal charge. The starting field
  must transfer ≥99% of its energy to staggered kinetic energy at some tick.
* Require the following on every boundary, including genesis. Use
  Hf = g (Σ(E²+4B²−B curl E))/(2R²), Hk = Σ p⁻·p⁺/(4 M U) where p⁺
  includes both impulses, V = F/U and bath = 0. Max absolute drift
  of Hf+Hk+V+bath from genesis divided by initial field energy ≤ 10^−5.
  Also report and gate the instantaneous account (omit −B curl E and
  replace p⁺ with p⁻) at ≤ 1% relative drift on the same scale.
  No residual credit, energy rescale, externally prescribed current,
  damping, recentering or thermostat. Report hashes and crossing times.
