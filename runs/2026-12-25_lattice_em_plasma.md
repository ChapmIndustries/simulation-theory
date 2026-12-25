# Release of a neutral electron slab | LatticeEM v0.2 | 2026-12-25

## Prediction and tests fixed before running

The primary prediction is **0.250655662336131 rad/tick**. Reducing the ion density
by four at fixed mass and separation should give **0.125081523592983 rad/tick**.
For each density require relative frequency error at most **0.000020** and maximum
absolute fractional change in total shadow energy at most **0.001**. Both runs
must have at least 75 downward crossings, no limited flux, and exact token totals,
nonnegative counts, zero Gauss residuals everywhere, and identical scalar and
NumPy state roots at every tick. Any violation fails that run. This is a local
pre-run prediction for a draft contract, without an external registration.

Take M = 2^32 and N = 2^28 (primary) or 2^26 (density control). On a 24 by 5
torus put N fixed ions and N electrons per site on columns 6 through 17 inclusive,
with vacuum outside. In every row displace A = 2^22 electrons from 6 to 17 in the
initial data. The sheets carry +A and -A. Set Ex = A on links 6 through 16 and
px at -1/2 = A/2 there. Everything else starts at zero. The first kick gives
px at +1/2 = -A/2, so momentum centered at release is zero. There is no drive.

All rows are identical. Curl E vanishes and the active longitudinal links see
the same kick. With k = N/M, omit flux quantization for the prediction and use
p' = p - E, E' = E + k p'. Eliminating p gives

    E[n+1] - (2-k) E[n] + E[n-1] = 0
    E[n] = A cos(n w),   w = 2 asin(sqrt(k)/2).

Here w is the discrete angular frequency. A signed charge observable avoids
frequency doubling. Sample D[n] = sum over all nodes of x (pos - neg) at ticks
0 through 4096. The initial D is -5 * 11 * A. For consecutive samples a > 0
and b <= 0 assign the crossing to n + a/(a-b), where a = D[n]. Use all downward
crossings and report 2 pi (count - 1)/(last - first). No window selection or fit.
Check total H[n] = M (4 ||B[n+1/2]||^2 + E[n] dot E[n+1]) + sum N_link p[n+1/2]^2
on all 4096 transitions, relative to H[0]. Compute integer sums before division.

The tolerances allow for quantization and sampling. With c = cos(w/2), one
unit of flux error changes E after m further steps by cos((m+1/2)w)/c and p
by -sin(m w)/sin(w), from the same two-variable recurrence. Through T = 4096
steps nearest rounding therefore gives |E - A cos(n w)| <= T/(2c) < 2065.
Before any first clipping, a donor has at least N - A - 2065 electrons and
at most one outgoing request, bounded by sqrt(k) A + k T/(2 sin(w)) + 1/2
< 1,050,000. Even the smaller N leaves over 62 million available. This rules
out first clipping. Linear interpolation adds at most A w^2/8 in signal units.
The combined bound puts each crossing within 0.034 tick of its ideal time
for both densities. The first and last span over 4000 ticks. The energy
balance in the contract bounds relative drift by T (A + T/(2c))/(A^2 c^2)
< 0.001 since the first flux is integral and the curl vanishes.

## Results

**PASS for both densities.** The dipole reverses repeatedly and reaches
nearly equal excursions on each side of zero. Quartering N nearly doubles
the period, with the small departure from a factor of two predicted by the
discrete time step.

| N | Predicted rad/tick | Measured rad/tick | Signed relative error | Peak absolute relative H drift | Downward crossings |
|---|---:|---:|---:|---:|---:|
| 268435456 | 0.250655662336131 | 0.250655645872822 | -6.56810e-8 | 9.35113e-6 | 163 |
| 67108864 | 0.125081523592983 | 0.125081509142516 | -1.15528e-7 | 8.30359e-6 | 81 |

Each run checked all 4097 states including release and the final tick.
Each held both totals fixed, every count nonnegative, all ions fixed and
G exactly zero at every node. Scalar and NumPy grids and state roots
matched throughout. No request was cut. All 4096 energy samples entered
each maximum. The final signed H changes had opposite signs.

Here B vanishes, so only rounding the number of crossings can change H.
For example, at the primary density the largest deviation was 0.0009351%.
K can briefly exceed H[0] because E[n] dot E[n+1] becomes negative on an
overshoot. There is no requirement that the staggered field term alone
be positive. In the ideal recurrence the peak K/H[0] is 1/(1-k/4).
The measured peaks are consistent with this. The bound applies to this
release and window only. With strong depletion, ungranted crossings
can do substantial work in the energy balance of
`docs/contracts/CONTRACT_LatticeEM_v0.2.md` section 4.1.

For clarity on the sampling bound, Gauss and the unchanging exterior give
D = -55 E. Near a zero, the signal error above bounds the crossing-time
shift by asin(T/(2c A) + w^2/8)/w. The two bounds are 0.03330 and 0.01955
tick, respectively. Each zero lies in a window narrower than a sampling
interval. Opposite signs at the window edges and at most one interior
interpolation knot give exactly one crossing. The ideal first-to-last
downward spans exceed 4060 and 4018 ticks, respectively. This leaves room
for both endpoint errors inside the stated frequency tolerance.

