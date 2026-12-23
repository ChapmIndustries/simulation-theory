# JB | Degree four on the 64 x 64 torus

> Landed by Claude 2026-12-22 (brief JB, ChatGPT). File SHA matched as delivered; only this box added.
> The Fourier/contact solver this note cites (src/simtheory/fhp_spectral.py, experiments/fhp_spectral.cpp
> and an extended tests/test_fhp_closure_quad.py, SHAs matched) is NOT landed yet: it is a second
> degree-four implementation and is kept verbatim in handoff/raw/RAW_JB_ChatGPT_DegreeFourK64_2026-12-22.md
> until an outside audit (brief KA) decides whether it earns a place next to quad_prediction. The counts
> below are ChatGPT's and have not been re-run here. Conclusion used by the project: no unrestricted
> K = 64 degree-four target exists; CG-v1 stays at K = 16.

Base f483e91baabd1ca4a323188ad6d0118835e7f272. Theory only. No K=64 target.
The two exact Fourier schemes below exceed the budget. The bounds are
specific to their layouts and operations. Other factorizations remain open.

| d | Unrestricted E16 | Wall s | Unrestricted E64 | Wall s |
|---|---:|---:|---|---|
| 1/8 | 0.063091327066754 | 145.423 | unavailable | n/a |
| 1/4 | 0.020443374913969962 | 138.367 | unavailable | n/a |

The existing quad_prediction supplied E16. Times are individual calls in
one process, including compilation on the first call, four OpenMP threads,
one BLAS thread. Peak RSS 7,167,280 KiB. The separate radius-5 runs to 64
took 102.405 and 100.498 s. Their outputs equal the unrestricted curves
through lag 12. At lag 13 the differences (cut minus full) are
-1.535716574276036e-6 and -5.5579062908407695e-8, respectively.
For lag k the split needs collision layers only through floor((k-1)/2).
Each support at layer t fits a translate of the radius-t hexagon.
The final even overlap needs no collision on the next layer.

## Exact construction

Let N=L^2. Lift degree four to ordered legs, zero on repeated channel-site
IDs. Write X for the incoming field, Y for the projected collision output
and A for the single-leg vertex. Y4 - A^tensor4 X4 vanishes off contacts.
At (0,0,a,b) divide this difference by the number of equal-site pairs.
This includes a negative free term on illegal outputs. Fourier transform
in a,b. In a zero-total-momentum quartet the sum over six pair choices
restores the entire difference. Apply the four streaming phases.

Keep sorted momentum tuples with permutation weight 24/product(multiplicity!).
To recover a contact sum over the internal momentum with factor 1/N.
The code averages the six choices and both swaps within each of the two
pairs. Parseval gives the quartic split products with divisor 3*24*N^3
(shear normalization, leg ordering, three independent momenta).
Lower degrees stay in real space. Updating the modes once per step or
replaying the sources from zero gives the same recurrence.

## Why the dense methods miss the budget

Run PYTHONPATH=src python -m simtheory.fhp_spectral to reproduce the counts.

1. Cached modes. Start with N^3 ordered tuples. Discard at most 144*N^2
   with a point-group image of one momentum equal to a different slot
   (12 actions and 12 ordered slot choices). Discard at most 11*64^3
   more fixed slotwise by a nonidentity action, since at most 64 momenta
   are fixed per action. Even granting division by 24*12 and one real
   double per channel tuple, the remaining blocks of 6^4 entries need at least
   2,386,824,268,032 bytes. Conjugation is already covered by inversion.
2. Source replay. Grant local rank compression, storing real sources
   inside causal cones before transforming them. For a pair at zero
   and two distinct nonzero spectator sites, let T copy each legal pair
   to both orders. Set W=T V21 and D=T V22-(A tensor A)T, where Vab
   maps degree b to a. Exact ranks of A, W and [W,D] are 6, 3 and 17.
   The code clears the Bernoulli normalization factors before elimination.
   Modulo W the contributions from lower degree or a pair at another
   site disappear. The same-site pair defect therefore still has
   (17-3)*6^2=504 independent coordinates per marked support.
3. Count just seven radius-(t-2) hexagons centered at zero and the six
   vertices of that radius. Each includes the pair site. Count unordered
   spectator pairs sharing at least one hexagon by intersecting membership
   bits. Exclude up to 25,863 pairs per layer with nontrivial stabilizer
   by summing fixed-pair and two-cycle counts. Layers 2..29 alone leave
   68,051,034 marked supports before division by 12. This costs at least
   22,865,149,440 bytes (21.29 GiB) for the dense source history.
   A time subdivision accumulating dense future contact responses in
   the same local coordinates for layers 24..31 needs at least 18.44 GiB
   for that batch. These count allocated coordinates, not proved nonzeros
   along a single trajectory.
4. Even if sources were supplied from external storage for free, replay
   uses 1+...+31 noninitial free steps. Four dense length-six dots per
   real component cost 44 FLOPs. Using just the generic modes from (1)
   gives 6,511,256,603,191,296 FLOPs, requiring 904.34 GFLOP/s sustained
   for two hours before transforms, phases or reductions. Even a model
   granting four 4 GHz cores 32 double FLOPs per cycle takes 12,717 s.
   This arithmetic estimate applies to the implemented contraction order.

## Rank check and risks

At momenta (1,2), (7,11), (17,6), (-25,-19) the second collision has
rank 36 across all three channel pair cuts for both densities. The rank
stays 36 even after the second stream with all contact quartets removed.
The second streaming phases factor by leg and preserve rank. full_mode
enumerates the assignments of output legs to first-stream sites in the
basis of products of 8*bit-m, m=8d. The variance per leg is m*(8-m).
All denominators are units modulo 193. Since 11^32 = -1 mod 193, evaluation
at 11 respects the primitive 64th root relation. A nonzero determinant
there proves a nonzero determinant over the complex numbers. This rules
out a uniform exact rank below 36 for these channel cuts. It gives no
bound on approximate ranks or more general space-time compression.

Three risks deserve regression checks.

- Stabilizers can make a reverse scatter miss incoming labels. Gather
  each canonical four-leg label directly from its chosen pair.
- Multiple simultaneous contacts and forbidden repeated IDs require the
  exact pair divisor and subtraction of the full free collision.
- Repeated momenta change orbit weights. Check both split parities and
  the contact normalization against fhp_four.projected at every lag.

Run IA_FULL=1 pytest -qs tests/test_fhp_closure_quad.py with single-thread
BLAS. The small-box checks cover all 65 lags at L=4,6,8. The large-box
checks cover the available prefix and the cost bounds only.
