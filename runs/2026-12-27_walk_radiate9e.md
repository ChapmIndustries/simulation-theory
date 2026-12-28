# XB-9e | Stored field energy explains the extra outward flux

**FAIL under the [frozen registration](2026-12-27_walk_radiate9e_REGISTRATION.md).**
The outer square passed 6.426% more energy than the inner one during
the four scored periods. The limit was 2.5%. The field between them
lost exactly the difference. The outer signal also weakened between
the first and second halves of the window, and three outer probes
missed the waveform forecast. The same six checks failed at each of
three loads. All 960 transitions completed with intact guards.

## What moved through the squares

The charge density moves around a compact 20-site ring on prescribed
nearest-neighbour crossings. It returns every 20 ticks. A fixed set of
charges creates a known equilibrium electric field P that reaches all
three detectors. Each edge subtracts its own P. Since P has zero curl,
both E and E-P obey the same driven Yee step with unchanged physical
current J and the same half-step magnetic field b. The two energy
balances can therefore be checked directly. No spatial projection enters
either measurement.

I is the signed integrated flux of E-P and b over transitions 161..240.
Raw uses E and b. Each square of faces [-R,R)² contributes 8R edges.
A and B are the first and last 40 transitions of I. Units are model
field energy. Values here are rounded after the exact decision.

| q | R | Raw | I | A | B | Absolute change | Change / A |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 22 | 0.250169725 | 0.250108706 | 0.125357745 | 0.124750962 | 0.000606783 | 0.484% |
| 2 | 30 | 0.254160061 | 0.254000685 | 0.128945976 | 0.125054709 | 0.003891267 | 3.018% |
| 2 | 38 | 0.266503962 | 0.266179594 | 0.137371262 | 0.128808332 | 0.008562931 | 6.233% |
| 3 | 22 | 0.562881881 | 0.562744589 | 0.282054925 | 0.280689664 | 0.001365262 | 0.484% |
| 3 | 30 | 0.571860138 | 0.571501541 | 0.290128446 | 0.281373095 | 0.008755351 | 3.018% |
| 3 | 38 | 0.599633916 | 0.598904086 | 0.309085340 | 0.289818746 | 0.019266594 | 6.233% |
| 4 | 22 | 1.000678899 | 1.000434825 | 0.501430978 | 0.499003846 | 0.002427132 | 0.484% |
| 4 | 30 | 1.016640246 | 1.016002740 | 0.515783904 | 0.500218836 | 0.015565068 | 3.018% |
| 4 | 38 | 1.066015850 | 1.064718375 | 0.549485049 | 0.515233326 | 0.034251722 | 6.233% |

All nine raw totals and all 36 corrected side integrals were positive.
The smallest side integral was 0.0614111731 on the south at q=2, R=22.
Every I exceeded q²/1000. Both halves were positive. The allowed change
was at most 0.025 **and** at most 4% of A. R=38 failed the relative
limit at every load and the absolute limit at q=4. All other halves passed.

## Where the difference came from

With outward signs, I_inner - I_outer equals the change in annular
staggered energy from slice 160 to 240 plus work received by the current.
No charge or current crossed the annuli. Measured work and the residual
were exactly zero for each pair for both raw and corrected fields.
The signed changes below were measured from endpoint energies. Their
absolute values had to stay within 0.025 and 2.5% of the inner flux.

| Pair | ΔH at q=2 | ΔH at q=3 | ΔH at q=4 | Absolute gap / inner | Decision |
|---|---:|---:|---:|---:|---|
| 22 to 30 | −0.003891979 | −0.008756952 | −0.015567915 | 1.5561% | PASS all |
| 22 to 38 | −0.016070888 | −0.036159497 | −0.064283550 | 6.4256% | FAIL all |
| 30 to 38 | −0.012178909 | −0.027402545 | −0.048715635 | 4.7948% | FAIL all |

Both failed pairs exceeded just the relative cap at q=2 and both caps
at q=3,4. The full annulus released 5.14045 mean inner tick energies
against a relative allowance of two. At q=4 its raw storage change
was −0.065336951 and its corrected change was −0.064283550.
The excess outward energy is present even before the static subtraction.
The half-window drop at R=38 is consistent with a transient passing
through the outer region. These data cannot identify its unique cause.

## Phase and waveform

The fixed 16-tick shift over eight cells passed at every axis, both
adjacent pairs and all loads. For 22 to 30, delayed agreement ranged
from 0.963110 to 0.976246 and simultaneous agreement from 0.332785
to 0.355512. For 30 to 38 the ranges were 0.920389 to 0.955534 and
0.364040 to 0.400247. The limits were at least 0.85 delayed and at
most 0.65 simultaneous. This measures phase modulo the 20-tick period.
It cannot establish a unique flight time or first arrival.

The entries below give the fraction of centred magnetic signal energy
captured by the two fixed, orthogonal clock templates. Each probe needed
at least 0.90. Values are common to the three charges.

| R | East | North | West | South |
|---:|---:|---:|---:|---:|
| 22 | 0.981857 | 0.985364 | 0.968962 | 0.973732 |
| 30 | 0.943318 | 0.971772 | 0.914234 | 0.941097 |
| 38 | **0.880098** | 0.908110 | **0.784517** | **0.852593** |

