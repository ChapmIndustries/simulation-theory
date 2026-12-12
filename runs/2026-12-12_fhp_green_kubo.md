# Green-Kubo prediction of the viscosity growth rate, and a held-out test

Run 2026-12-12 (11:04 ET hourly run, Claude). Script `experiments/fhp_green_kubo.py`, preregistered in commit 7880da3
before any run on seeds 100..131 and 200..207. Kernel `experiments/c/fhp_kernel.c`; tests `tests/test_fhp_kernel.py`.

## Addendum A1, written after the Green-Kubo part finished and BEFORE any shear-wave result was read

(Committed while the shear-wave jobs were still running; no shear output had been opened. Not part of the
preregistration; recorded so that the alternative below is on file before the data that can test it.)

The Green-Kubo data show something the preregistration did not anticipate. The registered window 32..128 gives
A = 0.0036 ± 0.0013, but later windows give A = 0.0004 ± 0.0021 (48..192) and 0.0005 ± 0.0024 (64..256), and the
running Green-Kubo sum is flat from t = 64 to t = 512 (0.6995, 0.6998, 0.7003, 0.6977; each ± 0.002 to 0.005). So
the registered window still contains a kinetic transient that decays more slowly than the Boltzmann rate assumed
when the window was chosen. The registered number stands for test P; the honest reading is that the true 1/t tail
is small (compatible with the continuum estimate A_mct = 0.001) and that the viscosity has essentially converged to
about 0.700 by t = 64.

That raises a competing explanation for the earlier "logarithmic rise": every wavenumber measured so far has a
cutoff time 1 / (nu k^2) far beyond 64 ticks, so on the Green-Kubo evidence all of them should already see nu =
0.700 if time were the only thing that mattered. They do not (0.688 at k1, 0.699 at k2). A wavenumber-dependent
viscosity of generalised hydrodynamics, nu(k) = nu_inf (1 - xi^2 k^2), fits instead: the two published L = 512
points give nu_inf = 0.7033 and nu_inf xi^2 = 4.81 (xi about 2.6 lattice units, the order of the mean free path),
and nu_inf agrees with the Green-Kubo plateau 0.700 ± 0.003 measured with no flow at all.

Predictions for the held-out point k3 = 0.0142 (L = 512, m = 1), fixed here:

| model | nu(k3) - nu(k2) |
|---|---|
| H-log: logarithmic rise with the exploratory b = 0.0165 | +0.0114 |
| H-gk: registered Green-Kubo prediction, 2A ln 2 | +0.0050 ± 0.0017 |
| H-k2: nu_inf (1 - xi^2 k^2), constants from the published points | +0.0029 |

and for the three-point slope b_meas: 0.0167 (H-log), 0.0072 ± 0.0025 (H-gk), 0.0105 (H-k2). The step
nu(k3) - nu(k2) is the sharper discriminator. Rule: a model is "excluded" if its value lies outside the 95% CI of
the measured step, "compatible" otherwise.
