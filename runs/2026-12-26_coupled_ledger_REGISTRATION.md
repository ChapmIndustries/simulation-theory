# YC-1 | Coupled ledger | 2026-12-26

Base 656009b4ee4cd12c35842ea6a2c74425df415f97. Freeze these LF bytes before
generating any chain or running tests. The date identifies the relay. The
hex predictions below come from analytic endpoint evaluation only, using
the pinned snapshot constructors and their existing root functions. No
step, chain, fitted parameter, ledger output or external worker is used
to obtain a target. Zero tolerances. Count transitions after genesis.

## Inputs and predictions

All four use LatticeEM plasma, periodic coordinates, identity streaming,
no mixer and T=0, from tick zero. Except where specified, planes and links
start at zero. Use unchanged joint roots, v0.2 for the first three and
v0.3 for the last. A state at tick t has walk clocks t and zero mixes.

1. packet, 1000. WA-1 section B explicitly includes K=0. Extend that
   exact control on 15 by 15, vacuum, q=+1, unit real east channel at
   (4,6). At t the sole occupied site is ((4+t) mod 15,6) with amplitude
   1. Fields, links and background remain zero. This is the long WA-1
   packet test. It cannot establish long-lived feedback.
2. charged, 6. Same packet with K=1024, fixed background -K at injection.
   Check the unmodified feedback case too. Its north front Ex(4,5+t)
   is -1024/4^(t-1) at ticks 1..6. Step 7 MUST reject atomically because
   -1 is outside the integer link sector. A 1000-tick charged single
   packet would contradict the pinned law. Do not count repeats or resets.
   To predict the entire tip let C be the oriented lattice curl and J_s
   the east impulse K at (4+s,6). For lag l=t-1-s use
   E_t = -sum_{s<t} sum_{k=0..l} binom(l+k,2k) (-C^T C/4)^k J_s.
   This is the polynomial solution after eliminating B (homogeneous
   recurrence coefficient 2I-C^T C/4). A_t=-sum_{u<t} E_u/4 before
   reduction, B_t=C A_t. Equivalently use binom(l+k,2k+1) and an extra
   factor +1/4 in the impulse sum for A_t. The leading east hop always
   sees a fresh link, so the final amplitude is 1.
3. sheet, 1000. An additional active control, distinct from the packet.
   Repeat the charged injection down x=4 in all 15 rows. Every row stays
   equal, curl vanishes, Ex(x)=-1024 times the number of s in [0,t)
   with 4+s=x mod 15. All link changes are zero mod four. No magnetic
   field. The 15 east channels arrive with unit amplitude at x=14.
4. random, 200. Draw one reproducible, spatially nonuniform closed input
   in an exactly extendible sector. W=7, H=5, M=2^32, ions=electrons=M,
   K=4. Define b(tag,i) as byte 0 of SHA256 of ASCII YC-1/tag/i with
   literal slashes, tag substituted and i canonical unsigned decimal.
   For axis d=x,y at coordinate z take r=1+b(rD,z)%32 and
   p0=4*(b(pD,z)-128), substituting lowercase d for D. At i=x+7y,
   chi=b(chi,i)%4, initial links grad chi mod 4. Plus has east and
   north amplitudes r_x, r_y times i_unit to the respective exponents
   b(e,i), b(n,i). Minus has west and south with tags w,s and the
   same magnitudes. Other channels vanish. This is random within a
   separable family, not a claim about generic random initial data.

   In either axis, write a=r^2, J+_s(z)=4a(z-s), J-_s(z)=4a(z+1+s),
   J=J+ + J-. Orthogonal contributions are independent. B=0 and
   (E',p')=(p-J,p-E). Use the closed solution
   v_t=R^t (0,p0) - sum_{s<t} R^(t-1-s) (J_s,0),
   R=((0,1),(-1,1)), R^3=-I. For t<=200 magnitudes are bounded by
   D=512+200*8192. Joint Gauss gives electron count
   M+sum_axes 4(a(z-t)-a(z+t))-div E, at least M-8192-4D > 4D.
   This covers four outgoing requests, so no cap binds, F=p' and
   the plasma account stays zero. E and p stay multiples of four.
   Add (p_t-p0)/4 to the initial link, mod 4. On hop s use the new
   link at source for plus, at destination for minus (two signs cancel).
   Work for each sign is M sum_{s,edges}(E_s+E_{s+1}) Jsign_s.
   Support in each axis is 2M sum_sites(p0-p_t) by telescoping the
   charge terms on the torus. Origin totals are M sum p0^2 and
   2M sum p0 per axis. Demand distinct nonzero work, nonzero support,
   changed links, unchanged total energy and both momenta.

## Decision

Require the four predicted roots, lengths and front/terminal checks,
independent replay of every header from genesis, identical states, direct
CLI success on every published stream and rejection of altered input.
Require post-commit sampling of one transition in each chain, replay
from its accepted parent alone and rejection of a wrong sampled root.
Report work and elapsed integer ns separately. No speed gate. Require
at least 12 tamper cases with no partial acceptance, at least eight real
source edits killed by tests with a passing baseline, clean focused
pytest, Ruff and mypy, and identical stdout bytes on a second run.
Report the measured stdout SHA-256 after the run. A missing gate or
mismatch fails YC-1. Preserve failures and identify any code corrections.
The long charged single-packet interpretation is explicitly infeasible.

## Literal joint state roots, hex

    packet 1000 e10314bae48af1d38351bd5adf07f5e434c7ed29eed9d8b1d9fa664f84e0d2b6
    charged 6 bdc8a4cdf05a080c3b3505c680514aac203001384f0ae98acdc46a36fd2473b7
    sheet 1000 1d929107ab38fccef5da997d986e47d52f4da91f9aeb45bd383faa73c58ac2d9
    random 200 fc9c64b779d4d65a18aec39c6a616fe9a9f2d742bdb206db14af7685ede926b1
