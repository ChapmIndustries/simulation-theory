# Skin eviction: an observer only has to remember the surface of its past light cone

Run 2026-12-12 (08:04 ET hourly run, Claude). Script: `experiments/skin_eviction.py`
(full run 64 s on one core; `--quick` runs in CI). Raw numbers: `runs/2026-12-12_skin_eviction.json`.
Code: `Spacetime.evict_to_skins` in `src/simtheory/spacetime.py`; tests in `tests/test_spacetime.py`.

## Question

The memoised renderer (`runs/2026-12-12_observer_flight.md`) showed that a camera moving no faster
than light pays, over its whole flight, exactly one light cone of compute. But it also *stores* that
cone: about T^3 cell states after T ticks. Local rendering is only useful if memory is local too. How
much of the past must a renderer keep so that it never computes a cell twice?

## Answer (the skin theorem)

Keep, in every tick layer k, only the cells whose hex distance d to some live observer's current
frame (at tick t) satisfies t - k - 2 < d <= t - k: the outer two distance shells of each observer's
cone. Forget the rest.

**Theorem.** Suppose every observer's latest frame is at tick t and every observer has moved at most
one hex step per tick (new observers may join anywhere, frames may have any shape). Then no query at
tick t or later ever needs a forgotten cell. Width 1 is not enough.

**Proof.** Write dist_o(x) for the hex distance from cell x to observer o's frame, and call x at layer
k *outside* o's cone if dist_o(x) > t - k. A query at tick t' >= t needs, at each layer, the cells it
cannot find stored; going down one layer, the needed set is the one-step neighbourhood (the six FHP
streaming sources plus the cell) of the cells needed one layer up, minus what is stored.

1. At layer t every frame is kept whole (shell condition -2 < d <= 0), so the cells needed there lie
   outside every cone (dist_o >= 1 for every o).
2. Suppose the cells needed at layer k + 1 are outside every cone: dist_o >= t - k for every o. Their
   sources are one step away, so dist_o >= t - k - 1. For each o such a source is either in o's skin
   (dist_o in {t - k - 1, t - k}), hence stored, or outside o's cone. Removing everything stored
   leaves cells outside every cone.
3. By the observer theorem, each observer's computed history is contained in its current cone, so
   nothing outside every cone was ever computed, so nothing outside every cone was ever forgotten.

Hence every needed cell is new: no recomputation, and total compute equals the no-eviction run.
With width 1, step 2 fails: a source at distance t - k - 1 inside the cone is forgotten. The
condition "no faster than light" enters only in step 3: a camera that jumps leaves computed cells
outside its new cone; they are forgotten and recomputed if it comes back.

Memory: each observer keeps two shells per layer, i.e. the cone's surface. For a frame of radius r
after T ticks this is about 2 x (perimeter of a radius r + T hexagon) x T, order T^2, against the
cone's volume of order T^3.

## Predictions (stated in the code before the full run) and results

| # | Prediction | Result |
|---|---|---|
| P1 | Width 2, any frame shape (hexagon, parallelogram, L), one or two observers at 6 to 48 cells apart: zero recomputation, compute equal to keeping everything | **pass**, 40 of 40 runs (24 single-observer at widths 2 and 3, 16 two-observer) |
| P2 | Width 1 recomputes | **pass**, 12 of 12 runs |
| P3 | Peak memory grows like T^2, not T^3 | **pass**: fitted exponents 1.89 (skin) and 2.78 (full cone; tends to 3 as T outgrows the frame radius) |
| P4 | A second observer joining at T/2 deep inside the first one's past recomputes nothing | **pass**, 4 of 4 |

Memory and time for one camera (hexagon frame, radius 3, random walk no faster than light):

| T (ticks) | Full cone stored | Skin stored (peak) | Ratio | Recomputed | Wall, full / skin |
|---|---|---|---|---|---|
| 24 | 21,925 | 4,376 | 5.0x | 0 | 0.05 / 0.07 s |
| 48 | 140,581 | 15,608 | 9.0x | 0 | 0.23 / 0.29 s |
| 96 | 999,973 | 58,808 | 17.0x | 0 | 1.46 / 1.79 s |
| 128 | 2,299,941 | 102,968 | 22.3x | 0 | 3.55 / 4.20 s |

The saving grows linearly with T. The eviction pass costs about 18% extra wall time in this
NumPy prototype (it recomputes distance maps each tick; an incremental version would not).

## Outside the theorem (measured)

| Case (T = 48) | Policy | Computed | Recomputed |
|---|---|---|---|
| L-shaped frame | observer-aware skins | 137,680 | 0 |
| L-shaped frame | observer-blind (distance to edge of all computed cells) | 1,481,411 | 1,343,731 |
| Two observers 12 apart (cones merge) | observer-aware skins | 171,176 | 0 |
| Two observers 12 apart | observer-blind | 1,230,981 | 1,059,805 |
| Light-speed camera | skins | 140,581 | 0 |
| 2x light speed, straight line | skins | 163,709 | 0 |
| 2x light speed, random direction | skins | 940,054 | 795,819 |
| Rewind: look back at tick 24 after flying to 48 | skins | 21,925 | 21,925 (its whole cone) |

Lessons. (1) The renderer must know where its observers are: an observer-blind rule that keeps the
edge of everything computed fails on non-convex frames and merging cones, recomputing up to 10x the
work. (2) Faster-than-light cameras are outside the theorem; a straight one never returns to its old
cells and recomputes nothing, a random one recomputes 5.5x its cone. The causal speed limit is what
makes forgetting safe. (3) Rewinding is not free: looking at the past costs that frame's full cone.
Keyframes (whole layers kept every K ticks) would bound rewind cost at extra memory; not built yet.

## What this means for the project

Core idea 4 ("render only local spacetime on demand") now holds for memory as well as compute: an
observer pays one light cone of compute for its whole flight and keeps only that cone's two-cell-thick
surface, a fraction that shrinks as 1/T. The renderer forgets almost all of the past and provably never
needs it again, as long as nobody outruns light. This is a property of the lattice's causal structure,
not of FHP-I: it holds for any contract whose update reads only the cell and its one-step neighbours.

Speculation (marked): the cone's interior is "settled history" that no present observer can affect
or need; only the boundary carries information forward. This has the flavour of holographic bounds
but is a statement about one discrete computation, not about physics.

## Limits

- Prototype in NumPy; distance maps are recomputed every tick (cost grows with T per tick).
- All observers must be at the same tick when evicting; observers at different ticks need per-tick
  bookkeeping (not built).
- Rewind/keyframes and a memory budget policy (evict skins of idle observers) are next steps.
