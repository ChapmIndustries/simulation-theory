# Light in an integer plasma | UB | pre-run registration | 2026-12-25

Base 93e00cb7e85c28c54c7e22994297c171cf6225e2. This local registration
fixes the predictions and all gates before any UB evolution. Hash the entire
UTF-8 file with LF endings, including its last LF. Report that hash in the
results. There is no independent registry or hardware job.

## Derivation

In the v0.2 plasma let M = 2^32, u = N/M, with pos = neg = N everywhere.
All rows agree. Only E = ey, B = bz and p = py can be nonzero among the
fields and momenta. Write C E = E[x+1] - E[x], C^T B = B[x-1] - B[x].
A source S_n adds a signed integer to E after the ordinary current update
on transition n to n+1. All indices wrap. With B,p stored at n-1/2 and
primes at n+1/2, define the actual signed electron grant F_n and defects

    B' = B - round_even(C E_n / 4)       b_n = C E_n + 4(B' - B)
    p' = p - E_n                         d_n = M F_n - N p'
    E_{n+1} = E_n + C^T B' + F_n + S_n.

Subtract consecutive increments. The exact integer equation for n >= 1 is

    4M (E_{n+1} - 2E_n + E_{n-1}) =
        M (E[x+1] - 2E[x] + E[x-1]) - 4N E_n
        + M C^T b_n + 4(d_n - d_{n-1}) + 4M(S_n - S_{n-1}).

The spatial difference uses tick n. The homogeneous operator acting on
exp(i(kx - w n)) gives 4 sin²(w/2) = u + sin²(k/2). This is the exact
discrete symbol. The full integer map is nonlinear. Its extra forcing
terms need not vanish, so identical frequencies at arbitrary amplitude
are not predicted. No clipping is allowed here. Then |b| <= 2 and
2|d| <= M. In the small-step, long-wave limit w² approaches u + k²/4.
The k=0 band edge is 2 asin(sqrt(u)/2). No magnetic kick is needed at
first order about zero velocity and zero background field.

## Free propagation

Box 64 by 3. Use all combinations below. Angular units are radians per
cell and per tick. A = 4194304. Set Q(j) = nearest integer to
A cos(2 pi j / 64), with j modulo 64. Use an integer lookup table.
Without using a target frequency, initialize at each column x with

    t = m x
    E = Q(t)
    p = round_even((E + 4 Q(t-16))/2)
    B = round_even((Q(t+m) - E + 3 Q(t+m/2))/8).

Zero source. Run 512 ticks, using all 513 E samples. All unspecified
fields and momenta are zero. With s = sin(k/2), the ideal spatial
coefficient evolves as cos(w n) - i beta sin(w n), beta =
(3s/4 + 2u)/sin(w). The launch favors +x and leaves a small reverse
component. In particular these are not releases from rest.

| m | k = 2 pi m/64 | w at N=268435456 | w at N=1073741824 |
|---:|---:|---:|---:|
| 2 | 0.196349540849362 | 0.269341537381907 | 0.515195692820185 |
| 4 | 0.392699081698724 | 0.318456300456734 | 0.543372500407923 |
| 8 | 0.785398163397448 | 0.461182965692994 | 0.640534076763886 |
| 16 | 1.570796326794897 | 0.768793548991278 | 0.895664793857865 |
| 24 | 2.356194490192345 | 0.998012924213451 | 1.106019509568182 |

Take z_n = 2 sum_x E_n[x] exp(-i k x)/(64 A) from row zero. Estimate

    c = Re sum conj(z_n) (z_{n-1} + z_{n+1}) / (2 sum |z_n|²), n=1..511
    w_hat = acos(c)
    R = |sum z_n exp(-i w_hat n)| / |sum z_n exp(+i w_hat n)|, n=0..512.

Use no target values in either estimator. Require relative error in w
<= 2e-5, R <= 0.20, and -Im(conj(z_n) z_{n+1}) > 0.10 on every step.
The last two checks reject a standing or reversed wave. The ideal minimum
rotation statistic is above 0.198 and the largest ideal backward/forward
amplitude ratio is below 0.146 before finite-record leakage. Require H[0]
positive and max |H[n] - H[0]| / H[0] <= 0.001 over the 512 transitions.
The tolerances allow quantization at a multimillion-unit signal scale,
and resolve even the smallest discrepancy here from sqrt(u+k²/4).

