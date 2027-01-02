# RM-55 | QE | Free N at 2000 K | 2027-01-02

Base 33ca732e0bf3db137ad1c046fdf7de826c0cc499. Hash this file locally before
the surface survey, any new law or any new trial. Prior information includes
the published RM-52 misses, passing oxygen controls, loss of 172/192 free N,
the RM-36g protocol and the formulas in the source. No pilot dynamics.

## Potential survey and single intervention

Compute relaxed paths on the actual law-30 integer evaluation. Forward is
N(4S) + H2 -> NH(X) + H. Vary both transferring distances, test bent access,
locate the bottleneck and reverse it. Compare the electronic difference and
linear saddle with Adam et al. DOI 10.1063/1.1862615, Tables II and III
(av6z +26.95 and +2.323 reverse in kcal/mol). Distinguish enthalpy and
zero-point terms. Check N2 pair depth, range, entrance and a third N.
Expect correct separated wells but excessive exchange cost and/or incorrect
angular dependence. An error above 2 kcal/mol in either barrier or a
spurious lower path warrants a local repair. Preserve good wells and
unchanged species sectors. Freeze the candidate in a supplement after
static diagnosis/design and before testing the new law in dynamics.
No fitting to rates, retuning after validation, changes to laws 25 or 30,
or implicit stabilization. A poor rate alone does not specify a force.
Use only 33 / 0x434D0020. Compare on the same static diagnostics.

## Isolated QCT, independent immutable addresses

Use j, i zero-based. RNG random.Random(550000000000000000 + j*10000000 + i),
same seed for preparation marks. No conditioning, replacements or bath.
512-row batches. For j=0..5 use exactly the RM-52 target functions, launch
prescriptions, channel predicates and units (including alternative products).
For clarity, n, radius in Å and event coefficient at T=2000 are as follows.

| j | Reactants | n | B | reference |
|---|---|---:|---:|---|
|0|N+N+N|16384|5|6.5e-27 T^-1.5|
|1|N+H2|32768|2.8|2.66e-10 exp(-104762/(8.314472 T))|
|2|H+NH|8192|4|5e-11|
|3|O+NH to NO+H|4096|4|1.16e-10|
|4|OH+NH to NO+H2, N+H2O or H+HNO|8192|5.1|8e-11|
|5|N+OH to NO+H|4096|4|1.8e-10 T^-0.2|
|6|N+N+N2|16384|5|7.6e-32 T^-0.5|
|7|N+N+Ar|16384|5|4.4e-31 T^-0.82|

Binary units cm^3 molecule^-1 s^-1, ternary cm^6 molecule^-2 s^-1,
event rate k3 [N]^2[M], with two atoms lost per event. References as
in RM-52, N2 as in RM-36g Taylor NBS TN 866 p. 33 (10.6028/NBS.TN.866),
Ar from Bortner NBS TN 484 p. 14 (10.6028/NBS.TN.484), provisional
interpolation. No extra multiplicity. Binary projected disks with
E/kT ~ Gamma(2,1), classical internal canonical sampling, 4 Å launches
and exits (5.2 for j=4), k=pi B² sqrt(8 kT/(pi mu)) times hit fraction,
converted from Å³/fs by 1e-9.

For all ternaries use relative coordinates x=(r1-r2)/sqrt(2),
y=sqrt(2M/(2m+M)) ((r1+r2)/2-r3), m=N mass, M collider mass, r3
the collider COM. Zero COM momentum. Isotropic six-velocity with
E/kT ~ Gamma(7/2,1), transverse uniform five-ball b^5/B^5 uniform.
Multiply the hit fraction by
(1+2m/M)^(3/2) / s * (8 pi²/15) B^5 sqrt(2 kT/m) Gamma(7/2)/2 * 1e-33
using Å, fs and the repository mass conversion. The first power is
the position Jacobian, s=6 for three indistinguishable atoms, else 2.
Take the first free-line incoming sphere, 2.55 Å for atoms, 3.60 for
N versus N2 COM, 4.60 for N versus Ar. Lines missing all are misses.
Sample an explicit N2 collider as a canonical Morse dimer inside 1.45 Å
with rotation and vibration. Use the empirical N-Ar Morse parameters
in Shui et al. DOI 10.1063/1.1674368, Table I, 200 K well, 3.18 Å,
1.49 per Å, smooth switch from 3.5 to 4.5 Å, inert Ar mass 40907/1024.
No substitution of an oxygen or a fixed scatterer.

Score one event for separated receding N2 + M (4 Å COM or more and
outside force range, 5.6 Å for Ar), using negative isolated internal
energy and pair radius inside 2 Å. For N2 require two disjoint bound
dimers, any pairing. One surviving dimer and two outgoing atoms,
including identity exchange, carry zero net recombination. Require all
fragments separated and receding for a resolved scatter. Preserve
analytic misses, launch guards, guards and deadlines separately.
Report outer 0.25 Å hits and cumulative ternary estimates at 3,4,5 Å.
The finite aperture cannot exclude delayed encounters outside it.

Use 26 Å periodic vacuum with pre-image guard (1.40 Å face margin,
2.40 with Ar), exact total momentum, stagger correction, work every
phase, Python endpoint comparison each 2048 phases or earlier stop,
peak absolute energy correction <=0.1 eV, 5000 fs rounded up to
eight phases. Evaluate exits before guard at segment ends. Keep
every address in denominator. Report point ratios and 95% Wilson
limits, including a second upper limit with all unresolved as hits.
Central gate [1/3,3] inclusive, secure pass requires the entire
conservative interval inside, clear slow if worst upper below 1/3,
clear fast if lower above 3, otherwise indeterminate if insecure.
Require all eight secure, complete, no outer hits for isolated PASS.

## Mixed endpoint and custody

Rerun law 33 on the identical RM-36g recipe, species counts, bath,
seeds, phase audits and pre-refresh reads (262144,524288,786432).
Use draws 0–3,4–7,8–11 separately. Each must end with 16–63 NO.
Give free-N balance per draw and panel at every read, reporting
16 - free N = 2(N2 - 8) + NH + NO + other bound N. Reuse the
RM-36g 5 fs / 50 fs accounting. Distinguish net stocks, graph spells
and NO episodes. Compare with published law 30 without replacing
the reference network. Overall PASS requires both screens and audits.
Expect at least atomic-N stabilization to remain difficult.

Four CPU hours aggregate incl. workers. Preserve all three panels,
the five requested beams and three controls. If needed keep fixed
stream prefixes and mark incomplete, never passing them. Report
any implementation faults, preserve failed logs, only rerun identical
addresses after fixing them. Raw per-shot and box traces in scratch,
digests and compact summaries for handoff.
