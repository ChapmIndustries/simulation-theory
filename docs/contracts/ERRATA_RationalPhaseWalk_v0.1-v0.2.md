# Proposed errata for RationalPhaseWalk v0.1 and v0.2

BB · 26 December 2026 · Proposed local checks for imported control states

These two changes address [AB items 1 and 2](../../runs/2026-12-26_rational_phase_walk_cleanroom.md#ambiguity-list).
They leave trusted histories, the step equations, both encodings and all
registered inputs unchanged. Neither pinned contract has been edited.

Use P = B/2^p for the integer scale of the uniform pulse. AB calls this
quantity H. In v0.2 H denotes the magnetic field instead. U, V and W below
are the uniform x electric numerator, x angle numerator and signed work
credit. W is distinct from the west channel. Q in v0.1 is q in the v0.2
compatibility branch. Measure j before applying the feedback switch.

## 1. Feedback-off construction and import

**Proposed addition to v0.1 §4.** For either control, at construction and
on import require U=P and W=0. In mode 1 also require V=−355 t P.
Keep the measured probe currents and support impulse. Require I=−jx as
on the connected path. A control need not have a silent probe in mode 1.

**Proposed addition to v0.2, compatibility only (q≠0).** Check the
same controls at every stored site. Require b=0 and e=(P,−P). In mode 1
require v=(−355 t P,355 t P). Check W=0 on the v0.1 projection. Compute
the work and impulse from the history when forming that projection.
Do not add either account to the v0.2 slice or root.

**Reason.** Feedback-off removes the current from the field update.
The uniform field has no curl. Thus P'=fP and V'=f(V−355P), starting
at V=0. Division by P' gives an exact decrement of 355 per tick.
For (Q,p,s)=(2^30,17,3), discarding the first kick and storing V=0
violates this identity even though the first probe current vanishes.

## 2. Phase-off construction and import

**Proposed addition to v0.1 §§2 and 4.** In mode 2 require
V=jx=jy=0 and L=(4Q²)^t, including on import. Retain U=P and W=0.
The pulse, clocks and support checks still apply.

**Proposed addition to v0.2, compatibility only (q≠0).** In mode 2
require v=(0,0) and measured j=(0,0) at every site and L=(4q²)^t.
Retain the uniform field checks in item 1. Apply these tests before
accepting an imported control slice or its legacy projection.

**Reason.** Every phase-off Cayley bin is zero and every multiplier
denominator is 4Q². At the first full tick for the base setting,
L=4Q²+3217². Relabelling that slice phase-off and zeroing V keeps its
zero current but cannot give a valid phase-off predecessor.

## Scope in the general v0.2 branch

For q=0 require L=F(D F²)^t in all three modes, even for zero digits.
In phase-off keep v zero, retain the frame factors and check the
zero probe current for this prescribed carrier. In feedback-off keep
the measured probe and the compensating charge and current. Apply the
local curl updates in either control. Constant e/B and a uniform linear
kick need additional initial symmetry. For example, a single x pulse
of 2^−14 at (0,0) gives e'(0,0)/B'=(2,1)·2^−16 in **both** controls.
Applying item 1's uniform test here would reject a valid trajectory.

These are necessary local checks. Establish reachability by replay from
the trusted initialization. The [BB tests](../../tests/test_walk_waves_differential.py)
record the two import witnesses against the pinned, pre-errata constructors.
If these proposals are adopted, change those acceptance witnesses into
rejection tests when updating the source pins.
