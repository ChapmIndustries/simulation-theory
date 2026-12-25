# Lattice electromagnetism, first measurements (2026-12-25, Claude)

Contract: `docs/contracts/CONTRACT_LatticeEM_v0.1.md` (draft). Code: `src/simtheory/contracts/lattice_em.py`.
Command: `python experiments/lattice_em_run.py` (about 1.5 minutes on one core). Output:
`runs/2026-12-25_lattice_em_first.json`. Exploratory, not pre-registered: these numbers set the
baseline that v0.2 and the independent implementation must reproduce.

## Exact laws (audited)

`tests/test_lattice_em.py`: Gauss residual and token totals identical on every one of 150 ticks with
charges moving (with and without random initial fields); reference and NumPy engines agree bit for
bit (state roots) over 4 x 60 ticks; 300 vacuum ticks forward then 300 back return the same root;
one changed value influences at most 2 cells per tick; heat accounting keeps shadow energy + heat
flat; out-of-range states are refused. 21 tests pass.

## Light

| wave (mx, my) on 64 x 64 | k | measured w | Yee formula | speed w/k |
|---|---|---|---|---|
| (1, 0) | 0.0982 | 0.049073 | 0.049073 | 0.4998 |
| (4, 0) | 0.3927 | 0.195401 | 0.195401 | 0.4976 |
| (8, 0) | 0.7854 | 0.385058 | 0.385058 | 0.4903 |
| (1, 1) | 0.1388 | 0.069406 | 0.069406 | 0.4999 |
| (8, 8) | 1.1107 | 0.548030 | 0.548028 | 0.4934 |

All eight waves match the Yee dispersion relation to better than 4e-6 (relative). Long waves move at
the design speed of 1/2 cell per tick. Anisotropy at equal |k| (diagonal speed / axis speed):
1.0002 at k = 0.1, 1.0053 at 0.5, 1.0218 at 1.0, 1.0517 at 1.5. This is a measured lattice artifact
of the kind the scientific-value dimension asks for: a lattice universe of this type would show
light of short wavelength moving faster along diagonals.

## Energy (shadow energy, 100,000 ticks, 48 x 48, dispersing pulse)

| peak amplitude | min | max | final | trend per 10k ticks |
|---|---|---|---|---|
| 5,000 | 0.99788 | 1.03651 | 1.03409 | +0.38% |
| 5,000,000 | 1.00000 | 1.00002 | 1.00002 | +0.000% |

Rounding error is fixed in absolute size, so weak fields drift more. Practical rule for runs:
scale fields so that typical values are well above 1,000.

## Charge: a released capacitor

Two sheets (3 positive tokens per node on one column, 3 negative four columns away) joined by their
exact field, on 32 x 32. Gauss and token totals were audited every 10 ticks for 400 ticks: exact.
The dipole moment per row went -12 (start), -10, -6, -2 and then stayed at -2; field energy fell
from 832 to 64. The sheets attract and partly neutralise, but they do not overshoot: v0.1 tokens
have no inertia, so the contract behaves like a resistor, not a plasma. The field energy that the
moving tokens absorb is booked as `heat` (audit A4, added after the Codex review of PR 107), and
shadow energy + heat is exactly constant in this run because nothing is rounded (fields stay
uniform along y). This is the main physics gap for v0.2 (give tokens
momentum, or move them with the quantum-walk contract: that is the planned combined test).
