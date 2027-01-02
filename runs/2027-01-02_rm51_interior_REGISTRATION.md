# RM-51 | Interior saddle search, PC 2027-01-02b

Supplement fixed during the primary computation. The eight requested path
peaks and both HOCO wells are known. In particular the EO entrance peak
has one unstable mode but descends to two reactant-labelled structures.
A lower intermediate can hide a second, internal saddle. EH has a direct
connection and NH has a large constrained error. Keep all primary starts,
results and scores. This additional search cannot rescue the original
gate. Do not mix method-specific estimates.

For every transfer except WH (same saddle as WO) run a second set of
unconstrained searches. Use H-transfer internuclear distances as starting
coordinates, with no reference energy used for selection. On the frozen
collinear spectator cut solve the two projected force equations from
all 25 pairs of offsets 0.05, 0.18, 0.31, 0.44, 0.57 Å added to the
initial D-H and final H-X lengths. Keep distinct roots in both offsets
[-0.10,0.80] with max projected residual <= 0.001 eV/Å and Hessian
eigenvalues on opposite sides of ±0.01 eV/Å². Deduplicate within
0.005 Å per coordinate in seed order. Skip a peak already within 0.01 Å
in each coordinate of the registered primary path peak. Use all remaining
roots as starts for the original full Cartesian search and its same
stationarity, curvature and downhill criteria. Report the outcome with
and without these extra starts. Keep signed energies, even below the
reactants. If one path passes through a complex, a saddle connecting
labelled graphs need not by itself predict the overall entrance barrier.
No new CO entry coordinate, law, fitting, or change to references.
Count against the same 14,400 CPU seconds.
