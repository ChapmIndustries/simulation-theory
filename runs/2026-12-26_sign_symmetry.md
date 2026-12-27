# CE-1 | Why the mirror edge matters

**PASS for the reflected symmetry. BC strict remains FAIL.** A crest
centered on site 0 has an east-pointing link on either side. The opposite of
the right-hand reading is on the left in the reversed run. A uniform
wave hides the distinction. A ripple exposes it on the third hop.

[Plan](2026-12-26_sign_symmetry_REGISTRATION.md) ·
[Exact fractions](2026-12-26_sign_symmetry_predictions.tsv) ·
[Tests](../tests/test_sign_symmetry.py) ·
[BC report](2026-12-26_spectral_xb34.md)

## Which transformation commutes with a step?

Work in the [v0.2](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.2.md)
longitudinal preparation, identity frames, r=x−y. Divide physical
amplitudes by i^r [−(1+i)/√2]^t. In E,N,W,S order they have form
(A,−iB,σB,−iσA), σ=(−1)^t. Here B is a spinor component.
Initially A=B=1. With U=(1+i)/2, V=conj U and z_r the unit
positive x transport, substitution into the sender sums and differences gives

    A'_(r+1) = z_r (U A_r + V B_r)
    B'_r = conj(z_r) (V A_(r+1) + U B_(r+1)).

The other two channels reproduce the same pair with σ reversed.
Their weights make J_y(r)=−J_x(r−1). The same relation for E and
the kick is therefore preserved, the curl vanishes and H stays zero.

Exchange A and B at −r. A directed x edge from r to r+1 maps to the
reverse of the edge starting at −1−r. For y the partner starts at
1−r. Negate E and the phase there. Nearest-even rounding is odd,
the balanced digits negate and z becomes the conjugate partner.
The two equations exchange exactly. So the probe reverses, Ampere
preserves the mapping with either switch, and density reflects as a
scalar. The fixed background div E₀−n also reflects. Each preparation
determines its own background.

The XB-4 x pulse obeys w_r=w_(−1−r). Only for such an edge-even
profile does this reflection give the simple negative pulse about
this origin. For a generic profile one must reflect the input too.
Here half-wave shifts 16, 8, 16 for m=1,2,3 also negate w while
preserving the carrier. Either pairing cancels the projected sums.
Spatial uniformity collapses reflection to same-edge reversal for
observables. The uniform [v0.1](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.1.md)
Cayley link also conjugates under reversal. This is a statement about
the law continued to both signs. Its constructor admits only +1.

## Where the even part enters

Write d=(|A|²+|B|²)/2, I=Im(A conj B). The two outgoing weights
are d−I and d+I, so the x probe u=J/n after a hop is
(d_r−d_(r+1)−I_r−I_(r+1))/4. This velocity differs from the
stored link coordinate. Hop one has zero current. Its pair at r is
(a_(r−1),conj a_r), with a,b the first two x rotations computed
directly from one and two initial kicks. Thus I at hop one is odd.
At hop two the two signs' d values sum to 2 at each site. Expanding
A₂ conj B₂, the UV terms cancel in the sum of imaginary parts.
More explicitly, the two factors in A₂ conj B₂, after taking out
b_(r−1)b_r, are U a_(r−2)+V conj(a_(r−1)) and
U conj(a_r)+V a_(r+1). U²=i/2 and V²=−i/2 leave exactly

    F_r = Re[b_(r−1) b_r (a_(r−2) conj(a_r) − conj(a_(r−1)) a_(r+1))]
    Δu_x(3,r) = −(F_r + F_(r+1))/4,     Δ = positive + negative.

The third rotation drops out of each weight. At x0, F₀=0. With
α=arg a, β=arg b, the result is ½ sin(β₀+β₁+(α₂−α₁)/2)
sin((2α₀−α₁−α₂)/2). The two small factors give a quadratic
defect in the realized angles. Spatially different phases interfere
at the coin. The carrier parity cancels in the weights. A fixed
quantizer has a dead zone, so this order statement concerns the
angles, with no Taylor expansion through a bin boundary. For these
three inputs α₀<α₁<α₂<0 and both sine arguments lie between −π and
zero. Thus Δu is positive, with no need to infer the sign from a fit.

## Prediction and check

I knew the qualitative result and first site from the brief. I froze
the all-edge formula and then saved the exact x0 fractions before
reading BC's table or its existing edge-zero witness. The printed BC table and [earlier witness](../tests/test_spectral_witness.py)
already give the x0 result. The extension here covers the spinor,
both axes and arbitrary edges. The following comparison uses ΔJ=nΔu, n=9/64. Only the display is rounded.

| m | Predicted ΔJ | Predicted Δu | BC table and production |
|---|---:|---:|---|
| 1 | 1.180721079e-11 | 8.396238784e-11 | match |
| 2 | 4.045328710e-11 | 2.876678194e-10 | match |
| 3 | 6.953266787e-11 | 4.944545271e-10 | match |

Full ΔE=−ΔJ. Feedback-off has the same probe defect and ΔE=0.
Phase-off and m=0 have zero defects. All 768 tick-three edge pairs
matched by integer cross multiplication. Over 12 pairs of 137 slices,
reflection, projection and the positive root digest passed. Each
nonuniform connected run missed same-edge reversal on all 8,576
edge-times from tick 3 onward for both quantities. With feedback off
only the probe missed. An asymmetric preparation also passed when
reflected. The 1,644 positive roots reproduced the registered SHA-256
94d0eb348bddcc305d2491ecdb70dc2fc081f2f7c57fad15ccb8c1be3e076506.
All 15 tests below passed. The installed AnyIO plugin emitted one
pytest deprecation warning. This checks the XB-4 sector of BC. No
XB-3 or spectral refit.

Local order on 26 December 2026, UTC, base 8f21374b8721f297a7c716db4b16cdb37585a63c.
These hashes provide a local record without an external timestamp.

- 17:18:30 plan SHA-256 cee23fbe13b46de90721ce1f0447cce712c406c29b7d395adc9581993a94fcf8
- 17:19:19 fractions SHA-256 bad7b249205978e86856f396e300b7d7004f072392685864e628bc4b6375e50e

## Repeat from the repository root

    PYTHONPATH=src:. python tests/test_sign_symmetry.py --predict | sha256sum
    python -m pytest -q tests/test_sign_symmetry.py tests/test_spectral_witness.py
