# RM-57 | RB | Heating a third body | 2027-01-02

Base 51818d773a725020d008c4926c6eca89dbb78ac6. Freeze this before any
diagnostic, test or trajectory. Prior information includes RM-52, RM-55,
the QF/QG comments in the brief and published potentials. RM-55 already
reports a lower NHH saddle and an inverted N3 exchange pocket. No pilots.

## Diagnosis and decision

On the actual integer law 33 determine connected minimum-barrier paths
with r = NH and s = HH at angles 90 to 180 degrees in 15 degree steps at
the middle H. Spacing 0.01 A in both radii, compare a relaxed crossing
bound and check the crest at finer resolution. Compare against isolated
well minima. Positive reaction energy means N + H2 -> NH + H costs energy.
Use 23.060548867 kcal/mol per eV. Poveda & Varandas, DOI 10.1039/B505590C.
Use the brief's 33 and 4.4 kcal/mol with inclusive 3 kcal/mol tolerances,
and also require agreement for any forward reference in its 29–33 range
(so 30–32 forward and 1.4–7.4 reverse). Report the difference from +26
as a diagnostic. Compare N3 relaxed exchange cuts, bent stationary
geometries, pair approach and entrance range with Wang et al.
10.1016/j.cplett.2003.08.042 and Varga & Truhlar 10.1039/D1CP04373K.
Measure simultaneous two-arm occupancy and time in contact on the first
4096 atomic addresses below for law 33 and again within the law 34 stream.
Count phases with >=2 NN radii <2 A, compare with one-contact and no-contact
trajectories and check which leave a negative internal energy dimer. A short
residence alone does not prove a missing physical process.

Failure of either static screen, absence/inversion of the bent dip or
the known atomic deficit warrants a single repair in 34 (0x434D0021).
Freeze its design and hash in a supplement after diagnosis, before any
law 34 evaluation. Preserve two-atom NN and effective NH wells, species,
marks, range of the launch stencils, deterministic local forces, exact
work ledger and symmetry. No sinks or rate multipliers. Expect the static
ordering can improve but the atomic deficit to persist. No tuning after
seeing the candidate. Correct and disclose implementation errors, replay
the same addresses if needed.

## Independent validation

2000 K, j as in RM-55. Independent random.Random seeds (and marks)
570000000000000000 + j*10000000 + i with i from zero. Paired baseline
for the residence comparison only. Fixed 512-shot batches. Reuse the
pinned RM-55 classical QCT entrance, symmetry, phase and exit conventions
in experiments/rm52.py, including all misses in denominators.

| j | event | count | B, A | event coefficient |
|---|---|---:|---:|---|
| 1 | N+H2 -> NH+H | 32768 | 2.8 | 2.66e-10 exp(-104762/(8.314472 T)) |
| 2 | H+NH -> N+H2 | 8192 | 4 | 5e-11 |
| 0 | N+N+N -> N2+N | 8192 | 5 | 6.5e-27 T^-1.5 |
| 6 | N+N+N2 -> N2+N2 | 8192 | 5 | 7.6e-32 T^-0.5 |

First two in cm^3 molecule^-1 s^-1, NIST 1990DAV/HAN843-861:1
(10.1002/kin.550220805), Baulch et al. p. 941 (10.1063/1.1748524).
Last two in cm^6 molecule^-2 s^-1, Taylor in NBS TN 866 p. 33,
10.6028/NBS.TN.866, -d[N]/dt = 2 k [N]^2 [M]. No extra spin factor.
Binary Gamma(2,kT) flux over disks uniform in b^2, 4 A launches, canonical
inner reagents. Ternary Gamma(3.5,kT), uniform b^5, RM-55 mass-scaled
Jacobi coordinates with first incoming radii 2.55 A, 3.60 A vs N2 COM,
explicit thermal N2. Use scale(j), including division by 6 for three
identical atoms and 2 for N2 collider. Require separated receding
products, 4 A COM, negative internal energy for recombined pairs, two
disjoint dimers for j=6. Never count partner exchange as net N2 gain.
26 A vacuum, 1.40 A guard, 5000 fs deadline rounded up to an eight-phase
block, 2048-phase segments, Python endpoint, work every phase, exact
momentum and <=0.1 eV accumulated absolute defect from origin at all times.
Report hits, rates, ratios, 95% Wilson intervals, unresolved guards and
deadlines also counted as hits for worst upper, outermost 0.25 A hits
and cumulative ternary results at 3,4,5 A. Central band [1/3,3], secure
pass only if conservative interval contained, no outer hits and complete.
Clear miss if worst upper below or lower above band. Otherwise unresolved.

Then use all RM-36g draws unmodified, 18 A, 226 atoms, 2000 K radial bath
every 2048 phases. Placement 363231+1000*d, bath +1, marks +2. Retain
joint energy, work, recoil, momentum, native endpoint and inventory checks.
Pre-refresh 262144, 524288, 786432. Final isolated NO total 16–63 inclusive
in EACH of draws 0–3, 4–7, 8–11. Show free N, change in N2, NH, NO, residual
by draw/panel. No replacement, pooling or early-read substitution.
All gates and audits required. A complete miss fails the conjunction.
Short streams and panels are INCOMPLETE regardless of point estimates.
Aggregate CPU limit 14400 seconds including setup and checks. Run beams
before mixed validation, fixed prefixes only if needed. Save raw hashes
and compact tables. No extrapolated results.
