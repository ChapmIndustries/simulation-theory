# ZB-1 | Independent recoil differential, 2026-12-26

Local prospective registration. UTF-8, LF including final LF. Record its SHA-256
and substitute that digest for UNSET in the runner assignment before any
evolution. The plan locks the runner with only that assignment reset to UNSET.
The runner locks the plan, contracts, YA-1 registration, independent reference
and all production Python sources on its scalar path. Check before genesis.

Runner normalized SHA-256 39f9b561dbcf624fee4ffff455173d22371a39e579cba7055e236a6538d08873
Reference SHA-256 10a116c0e3fe571e03950a3a9d18bb910525bd050e0644bcbd3f35548b4c60e1

Base cc755983685a16f9915fa4a287f4bc52e915da79. Run from its root with
PYTHONPATH=src:. python experiments/recoiling_walker_differential.py
on CPython 3.12. Repeat from scratch. Preserve the first outcome. No
dropped seeds, resampling, smoothing, tolerances or fitting. Stop on the
first surprising exception or mismatch and report case, tick and cause.
Do not modify a failed prediction. Distinguish setup failures from data.

## Independence and scope

The reference including the v0.4 envelope was completed and hashed before
opening the production implementation. Its only physics inputs were the
draft v0.4 text and YA-1 plan. Both omit the imported byte formats. The
runner supplies a separate encoder per LatticeEM v0.2 §3 and CoupledBlock
v0.1 §4 after the freeze. Each model starts from the case inputs and steps
its own previous state. The only shared subsequent input is T. Previously
published YA-1 data are known fixtures. ZB tests interoperability, not a
blind prediction of that existing experiment.

## Gates

1. In YA-1 order run H+, H-, H0, L+, L- for 16 steps on 33 by 33, then
   E1 for one on 4 by 3. Include genesis every time. The four requested
   turns give 68 snapshots. Including both controls gives 87 in 81 steps.
   Require SHA-256 of the 87 concatenated raw joint roots to equal
   0bd09035eb1a99672ac1a512b1f1ca3baadfbae3a7e6eacb48425aac4c72e4c1.
   For K=4^12 require (H,Px,Py)=(2^92+1089*2^128,4K,0). Fields vanish
   through t=3 and always in H0. On turns at t>3 the doubled tag momentum
   is 4K east except for light t>=5 where it is 8K. Fuel is 2^92-G*Px_tag^2/m.
   Heavy (x,rx)=(16,4K(t-3)), light (16+t-3,-4K). Flip on each kick.
   B at (17,16+d) is zero before t=6+d, then -s(d+c)K/4^(d+2), with
   c=5 heavy and c=1 light. Negate for (17,15-d), d=0..10. In E1 require
   Ex'=5, px'=2M, remaining planes unchanged, every grain at its old site
   with Px=rx=8, Py=ry=0 and fuel 2^128+9MD-64. M=2^32, G=2^64, D=2^34.

2. Independently seed Python Random with 0x5A4220261226+i for i=0..255.
   The exact draw order, sizes, fields, packets and schedules are locked
   by the normalized runner digest above. Each transition has a sampled
   Z4 phase per site. Prediction is 256 distinct genesis roots, all cases
   admissible at full depth, 768 steps and 1024 snapshots. In order

   | i | steps each | construction |
   |---|---:|---|
   | 0..63 | 4 | vacuum, K=256, divergence-free E=C^T psi, B and psi multiples of K |
   | 64..127 | 4 | same fields with pos=neg in {0,K}, active p=jM for j=-2..2, at least one active link |
   | 128..191 | 1 | E multiples of 4, rho=div E realized by token counts, B=CA+4j, signed half-bin requests, alternating explicit/default lift |
   | 192..223 | 4 | selected east and partner west two cells apart, m=4K, fuel 4KG, side channels north |
   | 224..255 | 2 | K=2^j, j=20..26, B=G/(4K), transparent, fuel per grain 2^132, north/south pairs at z and z+(2,-1) |

   The first three families use up to eight occupied sites with Gaussian
   components in {-1,0,1}. A permutation and phase rotations preserve local
   neutrality. For four-step plasma, rounding stays at jK when the kick
   accumulation is below M/(2K). With combined norm <=128 the max field
   bound X'=5X+130K starting at 8K suffices through these requests. Grants
   remain multiples of K. Each quarter can remove two bits of divisibility.
   One-step terminal fields need not be divisible. Braking must give
   (Px,V)=(4K,0) at t=1 and (0,4KG) at t=2. In the crowd, 4BK=G
   drives positive half-cell hops. Exactly two grains occupy z+(1,0) at
   t=1 and their x impulses on step two in ID order must be (G,0).

3. For every snapshot require equality of EM headers and seven planes in
   both copies, both charges, clocks, mixes, norms, both link planes for each
   sign, all four signed Gaussian channels per sign per site, K, selector,
   origin, every tag and ID-ordered grain word and kinetic energy. Compare
   field, carrier, both walk, tag, grain and total (H,Px,Py) accounts.
   Use H=D sum[M(E^2+4B^2-B CE)+sum Np(p-E)]+sum[(G/m)|P|^2+V].
   P=4 sum B(Rx Ey,-Ry Ex)+2 sum Np+2K sum |a_d|^2 d+sum P_body.
   Require unchanged origin. Compare each EM root, both raw v0.1 roots
   and independent v0.4 root, including genesis and terminal states.
   Report SHA-256 over raw roots in the stated case order, t increasing.

PASS requires every gate, 262 histories, 849 steps, 1111 snapshots, zero
rejections, zero differences and identical stdout on fresh execution.
Run pytest for the new differential and both existing recoil test files,
and run the original YA-1 experiment as separate regression checks. Count
no replays, negative tests or diagnostic runs as extra histories.
