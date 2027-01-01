# RM-36d | Isolated probes on law 25 at 2000 K

Local freeze after primary attribution (routes SHA-256
e52f42136b84d859f92224675dd38b5bce440a6058117e3fb305e52c4ab3841f),
before any new isolated shot. The 2.606 ps excess includes six
N+OH and four other NO occupants, with a shortfall in N+O2.
CO2 is mainly of OH-family first origin, with atomic graph tags
on some returns. O2 and HO2 have no entries, and O+N2 has none.
The existing law-25 direct screens already cover the two molecular
CO exchanges and a high-pressure CO+O proxy. Probe the three active
binary sources for which no matched law-25 data were in the reference.
No assumption that an inferred N+O capture or an atomic O tag amid
HOCO recrossings represents an isolated binary product. Expect no
compelling high rate, with low power for rare CO+OH exits.

Use unmodified law 25 in isolation at 2000 K. Use the three fixed
streams below. They reuse RM-34 integer addresses for off-box sampling
and frame seeds. They are not RM-34 proposals, nor are they additional
box draws. For each channel j, seed = 34020261231 * 10000000 +
1000000 * j + i with i from 0 to N−1. One Python Random stream per
launch, same address as frame seed to derive permanent hash marks.
No spin post-weight. No use of law-20 or law-22 rates as law-25 data.

| j | Incident | N | R (Å) | Separated hit |
|---|---|---:|---:|---|
| 0 | CO + OH | 12288 | 4.8 | CO2 + H |
| 1 | N + O2 | 6144 | 4.0 | NO + O |
| 2 | N + OH | 3072 | 4.0 | NO + H |

Use the RM-36b disk method in experiments/mixed_box.py. Uniform b²,
uniform azimuth and flux-weighted relative Maxwell speed (E/kT sum
of two unit exponentials). Inner canonical reactants with Maxwell
internal velocities on a sphere of COM separation R. Apply the same
single initial stagger kick, no cross-edge at launch. CO from sample_arm,
O2/OH from qct._fragment on the H/O law-9 restrictions. Include all
marks under the actual law including closed N. Cube 26 Å, no bath,
native image guard, every-phase work and momentum checks, endpoint
Python agreement. Unchanged 2048-phase panels. Extend cutoff to
5000 fs rounded up to a full block. Stop upon outgoing reactant
return, expected product, alternative NH + O, guard or deadline.
Outgoing requires correct components, all cross separations outside
the force halo, receding COMs at least R apart. Both O assignments
count. Guards and unresolved rows stay in the denominator without hit
credit. Quote their all-success sensitivity. Peak drift ≤ 0.1 eV.
No change to ordinary 1200 fs runs.

For reduced mass mu in u and speed in Å/fs compute k = π R² times
sqrt(8 kB T / (π AMU mu)) times hits/N times 1e−9. Wilson 95%
interval on the sampling fraction. In cm³ molecule⁻¹ s⁻¹ compare to

- Joshi & Wang, DOI 10.1002/kin.20137, binary products,
  1.17e−19 T^2.053 exp(139/T) + 9.56e−12 T^(−0.664) exp(−167/T).
  Independent diagnostic only, Wooldridge et al.,
  DOI 10.1016/S0082-0784(06)80706-X, 2.12e12 exp(−2630/T)/N_A.
- Baulch et al., DOI 10.1063/1.1748524, Table 4.1 in the order above,
  9.7e−15 T^1.01 exp(−3120/T) and 1.8e−10 T^(−0.2).

Use both the primary registration's robust decision and the simple
point-ratio screen. High if even the no-credit Wilson lower limit
exceeds 3 times target. Low if even the all-credit Wilson upper limit
is below target/3. Do not flag a high rate solely from entering a
graph or an extrapolation from another law. No data-dependent stopping
or fitting. A shortage is not evidence that a rate drives an excess.
Stop before 6000 process CPU seconds of trial work, retain the
aggregate cap and report incomplete channels if limited.
