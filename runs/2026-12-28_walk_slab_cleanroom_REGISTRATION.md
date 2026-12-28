# KD | XB-10 WalkSlab v0.1 | prospective comparison

Base f8d30727eb78858c7890cf6c59139f738e202e5b. Local SHA-256 freeze before any
trajectory, test, population draw or outcome. No claim of external timestamping.
The only physics input to impl/walk_slab_ref.py was the contract at that base.
I hashed and made the reference read-only before opening the original plan,
law, driver or tests. After the freeze I read the original plan and interfaces
to specify the common input domain, run lengths, account mapping and digest.

SHA-256 pins (raw bytes)
- docs/contracts/CONTRACT_WalkSlab_v0.1.md 136e42daa7d8fe32f4526c1c6cf1c7baeeae87f935d73e654c98df32ce572ef1
- impl/walk_slab_ref.py f8d1dd9c1390973faf0812f66f02b595f373f7c8c631c02d58dfd591dc780004
- runs/2026-12-27_walk_slab_REGISTRATION.md 26282e80a9e8e6b54ad4e4e77906c47f3353a013282c7f40b8bb7a1c1a41240f
- src/simtheory/contracts/walk_slab.py 28a60e2feae3d07307db9d032709cc6baa923bb51386ba273501122d3076d575
- experiments/walk_slab.py a793b52f8721fac83aa28873f698d14122a34f151eccc8d896f2a8d5e31a58b4

## Population and order

Cold genesis in every scored case. Tuple order is P,L,K,W,o,a followed by
transition count T. Include tick 0 and ticks 1 through T, without resets.

1. X00..X15 in nested order P=(20,16,10,8) outer, L=(0,3,5,7) inner.
   K=4096, T=640. X16 is (16,7,0) for 640. X17, X18 are (16,0,224) and
   (16,7,224) for 320 each. All use W=1320, o=650, a=670.
2. R000..R371. Use one CPython 3.12 random.Random(0x4B44584210) stream.
   Do 12 consecutive blocks. In each, shuffle a fresh ascending list of
   even P from 4 through 64 inclusive, then process that list in order
   before shuffling again. i is the zero-based random case index across
   blocks. Use inclusive randint, in this exact order and only when called.
   - W=randint(5,48), o=randint(0,W-2).
   - By i mod 4 choose the slab. 0 means vacuum, a=randint(0,W-1), L=0.
     1 means a=randint(0,o), L=o-a+1. 2 means a=o+1, L=randint(1,W-a).
     3 means draw j=randint(0,W-3), a=j if j<o else j+2, and
     L=randint(1,(o if a<o else W)-a). Thus both single-end overlaps
     and entirely off-track nonempty slabs are sampled.
   - K=randint(lo,hi), even for singleton intervals. Select the pair
     by (i//4) mod 12 in this zero-indexed list
     [(0,0),(1,1),(2,8),(9,32),(33,128),(129,256),(257,1024),
     (1025,4096),(4096,4096),(1,16),(1,512),(4097,65536)].
   - T=randint(2*P,2*P+2*W). No discarded draws, pruning or substitutions.

## Decision rule

Predict PASS. Require all 391 trajectories, zero differences and no skipped
states, exceptions, pin failures or broken invariants. Otherwise FAIL.
Compare by exact integer equality, never a digest in place of values.
Advance the two states independently with their respective audited step
functions. Both audits must accept. Compare settings and then at every
state, in order, tick, phase, x, y, K numerator, D, X, Y, B, p (column
order within each plane), onboard, field, positive kinetic, kinetic stagger,
row total and every H_i. Use 4 D^2 as energy denominator. Require each row
total to equal 4 D^2 times initial K. Include terminal SHA-256 equality
over the contract records using the original experiment's digest and the
independent encoder. Report every mismatch with exact values, first by
registered case, tick and component order. Keep comparing after differences
whenever both trajectories remain defined. Report any aborted case and
unavailable suffix, never normalize equal fractions with different numerators.
Changing the reference or the population invalidates this trial.

## Reproduction and separate checks

From the base with the delivered files run
    PYTHONPATH=src:. python3 -m experiments.walk_slab_cleanroom
    python3 -m pytest -q tests/test_walk_slab.py tests/test_walk_slab_cleanroom.py
    PYTHONPATH=src:. python3 -m experiments.walk_slab

Run the original experiment and worked checks as supporting evidence.
Do not put spectral estimates or floats in the KD gate. Separately report
constructor acceptance for (8,0,1,4,1,2), (8,0,1,5,4,0), (8,2,1,5,1,4)
and (8,0,1,5,1,5). These test width, seam and empty-interval conventions
outside the common domain. They have no scored trajectories. Identify
any specification gaps separately from differences in the evolution.
