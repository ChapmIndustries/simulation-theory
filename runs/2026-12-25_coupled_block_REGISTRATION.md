# UA-1 | A walker in an evolving plasma wave | 2026-12-25

Pre-execution registration for combined test 2. Base `93e00cb7e85c28c54c7e22994297c171cf6225e2`.
Freeze the SHA-256 of these UTF-8, LF bytes in the conversation before execution.
One deterministic experiment. No sampling, fitting, seeds, tolerance or hardware.

## Field and coupling

Use LatticeEM v0.2 on a periodic 4 by 4 lattice. Row sign s = (−1)^y.
Every site has pos = neg = M = 2^32. Everywhere set ey = py = 0 and
(ex,bz,px) = s (4a,2c,4u). Start at (a,c,u) = (2,1,0).
The walker starts with positive-edge exponents (Ax,Ay) = (s,0) modulo 4.

In each block run one EM step first. On every conducting link advance A
by the **new minus old** electron momentum divided by four. This equals
−E_old/4 here. Add the spatial gradient of the temporal exponent T and
multiply every source channel by i^(q T) before the coin and hop. Use the
resulting new links, which must have curl equal to new bz modulo four.
Run once with T = 0 and once with chi_t(x,y) = −t x mod 4,
T = chi_(t+1) − chi_t mod 4. Use identical EM data in both runs.

The curl of E is 8as. The kick gives u' = u−a. Each grant is the entire
request 4u's since N=M and the old donor count suffices. Equal influx and
outflux leave every count unchanged. Faraday gives c' = c−a and Ampere
gives a' = a+c'+u' = c+u−a. Thus Ax = sc at every tick in the first gauge.

| t | a | c | u | total absolute crossings into t |
|---|---|---|---|---|
| 0 | 2 | 1 | 0 | initial |
| 1 | -1 | -1 | -2 | 128 |
| 2 | -2 | 0 | -1 | 64 |
| 3 | 1 | 2 | 1 | 64 |
| 4 | 2 | 1 | 0 | 0 |

Require all seven grids exactly, including the fourth-step return. Recover
grants from the electric increments and new magnetic differences. Require
both token totals 16M, every Gauss residual zero and both sums of density
times carrier momentum zero throughout. On each transition require the
v0.2 shadow energy H = 16M [4(2c')² + (4a)(4a') + (4u')²] = 768M.

## Walk and predictions

Inject (E,N,W,S) = (r,v,0,0) at (0,0). The three sources are X = (1,0),
Y = (1,−i) and K = (1+i,−i). For each use q in {1,−1,0,2}.
H mixes the E,N and W,S pairs by unnormalized sums and differences.
Mix at ticks 1 and 3 only. At tick 2 swap E and N at (1,0) and (0,1)
only. Otherwise use identity routing. Every tick includes a hop.

Let L = (r+v)i^(−q) and R = r−v. In the first gauge the only possible
nonzero channels at each tick are as follows.

- Tick 1 has E at (1,0) equal to L and N at (0,1) equal to R.
- Tick 2 has (E,N) at (1,1) equal to (R,L), since c2 = 0.
- Tick 3 has E at (2,1) equal to (−1)^q (R+L) and N at (1,2)
  equal to R−L. Read both detectors here, before the return step.
- Tick 4 has E at (3,1) multiplied by i^(−q) relative to tick 3
  and N at (1,3) unchanged relative to tick 3.

The complete tick-3 targets are integer weights. Divide both by D.

| source | q | east | north | D |
|---|---|---|---|---|
| X | 1 | 2 | 2 | 4 |
| X | -1 | 2 | 2 | 4 |
| X | 0 | 4 | 0 | 4 |
| X | 2 | 0 | 4 | 4 |
| Y | 1 | 0 | 8 | 8 |
| Y | -1 | 8 | 0 | 8 |
| Y | 0 | 4 | 4 | 8 |
| Y | 2 | 4 | 4 | 8 |
| K | 1 | 2 | 10 | 12 |
| K | -1 | 10 | 2 | 12 |
| K | 0 | 8 | 4 | 12 |
| K | 2 | 4 | 8 | 12 |

## Controls and decision

For X, q = 1, the relative path exponent c1+c2 is −1. Freezing the
injection links gives 2c0 = 2 and weights (0,4). Reading one tick late
gives c0+c1 = 0 and (4,0). With the time-dependent gauge, deleting only
the scalar source phase must first break amplitude covariance at tick 2,
giving (E,N) = (−1,−1) instead of (−1,i). At tick 3 it must give (4,0)
instead of (2,2) despite exact norm. These are deliberately wrong walks.

Run `PYTHONPATH=src python experiments/coupled_block_run.py`. Require
all 12 rows in both gauges, every field and channel prediction, the three
controls, and no leakage. At ticks 0 through 4 require both clocks equal,
mix counts (0,1,1,2,2), exact weight (|r|²+|v|²) times 2^mixes, and
amplitudes related by i^(q chi_t) with spatial links related by grad chi_t.
Replay each history from fresh inputs and require identical joint roots
at all five ticks within that gauge. Compare EM alone across gauges and
sources too. Any mismatch fails. An incomplete run cannot pass. Preserve
the original targets and report the first discrepancy if a correction is needed.
