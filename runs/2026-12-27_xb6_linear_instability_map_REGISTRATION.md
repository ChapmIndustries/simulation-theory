# XB-6 linearised walk plasma: instability map and three registered growth rates | Claude | 2026-12-27 00:40 ET

Follow-up to Gemini TB's P0 (XB-6 review) and Gemini TD (could not execute; chat
https://gemini.google.com/app/10d7d88e0fb99491). Computed with the repository's own
13-component tangent map `experiments/walk_light6.py::tangent(x, y, s, FULL)` at this
branch (g = 355/904, n = s^2/64), growth rate gamma = ln max|eigenvalue| per tick.

## Sweep (64 x 64 grid over the Brillouin zone, float64 eigvals)

| s | fraction of grid with gamma > 1e-9 | max gamma | at k |
|---|---:|---:|---|
| 1 | 0.837 | 0.06714 | (-0.196, 0.196) |
| 2 | 0.846 | 0.1243 | (-0.295, 0.295) |
| 3 | 0.866 | 0.1757 | (-0.393, 0.393) |

Registered XB-6 modes at s = 2: NE (pi/4, pi/8) and SE (pi/4, -pi/8) stable (gamma < 1e-8),
X40 (pi/20, 0) stable (3.5e-8). Axis (pi/4, 0) gamma = 0.05225, (pi/8, 0) 0.04619, (pi/6, 0) 0.05391.
With the coupling off (s = 0) every k is stable to 1e-7. At s = 2 the axis growth does NOT vanish as
k -> 0 along x: gamma(0.01, 0) = 0.0229, gamma(0.05, 0) = 0.0443, while gamma(0, 0) ~ 1e-5.

**Reading (unverified until the integer test below):** the smooth-phase linearisation of the
walk plasma is unstable over most of the zone, including long wavelengths, consistent with a
counter-streaming (two-stream-like) instability of the two opposite-moving carrier pairs. The XB-5/XB-6
PASS results are true for the registered modes, which sit in stable pockets; a claim of general
2D stability would be false. The integer contract quantises link phases, so its behaviour may differ.

## Registered predictions (frozen before any integer run)

Seed each mode at small amplitude in the integer RationalPhaseWalk v0.3 + Yee runner used by XB-6,
on a periodic torus that fits k exactly, and fit exponential growth of the mode's transverse field
amplitude over the linear window (before saturation). Predicted gamma per tick (4 s.f.):

| ID | s | torus | k | predicted gamma |
|---|---|---|---|---:|
| U1 | 2 | 48 x 48 | (pi/6, 0) = 2pi(4,0)/48 | 0.05391 |
| U2 | 2 | 32 x 32 | (pi/8, 0) = 2pi(2,0)/32 | 0.04619 |
| U3 | 3 | 32 x 32 | (pi/4, 0) = 2pi(4,0)/32 | 0.07133 |
| C1 (control) | 2 | 32 x 32 | (pi/4, pi/8) NE | 0 (stable) |

Pass band: measured gamma within 10 % of predicted for U1-U3, and C1 growth below 0.005/tick.
If the integer runner shows no growth for U1-U3, record that as a FAIL of the linearisation's
transfer to the quantised contract, which is itself a result.
