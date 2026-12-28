# XB-8c | Can the slow part of the spectrum predict the signed error?

HC, 27 December 2026. Base 4ea780eb4521ae047cc98f67e29d63a30f29d300.
The 9,251 published XB-8b stdout bytes (SHA-256
069035a44153d88a6e63d5fd1ddd153301c8affdc891c6af01fb51581dc238a5),
the earlier design and the rule are known. XB-8b remains FAIL.
No new launches, measurements or numerical spectral probes before writing,
hashing and locally committing this plan. Then compute and record the
numerical predictions and hash their stdout before any trajectory,
diagnostic, mutant or test. No changes to cases, model or gates.

## Sample and target

Keep the XB-8b Q=256 integer two-level disk packet, field convention,
two-box velocity from the origin and r=e/b=1/8. Use all the following
histories. The final column is the complete list of scored windows.
No member of this set of launches was in XB-8b.

| L | b | e | s in percent | w |
|---:|---:|---:|---:|---|
| 4 | 64 | 8 | 90 | 10 |
| 8 | 64 | 8 | 90 | 10 |
| 8 | 32 | 4 | 90 | 14, 28 |
| 16 | 48 | 6 | 100 | 12 |
| 16 | 16 | 2 | 90 | 16, 20, 24 |
| 32 | 8 | 1 | 90 | 28 |

Use 6 max(w) transitions in each frame. The sweep narrows the packet
by 10%, probes the original coarse box reversal and changes the filter
on two histories. b=48 is a new field between 32 and 64, with w obtained
by the original approximate gap rule rounded to an even tick. The
contract admits no fifth doubling. Do not extrapolate to a continuum.

## Prospective error model

In frame B take the x Fourier transform with basis exp(i k X).
For outgoing direction d=dy in (0,1,0,-1) the kinetic phase
p=k+beta Y+epsilon t becomes p'=p+beta d+epsilon modulo 2 pi.
Here beta=2 pi b/256, epsilon=beta/8. The normalized coin is
G/2 with diagonal -1/2 and other entries 1/2. The stream reverses
channels, rolls the two vertical departures by d, and multiplies the
east and west departures by exp(-i p) and exp(+i p), respectively.
For the three signed observables use post-coin diagonal multipliers

    delta   1+8d
    A       R (1-cos p') + 8d (1-cos p)
    D       8 (sin p' - sin p) / sin beta
    R       8 sin epsilon / sin beta.

These are expectations, with a common launch norm. In particular the
endpoint term is a difference of sines. Neither the direction-dependent
gradient in A nor the survival of D can be inferred from one packet RMS.

Write P for translation of the state by +1 in Y. Since 8 epsilon=beta,
U(t+8)=P^-1 U(t) P. Thus in the frame shifted by one cell per eight
ticks the single block operator is F=P U(7)...U(0). At t=8m+j the
shifted state is U(j-1)...U(0) F^m psi0. Its multiplier uses phase
k+beta Y+epsilon j. Form F from eight **operators** per k, independent
of the measurement horizon. Use the algebraic launch in B (scalar
phase -bXY/2 in counts, the same two circular components and t=0
reversing shift as the transformed A packet). Fourier transform in x.
Decompose into F eigenvectors, including the launch coefficients.
For a bra/ket pair a,c with eigenvalues exp(i phi_a,c), let h_j be
the complex matrix element between their coefficient-weighted vectors
after the first j operators and the coin, for the indicated multiplier.
It contributes h_j exp(i m (phi_c-phi_a)). Consequently the eight lines

    omega_l = (phi_c-phi_a + 2 pi l)/8, reduced to [-pi,pi)
    c_l = sum_{j=0..7} h_j exp(-i j omega_l) / 8

recover that pair at all integer t. The centre estimator convolves
three normalized boxes of lengths w,w,4w in departure time, so the
transfer is H_w(omega)=B_w(omega)^2 B_{4w}(omega), with
B_n=sum_{j=0..n-1} exp(i j omega)/n. No extra one-tick delay.

**Prediction** for each of delta, A, D is the real sum over k, pairs
and only |omega| < 2 pi/w of c_l H_w, with the state normalized.
Discard every line outside this central interval. This is a spectral
approximation to finite-window error. It uses neither a measured
moment nor a simulated current trace. The infinite-time diagonal alone
misses slow beats. The all-line solution is excluded as a prediction.
The cutoff is the first zero of the repeated box. Outside it,
|H_w| <= 1/(4 w^3 |sin(omega/2)|^3), roughly 0.008 or less for
these w. This is a per-line bound. It does not bound the sum by that
number. The numerical accuracy tests below are hypotheses.

Calculate predictions in complex128 using NumPy, solve for launch
coefficients in the right eigenbasis, and check F unitarity, eigenpair
and launch reconstruction residuals below 1e-8 in max entry, basis
condition number below 1e7, and imaginary leakage below 1e-8.
Use a 1e-8 inward margin in forecast comparisons. These are numerical
checks, not a rigorous enclosure of the spectral prediction.

## Decisions made before measurement

1. Require absolute prediction error at most 0.005 for **each** of
   delta, A and D in **each** of nine readings. For velocity this
   corresponds to 0.000625 cell/tick. Also require the central-line
   model to improve strictly on delta=0 in total absolute error across
   the nine signed drifts. No fit, new exponent or cancellation credit.
2. Test separate physical expectations from the published contrasts.
   At b=64 predict 0.5 < delta < 1 on L=4 and delta > 1 on L=8.
   At (8,32) predict delta > 0.25 for both windows. At (16,16,w=20)
   and (32,8,w=28) predict |delta| < 0.08. At (16,16) predict
   delta(w=20)-delta(w=16) > 0.015. The published change was close
   to 0.04. These are transfer hypotheses under the width change.
   For the new b=48 use the spectral tests only.
3. Use unchanged Crossed.step and XB-8b dual-frame trajectory checks,
   packet, root enclosures, fixed-point integer readout and split.
   Require frame, trace, links, conditioning, norm and per-hop and
   integrated translation identities as in XB-8b. Use inward 2^-70
   on each measured quantity for the direct inequalities. Structural
   errors abort. A scientific miss must print as FAIL even if the
   command completes normally. Report every scored row and failure.
4. Require focused pytest and at least twelve distinct behavioural
   mutants, each with passing clean probe, changed observable and no
   exception-only kill. Count the scientific gates conjunctively.
   Run on one logical CPU under 1,800 s for the experiment, including
   forecasting. Print stdout and stderr separately with byte hashes.

Additional analysis is descriptive only. Use a principal phase in
[-pi,pi) and count signed wraps to separate branch flow and the
bounded endpoint from the sine identity. Check the original windows
against published stdout, examine conditional coherence and separate
window and width effects. No such diagnostic can change a decision.
No baseline modification, external hardware or service submission.
