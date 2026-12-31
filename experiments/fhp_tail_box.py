"""Preregistered: is the long-time tail of the FHP-I stress correlation there, at the size mode coupling predicts?

Where this stands (runs/2026-12-12_fhp_green_kubo.md, _fhp_staggered.md): the estimate for this lattice is a tail
c(t) -> A / t with A = 0.00105 (ordinary shear and sound modes 0.00070, staggered modes 0.00035). Every
measurement so far was compatible with it and with zero (best bound: A = 0.0005 +/- 0.0024, lags 64..256, 4.8e7
ticks). Grok's condition for a science score of 9 is to see this tail or rule it out with a registered measurement.

Two obstacles, and how this run gets round them.

1. NOISE. The noise of c(t) depends on the number of ticks, not on the box. So the run uses small boxes and a new
   bit-packed kernel (experiments/c/fhp_kernel_bits.c, 64 cells per word, correlation sums accumulated in C in exact
   integers): about 1,000,000 ticks per second per core at L = 128 and 2,800,000 at L = 64 on this machine
   (AVX-512), against 30,000 for fhp_kernel.c at L = 128.

2. A small box has no 1/t tail: it has a discrete set of slow modes. So the prediction is not "A / t" but the
   finite-box sum, with every wave vector of the box, and it has no free parameter (THEORY below). In a box the
   kernel is predicted to wobble (sound modes go round the box) and to die when the slowest modes have decayed, and
   it depends strongly on the box: at lag 128 the prediction for L = 128 is eleven times that for L = 64.

   That box dependence removes the second obstacle too: the slow transient at lags 8..64 that spoiled the first
   registered tail window (PR 32). A transient made by collisions within a few cells is the same in both boxes, so
   the DIFFERENCE c_128(t) - c_64(t) does not contain it. (Assumption, stated: the transient is local, that is,
   independent of the box at these sizes. Hydrodynamic modes are the only known box-dependent contribution.)

THEORY (leading-order mode coupling in a periodic L x L box; Claude's derivation, 2026-12-12, to be reviewed)
  Stress quadratic in the slow fields:  J_ab = (g / rho) sum_x p_a p_b  (p momentum per cell, g = (1 - 2d) / (2 (1 -
  d)) = 1/3, rho = 6d, <p_a p_b> = chi delta_ab, chi = 3 d (1 - d)), plus for each lattice axis a the staggered part
  (v / 2) sum_x theta_a(x)^2 along j_a (v = -1/6, <theta^2> = chi_s = 4 d (1 - d); PR 36). Gaussian fields, Wick:

      c_xy(t)  = (g^2 chi / rho^2) (1/N) sum_{k != 0} [G_xx G_yy + G_xy^2]
               + (v^2 chi_s^2 / (2 chi)) (1/N) sum_a j_{a,xy}^2 sum_{q != 0} s_a(q)^(2t)
      c_n(t)   = (g^2 chi / rho^2) (1/N) sum_{k != 0} (1/2) [G_xx^2 + G_yy^2 - 2 G_xy^2]  +  same with j_{a,n}^2
      G_ab(k, t) = (delta_ab - k_a k_b / k^2) |l_T|^t + (k_a k_b / k^2) |l_S|^t cos(arg(l_S) t)

  c_n is the kernel of (J_xx - J_yy)/2; c(t) is the mean of the two, as in fhp_green_kubo. l_T(k), l_S(k) are the
  shear and sound eigenvalues of the linearised Boltzmann tick M(k) = diag(exp(-i k.c_i)) C at the box's wave
  vector k, and s_a(q) the staggered eigenvalue at K_a + q (fhp_boltzmann_dispersion, fhp_staggered). Modes that are
  not slow (|eigenvalue| <= 0.9, or a staggered branch that has turned complex) are dropped: they are below 1e-6 by
  lag 64. For N -> infinity the sums become the integrals behind A = 0.00070 + 0.00036 (tested).
  Measured corrections to Boltzmann, applied to the decay rates only (ln |l| -> scale * ln |l|): ordinary modes
  scale 0.704 / 0.665123 = 1.0585 (viscosity plateau, PR 32); staggered modes 1.025 (PR 36). Sound damping is taken
  to scale like the viscosity (FHP-I has no bulk viscosity in Boltzmann theory). The unscaled template is reported
  as a sensitivity check.
  The k = 0 terms are absent because the runs start with total momentum exactly zero AND all three total staggered
  momenta exactly zero (new start state, `equilibrium_zero`); both are conserved exactly, so no constant stress.

RUN
  Boxes L = 128 and L = 64, density 1/4, start state `equilibrium_zero`, burn-in 4,000 ticks, then T = 4,000,000
  ticks per seed, c_xy(t) and c_n(t) for lags 0..512 from all time origins (exact integer sums in the kernel).
  L = 128: seeds 1000..3999 (3,000 seeds, 1.2e10 ticks).  L = 64: seeds 10000..15999 (6,000 seeds, 2.4e10
  ticks). Sized from the pilot's noise (below) for a 95% half-width of about 0.35 on R1 and 0.3 on R2.
  Per seed and template m(t): amplitude a = sum_t m(t) c(t) / sum_t m(t)^2 over the window (least squares, no
  intercept), c the mean of the two stresses.

TESTS (95% intervals: Student t over seeds; Welch for differences)
  G0 (normalisation, both boxes, must pass or everything below is void): |c(0) - 1/4| <= 0.001; total particle
     number and momentum of the final state exactly as at the start for every seed.
  T1 (primary; free of any local transient): window 32..256, template m = pred_128 - pred_64.
     R1 = mean_seeds a(L = 128) - mean_seeds a(L = 64). Prediction R1 = 1; no box-dependent slow part: R1 = 0.
  T2 (single box, late window): L = 128, window 96..384, template pred_128. R2 = mean a. Prediction 1; no tail 0.
     Not transient-free: a transient surviving to lag 96 would push R2 up.
  Reading rule, each test: SEEN if the interval excludes 0 and contains 1; ABSENT if it contains 0 and excludes 1;
     MISMATCH if it excludes both; UNDECIDED if it contains both. If the half-width exceeds 0.5 the test is also
     marked UNDERPOWERED.
  Overall: "tail seen at the predicted size" only if T1 is SEEN and T2 is not ABSENT. "Ruled out at the predicted
     size" only if T1 is ABSENT. Anything else is reported as it falls.
  Reported, not tests: R on the unscaled (pure Boltzmann) templates; T2-style amplitudes for L = 128 on 64..256 and
     128..512 and for L = 64 on 48..192; the two stresses separately; the local transient c_L(t) - pred_L(t)
     averaged over lags 32..64 in each box (the assumption behind T1 says the two agree); the plain 1/t fit A on
     64..256 for comparison with earlier runs; the Green-Kubo sum to lag 512 for each box.

PREREGISTRATION: this file, the kernel and tests/test_fhp_tail_box.py, tests/test_fhp_kernel_bits.py were committed
before any run on seeds 1000..3999 or 10000..15999. Pilots before the commit: kernel timing and bit-exactness on
throwaway states; seeds 900..931 (L = 128) and 950..981 (L = 64) with T = 1,000,000, run on an earlier draft of the
kernel (same rule, tie-bit words laid out differently), for timing, an end-to-end check, and the noise per seed.
What was seen: the full analysis for the first four seeds of each box (R1 = 7 +/- 28, R2 = 2 +/- 7: no
information), and the standard deviation per 1e6-tick seed of the registered amplitudes (14.1 and 17.7 for T1's two
boxes, 14.7 for T2), which set the number of seeds. The existing L = 128 data of PR 32 (8e6 ticks, A = 0.0009 +/-
0.0049) had been seen. The windows were chosen before the pilot and not changed after it. Team decisions (Chris may
override): windows, the 0.5 power rule, the two boxes, the decay-rate scales.

AMENDMENT 1 (committed while the run was in progress and before any registered result was computed or read;
prompted by the outside reviews of the registration: ChatGPT P1-TAIL-01..05, P2-TAIL-06..08, Grok P1). The run, the
seeds, the windows, T1, T2 and the original reading rule above are unchanged and are reported as registered. This
is a pilot-informed preregistration: the pilot amplitudes listed above were seen; production seeds are separate.
Added, all computed by `amendment_lines`:
  S1 (theory sensitivity, P1-TAIL-01 and -03): a second template from the FULL linearised propagator of the
     occupations, G_ab(k, t) = V M(k)^t V^T / 3 (V = the channels' Cartesian velocities) and, for the staggered
     field, w_a (S_a M(q))^t w_a / 4, with no eigenvalue cutoff and no projector approximation
     (`prediction_full`). The sum keeps the registered restriction |k| <= 0.7, and that restriction is physics, not
     convenience: summed over the whole Brillouin zone the momentum propagator would count the staggered modes a
     second time (a staggered momentum IS momentum at wave vector K_a) and with the wrong vertex, g / rho instead
     of the measured v / 2; the first draft of this amendment did that and gave a kernel that never decays. The
     cutoff is varied instead (0.5 and 1.0). The full form is unscaled Boltzmann, so it is compared with the
     registered UNSCALED template: R1 and R2 against both, and the ratio of the templates' norms on each window. A
     difference between them measures the error of the hydrodynamic-projector approximation.
  S2 (P2-TAIL-06): R1 and R2 with the sound damping scaled by 1.0 and by 1.12 instead of 1.0585.
  C1 (P1-TAIL-02; is the transient really the same in both boxes?): mean over lags 8..31, which are outside every
     test window, of [c_128 - c_64] - [full_128 - full_64], with its 95% interval. T1's assumption predicts 0. If
     the interval excludes 0, T1 is reported with the flag CANCELLATION NOT SHOWN.
  G1 (P1-TAIL-05): exact replay of one seed in 100 of each box (seeds divisible by 100) with the kernel's state
     output; the final state must have the registered particle number, zero momentum and zero for all three
     staggered momenta. Any failure voids the run.
  Stricter reading (P1-TAIL-04), reported next to the original "Overall" line:
     T1 SEEN, T2 SEEN: strong confirmation.  T1 SEEN, T2 UNDECIDED: difference signal confirmed, absolute amplitude
     unresolved.  T1 SEEN, T2 MISMATCH or ABSENT: difference signal confirmed, full model incomplete.  T1 ABSENT:
     registered difference amplitude excluded (an amplitude of 1 is excluded; that is not proof of no tail).
     T1 MISMATCH: quantitative prediction fails.  T1 UNDECIDED: primary test inconclusive.
  Provenance (P2-TAIL-07): the result file records SHA-256 of the kernel source and of each template, the compiler
     version and flags.
Not done here, named as the follow-up: a third box size (L = 192) as an independent replication of the box law.

Usage: python experiments/fhp_tail_box.py [theory|run|analyse|audit|all] [--workers N] [--pilot]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from simtheory.fhp_tail_box import main  # noqa: E402


if __name__ == "__main__":
    main()
