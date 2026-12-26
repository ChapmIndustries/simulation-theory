# XB-2 | Can the exact walk reach the dilute plasma branch?

YB · 2026-12-26 UTC · Prospective registration, proof arm (b)
Base 656009b4ee4cd12c35842ea6a2c74425df415f97. Keep XB-1 and its FAIL intact.
Freeze these UTF-8 LF bytes and announce their SHA-256 before executing
any dynamics or enumeration. No fits, seeds, searches, hardware or edits
to the contracts. Run from the root with
`PYTHONPATH=src python experiments/walk_plasma2.py`.

## Target and scope

The target is the *dilute, coherent, field-restored* walk response in the
[XB-1 registration](2026-12-25_walk_plasma_REGISTRATION.md). For its
uniform mode, q=1, g=pi/8, absolute mobile charge per site n,

    4 sin²(omega/2) cos(omega) = g n/2
    cos(omega_low) = (1 + sqrt(1-g n))/2
    omega_low ~ sqrt(pi n/16).

The real branch requires 0 < n <= 8/pi. Linearizing the transport also
requires small nonzero field-induced relative rotations of coherent paths.
A finite test below the branch endpoint would still have to establish
small response and distinguish the walk motion from feedback-off motion.
A free coin beat, a programmed orbit, a tiny box mean or a changed field
alone cannot establish this. Do not fit a period to the three-hop checks.

Predict **inaccessible**, with three separately falsifiable consequences.

1. For any legal v0.2 or v0.3 history with fixed external inputs, a
   field-dependent change of a channel weight needs an interfering pair.
   Just before its mixer the local absolute mobile charge of that species
   is at least 4. Even the upper end of the XB real band is smaller.
   Count each sign separately. A pinned or mobile opposite charge cannot
   subtract from the responding population.
2. Compare to the same injection and schedule with the walk source
   disconnected. Each field-induced change of a relative path multiplier
   is in {1,i,-1,-i}, squared chord 0,2,4 or 2 from identity. Below the
   first nonzero chord the walk weights cannot respond. This also applies
   to other carriers, longer paths, arbitrary fixed permutations, delayed
   mixers, both signs and temporal gauges. The XB dispersion itself is
   specific to its carrier. Do not infer impossibility of all nonlinear,
   projected or coarse-grained oscillations.
3. Stronger finite test for a fixed shape in vacuum. Start with zero
   fields and links, scale all injected amplitudes by s=1,2,3, hold K,
   q and layers fixed. Where legal, s=3 must have exactly the s=1 links,
   triple the amplitudes and nine times E,B throughout. In fact the
   change in link kick is 8 E(1)/4 = 0 mod 4. Thus even a finite 1:2:3
   frequency ladder cannot occur on this 1:4:9 sweep. This does not
   assume that sparse box averages are legitimate uniform densities.

## Locked checks and exact targets

All dynamic rows start in RULESET_PLASMA vacuum with A,E,B,p,T zero,
periodic boundaries and identity routes. Streams omit the coin, mixes
use the existing two Hadamard pairs. A detector reads raw squared
magnitudes of E at (3,0) and N at (2,1) after tick 3, i.e. both outputs
from (2,0). Use the whole record. No early stopping or domain repair.

**L | Finite local enumeration.** For one pair a,b in the Gaussian
integers enumerate all even positive pre-mix scales k with
0 < k (|a|²+|b|²) <= 4. Empty spectators minimize the cost. Enumerate
the four q residues 0,1,2,-1, relative exponent d=0..3 and all 24 routes.
Use the actual rotation and Layer.coin against a no-kick twin. Predict
routed raw weights by permuting (w+2h,w-2h,0,0), w=|a|²+|b|² and
h=Re(i^(qd) a conj(b)). In the twin use d=0. Verify the chord table and
the convex bound 1-Re(z) >= |Im(z)| for z=i^(qd). There are 40 inputs
before exponents and routes (8+24 at k=2, 8 at k=4). Predict 15360
comparisons, 6144 at cost <=2 with zero changes, 2304 changed at cost 4.
Only the 16 unit-unit inputs can respond. Of 16 products qd, four give
odd residues changing all 16, four give residue 2 changing eight.

**B | Full boundary enumeration.** On 4 by 4, K=2, stream, stream, mix.
For every b,d in 0..3 and q in 0,1,2,-1 use E=1 on even x, W=1
on odd x, N=i^b on even y and S=1 on odd y. Other channels start at
zero except for the following additional stripe for d.

| d | extra channel (all y) | Jx on x=1 at tick 1 |
|---|---|---:|
| 0 | none | 0 |
| 1 | E=1+i on x=1 | 4 |
| 2 | E=2 on x=1 | 8 |
| 3 | W=1+i on x=2 | -4 |

Baseline opposite traffic cancels on each edge on both streams. The
stripe current is longitudinal. At tick 2 the site (2,0) has only
E=i^(qd), N=i^b and exactly four absolute charge units. Predict detector
(2+2c,2-2c), c=cos((qd-b) pi/2). For each row run both K=0 at the same
q and q=0 at the same K, replacing qd by zero in the formula. Predict
24 of 64 rows different from both controls and 40 identical to both.
All three histories count even when an input coincides with a control.

**S | Sparse stress test.** Use a 1024 by 3 torus, K=8, s=1,2,3.
At x=0,1 for every y inject only E=s for the positive walk, q=1.
Stream, mix, mix. In v0.2 run full, source-off (K=0) and phase-off
(q=0). Also run v0.3 with the same positive input plus W=s on the
same stripes for the negative walk, streaming all three ticks. Its
source-off comparison is the pair of independent K=0 v0.2 probes in
the same empty field, reusing the positive probe and adding q=-1 for
the negative one. K=0 is illegal in ClosedBlock itself.

The full mean per sign is 16s²/1024 = s²/64. Jx at x=1 on tick 1 is
8s² for both contracts. The negative stream crosses x=-1 and 0 only.
At (2,0) after tick 2 predict positive EN=s((-1)^(s²),1), zero WS,
local positive charge 8s². The detector divided by s² must read
(0,4),(4,0),(0,4) respectively in *each* full model versus (4,0)
throughout for disconnected probes and the v0.2 phase-off control.
The negative weight pattern must match its free probe. Check the
complete s=1 to 3 scaling identity above for both full models, including
both signs and every slice. An order-one phase flip amid mostly empty
cells is a sensitivity witness, not a plasma detection.

## Acceptance

Require L, B, S exactly, including all controls. Require legal steps,
joint Gauss zero, correct clocks, charges, scales, mix counts, norms,
vacuum stocks and momenta, actual oriented crossings against Ampere,
Faraday, link recurrence, contract continuity and work checks, and
v0.3 totals. Re-inject and replay each history with identical states
and roots. Any failed check invalidates the numerical result. Hash raw
roots once per history including genesis in chronological order. B order
is b,d,q as listed then full, source-off, phase-off. S order is s then
v0.2 full, source-off, phase-off, v0.3 full, negative probe. Expect
207 histories, 621 advances plus replay and 828 root pairs.

Support the proof decision only with an exact argument independent of
these finite examples. A legal counterexample to a stated bound defeats
that bound. Keep dilute access and observed plasma separate from check
success. No period or fitted exponent is a registered outcome. Record
the raw LF stdout SHA-256. Require clean pytest witnesses and at least
six isolated real source edits killed by failing test calls. Include a
costed, unrun successor design addressing both phase and source resolution.
