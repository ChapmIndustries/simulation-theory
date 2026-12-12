# Skin eviction: an observer only has to remember the surface of its past light cone

Run 2026-12-12 (08:04 ET hourly run, Claude). Script: `experiments/skin_eviction.py`
(full run about 3 min on one core; `--quick` runs in CI). Raw numbers: `runs/2026-12-12_skin_eviction.json`.
Code: `Spacetime.evict_to_skins`, sparse layer storage and `causally_contained` in
`src/simtheory/spacetime.py`; tests in `tests/test_spacetime.py`. Outside review:
`docs/reviews/REVIEW_SkinEviction_PR27_ChatGPT.md` (round 1 found that the first version freed no
memory and that the proof needed invariants; round 2 found that sparse keys could alias far-away
cells; all fixed below).

## Question

The memoised renderer (`runs/2026-12-12_observer_flight.md`) showed that a camera moving no faster
than light pays, over its whole flight, exactly one light cone of compute. But it also stored that
cone: about T^3 cell states after T ticks. Local rendering is only useful if memory is local too. How
much of the past must a renderer keep so that it never computes a cell state twice?

## The policy

Keep, in every tick layer k, only the cells whose hex distance d to some registered observer's current
frame (all frames at tick t) satisfies t - k - 2 < d <= t - k: the outer two distance shells of each
observer's past cone. Forget the rest (`evict_to_skins(frames, width=2)`).

## The skin theorem

Definitions. d_o(x) is the hex distance from cell x to observer o's frame F_o(t); at layer k write
n = t - k. Cone C_o(k) = {d_o <= n}; skin S_o(k) = {n - 2 < d_o <= n}; deep interior
I_o(k) = {d_o <= n - 2}. E_k = cells ever computed at layer k, K_k = cells stored now, D_k = E_k \ K_k
(forgotten).

Hypotheses.
- (H1) Locality: a cell's state at k + 1 depends only on itself and its six neighbours at k (true for
  FHP-I with static obstacles).
- (H2) Causal frame containment: each observer's consecutive frames satisfy F_o(s) within one hex step
  of F_o(s + 1) (`causally_contained`). Fixed-shape moves of at most one step satisfy it; shrinking a
  frame faster than one step per tick, or jumping, does not. (Camera-centre speed alone is not enough.)
- (H3) Coverage: every render so far was a frame of a currently registered observer (observers may
  join at any place at the current tick; none is removed).
- (H4) Synchronous eviction: all registered frames are at the same tick t, rendered before eviction,
  and no layer newer than t exists (the code rejects mixed ticks, newer layers and empty registries).
- (H5) Clean start: the renderer starts with nothing forgotten (or from a state satisfying invariants
  A and B below), and width 2 is applied after every tick. Evicting at width 1 and then switching to
  width 2 does not restore the guarantee for cells already lost.

**Theorem.** Under H1 to H5, with width 2 applied after every tick, no query at tick t' >= t ever needs a
forgotten cell. So no cell state is ever computed twice, and the total number of computed cell states
equals that of a renderer that forgets nothing. Width 1 is not enough.

**Proof.** Two invariants hold after every eviction round.
- (A) Coverage: E_k = union over o of C_o(k). By H3 every computed cell lies in the cone of some past
  frame of some observer, and by H2 and the triangle inequality each past frame's cone lies inside the
  current frame's cone (this is the observer theorem); conversely each current cone was rendered (H4).
- (B) Safe forgetting: D_k lies inside the union of the deep interiors I_o(k). A newly forgotten cell is in
  some cone (A) but in no skin, hence deep for some o. An earlier forgotten cell stays deep: by H2 its
  distance to the frame grows by at most 1 per tick while the cone radius grows by exactly 1.

Now take a query at t' >= t and trace its dependencies downward, removing stored cells at each layer.
At layer t every current frame is stored whole (shell condition -2 < d <= 0), so what remains needed
there lies outside every cone. Suppose what remains needed at layer k + 1 lies outside every cone:
d_o >= t - k for all o. Its sources are at most one step away, so d_o >= t - k - 1 for all o; none is in
any deep interior, so by (B) none is forgotten. A source inside some cone was computed (A) and not
forgotten, so it is stored and removed; what remains is outside every cone. By induction down to
genesis, every needed cell is new. For width 1, a stationary one-cell observer is a counterexample: the
genesis origin is forgotten after tick 1 and needed again at tick 2 (`test_width_one_minimal_counterexample`).
For a contract whose update reads radius R, the same argument needs width 2R.

What the theorem does not say: it counts cell-state computations. Other work (tie-bit hashes of
already-known sources, distance maps, mask bookkeeping) is not covered and is measured as wall time.

Exact counts. For a hexagonal frame of radius r (B(R) = 3R^2 + 3R + 1 cells), after T ticks the cone holds
V = sum over j = 0..T of B(r + j) cells and the skin S = B(r + T) + B(r + T - 1) (the shell differences
telescope) for T >= 1, and S = B(r) at T = 0, for a stationary or a moving camera alike. Tests assert both formulas for every T up to 11.

## Storage that actually shrinks

The first version only cleared a mask inside dense arrays, so allocated memory stayed cubic (ChatGPT's
round-1 P0). Now a layer starts dense (fast while being filled) and switches, on eviction, to sparse
storage whenever that is smaller: sorted 32-bit keys holding the cell's offset from a per-layer base in
16 + 16 bits, plus one value byte (5 bytes per stored cell). A later write that falls outside the
base's 16-bit range switches the layer back to dense storage instead of wrapping (round-2 P0: the
first sparse version could alias a cell 65,536 steps away; a test now writes exactly there). The
planner keeps only one dense dependency mask at a time and the others as coordinate lists. The audit
record of every computed cell (`audit=True`, one byte per computed cell, cubic) is optional; with it
off `Stats.recomputed` is `None` (unknown), and memory measurements check zero recomputation by
comparing compute totals instead.