An independent reduction used exact rational rounding of N p'/M with
Python Fraction on one link and rebuilt the sheet counts and final
row-major root bytes. It matched the dipole ranges, crossing statistics,
H extrema and final values, and both roots below. At tick 4096 the
(Ex, px) pairs on interior links were (-3425322, -11319296) and
(-4059391, 6395430). A second full two-engine run also reproduced the
same stdout byte for byte.

## Reproduction and output

The source baseline was `ChapmIndustries/simulation-theory` at
`5eb2f00191454c29583a7e6c5cc93e04e7107a13`. Apply the TB files before
running. The first 2973 UTF-8 bytes of this note, ending with the newline
after the prediction, were written and hashed before the first experiment.
Their SHA-256 is
`9559d1e0f9aff8c6da911b18f1bfadb3ca1a675544e68d52fad2ad48042ca639`.
This identifies the local text and supplies no independent timestamp.

The full release used NumPy 2.3.5. From the repository root run
`PYTHONPATH=src python experiments/lattice_em_plasma.py`. The runner
writes only to stdout and exits with an error if a gate fails.

    Limits: abs(relative frequency error) <= 2e-5, peak abs(relative H change) <= 1e-3
    N=268435456 prediction=0.250655662336131 rad/tick
    N=67108864 prediction=0.125081523592983 rad/tick
    N=268435456 ticks=4096 audited_states=4097 A1=A2=replay=exact limited_links=0
      D0=-230686720 Dmin=-230686720 Dmax=230686775
      downward=163 first=18.799242163 last=4079.653392161
      measured=0.250655645872822 rad/tick relative_error=-6.568097621e-08
      H0=4090749965785830166364160 Hmin=4090748972184524375982080 Hmax=4090788218910248104099840 Hlast=4090788218910248104099840
      peak_drift=9.351127480e-06 final_drift=+9.351127480e-06 peak_K/H0=1.015878344
      final_root=c88acfd7f3edf421d31a876beb464327b20d9c2161088f39daef23d13369dae4
    N=67108864 ticks=4096 audited_states=4097 A1=A2=replay=exact limited_links=0
      D0=-230686720 Dmin=-230686720 Dmax=230686280
      downward=81 first=37.674341760 last=4056.292505390
      measured=0.125081509142516 rad/tick relative_error=-1.155283847e-07
      H0=4139449370140423382630400 Hmin=4139414997839399522140160 Hmax=4139452496602696620441600 Hlast=4139431873741430823321600
      peak_drift=8.303592568e-06 final_drift=-4.226745499e-06 peak_K/H0=1.003921269
      final_root=3ffa6bbb1510d671fbb49ed7e02c125eae9313c9f27b50cd5b65471ded344e0d
    PASS both densities

### Tests and static checks

The targeted file retains the 18 original tests verbatim and adds 19 cases.
The seeded 2D tests follow 150 ticks each with initially zero G, nonzero G,
and severe depletion. They check the energy-change identity, including
Faraday rounding and curtailed electron transfers. The y-oriented release
uses a different box and measures a surface charge directly. Other cases
include priority, no re-spending, periodic transport, overflow rejection,
the vacuum inverse and an exactly periodic six-tick example. The separate
NumPy 1.26.4 installation below was prepared with
`python -m pip install --no-deps --target numpy126 numpy==1.26.4`.
Disabling third-party pytest plugin discovery avoids unrelated environment
plugins. These are the LatticeEM tests, with no repository-wide test claim.

    $ python --version
    Python 3.12.16
    $ python -m pytest --version
    pytest 9.2.0
    $ python -c 'import numpy; print(numpy.__version__)'
    2.3.5
    $ env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_lattice_em.py
    .....................................                                    [100%]
    37 passed in 5.31s
    $ env PYTHONPATH=numpy126 python -c 'import numpy; print(numpy.__version__)'
    1.26.4
    $ env PYTHONPATH=numpy126 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_lattice_em.py
    .....................................                                    [100%]
    37 passed in 5.46s
    $ ruff check src/simtheory/contracts/lattice_em.py tests/test_lattice_em.py experiments/lattice_em_plasma.py
    All checks passed!
    $ mypy src/simtheory/contracts/lattice_em.py tests/test_lattice_em.py experiments/lattice_em_plasma.py
    Success: no issues found in 3 source files

### Legacy control

Calling the original `capacitor()` in `experiments/lattice_em_run.py` with
its defaults still gave the following summary over 400 ticks. The energy
entries are the first and last instantaneous field sums in that script.

    dipole -12 -10.0 -6.0 -2.0
    sign changes 0
    field energy 832 64

The old capacitor has separated token sheets with empty space in between.
The new release has an electron population throughout the slab and a fixed
ion background. This check establishes backward compatibility. Comparing
the two geometries cannot isolate the effect of inertia alone.
