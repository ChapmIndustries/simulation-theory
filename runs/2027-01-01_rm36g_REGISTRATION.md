# RM-36g | NC | Nitrogen competition at 2000 K

Base 80168999593e0d7bd382f6ab97765fea651fa8fe, 1 January 2027.
Freeze locally by SHA-256 before any new dynamics, comparisons or tests.
Prior information includes RM-36d N+OH, the RM-36e gates and exposure,
and RM-36f histories and corrected N+NO beam (3.705 times Baulch).
Expect an ordinary isolated OH rate, preferential depletion of binding
N in boxes, and at least one excessive N sink. The intervention is a
single attempt. No optimisation on either old or new box results.

## Beam and decision

Use the mixed integer driver with the usual stagger correction, no bath,
26 Å cube, 2048-phase segments, 5000 fs limit rounded up to a block,
vacuum guard, work audit every phase, 0.1 eV correction limit, Python
endpoint checks and exact momentum. Launch N from 4 Å, azimuth uniform,
uniform projected area, flux energy Gamma(2,kT), independent classical
canonical inner diatom, isotropic, all rotational/vibrational momenta,
zero total momentum. Use RM-36d atom_launch for OH. Use its HH analogue
and qct.sample_air style radial rejection on NH and N2. Inner radii
1.30, 1.10, 1.35 and 1.45 Å for OH, H2, NH, N2. bmax 4 Å except 2.8 Å
on H2 (well outside 1.85 + 1.10/2). Use 4 Å for exit for all. No
discard of small or slow impacts. Require isolated receding fragments
beyond all cross stencils. Keep exchanges, guard, deadline, return,
alternative and primary products distinct. Do not count graph touches.
N on N2 partner change scores exchange with zero net free N consumed.
N on NH forming a different NH counts as exchange only.

Law 25 in order of stream j = 0..3 for OH, H2, NH and N2 has
4096, 12288, 4096 and 2048 launches. Law 24 repeats all 4096 OH
launches, paired. RNG seed = 360700000000000000 + j*10000000 + i,
i zero-based, use that seed for immutable marks too (no conditioning).
Estimate k = pi bmax² mean thermal relative speed times success fraction,
with Å³/fs to cm³/s factor 1e-9. Wilson 95% intervals and worst case
upper including every unresolved trajectory. Ratios to these fixed
cm³ molecule⁻¹ s⁻¹ targets, T = 2000, no additional spin factors.

- N + OH → NO + H. Baulch et al. 2005 Table 4.1 p. 786,
  DOI 10.1063/1.1748524, 1.8e-10 T^(-0.2).
- N + H2 → NH + H. Zhang and Truong JCP 113 (2000) 6149,
  2.33e14 exp(-30.83/(0.00198720425864 T))/6.02214076e23.
- N + NH → N2 + H. Caridade et al. 2007, as tabulated by
  Loison (KIDA 1443), 7.3e-11 (T/300)^0.094. Both latter targets
  are theory. Report alternative comparisons as sensitivity only.
- N + N2 → N2 + N. No binary sink coefficient. Separate persistent
  three-atom complexes from net consumption. Check box N partner
  exposures and distinguish exchanges from changes in molecule counts.

Use a threefold screen. Require the lower bound above 3 times target
for a clear excess or worst-case upper below 1/3 for a clear deficit.
Priority for a single law-30 intervention is excessive H2, excessive
NH, clearly deficient OH, otherwise the already failed N+NO beam
in RM-36f. In the last case preserve the forward OH surface. Classify
uncertain rates as such. Do not rescale forces globally or multiply
observed yields. Pin the exact candidate, its independent validation
beam and test criteria in a supplement before its first computation.
Use only 0x434D001D and a dedicated module. Target validation is
separate from the mixed endpoint. Do not iterate after seeing it.

## Primary mixed endpoint

Reuse the RM-36e recipe, no change to its rates, observation or band.
Use law 30 with draws 0–3, 4–7 (historical addresses) and 8–11
(prospective) in three distinct four-box panels. No replacement.
Placement 363231+1000*d, bath +1, marks +2. H2 22, O2 24, CO 24, N2 8,
OH 23, N 16 and O 8 at 2000 K, side 18 Å. Preserve 2048-phase bath,
pre-refresh reads at 262144, 524288, 786432, 98304 eight-phase blocks,
species, impulse, energy, recoil, heat and correction checks, native
against Python. Bind the new chains to the supplement including this pin.
Require final isolated NO in the registered inclusive RM-36e interval
in EACH panel (31.74775089464453 / 2 to twice that mean, 16–63 whole
molecules). Report pooled replay as a secondary check scaled to eight.
A completed miss fails. Require every panel complete for PASS.
Report free N, NH, N2, the exposure integral of N times OH and the
fraction with connected N marks. Compare actual OH episodes to the
frozen rate times observed pair-time. Other checkpoints are diagnostic.
No fitted collider change. A pass is a screen, not physical validation.

## Regression and budget

Parameterize the initial collider census and volume, preserve the
registered fixed-collider convention. Expect both MF single mutants to
fail dedicated tests. Regenerate e and f tables from the affected
pipeline with byte comparisons in separate folders. Prioritize all
mixed histories and reference-dependent outputs, then independent
RM-36f vacuum control batches as budget allows. Use the 14400 CPU s
cap across workers, never replace missing output with a scored success.
Report incomplete checks and separate unchanged-input hashes from
actual recomputations. Raw shot streams outside the repo, give hashes.
