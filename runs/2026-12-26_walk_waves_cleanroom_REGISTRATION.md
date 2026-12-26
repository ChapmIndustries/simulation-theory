# BB | Prospective differential of RationalPhaseWalk v0.2

2026-12-26. Freeze these LF bytes and record SHA-256 before running any
trajectory or test. Compare against cf13eee70c63ff080d4a11c98630e65344330bac.
Only the following two texts supply physics to the independent law.

* docs/contracts/CONTRACT_RationalPhaseWalk_v0.2.md
  `7b3f25ac4424489626f7305d812eece175882c23c189a5f7ed25eaff6206440a`
* runs/2026-12-26_walk_plasma4_REGISTRATION.md
  `236d07dd3773705d4c0ee3762cf007e9aa4d5c97d6a4032a42b6cf4f4166059c`

Freeze and hash the independent module **before** opening either production
file. Then pin the actual production source, this registration and the
reference in the driver. Reject any source drift. Keep disagreements and
report the first bad field and tick per failing row. No post hoc tolerance,
sample substitution, or changing the frozen law. Registration is local.

## Sample fixed before execution

1. The 12 ordered XB-4 waves, m=0..3, then mode=0..2 within m, 136
   steps each. Use 32 diagonal representatives, p=44, s=3, F=1. Compute
   w by integer bounds on cos(pi m(2r+1)/32), scaled by 2^30. Use
   (w[r],-w[r-1]). Compare an ordered SHA-256 over raw 32-byte roots,
   t fastest, including t=0, with the published wave digest if available.
2. Gate 5. All 27 full 4 by 4 compatibility histories, 8 steps except
   s=3 full base through 136. Use the actual three registered (q,p) pairs
   and base designation as input data after freeze. Those constants
   are absent from the two texts. Predict Z=(2q+i a)^2, a the nearest
   even rounding of q h/(904 B), M=4q²+a². Include the full lattice.
3. Gate 6. Both 4 by 4 curl histories, 8 steps, single x pulse,
   s=3 full. Match the registered runner's exact checkerboard parity
   and frame representation as input data where the text is silent.
4. 256 nonuniform histories, six steps each. For i=0..255 seed
   random.Random(0xBB260000+i). Cycle shapes in this order (W,H,diagonal)
   (4,4,0), (4,8,0), (8,4,0), (8,8,0), (4,4,1), (8,8,1), (12,12,1),
   (16,16,1). Take mode=i%3, s=1+(i//3)%3, p=(14,16,20,44,64)[i%5],
   F=(1,5,13,65,65535)[(i//5)%5]. Draw independent x,y pulse integers
   uniformly from [-2^(p-14),2^(p-14)] per stored site, then draw frame
   numerators uniformly from a fixed ordered collection of Gaussian
   integers of squared norm F². Require a spatially nonconstant pulse
   and a distinct genesis root for every seed. No rejected steps allowed.

## Predictions and pass gates

Predict exact agreement for all 297 histories. Require 3,528 transitions
(1,632 + 344 + 16 + 1,536) and 3,825 slices including every genesis.
At each time compare all stored integers, including geometry, frames,
pulse, clock, four ordered complex pairs, e, b, v, L and the derived scale
B=2^(p+t)L². Compare raw independently encoded roots, all physical
density numerators, and both oriented signed crossings on every step.
Test exact identities separately on both paths. Write f=B'/B,
C=s² 2^(p-8), R=C sum |psi|², N=s²B/64 and A=div(E0) B.
Require sum R=N times stored size, R'-fR+div j=0,
div e=A-N+R+Rc, and Rc'-fRc+div jc=0, where (Rc,jc)=(N-R,-j)
in mode 1 and zero otherwise. Require zero flux sum for b, curl v=1420 b
when connected, exact field update, streaming momentum equal to integrated
crossings, and 2(S'-S)+sum(E'+E)·J_source=0 with S as in the contract.
Count quotient representatives with multiplicity W in extensive checks.
Require constant E in the wave controls, zero phase-off current and a
nonzero feedback-off probe somewhere in each row. Check the worked
first curl step. Any discrepancy, missing row, integrity failure or
exception fails BB. A demonstrated ambiguity explains a failure without
turning it into a match. This is a replication of state histories.
It does not re-score dispersion, the XB-3 stdout or AA's mutation campaign.

Reproduce from the repository root with Python 3.11+ using
`PYTHONPATH=src python experiments/walk_waves_differential.py` and
`PYTHONPATH=src python -m pytest -q tests/test_walk_waves_differential.py`.