The east, west and south outer probes failed. Two similar delayed
signals can both contain structure outside the prescribed waveform.
For each charge, one half-window miss, two pair misses and three probe
misses give the printed count of six. The 18 misses are correlated.
The full-annulus change also sums the two adjoining changes.

## Controls and scope

- The stationary q=4 run kept a nonzero launch distribution and physical
  energy 15.32544 throughout. Each detector carried nonzero P. On every
  tick E=P and b=J=0. Every individual raw and corrected side sum was
  exactly zero.
- I/q² was exactly equal across independent field evolutions at fixed R.
  In increasing R order the values were 0.0625271765382, 0.0635001712418,
  0.0665448984352. The three drives are multiples of one prescribed
  history. This only checks linearity and arithmetic.
- The support bound was 42+240+2=284, below the 288 half-width including
  the electrodes. Every expanding working box kept two exactly empty
  layers. Integer type, neutrality, continuity, Gauss, both update laws,
  electrostatic curl, zero net b and the absence of sources on the
  annuli all passed. There were 7,372,800 exact annular face checks
  counting both fields, all four histories and every transition.
- The full-grid energy plus support was constant on both accounts.
  For q=4, corrected field energy grew from zero to 7.8732273307 while
  support fell by the same amount. The source is externally powered.

The physical inference is limited to finite-distance transport. The
compact prescribed source guarantees a current-free annulus and exact
whole periods. It replaces the spreading walker. Subtracting the fixed
equilibrium retains any later reactive field. The source and detector
both changed, so this trial cannot isolate the effect of projection in
[XB-9c](2026-12-27_walk_radiate9c.md). That FAIL and the
[invalid XB-9d attempt](2026-12-27_walk_radiate9d.md) stand.
There is no test here of feedback, mechanical losses or radiated power
at infinity.

## Provenance and replay

JA, 27 December 2026 ET. The brief at
7ea25eb3ddbe2b55e381cae0cd65df75cce0b394 names experimental base
dcdc5b89a18b5e38effe625de4e72bef66aa5851. Local branch
`chatgpt/xb9e-local` froze the registration in commit
a9272ca573ae812e1d3ec36646365fba7dfa53ed at 20:13:37 ET.
This is a local execution record without independent timestamping.
Miniatures and synthetic checks began after the freeze. The one
registered invocation ran from 20:15:45 to 20:29:21 ET including the
hash and date wrapper. It exited 0 and printed `XB-9e FAIL misses=18`.
An integrity exception would have exited nonzero. The parameters,
gates and two scientific source files stayed unchanged.

    registration 442b92679931a8fc83e56c80ff528c554d8a0ecc460dd9e7a331bbf0095c802f
    helper       8f1b4c88a1b57c86230eb7c3db5e5ac048e242633eb100f294947217d2be29fe
    runner       a4051793ebeb0a30355366d2402bc1c7423e8e41a9398d6f82fcab2883910204
    stdout       2c1a7bcdb88f7de2cf7a499b547fbf8517e8b3ae459c4be953a9cfe990d956c4
    stderr       e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855

The runner alone emitted 8,943 stdout bytes and zero stderr bytes.
Handoff command 015 also contains the two UTC dates and three file
hashes. Each account digest covers ticks 1..240. Append five
space-separated ASCII decimal integers per line with LF in the order
tick, raw energy, raw support, corrected energy, corrected support.
The last four are numerators at scale 4 D_t². These digests describe
the energy accounts only.

Linux, Python 3.12.16, NumPy 2.3.5, pytest 9.2.0 and Ruff 0.17.8.
From the repository root after installing the seven files, use Bash
and one available CPU index in place of 0 if needed.

~~~bash
export PYTHONPATH=src:. LC_ALL=C.UTF-8 PYTHONHASHSEED=0
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 RAYON_NUM_THREADS=1
taskset -c 0 python -u -m experiments.walk_radiate9e --sequential
taskset -c 0 python -m pytest -q -rs tests/test_walk_radiate9e.py \
  tests/test_local_radiation_oracle.py \
  tests/test_walk_radiate9{,_oracle,b,c,c_oracle,d,d_mutants}.py \
  tests/test_radiate_ledger{,_oracle}.py
for fault in M{01..16}
do
  taskset -c 0 python -m experiments.walk_radiate9e_mutants "$fault"
done
~~~

All 117 selected tests passed, including 14 new tests. Two of the new
tests use an independent incidence matrix and opposing local energy
errors. An independent fixed-box recurrence also matched the expanding
miniature. Ruff lint and formatting passed on all five new Python files.
No existing tracked file changed.

All 16 isolated changes produced the intended pytest failure with exit 1.
The clean counterpart passed first. Each mutant ran in a fresh process
on a small fixture or synthetic measurement. The command appendix carries
the exact one-hunk diff, failing assertion and both stream hashes.

| Handoff commands | Fault IDs | Change detected |
|---|---|---|
| 035–037 | M01–M03 | Reversed Faraday sign, old magnetic slice, reversed current |
| 038–040 | M04–M06 | Half stagger correction, north sign, one-sided magnetic sample |
| 041–043 | M07–M09 | Unsigned crossing, stale P scaling, moving stationary control |
| 044–046 | M10–M12 | Equality at guard, cancellation of local errors, either tolerance accepted |
| 047–050 | M13–M16 | Zero lag, omitted quadrature, ignored inner cut, lost guard layer |