Scope: the storage saving holds for layers whose stored cells fit within 65,536 steps of a base;
a layer holding cells farther apart falls back to dense storage (exact, but without the saving).
Segmented sparse storage would lift this; not built.

Planner workspace, qualified: the coordinate lists hold every new cell of one query (8 bytes each). In
a continuous flight under H2 a query's new cells are a thin shell, so the workspace is quadratic; a cold
start at a large tick, a distant late joiner or a rewind computes a whole new cone in one query, and
then its workspace is cubic too, in proportion to the compute it is doing.

## Predictions (stated in the script before each full run) and results

| # | Prediction | Result |
|---|---|---|
| P1 | Width 2, any frame shape (hexagon, parallelogram, L), one or two observers 6 to 48 cells apart: zero recomputation, compute equal to keeping everything | **pass**, 40 of 40 runs (28 at width 2: 12 single-observer, 16 two-observer; 12 at width 3) |
| P2 | Width 1 recomputes | **pass**, 12 of 12 |
| P3 | Stored cells equal the closed forms; storage bytes grow like T^2 with skins, like T^3 without; same compute | cell counts **exact** at every T; same compute **yes**; skin bytes exponent **1.89 (pass)**; full-storage bytes exponent **2.44, below the 2.5 I set: this sub-criterion failed** |
| P4 | A second observer joining at T/2 deep inside the first one's past recomputes nothing | **pass**, 4 of 4 |

On the P3 miss: over T = 24 to 128 the dense full-cone storage grows more slowly than T^3 because of
the frame radius and the fixed 8-cell margins of dense rectangles; its local slope between T = 96 and
128 is 2.69 and the cell count itself matches the cubic formula exactly. The threshold was mine and is
kept as a failure, not moved.

One camera, hexagon frame radius 3, random walk no faster than light (audit off):

| T | Cone cells (formula) | Skin cells (formula) | Storage bytes, keep all | Storage bytes, skins | Ratio | Peak traced allocation, keep all / skins | Wall, keep all / skins |
|---|---|---|---|---|---|---|---|
| 24 | 21,925 | 4,376 | 116,668 | 21,880 | 5.3x | 0.22 / 0.15 MB | 0.06 / 0.10 s |
| 48 | 140,581 | 15,608 | 521,104 | 78,040 | 6.7x | 0.84 / 0.43 MB | 0.25 / 0.43 s |
| 96 | 999,973 | 58,808 | 3,142,460 | 294,040 | 10.7x | 3.89 / 1.16 MB | 1.56 / 2.64 s |
| 128 | 2,299,941 | 102,968 | 6,819,706 | 514,840 | 13.2x | 8.01 / 1.97 MB | 3.69 / 6.05 s |

"Peak traced allocation" is tracemalloc's peak over the whole run (all NumPy and Python allocations,
including transient planning and distance-map workspace; not total process memory). Wall times come
from separate untraced runs. With skins it is about 4x the stored
skin, so the peak traced allocation is 4.1x lower than keeping everything at T = 128, not 13x.
Eviction costs about 60% more wall time in this NumPy prototype (distance maps every tick, sparse
lookups).

## Outside the hypotheses (measured)

| Case (T = 48) | Policy | Computed | Note |
|---|---|---|---|
| L-shaped frame | observer-aware skins | 137,680 | equals keep-all |
| L-shaped frame | observer-blind (`evict_interior`: distance to the edge of all computed cells) | 1,481,411 | 10.8x |
| Two observers 12 apart (cones merge) | skins | 171,176 | equals keep-all |
| Two observers 12 apart | observer-blind | 1,230,981 | 7.2x |
| Light-speed camera | skins | 140,581 | equals keep-all (satisfies H2) |
| 2x light speed, straight line | skins | 163,709 | equals keep-all here (breaks H2 but never returns) |
| 2x light speed, random direction | skins | 940,054 | 6.5x keep-all (breaks H2) |
| Rewind: look back at tick 24 after flying to 48 | skins | 21,925 | the whole cone of that past frame |

Tests also show recomputation, with exact answers, when a frame shrinks (breaks H2) and when an
observer is dropped from the registry (breaks H3).

Lessons. (1) The renderer must know its observers: the observer-blind rule fails on non-convex frames
and merging cones. (2) The causal speed limit (H2) is what makes forgetting safe; a camera that outruns
light and comes back pays again. (3) Rewinding is not free: in the measured case the past frame cost its full cone. Keyframes
(whole layers kept every K ticks) would bound that at extra memory; not built.

## What this means for the project

Core idea 4 ("render only local spacetime on demand") now holds for memory as well as compute in
this prototype: an observer pays one light cone of compute for its whole flight and stores a two-cell-thick
surface of that cone, a share that falls like 1/T. This follows from locality and the causal speed limit
alone, so it holds for any contract that reads only one-step neighbours (width 2R for radius R).

Speculation (marked as such): the interior of the cone is history no present observer can need; only
its boundary carries information forward. This resembles the boundary-versus-volume flavour of
holographic bounds, but it is a property of one discrete computation and says nothing about physics.

## Limits and next steps

- NumPy prototype; eviction adds about 60% wall time and quadratic transient workspace (about 4x the
  stored skin at T = 128). An incremental distance map would cut both.
- All observers must evict at the same tick; asynchronous observers need per-observer bookkeeping.
- Keyframes for cheap rewinds; a memory-budget policy for idle observers (which would trade away the
  zero-recomputation guarantee, since it breaks H3).
