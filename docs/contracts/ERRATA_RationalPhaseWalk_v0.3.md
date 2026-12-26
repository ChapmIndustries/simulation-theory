# Proposed clarifications for RationalPhaseWalk v0.3

CB, 26 December 2026. Applies to the [v0.3 contract](CONTRACT_RationalPhaseWalk_v0.3.md)
at 8f21374b8721f297a7c716db4b16cdb37585a63c. This proposal leaves
the published bytes, rule number, transitions and digest scheme in place.
See the [CB tests](../../tests/test_walk_light_differential.py) for
the examples. The quoted paragraphs are suggested replacement or
insertion text.

## 1. Which current has zero divergence?

“Both curl* and the applied current have zero divergence” could be
read as a condition on the total current subtracted in Ampere's law.
It only holds generally for the external drive. In the first seeded
box, the probe has nonzero divergence at the second arrival.

> Write S for the external current and a for the applied walk current.
> Require div S=0. The identity div(curl* b)=0 holds identically.
> The walk current satisfies div j'=f rhoN-rhoN'. In modes 0 and 2
> take a=j'. In mode 1, rho_c=s²B/64-rhoN and j_c'=-j' in the
> respective slice units. Then a=j'+j_c'=0. Still measure j' for
> continuity and diagnostics. Require rho_c'-f rho_c+div j_c'=0.
> Use j_0=0 for the preparation. The first measured crossing is j_1.

## 2. Preparation, layouts and valid time interval

> Accept a full v0.2 Setup with Mesh(W,H,0), p, s, mode, frames, F,
> pulse and q=0. Both arrays contain W H pairs in x-fastest order,
> even for stripe=1. Every array and pair is a tuple and each scalar
> is a plain int. Test full translation symmetry before retaining
> indices 0 through W-1. The reduced neighbor table is (r+1,r+1,
> r-1,r-1) modulo W in E,N,W,S order. Do not use the v0.2 x-y
> quotient. Both y hops acquire the representation sign. Every
> subsequent source has W pairs in stripe mode and W H otherwise.
> An omitted source or None denotes the all-zero array. Source t
> affects the arrival e_t and external_t, after the t-th transport.
> Site sums use one copy on the mesh and W on the stripe.
>
> Start at t=0. Permit arrivals 1 through 136 inclusive. Reject an
> attempt to advance t=136. Reject an out-of-range signed phase bin
> before transport, even if it would be the final transition. Check
> each stored v with its own B on validated snapshot import, too.
> Component bounds on pulse and source do not guarantee that a
> future kick will fit. Rejections leave the old state unchanged.

For example at p=8 a uniform x pulse of 3 is admissible at genesis
but its first connected kick exceeds the bin limit. A pulse of 2
succeeds. The 3 case succeeds with the phase kick disabled.

## 3. Saved states and trust

> The public forward protocol is Light.start followed by step. An
> imported slice can pass algebraic checks while violating its history.
> To treat a snapshot as reached, replay the specified initial state
> and every source in arrival order. Check t, L=F(D F²)^t, the full
> represented state, and each work account separately. In mode 1,
> work is identically zero. Neither the combined work balance nor
> the root alone establishes that the encoded split is attainable.

A useful optional strengthening of the production import validator
is to require work=0 in mode 1. It already holds on every legal path.
This would change acceptance of some constructed records. Review
that change separately from editorial clarifications.

On a cold identity grid in mode 1, t=1, the production constructor
accepts work=1 and external=-1 together. It also accepts the original
accounts and uniform v=(B,0). The first example preserves the total.
The second adds no curl but contradicts the first kick. Both change
the root. Neither can arise at this tick from the stated genesis.
The production constructor rejects v=(904B,0) at import. The reference
container is intended for forward replay and its local check alone
does not validate this import. Its next step rejects the phase.

## 4. Encoding, units and stream order

> Use unsigned byte 1 for a negative integer and 0 otherwise, then
> the four-byte length in little-endian order, then the minimal
> little-endian magnitude. Zero is five zero bytes. Use exactly
> 32 digest bytes, with no text conversion during aggregation.
> Hash the twelve header integers followed by seventeen integers
> per stored site. Preserve F, unreduced numerators and the stripe
> bit. For hand checks the phrase “one unit” means numerator 1 in
> pulse units 2^-p, so E'(0,0)=(2,1) times 2^-16 at p=14.
> The kick h=(-355,0) precedes the rescaling v'=f h.

Suggested XB-5 reproduction note, separate from the frozen registration.

> Use F=1 and stripe=1 throughout. Within each standing triple hash
> t=0..80 with modes 0,1,2 inside each tick. Within each driven row
> hash t=0..128. In each case concatenate raw roots and apply SHA-256.
> Hash the six binary triple digests in registered (s,W,m) order,
> then the four binary drive digests in (s,below/above) order, together
> in a single SHA-256 stream. This grouping is specific to XB-5.
