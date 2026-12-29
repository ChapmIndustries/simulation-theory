# XB-15 | Free recoil and a resolved internal turn | registration

PD, 2026-12-28. Base 3ebfda1ffbbb368444404d12f92e9cf671355626.
Ruleset XB15-CIC24-R4096-M16-DRIFT-1. Freeze this file as UTF-8 with
one terminal LF by SHA-256 before forecasting, testing or evolving.
Local ordering only. Use no random inputs, fitted constants, reranking,
threshold changes or replacement rows. A missing row cannot pass.

## Prepared experiment

Use both Q=4 and Q=8 with q=1/(256 Q), n=11, cold fields, XB-14
initial ray, charge background and Q² launch balance. Here E,B,J,rho
are in q units, energy and **ordinary** momentum in q² units, speed in
cells/tick. Free inertial mass M=16 Q² in these units (one physical
mass at both charges). P=X=0 initially. No wall, layer or support.
Use the unbounded plane up to a zero halo, exact integers or rationals.
Each tick drift X by old P/M. Rotate on the old position by XB-13's
two-port rule with ratio h/(4096*11), h=floor(4096 k/Q²+1/2)
using last balance k. Sample X by floor(2^24 X+1/2) in each axis,
use separable linear cell weights. Spread the two Born transfers at
old X, then translate the new signed distribution (both constituents)
in x then y by conservative link transport. Use XB-13 Faraday/Ampere,
add half its summed doubled Lorentz receipts to P. The signed local
work W=J·(E_old+E_new)/2 summed over links funds the change in k
plus the change in T=|P|²/(2M). No kinetic award for internal motion.

Run these separate cold histories at EACH charge.

* Live through 216. At 217 unrotate both channels back to the launch
  ray with the inverse of the accumulated rotation. Pay for that step
  normally. Hold the ray and coast through 221. Score live bins,
  peak loss, RMS and mean kinetic only over 1..216.
* Frozen register through 216. Latch the rotation register at Q².
  The finite internal energy account still pays all costs. The latch
  cannot spend energy. This isolates loss of readback, with no motor.
* No field through 216. Zero both charges, keep the live walk.
* Short live pulse. Undo the accumulated rotation on tick 3 and hold
  as above through 16. This gives an independently solvable emission.

## Predictions and gates

A. At every step in every row, exact zero residual for continuity and
Gauss on the mesh, magnetic flux, norm, joint energy k+T+H=Q² and
P+P_F=0. No overdraft. Support impulse and work exactly zero.
P_F=2 sum B (R_x E_y, -R_y E_x), R_i=1+forward shift. Check the field
by an independent full-mesh sum of shadow and momentum at least at
heights 2,3 and the endpoint of every row, also 216 and 217 if reached.
The local update must never use those sums. At heights 3..16 of the
short pulse and 217..221 of the released live row require zero charge,
positive H, nonzero recoil, and P exactly minus **emitted free-field**
momentum. From the step AFTER each release require J=0 and constant
P,T,k,H with exact uniform drift. In a driven row total field includes
near momentum. At 216 report inside and outside face-square [-8,8)^2
momenta and check (P+P_inside)=-P_outside. Do not infer bare equality
to the far part alone or classify all energy at 216 as radiation.

B. Exact analytic targets, no evaluation of a coupled trajectory needed.
Step 1 has H=1/976, P=0, next bin still full. For each charged row at
2 predict P=A=-(660,1331)/3631696. For the short released pulse at
3..16 predict P=C=(11,-11)/(16*122²). Thus the following are signed
velocity and kinetic energy forecasts, all exact including signs.

| Q | v at 2 | T at 2 | coasting v | coasting T |
|---|---|---|---|---|
| 4 | A/256 | (A·A)/512 | C/256 | (C·C)/512 |
| 8 | A/1024 | (A·A)/2048 | C/1024 | (C·C)/2048 |

Predict short X(t)=(A+(t-3)C)/M for t>=3. Compare by exact equality.
Derivation uses unloaded first transfers (x,y)=(1,-11)/244,
(a,b)=(181,-649)/14884. B2=curl(J1)/4. Substituting E2 gives
A=(x(y+b),y(x+a))/2. For J3=-J1-J2 the skew cross term gives
C=(xb-ya)(1,-1)/8. The reset transports zero net density.

C. Long-window forecast before the exact trajectories. Independently
drive a vacuum lattice using the unloaded orbit phi=t*2 atan(1/11)
at a stationary pivot, no receipt feedback. Compute ordinary recoil
vector U(t) from those fields or local impulse, in binary64 with no
periodic return to source. Define L=mean(|U|²) over 1..216. Require
L>0. Predict RMS speed sqrt(L)/M and mean T=L/(2M) for both live
charges. Require each within 10% relative inclusive. This weak-coupling
test tolerates phase and translation errors. It is separate from exact
identities. Report endpoint velocity and T too, without an endpoint
fit or gate. No reference trajectory may drive the registered law.

D. For BOTH live charges before release require a positive peak and
endpoint debit, a step using h<4096 after a prior debit strictly below
the published Q8 peak 0.1064452839, and a changed normalized ray
relative to frozen at first changed turn. At Q8 the first threshold
is strictly above 1/128 in the sense that equality retains h=4096
(the bin width is 1/64). Require actual translation feedback: at tick
3 sampled centre nonzero and deposited J different from the stationary
Born transfer. Frozen must keep the unloaded ray and register, lose
net balance and recoil. Neutral must retain unloaded ray, Q², zero
source, work, fields, displacement, momentum and kinetic energy.

Overall physics PASS iff A through D pass for both charges. Log any
violations without changing the gates. Report test, ruff and mypy
status separately. Require at least twelve distinct executable
behavioural mutations killed by focused pytest failures, no import,
collection or syntax failures counted. Preserve prior registrations.
