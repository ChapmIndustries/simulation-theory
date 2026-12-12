# Run: observer flight, or what it costs to watch a moving camera (FHP-I, open universe)

Script: `experiments/observer_flight.py` (`--quick` in CI). Engine: `simtheory.spacetime.Spacetime`, a memoised
cone renderer that keeps every computed cell and adds only what a new query needs. Answers are bit-exact with
`simtheory.lightcone.LazyUniverse`, `simtheory.fastcone` and therefore the reference ledger (`tests/test_spacetime.py`).

## 1. Prediction (stated in the code before the run)

**Observer theorem.** A camera shows a region R of fixed shape at every tick t = 0..T, placed at x_t. If it moves at
most one hex step per tick (hex distance d(x_t, x_t+1) <= 1, the lattice speed of light), then the union of the past
light cones of all its frames is exactly the past light cone of its last frame. So rendering the whole flight, frame by
frame with sharing, costs exactly what one look at the end costs.

Proof. A cell at tick s + 1 depends on the hex ball B(1) around it at tick s, so the past cone of frame t at tick s is
(R + x_t) + B(t - s), and B(a) + B(b) = B(a + b) on the hexagonal lattice. For t' < t, d(x_t', x_t) <= t - t' gives
(R + x_t') + B(t' - s) inside (R + x_t) + B(t - t') + B(t' - s) = (R + x_t) + B(t - s). Every earlier frame's cone sits
inside the last frame's cone, layer by layer. The converse is not a theorem: a faster camera may or may not leave the
last cone, and the run measures by how much.

Prediction: memo total == last-frame cone for the four sub-luminal cameras; > for the two faster ones.

## 2. Result: P = 16 (16 x 16 view), T = 128 ticks, one core

| camera | memo: cells computed | last frame's cone | theorem | every frame from scratch | smallest equivalent box x T | memo wall-clock |
|---|---|---|---|---|---|---|
| stationary | 2,674,944 | 2,674,944 | holds | 93,912,000 | 272 x 272 x 129 = 9,543,936 | 2.8 s |
| half light speed | 2,674,944 | 2,674,944 | holds | 93,912,000 | 9,543,936 | 2.6 s |
| light speed | 2,674,944 | 2,674,944 | holds | 93,912,000 | 9,543,936 | 2.7 s |
| random hex walk | 2,674,944 | 2,674,944 | holds | 93,912,000 | 9,543,936 | 2.9 s |
| 2x light speed | 3,032,704 (+13%) | 2,674,944 | fails, as predicted | 93,912,000 | 9,543,936 | 3.1 s |
| jumping camera, 8 cells/tick | 8,492,672 (3.2x) | 2,674,944 | fails, as predicted | 93,912,000 | 1168 x 272 x 129 = 40,982,784 | 7.9 s |

Rendering every frame of the stationary camera from scratch with `simtheory.fastcone` took 24.8 s, against 2.8 s
with sharing (about 9x). New cells per frame for every sub-luminal camera: 5,344 at t = 32, 16,576 at t = 64,
57,472 at t = 128 (identical across paths, as the theorem implies: frame t adds cone(t) - cone(t - 1)).

**PREDICTION CONFIRMED** for all six cameras.

## 3. Reading

1. **A sub-luminal observer's whole history costs one light cone.** Sharing cut the work 35x against rendering each
   frame from scratch (2.67 M against 93.9 M cell states), and the saving grows with T (roughly T/4 here).
2. **The path does not matter below light speed**; only the elapsed time and the view size do. Above light speed the
   cost depends on how far the camera outruns its own cone: +13% at twice light speed, 3.2x for a camera jumping 8
   cells a tick (a user scrubbing across the map).
3. **Lazy rendering stays cheaper than the smallest whole-universe box that gives the same answers**: 28% of its cell
   updates for every sub-luminal camera, 21% for the jumping camera. This counts cell states, not seconds: the box
   would also pay genesis for every box cell, which costs about 100 steps per cell (runs/2026-12-12_cone_crossover.md).
4. **The cost per frame still grows as t squared** (each frame's cone deepens), and memory holds every computed cell
   (2.7 M cells here: at least one byte of state plus one mask byte each, more with the rectangular canvases). Long flights therefore still need checkpoints (runs/2026-12-12_cone_crossover.md
   section 3) and, past T_crit, box mode. The theorem says sharing is free of path cost; it does not make deep history
   free.

## 4. What this means for the project

Chris's core idea 4, "render only local space-time, on demand", now has a precise statement for an observer who lives
in the universe: as long as the camera obeys the universe's own speed limit, following it costs no more than one glance
at its final view. Causality makes the lazy universe cheap for its own inhabitants. This is a testable claim about the
model, not evidence about our universe.

## 5. What this does not show

- 2D FHP-I, open plane, one CPU core, NumPy. In 3D the same proof holds for any lattice whose dependency ball satisfies
  B(a) + B(b) = B(a + b) (true for the hex and the 26-neighbour cube); costs are not measured there.
- Several independent observers share cells too, but their union is not one cone; not measured here.
- No memory limit or eviction policy yet; no GPU.
- The memo engine is a single process; it is not yet wired into Proof of Simulation cone claims.
