# DB | Mirror splitting in a walk plasma

26 December 2026. Base d8746ace1a3065a5291d0021350246760a7f8993.
Freeze and hash these UTF-8 LF bytes locally before generating any
DB history (including linear traces), fit, test, mutant or replay.
The already published XB-6 case is an anchor, not a blind discovery.
During design only I inspected analytic eigenvalues and transverse
residues on candidate bins 1 <= a <= 8, 0 <= |b| <= a. Some modes
grow, for example (4,0) at s=2. This is a prospective test on stable
injected modes. No fit or measured history was used for selection.

## Inputs and predictions

Use a periodic 32 by 32 mesh. Write k=2 pi (a,b)/32, s=1,2,
n=s^2/64, g=355/904, r=gn. For each row include BOTH orderings and
ALL independent signs, discarding duplicate index tuples only. This
gives 40 signed directions (20 unoriented) per density. In each row
use w+ for ab>0, w- for ab<0 and the common entry on axes. The split
is reflected minus original, w- minus w+, in radians per tick.
Different rows can have different wavelengths. Compare mirrors only
within one row and density.

| s | a | b | w+ | w- | split |
|---|---|---|---|---|---|
| 1 | 8 | 0 | .721222185 | .721222185 | .000000000 |
| 1 | 8 | 3 | .781252213 | .781036360 | -.000215853 |
| 1 | 4 | 2 | .439666680 | .445391564 | +.005724884 |
| 1 | 5 | 3 | .569027291 | .570438782 | +.001411491 |
| 1 | 4 | 3 | .491142483 | .492557569 | +.001415086 |
| 1 | 4 | 4 | .555961638 | .554218755 | -.001742883 |
| 2 | 8 | 0 | .717128699 | .717128699 | .000000000 |
| 2 | 8 | 3 | .770336478 | .772399101 | +.002062624 |
| 2 | 4 | 2 | .461528003 | .471044731 | +.009516729 |
| 2 | 5 | 3 | .596039395 | .592565641 | -.003473755 |
| 2 | 4 | 3 | .509806170 | .511670211 | +.001864041 |
| 2 | 4 | 4 | .582277126 | .570798766 | -.011478360 |

