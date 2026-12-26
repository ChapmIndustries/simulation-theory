# YA-1 | Free recoil on the reversal track

Local pre-registration, before running dynamics. Base
656009b4ee4cd12c35842ea6a2c74425df415f97. Use the exact bytes of
this file (UTF-8, LF, final LF). Record SHA-256 before running and
make the runner check it before evolution. Report the first attempt
and any repairs. No fitting, stochastic inputs or tolerance. Execute
from the repository root with
`PYTHONPATH=src python experiments/recoiling_walker.py`.

## Fixed mechanism and inputs

Use v0.3 fields, plasma, two Z4 charges, no mixing or temporal phases.
One neutral tagged scatterer swaps E and W for the selected species at
its current cell. It switches selection on a nonzero impulse. Zero
selection is transparent. Only this contact can change a channel.
All body momenta are doubled. A tag of mass m takes
q=(4K(|E_channel|²−|W_channel|²),0) from that species there. Each
neutral grain of mass G=2^64 starts at its own cell and takes the
local non-coin impulse defined below. For every body,

    P' = P + q,    h = floor((r + P' + m)/(2m))
    r' = r + P' − 2m h,    cell' = cell + h (periodic)
    T = (G/m)|P|²,   ΔT = (G/m) q·(2P+q).

Apply per component with −m ≤ r < m, use G for grain mass, require
|P'_i| ≤ 2m. All bodies start centered at rest. Set M=2^32, D=4G/M.
Tag internal energy starts at A=2^92 and pays ΔT. Each grain starts
with F=2^128 and pays its own ΔT after receiving D times the v0.3
local work of both walkers and plasma. Reject negative internal
energy. No body momentum is assigned from a box-wide difference.

Repeat XA-1, 33×33 vacuum, zero fields and links, unit real east
channels of opposite signs at (13,16), K=4^12, tag at (X,Y)=(16,16),
arrival τ=3. Use t=0..16 inclusive. In order use heavy mass 64K
with initial selections s=+1,−1,0 then light mass 4K with s=+1,−1.
Use the identical A and F in all five histories. Run the original
v0.3 static swap of member s at (X,Y) as the heavy reference
(identity for s=0). Compare against actual pinned code.

## R1. Momentum and energy on every block

At every snapshot recompute from the decoded state. With R_i=1+shift_i,
N the minimum adjacent ion density, E and p positive-edge variables,
a the Gaussian channels and d their unit direction vectors, require

    P = 4 Σ B(R_x Ey,−R_y Ex) + 2 Σ (Nx px,Ny py)
        + 2K Σ |a|² d + P_tag + Σ P_grain = (4K,0)
    U = M Σ (E² + 4B² − B curl E) + Σ Np(p−E)
    H = D U + Σ_bodies (T + internal) = A + 1089F.

Require t, both norm-one packets, common Z4 links, joint Gauss, vacuum
stocks, exact continuity per species, and sitewise shadow-work balance.
Require each transition's grain impulse to use the old local density ρ,
new magnetic field b and actual total conventional current J,

    q_x = Ex R_x ρ + 4 b R_x Jy + 2 Nx Ex
    q_y = Ey R_y ρ − 4 b R_y Jx + 2 Ny Ey.

Use local work (E+E')·[M(J_plus+J_minus−electron_flux)+N p'] on
the two outgoing edges. Audit the force and work independently with
the test oracle. Check zero fields through τ and throughout the control.

## R2. The first kick

For each s≠0 at tick 4, require P_tag=(4K,0)=(67108864,0) exactly
equal to the actual v0.3 support impulse. Every grain momentum is
zero. The tagged species loses 4K in doubled x momentum. Require
Ex=sK only at (X−1,Y),(X,Y), all Ey,B zero. Each of these two grains
loses DMK² internally. The tag spends (G/m)(4K)², equal to 2^86
heavy and 2^90 light. The selection changes to −s. The control has
no kick, drift or spending.

## R3. Heavy limit

Each turned packet is at (X−(t−τ),Y) after τ. Its partner stays on
(13+t,Y). The tag stays at (X,Y), and after τ its x remainder is
4K(t−τ), at most 52K < 64K. Compare all seven EM grids, clock,
dimensions, ruleset, canonical EM bytes and root, both entire walks
and the sum of all mechanical momenta versus v0.3 support for each
of the 51 heavy snapshots. Full joint roots use different formats.
No comparison of a terminal slice alone suffices.

## R4. A moving defect changes the front

In either light turn the same initial impulse reaches the positive
half-cell tie. Require x_tag=X+t−τ after τ, y_tag=Y, r_x=−4K,
r_y=0. At t=4 the tag shares (X+1,Y) with the other eastbound
packet. That packet reverses on 4→5, then stays at x=X+1−(t−4).
The first packet follows R3. From t=5 require P_tag=(8K,0),
selection s and zero tag fuel. No third contact occurs. The mass
alone differs between matched inputs. Predict first E differences
at t=5, first B differences at t=6. At t=5 both masses have Bz
equal to −sK/4 at (X−1,Y),(X,Y) and +sK/4 just south, zero elsewhere.

Probe x=X+1 where the two fronts differ. At each d=0..10 require
**all earlier samples zero**, first nonzero at t=6+d on rows Y+d
(north) and Y−1−d (south). South is the negative of north. Predict

    B_light,north = −s (d+1) K / 4^(d+2)
    B_heavy,north = −s (d+5) K / 4^(d+2).

In particular the first north values for s=+1 are −1048576 versus
−5242880, then −524288 versus −1572864. At d=10 they are −11
versus −15. From 4δ²B=ΔB+curl J, the t=5 face at X has d+1
shortest paths (one east and d north steps), each contributing
−sK/4^(d+2). Heavy alone adds the straight d-step path from
the continuing current at X+1, worth −sK/4^(d+1). The returning
light current at X and all later sources arrive too late. At the
first hit also require the local north flux
−M B_new(Ex_old+Ex_new) evaluated one edge above the face for E
to equal M B_new², positive. These are first supports, not peaks.
Require every B grid to match the vacuum recurrence driven by the
predicted tracks, independently of measured currents.

## Additional non-vacuum gate and replay

Repeat XA-1 E1 for one block on 4×3, K=4, both east at (0,0),
transparent tag at (0,0), m=64K, same A,F. Uniform pos=neg=1,
Ex=4, px=2M+4, py=M/2, other components zero. One electron is
granted east. Require Ex'=5, px'=2M, others unchanged. Each grain
takes (8,0), drifts to r=(8,0) and gains 9MD−64 internally.
The total mechanical impulse (96,0) must match v0.3. H and both
P components must equal the non-vacuum genesis totals.

Repeat all six histories from fresh starts. Check equality of every
decoded state and joint root. Count 81 transitions and 87 snapshots
before replay. Hash concatenated raw 32-byte v0.4 roots in the above
order with time increasing, including genesis, first pass only.
Record that SHA-256 and stdout SHA-256 after running as replay
fixtures. PASS requires all gates. Unit and independent tests,
at least ten distinct source edits killed by named passing witnesses,
ruff and mypy are separate acceptance checks.
