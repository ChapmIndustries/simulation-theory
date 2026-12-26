# VB-1 | Coupled cone and plasma work | 2026-12-25

Pinned base e9f3389335d52cd0e3cafaf5909933750868ab3e. Freeze these UTF-8 LF
bytes by SHA-256 before running simulations or tests. No hardware. Use the
scalar contracts as the full-box reference. Fail on any exact mismatch.

## Projection

For accepted CoupledBlock trajectories, predict exact equality at every
queried owner of seven EM words, two positive Z4 links and all four
Gaussian-integer channel pairs, including zeros. Use absolute ticks,
wrapped and duplicate sites, nonzero checkpoints and whole-box readout.
Exercise seeds 25001 through 25008, five steps each, q in (1,-1,0,2)
and both signed int64 endpoints. For each, pair T=0 with time-dependent
gauge increments and compare transformed amplitudes and links. Randomize
fields, momenta, initial coins, routes and basis. Keep incoming E divisible
by four using full-density perturbations in multiples of 4^5 on the
alternating-row mode. Check a mixed conductor/insulator case separately.
Also reproduce the 4x4 UA positive-charge meeting at (1,1) after two
steps, (1,-i) versus (-1,i) under chi=-tx. Check a reverse seam hop.

## Locality and cost

At age k from the answer, the conservative EM owner set is the periodic
Manhattan dilation of Q by 2k. Predict no extra EM owners for gauge
transport. Trace requested channels through the inverse route and both
butterfly inputs when mixing. Trace needed positive links back in place.
Guard checkpoint reads and count updates, including links and channels.
A single owner four ticks ahead on 32x32 requires 145 EM reads and 140
EM updates. For a 4x4 region at delay four predict 256 reads and 344
updates on 32x32. For square sides 4 through 12 the latter query reads
every EM owner. Side 13 is the first with a strict input saving.

Time cold render versus four scalar CoupledBlock.step calls and projection,
4x4 Q starting at (0,0), q=1, dense walk, nonzero temporal inputs.
Use square sides 4 through 20 by ones, then 24, 32, 48, 64, 96.
Use seven paired measurements per side, alternating order, same resident
start and schedule per side. Include construction and planning on the cone
side and normal validation on the box side. Exclude preparation, comparisons
and hashing. Check each pair. Report individual times, work counts and the
first adjacent measured sides where median paired cone/box goes from
at least one to below one, plus any reversals or absence of a crossing.
Expect a loss at 4 and a win at 96. Timing is descriptive, with no pass gate.

## Per-tick plasma accounting

Write H = total_shadow_energy, M = MASS, C = curl and E,B,p for old data.
With granted electron flux F and optional sheet S, predict that two states
suffice to recover R = M (B+B') dot [C E + 4(B'-B)] and
D = N p' - M (F+S) on links, all in exact integers. Book signed
Q = (E+E') dot D - R. Predict W = H + sum(previous Q) + E dot D - R
is exactly constant along accepted chains even with clipping, ties, Faraday
rounding and changing sheet drives. Separate source work from internal
defects. An ideal undriven exact cycle has Q=0 and W=H. On 3x3 with all
other entries zero, uniform pos=M, neg=2, px=9 gives Q=126M. Uniform
pos=neg=M/2 and px=3 gives Q=-9M. Only ey[0][0]=bz[0][0]=1 in vacuum
gives Q=2M. An empty plasma box with a single sheet increment 4 gives
Q=-48M. Expect unchanged v0.1 results and unchanged root bytes.