Rounded display only. Use the following unrounded prescription. Take
the smooth exp(i theta) limit before differentiation. Factor out the
free carrier of each channel. Fourier transform the real and imaginary
parts (a_sigma,b_sigma) of fractional perturbations separately, with
synthesis exp(i k dot x). Each pair has two components, x and y.
Write P for the 2 by 2 all-ones matrix divided by two, R=I-P.
In positive link tail coordinates, h_j=exp(i k_j), D=(1-1/hy,1/hx-1),
K=(1-hy,hx-1), the one-step map M on 13 complex Fourier coefficients is

    p_sigma=P a_sigma - R b_sigma,  q_sigma=R a_sigma + P b_sigma
    theta' = theta - g E,   H' = H - K E / 4
    a+' = p+ / h,           b+' = (q+ + theta') / h
    a-' = h p-,             b-' = h q- - theta'
    J' = n (p+ - h p-) / 2, E' = E + D H' - J'.

For the phase-off control set the kick gain to zero. Start from E=D
with all remaining variables zero. Define L_t=Re(D* E_t / (D* D))
where * denotes conjugate transpose. In the connected map identify
the simple positive unit pole with largest absolute transverse residue
in [.02,1.2] (break ties by lower frequency). The residue of z is
(D* v_E)(l* initial)/(D* D) with l* v=1 for the left/right vectors.
Require | |z|-1 | <= 1e-8 and frequency within 1e-8 of the stated
entry. As a separate scalar check put

    u=cos w, A=(kx+ky)/2, C=cos((kx-ky)/2), U=cos A
    X_sigma=cos(w+sigma A), Q_sigma=4 X_sigma^2-4 C X_sigma+2 C^2-2
    S=sum_sigma(3+C^2-4 C X_sigma) Q_{-sigma}
    F=(2u-1-CU) Q+ Q- - r S/4 - r^2 (1+u)(1-C^2)/2.

Require |F| <= 1e-10 and min |Q_sigma| > 1e-6 on the selected line.
At zero response use w=2 asin(hypot(sin(kx/2),sin(ky/2))/2).
The analytic finite-window prediction is the estimator below on L_0..64,
including every mode. Save a numeric prediction stream before sampling.
No window adjustment to the pole gate is allowed.

## Measurement

Identity frames, F_frame=1, q=0, p=44, v0.3, no drive, FULL and
PHASE_OFF. Use P0(x,y)=round_even(2^32 cos(k dot (x,y))) on
plaquettes and pulse=(P0-P0_down,P0_left-P0). Use exact integers
throughout the update including the production ternary link. Measure
both signs and both orderings independently. Permit the exact cyclic
translation reduction j=(a x+b y)/d mod (32/d), d=gcd(a,b,32).
Remove the spatial factor i^(x-y) on storage, restoring it on lift.
East/north links gain -i,+i respectively in this representation.
Check the lift against full production Light on the 32-square through
at least three ticks on an oblique bin and against the anchor tiles.
No initial longitudinal field or magnetic field. Require exact charge,
continuity, Gauss, magnetic flux, unrounded circulation, streaming sums,
and staggered energy plus walk work on every tick. Check nonzero
magnetism for every history, current in each full history and none
with phase off. No external work.

Record t=0..64 inclusive. At k use the Fourier coefficient of the two
electric components in tail coordinates. Use the real part of D* E_t
divided as a complex number by D* E_0. Report the longitudinal over
transverse RMS ratio at k from the orthogonal complement, including
complex amplitudes and all slices. For the linear L/T prediction use
the same projections on the full tangent. Do not gate leakage.

Use the same blind matrix pencil for any normalized series y. Take
H0_ij=y[i+j], H1_ij=y[i+j+1], 0<=i<32, 0<=j<=32. Truncate the SVD
U S V* of H0 at singular values strictly above 0.0001 times the largest.
Take eigenvalues of U* H1 V S^-1. Least-squares fit their powers z^t
on all slices. Keep the largest absolute coefficient at positive angle
in [.02,1.2], ties to lower angle. No prediction enters the estimator.
For both linear and measured rows require finite fits with modulus
within .01 of unity, amplitude >= .1, relative reconstruction norm
<= .02. The smaller cutoff than XB-6 (.001) is to resolve weaker
nearby lines. Also report the original .001 result on the (4,+/-2)
s=2 anchor for comparison only.

## Conjunctive decision

* Require the complete 160 histories, 10,240 transitions, both checks
  of each connected pole and all audits. Require each measured frequency
  within 1e-4 rad/tick of its finite-window prediction and within 0.5%
  of its pole. No re-selection, averaging or omission.
* For EVERY horizontal or vertical reflection compare signed differences
  in measured frequencies to the corresponding differences in poles AND
  in fitted linear predictions. Use absolute error <= max(0.02 |prediction|,
  1e-4) rad/tick. Thus the absolute allowance applies below .005.
  Also require the correct sign for every nonzero tabulated split.
* For each orbit require pairwise equality to 1e-9 rad/tick in each
  of pole, linear fit and measurement within {k,-k,(ky,kx),(-ky,-kx)}.
  Impose full square symmetry for phase off. Compare unrounded values.
* Require focused pytest, >=12 independently killed behavioral mutations
  and unchanged XB-3/4/5/6 stdout against the digests in the XB-6 note.
  An exception, changed digest or syntax error does not count as a kill.
  Report failures under the same plan.

Use Python 3.11+, NumPy and one BLAS thread. Run from the root with
PYTHONPATH=src. Use experiments/walk_light_chiral.py --predict first,
then the same command without the flag, then walk_light_chiral_mutants.py
in experiments. Record SHA-256 of the plan and stdout.
