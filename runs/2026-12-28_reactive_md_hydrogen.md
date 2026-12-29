# RM-1 / RM-1b run | Molecules form, break and reach equilibrium

2026-12-28, Claude. Contract `docs/contracts/CONTRACT_ReactiveMD_v0.1.md`
(code [`archived: src/simtheory/contracts/reactive_md.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/contracts/reactive_md.py)), registration
`runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md` (committed before
the runs; Amendment 1 before any output was read; RM-1b added after RM-1's
result and before RM-1b ran). Runner `experiments/reactive_md_hydrogen.py`,
prediction `src/simtheory/chem_equilibrium.py`, figures
`experiments/reactive_md_figures.py`. Each 800,000-tick run of 128 atoms
took about 12 minutes on one core.

## Outcome in one paragraph

Hydrogen atoms on the ledger now bond into H2 molecules, the molecules
vibrate at the real frequency, break apart in hot collisions and re-form,
and only three-body collisions create them, as in nature. A cold gas of
atoms heats itself from 2,400 K to 11,000 K as bonds form; a hot gas of
molecules cools down as they break. Both settle on the same mixture (28.8
and 28.7 molecules), at the temperature the law of mass action predicts
(within 1.4%). Momentum, atom counts and reversibility were exact at every
one of 6.4 million ticks. Registered verdict: **RM-1 FAIL** on two gates.
The molecule count is 12% below the ideal-gas prediction (G4 allowed
10%), and one of four runs let its energy wander 0.53 eV against a 0.5 eV
band (G2). **RM-1b FAIL**: spreading the gas out did not make the
shortfall go away cleanly (-12%, -14%, -8%), so it is not only the very
high pressure.

![RM-1](../docs/figures/reactive_md_rm1.png)

## RM-1 gates (box 30 A, E = 40 eV)

| Run | E0 (eV) | N_H2 late mean | Prediction | T late (K) | Prediction | KE+PE span | exact |
|---|---|---|---|---|---|---|---|
| atoms seed 1 | 39.995 | 28.83 ± 0.31 | 32.72 | 11,203 | 11,135 | 0.526 | yes |
| atoms seed 2 | 39.995 | 28.71 ± 0.45 | 32.72 | 11,103 | 11,135 | 0.194 | yes |
| molecules seed 1 | 39.957 | 29.08 ± 0.34 | 32.72 | 11,289 | 11,134 | 0.301 | yes |
| molecules seed 2 | 39.957 | 28.27 ± 0.45 | 32.72 | 11,005 | 11,134 | 0.268 | yes |

- G1 exact identities: **PASS** (counts and momentum identical every tick).
- G2 energy band 0.5 eV: **FAIL** in atoms seed 1 (0.526 eV; a slow wander
  of +0.41 eV over 63 ps, no single jump above 0.04 eV). Others 0.19 to 0.30.
- G3 two starts agree: **PASS**, 28.77 ± 0.28 against 28.68 ± 0.28.
- G4 match prediction: **FAIL** on molecule count (-11% to -14%); the
  temperature part passes (-1.2% to +1.4%).
- G5 chemistry (Amendment 1): **FAIL** as written. 6.6% of samples show a
  bonded cluster larger than H2 (allowed 1%) and the largest seen had 9
  atoms in clusters at once (several simultaneous 3-atom groups; no
  4-atom cluster was checked by re-running). These are H + H2 encounters
  at the 0.42 eV exchange saddle, where the census sees both bonds;
  the 1% allowance was set without measuring how often that happens at
  11,000 K.

## RM-1b (molecules start, E = 40 eV)

| Box | Density (1/A^3) | N_H2 seeds 1, 2 | Prediction | dev | T seeds 1, 2 (K) | T pred |
|---|---|---|---|---|---|---|
| 30 | 0.00474 | (RM-1, all four) | 32.72 | -0.122 | | 11,134 |
| 38 | 0.00233 | 24.83, 25.71 | 29.31 | -0.138 ± 0.008 | 9,885, 10,081 | 10,251 |
| 48 | 0.00116 | 24.13, 24.20 | 26.24 | -0.079 ± 0.010 | 9,562, 9,543 | 9,452 |

- H1 shrinks monotonically: **FAIL** (box 38 is not below box 30).
- H2 |dev48| <= 5%: **FAIL** (7.9%).
- H3 temperature within 3%: **FAIL** for box 38 seed 1 (-3.6%); the
  other three pass.
- G1 exact: **PASS**.

![RM-1b](../docs/figures/reactive_md_rm1b.png)

## Diagnosis so far (not registered)

- Not the small-system ensemble. An exact microcanonical count for 128
  atoms (density of states with the bond-energy convolution) moves the
  prediction by 0.2%: 32.66, 29.25, 26.17 instead of 32.72, 29.31, 26.23.
- Inside the bond the sampling is right. Pilot histograms of H-H
  distances (box 30 seeds 5 and 7, box 48 seed 6, 200,000 ticks each)
  give ln g(r) + V(r)/kT flat to ±0.05 from 0.5 to 1.3 A: the dynamics
  populates the well exactly as Boltzmann's law says. The missing 8 to 14%
  is in the balance between bonded pairs and the rest of the gas, and the
  excess appears at 1.35 to 1.7 A, where a third atom feels a partly
  saturated partner.
- Leading suspect: non-ideal gas from the bond-order interactions (a free
  atom near a molecule is repelled, and two free atoms at 1.3 to 1.7 A
  attract). The box 38 point is very temperature sensitive (1% in T is 5%
  in the count), which can hide a monotone trend at this sample size.
- The decisive next test is a much more dilute gas run much longer (box
  70 or more, millions of ticks), which needs a faster kernel or many
  cores.

## Water (demonstration, not registered)

`experiments/reactive_md_water.py`, 64 H + 32 O atoms, box 20 A, starting
at 1,500 K, 600,000 ticks (48 ps), seeds 1 and 2.

- Closed box: the gas heats to about 12,500 K and sits as a hot mixture
  of H, O, OH, H2, O2 and a few H2O, as real hydrogen-oxygen does that hot.
- Losing heat to 3,000 K (weak-coupling rescale in integers, with the
  removed energy booked to a surroundings account; KE + PE + surroundings
  spanned 0.26 eV over 48 ps, re-run after a review fix to the sampled
  kinetic energy; dynamics and census identical): water becomes the main product, 19 to 20 H2O out
  of a possible 32, with 11 to 13 H2 and 5 to 6 O2 left over and 1 to 3 OH.
  The leftover H2 and O2 do not react further in 48 ps, which is also
  true of real H2/O2 below ignition chemistry time scales.
- Exact identities held in all runs (with the cooling harness keeping
  total momentum exactly zero).

![Flame](../docs/figures/reactive_md_flame.png)

## Reproduce

```
python experiments/reactive_md_hydrogen.py --start atoms --seed 1 --steps 800000 --out a1.json
python experiments/reactive_md_hydrogen.py --start molecules --seed 1 --steps 800000 --box 38 --out b38-1.json
python experiments/reactive_md_hydrogen.py --summarize a1.json ...
python experiments/reactive_md_water.py --seed 1 --steps 600000 --cool-to 3000 --out c1.json
python experiments/reactive_md_figures.py --rm1 ... --rm1b ... --water w1.json --flame c1.json
```

Final roots (state after 800,000 ticks): atoms-1 d5a2a5d8..., atoms-2
c40fd36d..., molecules-1 ead56059..., molecules-2 ab6554c3....
