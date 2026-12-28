# DD | Turning light · Explorer lesson 14

26 December 2026. Base d8746ace1a3065a5291d0021350246760a7f8993.
Freeze these LF bytes and record SHA-256 locally before execution.
The [XB-6 result](2026-12-26_walk_light6.md) is already public. This
tests faithful replay and presentation. It makes no new prediction
about nature, untested angles, packet speed or learning outcomes.

## Prediction and reveal

Compare just the two mirror settings on the periodic 8 × 16 grid.
At density 4/64 use k = (2, σ)π/8 radians/cell, σ = +1 for NE and
−1 for SE. The two lengths |k| match. Snap between them. Ask the
learner to predict NE faster, a tie or SE faster before showing either
measurement for a setting. Allow a change of focus without moving
the time cursor. Show the two rhythms against a shared clock.

Expect the vacuum rate 2 asin(hypot(sin(kx/2),sin(ky/2))/2) in
both directions for both disconnected controls. The sign disappears
in the square. With the response connected, expect SE faster.
Use the 65-sample fitted transverse frequencies F_actual from
[the original runner](../experiments/walk_light6.py), in rad/tick.

| Mode | NE | SE | Expected choice |
|---|---:|---:|---|
| feedback-off | 0.432915316 | 0.432915316 | Same rhythm |
| phase-off | 0.432915316 | 0.432915316 | Same rhythm |
| full | 0.461620023 | 0.471044695 | SE faster |

Require the separately printed SE−NE measurement 0.009424671 and
pole prediction 0.009516729. Subtract before rounding as in XB-6.
The relative increase 100 × measured / NE rounds to 2.04%.
Keep the last digit even though subtraction of rounded rates differs.
Keep the XB-6 spectral quality, 0.5% pole, 0.05% window and 5% split
gates on unrounded fits. For the clock illustrations use φ = t F_actual
from the printed rates, both hands starting at zero, cycles φ/(2π).
Label this ideal timing aid separately from the actual field samples.

## Replay and parity

Use the unchanged [XB-6 plan](2026-12-26_walk_light6_REGISTRATION.md)
and full Python Light states, t = 0..64. No applied drive. Require both
controls to match in electric and magnetic fields at every slice,
full fields to differ at least once, and current presence (yes, yes, no)
in full, feedback-off and phase-off order. Preserve integer audits.

The JS replay can store one representative for each r = (2x+σy) mod 16.
Remove the carrier i^(x−y) from each spinor. The initial four entries
become (1,−i,1,−i). A positive x or y neighbor advances r by 2 or σ.
The four arrivals E,N,W,S thus carry factors −i,+i,+i,−i respectively
after the sender's sum/difference coin and forward/conjugate link.
Use only these periodic neighbors. Start with B = 2^44, E = dual(P),
P = RN(2^32 cos(2πr/16)), dual(P) = (P−P_down,P_left−P).
With D the existing ternary denominator, f = 2D², use

    h = v − gain E             v' = f h             B' = f B
    link = ternary(RN(3^17 h / (1808 B)))
    b' = f b − (f/4) curl(E)
    J' = 2^38 (|east_right|²−|west|², |north_up|²−|south|²)
    E' = f E + dual(b') − connected J'

Use gain 355 except 0 for phase-off and connected 1 except 0 for
feedback-off. RN rounds to nearest with even ties. Test representative
state digests including spinors, links' potentials, current and fields
at t = 0,1,2,4,64 against Python, plus direct early numerical checks.

Plot RN(2^24 Re(T(t)/T(0))) for XB-6 transverse projection T. For
independent BigInt readout use W = dual(RN(2^48 cos(2πr/16))) and
RN(2^24 B0 sum(W·E(t)) / (B(t) sum(W·E(0)))). Equal multiplicities
cancel. Require equality to Python's projected display at all 390
samples, including signs and endpoints. Measurements never feed back.

## Gates for delivery

- Regenerate identical fixture bytes. Preserve XB-3 through XB-6 stdout
  byte for byte against published hashes 946a29bb, e52ef87b, ff134816
  and 52c38502 respectively. Preserve prior quiz sources and payloads.
- Require clean Node parity and embed checks. Reject at least 12 distinct
  single-site JS mutants, each by a named behavioral assertion with
  pristine controls passing. No crash, timeout, skip or digest-only kill.
- In Chromium open an isolated offline HTML file under 1,300,000 bytes.
  Check all nine prediction paths, mirror selection, plotted data,
  clocks and exact printed rates, keyboard and narrow layout, playback,
  navigation, replay and reset. No extra network requests or page errors.
  Run browser regressions for lessons 8–13.
- Append questions 43–45 (key BDC) with misconceptions and a teacher
  activity. Require all 180 choices, feedback, scoring and reset in
  the browser and the quiz pytest checks. Wire checks into CI.
- Record failures and corrections without moving gates. No change to
  contracts, frozen records or previous registrations. No hardware job.