## Same source on opposite sides of the cutoff

Start from zero fields and momenta on a 48 by 3 ring. For each N run
4096 transitions with S_n zero except on the +y links of column 0.
There add the following fixed periodic sequence, starting at index 0,
to all three rows. This is a closed current loop with zero divergence.

    0 1605091 2965821 3875032 4194304 3875032 2965821 1605091
    0 -1605091 -2965821 -3875032 -4194304 -3875032 -2965821 -1605091

The drive frequency f = pi/8 = 0.392699081698724 rad/tick lies between
the two cutoffs. Extract only its complex amplitude. For E (row zero, each
column) and the source sequence separately sum samples n=0..4095 times
sin^6(pi n/4096) exp(+i f n). Divide the E sums by the source sum to get
T[x]. Sample E_n BEFORE applying S_n. The taper suppresses the undamped
turn-on modes. The closest low-density free mode is over 11 Fourier bins
away, the closest high-density one over 73. No damping, envelope seeding,
time discard, peak search or adaptive fit.

Let delta = u - 4 sin²(f/2) and r = min(x,48-x). Solve the harmonic
equation (delta - spatial_second_difference/4) T = (1-exp(i f)) at x=0,
zero elsewhere. With D = 1-exp(i f) the periodic predictions are

    delta > 0: a = 2 asinh(sqrt(delta))
    T[x] = 2 D cosh(a (24-r)) / (sinh(a) sinh(24 a))
    delta < 0: k = 2 asin(sqrt(-delta))
    T[x] = -2 D cos(k (24-r)) / (sin(k) sin(24 k)).

| N | cutoff | spatial prediction | abs(T[0]) | T[8]/T[0] | abs(T[24]) |
|---:|---:|---|---:|---:|---:|
| 268435456 | 0.250655662336131 | k=0.608479473684537 | 0.687188273284 | 2.117475919198 | 1.528373976925 |
| 1073741824 | 0.505360510284157 | a=0.615564076432394 | 1.191060125626 | 0.007266266932 | 0.000000913898 |

High N predicts **amplitude decay length 1/a = 1.624526248828019 cells**.
Fit log |T[x]| against x by ordinary least squares with free intercept
at exactly x=1..8. Take negative reciprocal slope. Require relative length
error <= 0.002, maximum absolute log residual <= 0.005 and strict decrease
of |T| from 0 through 8. Require |T[24]| < 0.0001. The periodic image
changes the near-source amplitudes by less than 4e-9 fraction through x=8.
At low N require |T[24]| > 1. This above-cutoff control is a standing
response on a ring. For BOTH runs require max over all 48 columns of
|T_measured - T_predicted| <= 0.0002 (complex absolute error in source
units). This tests phase, scale and both directions, including the source.
The far-end bound allows a rounding floor. Do not interpret a small
nonzero far-end value as a measured transmission coefficient.

## All-or-nothing checks

Audit tick zero and every successor. Require the exact v0.2 A1, A2 and
A3 checks, including fixed ions, each token total, nonnegativity, full
zero Gauss grid and equality of grids and state roots between independently
advanced scalar and NumPy engines. Require identical rows, ex = px = 0,
unchanged per-node counts, no limited grants, correct kick and nearest-even
Faraday and flux on every transition. Include the source in replay.

Compute H[n] = M (4 B' dot B' + E_n dot E_{n+1}) + sum N (p')² on every
transition. For every adjacent pair require the exact integer identity

    H[n] - H[n-1] = M (B' + B) dot b_n + E_n dot (d_n + d_{n-1})
                    + M E_n dot (S_n + S_{n-1}).

For each driven run require max |H[n] - H[0] - cumulative source work|
divided by peak |H| <= 0.001, with source work the last term summed
from 1 through n. Require finite defined estimators and positive energy
scale. Every row must pass every applicable check. Report failures and
keep this file unchanged. No fitting of material parameters, exclusions
or stochastic uncertainty estimates.
