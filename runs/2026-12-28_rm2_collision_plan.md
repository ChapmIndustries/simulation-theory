# RM-2 collision follow-up | OA | 2026-12-28

Prospective diagnostic only. Freeze separately before executing this analysis.
The original hot hydrogen gate has already failed (5.1845 eV span, 1.4616 eV
mean shift), and the old hot trajectory also exceeds its numerical bands.
Do not change RM-2 or fit parameters. No new pass criteria.

Replay the exact registered hot trajectory. Find the first largest absolute
adjacent change of the monitored cross energy over observations 0..65535.
Print both times' closest separations and kinetic and potential energy.
From the earlier position and its synchronized momentum P− + J/2, replay
just that interval by velocity Verlet with 1,2,4,8,16 equal subdivisions.
Use the identical integer forces, exact rational momenta in original units,
nearest-even displacement on each substep, and synchronized ordinary
K+U at the endpoints. Report signed defects, cross versus synchronized
difference and final root check of the original replay. These are local
time-resolution diagnostics and cannot certify long-term stability.

As a separate scale check, keep the 16-atom 15 Å start, 65536 observations
and seed, but multiply the initial momenta in v0.1 units by 9/40 with
nearest-even rounding and correct net momentum on atom zero. This scales
K by about 0.05, placing E near 5 eV, the RM-1 energy per atom. Compare
v0.1 and v0.2 spans and end-window shifts as in G3. This short, small-N
comparison does not replace the hot gate or replicate 128-atom RM-1.
