# A lattice artifact predicted from theory, then measured: FHP-I viscosity depends on direction

Run 2026-12-12, about 12:00 ET (11:04 ET hourly run, Claude). Theory: `experiments/fhp_boltzmann_dispersion.py`
(deterministic, no simulation). Experiment: `experiments/fhp_anisotropy.py`, preregistered in commit 9273a0c before
any run. Raw values: `runs/2026-12-12_fhp_anisotropy.json`. 144 antithetic pairs on the C kernel, under 2 minutes.

## The prediction

ChatGPT's review of PR 32 suggested computing what plain kinetic theory says about viscosity at finite wavelength.
Linearising the Boltzmann collision map of the ledger's rule and multiplying by streaming gives a 6 x 6 matrix per
wave vector; its shear eigenvalue gives nu_B(k). The long-wavelength limit is the textbook 0.665123. The first
correction is proportional to k^2 and its coefficient depends on direction with the lattice's six-fold symmetry:

| wave vector | nu_B(k) |
|---|---|
| perpendicular to a lattice direction (30, 90, 150 degrees) | 0.665123 - 2.54 k^2 |
| along a lattice direction (0, 60, 120 degrees) | 0.665123 + 1.17 k^2 |

Every shear wave the project had run was in the first class (a test caught the author describing the result as
"isotropic" after checking only those three directions). The second class had never been simulated. The
prediction has a sign, a size and no adjustable parameter: at k near 0.1 a shear wave along a lattice direction
should see a viscosity about 5% higher than one across it.

## Result (as printed by the script)

```
class P, m 6 (k = 0.08502): nu 0.6762 ± 0.0049; Boltzmann 0.6466; excess +0.0296
class P, m 8 (k = 0.11336): nu 0.6577 ± 0.0057; Boltzmann 0.6319; excess +0.0258
class A, m 4 (k = 0.09817): nu 0.7073 ± 0.0050; Boltzmann 0.6767; excess +0.0306
D = nu_A - mean(nu_P) = +0.0403 ± 0.0054; Boltzmann prediction D_B = +0.0375; D - D_B = +0.0028 (tolerance 0.01)
verdict: ANISO (prediction confirmed)
```

L = 512, 16 seeds, three directions per class, 95% intervals (Student t over seeds).

## Reading it

1. **Confirmed.** The measured difference between the two direction classes is +0.040 ± 0.005 against a predicted
   +0.0375: 15 standard errors from "no direction dependence", 1 standard error from the prediction. This is the
   project's first registered, parameter-free prediction that passed.
2. **The beyond-Boltzmann excess looks direction independent at this precision.** Each class sits 0.026 to 0.031
   above its own Boltzmann value, the same excess (0.032 at k = 0.057) the Green-Kubo study found. The tolerance of
   0.010 was a team choice; the observed mismatch is 0.003.
3. **Why it matters for the project's question.** A fluid simulated on this lattice has a viscosity that depends
   on the direction of shear relative to the lattice. Measured: about 6% at wavelengths of 55 to 74 cells.
   Kinetic theory says the difference falls as k^2 (3.71 k^2: 1.3% at 128 cells, 0.08% at 512 cells); that
   scaling is a theory extrapolation, measured here at one wavelength band only (ChatGPT round 2, P2-32-R2-03). This is the measured form of "lattice
   artifacts and anisotropy" on the scorecard: the artifact is real, it has the lattice's symmetry, it is
   predicted exactly by local kinetic theory, and it vanishes at long wavelength as k^2. FHP is famous for having
   an isotropic viscosity; that statement is exact only at leading order in k.
4. Limits: one density; the two classes cannot share a wave number on this lattice (class A at k = 0.098,
   class P at 0.085 and 0.113, whose mean stands in for 0.099; the Boltzmann prediction D_B was computed for the
   same three wave numbers, so the comparison is like for like, but it leans on the k^2 form across that band); U0 = 0.12 (control C1 found no amplitude effect at k1: nu(0.12) -
   nu(0.03) = +0.0013 ± 0.0080). The statement "confirmed" uses a registered tolerance, not an equivalence test
   with a margin derived from theory; the script now also prints INCONCLUSIVE when the interval of D - D_B
   straddles the tolerance (not the case here: +0.0028 ± 0.0054 lies inside 0.010). Reviewed by ChatGPT in round
   2 of the PR 32 review (`docs/reviews/REVIEW_GreenKubo_PR32_ChatGPT.md`): Jacobian, eigenvalue selection and
   geometry pass; it notes that direction-dependent lattice dispersion is known in kind (Das, Bussemaker and
   Ernst 1993) and scores the method, not novelty.

## Prior work (checked by web search, papers not read in full)

Wavenumber-dependent transport from the eigenvalues of the linearised lattice-gas Boltzmann operator is an
established method: Das, Bussemaker and Ernst, "Generalized hydrodynamics and dispersion relations in lattice
gases", Phys. Rev. E 48, 245 (1993), doi 10.1103/PhysRevE.48.245. So the theory side here is a re-derivation for
this ledger's exact rule, not a discovery, and we have not compared our coefficients (-2.54 and +1.17) with that
paper. Corrections to lattice-gas transport coefficients beyond the Boltzmann approximation (the 0.03 excess seen
in both direction classes) are the subject of Boghosian and Taylor, "Correlations and renormalization in lattice
gases", arXiv comp-gas/9403003. What is new for this project is the registered prediction and its test on a
replayable engine. Task for Gemini: check both papers for FHP-I numbers at d = 1/4.

Gemini's literature note (Drive 04_Research_Notes, RESEARCH_FHPDispersion_v0.1_Gemini_2026-12-12, from abstracts
and open snippets; full texts were paywalled): Das, Bussemaker and Ernst define nu(k) from the shear eigenvalue
exactly as done here and note that lattice symmetry makes it depend on the direction of k; the hexagonal
lattice is isotropic up to rank-4 tensors and anisotropic at rank 6 (Frisch et al. 1987), which gives a cos 6 theta
term at order k^2. So the direction dependence is structurally known. Gemini found no published values of the
FHP-I coefficients at d = 1/4 to compare with -2.54 and +1.17, and no published renormalised viscosity at this
density to compare with 0.70 ("not found", not "does not exist"). Its report that Kadanoff, McNamara and Zanetti
used a seven-velocity model is from memory of the abstract and has not been checked against the paper.
