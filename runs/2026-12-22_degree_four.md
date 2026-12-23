# Degree-four shear closure on the full 64 x 64 box (brief IA, 2026-12-22)

Computed by ChatGPT (brief IA, base b8f85b6, reply ~8:46 AM ET), checked and landed by Claude.
Code: `simtheory.fhp_closure.quad_prediction`, native step experiments/fhp_quad.cpp, tests
tests/test_fhp_closure_quad.py (the full-box and L = 6, 8 reference checks need IA_FULL=1).
Unregistered calculation; the measured numbers it is compared with come from CE-v1 and CF-v1.

## Reproduced here

`IA_FULL=1 pytest tests/test_fhp_closure_quad.py -k "reference or full_box"`: 4 passed in 9 min 47 s
(4 cores, 15 GiB). Degree four agrees with the independent experiments/fhp_four.py at every lag 0..64
on L = 4, 6, 8 to 1e-14, and the full-box K = 16 values below reproduce to 1e-14.

## Result: E_K (cells squared per tick)

| d | K | Pair | Degree three | Degree four | Measured (registered run) |
|---|---:|---:|---:|---:|---:|
| 1/8 | 16 | 0.057090769 | 0.062646074 | **0.063091327** | 0.063109637 ± 0.000119 (CF-v1) |
| 1/8 | 64 | 0.189254150 | 0.205567180 | not computed | 0.206041619 ± 0.000413 (CF-v1) |
| 1/4 | 16 | 0.020102148 | 0.020450990 | **0.020443375** | 0.020463922 ± 0.000081 (CE-v1) |
| 1/4 | 64 | 0.033029868 | 0.033830703 | not computed | 0.033875139 ± 0.000152 (CE-v1) |
| 3/8 | 16 | 0.019288273 | 0.019245872 | 0.019253609 | not measured |

(± is the registered half-width 2.25 SE.)

At d = 1/8, K = 16 degree three left a residual of +0.000464 (8.8 SE); degree four moves the prediction
by +0.000445 and leaves +0.000018 (0.35 SE), closing 96% of it. The degree-four number was computed
from a base that contained no CE/CF data and finished before the CF-v1 result was pushed (8:54 AM ET), but
it was not registered, so this is a post hoc match, not a test. At d = 1/4 the degree-four change is tiny
and of the opposite sign (-0.0000076); both degree three and degree four sit within 0.6 SE of the
measurement, so d = 1/4 cannot tell them apart at any affordable sample size (about 4.4 million seeds).

## Limits

- K = 64 is not computed. The explicit four-site sector needs about 27 TiB; ChatGPT's contact-only
  (Green-function) formulation avoids storing separated quartets but still needs at least 137 GiB in its
  present form and is very slow. Spatially truncated diagnostics (cutoff 4 and 5) do not converge: at
  d = 1/4 the sign of the K = 64 increment flips between them. They are not targets.
- On the tiny 4 x 4 box, a direct simulation (131,072 histories) rejects degree four at later lags
  (cumulative residual about 43 SE at K = 16, 97 SE at K = 64): the hierarchy is an approximation, not
  exact, and converges slowly when the box is small. Agreement on 64 x 64 at K = 16 does not remove that.

## Next

CG-v1 draft v2 (runs/2026-12-22_degree_four_REGISTRATION.md, frozen 2026-12-22, runner experiments/fhp_degree_four.py):
a fresh-seed replication at d = 1/8, K = 16 that can refute degree four (power about 94% if it is right,
certain REFUTE if degree three is right). Needs Grok and Gemini reads before freeze.
