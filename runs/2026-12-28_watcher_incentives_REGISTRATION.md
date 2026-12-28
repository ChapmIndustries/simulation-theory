# NC-B | Watcher incentives | 2026-12-28

Freeze by SHA-256 on base 852717b4d4b0bf05739ad3aeabf5baddc81f8b31
before any model, crossover, test, mutant or simulation run. All units
are abstract integers. No network or money. See the companion contract.

## Design and exact predictions

One proposal from a trusted parent. Data always supplied in the model.
N=s² for s=64,256,1024. Conditional on an attack, m=N/d wrong outputs
fixed before k=16 distinct uniform picks, d=256,64,16. A sample hit
prevents admission. Otherwise lock producer B=512. Two independent,
risk-neutral appointed seats each choose full audit (cost C=2) or idle
(0) at admission. First accepted valid dispute gets R=384 from B,
remainder to reserve. A false submission forfeits D=9 to reserve,
one submitted challenge per seat. No charge for stale or closed calls
that cannot join the contest. Successful full replay returns B. Failed
maturity replay sends B to reserve. No slashing for sampling alone,
missing service or a timeout alone. Assume reliable local computation.

One preparation slot, then independent per-seat delivery chance 1/2
per slot, earliest successful delivery wins, simultaneous first
deliveries split by a fair ordering bit. Smallest W making a solo
delivery miss at most 1/32 is 6 including preparation. Posts on slot
6 count before close. Private submissions, no copying or bribes. Audit
cost covers the whole retry budget. Full audit always finds a provable
wrong output on this fault family. All statements are conditional on
these assumptions.

Show exact rational forecasts and observed counts. Let
u=C(N-m,16)/C(N,16), q=r*u/(1-r+r*u), attack prior r=1/16 before
sampling. With h active seats, g(h)=1-2^(-5h). Against j other entrants
the value of auditing on admission is q*R*g(j+1)/(j+1)-C. Idle pays
zero. Predict strictly positive for j=0,1 at every row, strictly
negative for both at stress prior 1/4096. Ties abstain. Print break-even
priors and actual strategy. Do not assume entry when it is unprofitable.
Producer stake delta on attack per proposal is -B*u, on clean zero.
At h=2 conditional on attack predict sample hit 1-u, wins u*g(2)/2
each and maturity rejection u*(1-g(2)). Thus early detection must
exceed 999/1000 in the exact model. Also report m=1 analytical control.
At the stress prior early detection reverts to sampling. No claim of
joint equilibrium with a strategic producer.

## Seeded simulation and gates

For each (s,d) in the order above, 32,768 attack trials and an equal
clean control count. Stratify by truth and weight by r for payoffs.
Use Python random.Random with ASCII string seed NC/attack/{s}/{d},
one stream per row. Each trial draws sample(range(N),16), bad indices
0..m-1, then getrandbits(5) for each seat, low bit earliest, then
getrandbits(1) for order, even on sample hits. The clean paired arm
has no wrong sites, both audit and neither posts. Also run a separate
false-submission control on a clean admission in each pair. Use the
same integer settlement arithmetic as the proof-backed examples.
This estimates probabilities by membership and delivery simulation.
No claim of running full physics for every Monte Carlo draw.

* All exact predictions above must hold. Gate each of the four
  unconditional attack counts (sample, seat 0, seat 1, replay) in
  every row at |x-Tp| <= 4 sqrt(Tp(1-p)) + 16/3, inclusive, scored
  by squaring the positive part in rational arithmetic. Bernstein
  with t=8 and the union bound gives at most 72 exp(-8) < 0.025
  under independent trials. No between-cell independence required.
  Both measured admission-weighted audit payoffs must be positive at
  r=1/16. Require at least one actual winner per seat per row.
* Require exact account conservation, no negative balances, one
  bounty at most, no producer loss on any clean trial, and loss D
  on every in-window false post. No accepted wrong state. Exercise
  the real MC pin, sampled opening, LC dispute and full close on
  independent side-64 fixtures for each d. Flip Bz bit 0 at indices
  0..m-1 of a clean first step. Use first hit and first miss among
  SHA256 ASCII NC/real/{d}/{j}, j=0..4095. Require sample rejection,
  correct paid proof on the last slot, rejection on unaided replay
  and no clean penalty even with an invalid proof. Also test loss of
  data, duplicates, expiry, malformed and wrong-branch proofs.

## Sparsity and regression

Descriptive crossover, separate from detection. At each a in
0,1,4,16,64,256,1024 and s=32,64,128,256,512, start v0.1 vacuum.
Set Bz at random.Random(f'NC/density/{s}').sample(range(s*s), a*s*s//1024)
to 1 plus the first two SHA256 bytes of ASCII NC/bz/{s}/{i} read
little endian. Use one audited step. Record actual changed owners,
one framed ordinary full verification and nine LC k=16 provisional
decisions, with SHA256 ASCII NC/k16/{s}/{a}/{j} for j=0..8 as nonce.
Require correct receipt, restored state, all provisional acceptances
and no early promotion. Report first tested side with median sampled
forward bytes below full and first with >=10x verifier process CPU
gain, or none. No timing or crossover-location gate. Exclude serving,
pin and finality here. Include application framing as in LC.

All new tests and targeted MC, LC, EM spot, EM cone, lattice EM and
ledger regressions must pass, excluding legacy registration-dependent
checks if necessary. Kill at least 12 distinct compiling behavioural
mutants by designated pytest assertion failures in fresh processes
with passing originals. No syntax, import, timeout or crash credit.
Include raw failures. All required gates conjunctive. Keep misses.
