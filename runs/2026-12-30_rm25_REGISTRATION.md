# RM-25 | Singlet capture | BB | 30 December 2026

Base 2d8db97c21977fe142944b277604b79fa93eea67, brief 3086d90.
Freeze locally by SHA-256 before any new force or trajectory evaluation,
including controls. No independent timestamp. RM-15 and RM-21 published
outcomes are known. No rate fit, pilots, retuning, exclusions or early stop.

## Frozen intervention

Law 17 SINGLET_CAPTURE, ruleset 0x434D0010, state and receipt domain
st-chem-v16. Keep the law 14 draw verbatim (st-chem-v13 keyed by the
16-byte LE seed on LE uint64 counter 0, BLAKE2b-256, low two bits
of byte 0 zero for singlet, otherwise triplet). Draw at preparation
even for trajectories that never contact. Hold for this isolated
collision. Launch order H incoming 0, H resident 1, O 2, O 3. No change
to triplet dynamics or untagged spectators. Add to law 14 only on singlet

    V = -G W 14.70 / (r^6 + 2^6) eV, with r in angstroms
    r = |d02 + d03|/2
    G = F23(160,200) [1 - (1-F12(125,168))(1-F13(125,168))]
    W = F_r(350,400)

Here d is minimum-image displacement, F is the inherited falling quintic
with limits in hundredths of an angstrom. Use the law 14 integer scales,
U=2^59, Q=2^32, S=2^96. Take floor S radii, including the half-length.
Let * mean nearest-even product divided by U. Convert F and C6 to U by
nearest-even. Use * inside G, u=nearest(|d02+d03|^2/2048) from integer
vectors, v=(u*u)*u, depth=nearest(C6_U U/(4096 v+64 U)), V=-((G*W)*depth).
Use independent graph +/-1 probes and opposite kicks on all five edges.
C6 is a dispersion plus induction estimate from atom-in-molecule proxies
(DOIs 10.1063/1.3432765, 10.1103/PhysRevLett.102.073005,
10.1016/0022-2852(80)90268-4). Damping, gates and spin restriction are
model choices. Expect more singlet close encounters. Capture alone need
not rescue splitting.

## Starts, observer and decision

1500 K, exactly RM-21 case 3, i=0..3299, seed=2120261233000000+i.
Use qct.sample on the full R=4.5 angstrom flux disk. Check equal integer
launch digests against the complete pinned RM-21 replay. Retain identical
RM-21 case-3 all-exit long observer, 201168 fine ticks after first <=2
angstrom cross contact as latest start, 20117 further ticks to confirm.
Same 2.2/2.0 separation hysteresis, absorbing exits, original escape test
every 16 ticks and 301750 precontact guard. Preserve the early window
internally. Count one event per retained split including direct splits.
No credit for censored or unresolved paths. Guard exhaustion, invalid
coverage or failed momentum checks invalidate measurement. Report
endpoint cross-energy defects. Reuse of identically evolved triplets from
the checked RM-21 run is permitted. No reuse based on a product.

Single PASS iff BOTH point gates hold inclusively on all 3300 at 2 ps.

* k4 = pi R^2 mean_speed(3,1500) 1e-9 n4/3300 in cm^3 molecule^-1 s^-1.
  Require 1/3 <= k4 / [7.4e-10 exp(-700/1500)] <= 3. This is RM-15
  Baulch (2005) extrapolated beyond 250-1000 K as requested.
* n5 > 0 and 1/2 <= (n4/n5)/3.888 <= 2. Use exactly the brief's 3.888,
  not the ratio of two extrapolated Baulch rates. Also show the in-range
  Tsang-Hampson k4 comparison descriptively. No substitute gate.

## Diagnostics and compatibility

Compare the same seed labels for laws 14 and 17. Primary capture proxy
is ever forming the RM-21 hysteretic HOOH chain (extra edges allowed).
Also report first cross contact as a broader proxy and retained split
given formation. Cross sections are disk area times count divided by
ALL singlet draws, including misses. Compare to the unit-absorption
central -C6/r^6 estimate (3 pi/2)(2 C6/E)^(1/3), flux averaged with
Gamma(5/3) at E=kBT. Show finite-disk effect by averaging capped area
over sampled singlet energies. Report spin weighting separately. Use
95% Wilson intervals for event proportions and transformed conditional
odds with references fixed. Record matched gains/losses and fates.
Reproduce RM-15 complete sorted LF lines including header and RM-21
ordered raw file. Expected SHA-256 respectively
39b7a18923ba26c7fde8fa7fbffefd1048cd94246f08e9149fabfcdb96c22c10
and 16eb5bce177a86aa78cd8341c5637986b8c07ea34c48f52fe409572bd973ceae.
