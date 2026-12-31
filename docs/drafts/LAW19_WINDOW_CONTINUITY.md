## Law 19 at the HOCO window edges

**The early return adds zero energy and zero kick at both ends of both
changing-bond windows.** The [frozen formula](../../runs/2026-12-31_rm27b_REGISTRATION.md)
multiplies the patch by `U = (1 − z²)³` inside, where `z = δq/w`.
At either endpoint both U and its derivative `−6z(1 − z²)²/w` vanish.
Extending by zero gives a C² envelope. The other radial windows use
cubic smoothstep and are C¹. These statements concern the underlying
functions. The ledger rounds intermediate results.

The [integer probes](../../tests/test_law19_windows.py) take the exact
Q40 endpoint and offsets ±1. All three patch energies and all six
gradient components are zero for every row. Physical lengths come from
Q32 integer square roots shifted left eight bits, so none can land
exactly on these four endpoints. We also tested the nearest Q32 length
and both neighbours with orthogonal chain vectors and the other two
lengths rounded from the row centre. Each full law-19 energy and every
kick matched law 18 there. Moving 1/128 Å inward activated each patch.

| Bond, edge | Endpoint in Q40 | Remainder mod 256 | Max adjacent added energy / kick counts | Max adjacent total energy / kick counts |
| --- | ---: | ---: | ---: | ---: |
| Forming CO, lower | 1913775194739 | 115 | 0 / 0 | 2214 / 5 |
| Forming CO, upper | 2769519377177 | 25 | 0 / 0 | 0 / 0 |
| OH, lower | 1063693695097 | 121 | 0 / 0 | 2668 / 3 |
| OH, upper | 1863656244171 | 203 | 0 / 0 | 73 / 1 |

Counts are absolute changes in Q40 energy (2⁻⁴⁰ eV) and the largest
Q28 kick component. The total changes above come from the base law.
For the 20 radial joins, the same three-point probe of the isolated
chain gave maxima of 289 energy and 84 kick counts per Q32 step.
At the zero ends the energy step was always zero. The largest kick
step there was 84 counts (about 3.13 × 10⁻⁷ eV/Å on the force scale)
at the 0.25 Å terminal CO onset for the second row. The derivative
rises linearly from zero there. These are fixture measurements, not
global bounds on quantization error.

M5 (`>=` to `>`) does extra work at synthetic equality. Even then
the rounded normalized displacement is exactly ±1, so the last
product-rule step zeros energy and gradient. The test checks that the
early return skips that work. M4 changes the short-distance helper
below 0.25 Å, where the enclosing chain already returns zero. Neither
witness demonstrates changed trajectory physics.

### Conservation

[`CarbonLaw.audit_block`](../../src/simtheory/contracts/reactive_md/carbon.py)
compares nine exact energy numerators per eight-tick block against
the reference and rational band, and checks momentum. As an additional
[FC check](../../runs/2026-12-31_fc.md), we crossed each signed width
in both directions on the first tick, with eight blocks per law.
All 16 receipts replayed and reversed exactly. Total momentum stayed
zero. The largest absolute energy deviations across the nine samples
were 1.31645 × 10⁻⁶ eV for law 19 and 1.12888 × 10⁻⁶ eV for law 20.
These measurements cover the whole step, including the base forces.

The original native campaigns tracked per-tick drift, added 12 Q40 counts
for rounding and checked endpoint changes against that bound with a
0.1 eV guard. The tables give maxima across all temperatures in eV.

| Campaign | Fine steps | Drift bound | Absolute endpoint change |
| --- | ---: | ---: | ---: |
| [RM-27b, law 19](../../runs/2026-12-31_rm27b_outcomes.tsv) | 4,911,034,358 | 0.0000332108939 | 0.0000236835490 |
| [RM-27c, law 20](../../runs/2026-12-31_rm27c_outcomes.tsv) | 1,664,557,963 | 0.0002428355665 | 0.0001748403318 |

Law 20 retains these terms and adds a separate motif. The aggregate
drift data do not allocate errors to individual crossings. Neither
the edge probes nor those bounds implicate the early return in the
observed drift or rate failures. No law or registration changed.
