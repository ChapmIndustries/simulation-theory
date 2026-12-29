# CONTRACT WatcherIncentives v0.1

Draft, 28 December 2026. One local sequencer, one disputed transition,
two appointed seats and abstract integer stake units. No real assets.
This adds an optional contest to [MC01](CONTRACT_DataAvailability_v0.1.md)
and [LC01](CONTRACT_SampledChallenge_v0.1.md). Their existing callers
keep the same protocols. A provisional sample can reject an error early.
Only independent full replay can install a successor.

## 1. DataAvailability v0.2 producer addendum

For a locally validated, unchanged drift world and its own JC child,
Publication.from_state packs little-endian signed 64-bit rows of ex, ey,
bz, pos, neg in that order. Repeat the row references twice and join
once into a physical S || S. Both halves are stored. The old snapshot
prefix and intermediate flattened strings are unnecessary here. The
old and new APIs share the same position-bound MC01 tree, offer, light
and bulk service. This changes construction cost only. A producer can
still lie. A local metadata check cannot authenticate a state root.
The custodian still checks every byte via the original pin, including
the repeated commitment and the child owner root, before admission.

## 2. Authority, scope and admission

A round concerns a single candidate at the next height of a trusted
full checkpoint. No descendants or competing proposals share its
funds. A trustworthy local driver provisions 512 units for the producer
and 9 for each of two distinct, authenticated watcher seats. It assigns
each account once, controls the clock and binds the session to the
proposal. Network inputs are bounded byte messages. No caller-supplied
verdict, challenger identity inside a proof, or claimed balance is
authority. Seat indices are local authenticated routing, never peer
assertions. This is a model of one funded round, without account reuse,
cross-round balances, signatures, permissionless entry or consensus.

Create watcher_court.Contest(checkpoint, offer) with a fresh post-commit
draw source. Route its three requests to LC serve and MC light and bulk
respectively. admit accepts the three responses once, only if the
sample, availability checks and full pin all succeed. k=16, q=min(8,M).
Before admission funds are untouched. Sampling out a proposal, loss
of a chunk pair, an invalid frame or an unanswered proposal earns
nothing and opens no funded challenge. Bound all reads at transport.
The fee model does not deter bandwidth abuse before admission.

On admission lock B=512 and earmark each D=9. In this isolated ledger
the lock plus returned producer funds, both seat balances and the
reserve sum to 530 at every step. All are nonnegative integers. The
reserve has no spending rule. It is never a producer or a watcher.
An audit costs C=2 units of utility per admitted edge, including all
delivery attempts. This is an external work cost, independent of the
stake transfers. An idle seat spends zero. There is no financing cost.

## 3. Clock, objective proof and settlement

Slot 1 is for fetching the retained offer and snapshot and completing
a full audit from a separately trusted parent. This completion deadline
is a modelling assumption, not a measured synchronization bound.
After that, each active seat that has a proof gets one independent
delivery opportunity with probability 1/2 per slot until a proof gets
through or the round closes. Failure leaves no submitted call. In W
slots a lone watcher misses with probability 2^(-(W-1)). Target at
most 1/32 even alone. W=5 leaves 1/16, W=6 gives 1/32, so choose 6.
Two independent seats miss together with probability 1/1024. Common
outages or longer audit time invalidate that product. A slot has no
fixed duration in seconds.

Process arrivals before close, including slot 6. Order simultaneous
first arrivals by an independent fair bit recorded by the simulation.
The court consumes ordered events deterministically. Private submission
prevents another seat or the producer from copying a pending proof.
A seat can submit once. Early, already spent, and closed-round calls
are ignored without a debit. An unknown seat is rejected at routing.
Packets outside a live session do not constitute paid challenges.

1. For a live submission, use MC Window.post. This routes to the
   stored parent and child and checks LC01, including the disputed
   index, child identity, both Merkle openings and the recomputed
   output. The two nearest-neighbour stages need at most 13 old
   owners. A timeout or a claimed missing chunk cannot establish
   a transition mismatch. A malformed, irrelevant or unproved claim
   submitted in the live session loses D to the reserve, consumes
   that seat and leaves the same deadline. The other seat may proceed.
2. The first valid proof drops the only pending entry and its pin.
   Slash B, pay R=384 from it to that seat, credit B-R=128 to the
   reserve and release unspent deposits. No second award. The parent
   stays canonical. Deterministic proof checking is separate from
   the full audit needed to find the index.
3. With no winning proof, the sixth close performs the existing
   audited full replay. Only a matching successor advances and
   releases B to its producer. On a replay rejection the whole B
   goes to the reserve. A missing lock, lost custody or local
   operational failure must halt processing, never simulate a verdict.
   No transfer is authorized by clock expiry alone.

The original integer physics, species and Gauss checks, signed storage
bounds and owner commitments remain in force. Whole-state encoding,
custody and audits do not add physics reads. Given binding commitments,
an honest local checker, functioning resources and a valid parent, a
correct child has no local inequality and matches full replay. Thus
no sequence of false submissions can cost an honest producer its bond.
A paid false claim has stake payoff -9. With no side benefit even a
free-to-compute false claim is worse than silence. Two seats cap those
checks at two per round. This says nothing about off-protocol flooding.

## 4. Participation and detection

Consider a public risk class with attack prior r before sampling.
When attacked, exactly m of N committed outputs are wrong, fixed before
a uniform draw of 16 distinct owners. The class, prior and costs are
known to the seats. The only risk signal before paying C is admission.
Assume complete availability and one provable transition discrepancy
per bad owner. The model excludes selective disclosure, retries with
a changed commitment, side channels and cheaper partial strategies.
A seat chooses between auditing fully and abstaining. No seat knows
the truth for free. Take u=C(N-m,16)/C(N,16) with C here denoting
a binomial coefficient. Admission probability is 1-r+r u. Bayes gives

    q = P(attack | admitted) = r u / (1-r+r u)
    g(h) = 1 - 2^(-5h)
    A(j) = R g(j+1)/(j+1)
    V(j) = q A(j) - 2
    r*(j) = 2 / [2 + u (A(j)-2)]

Exchangeability gives each of h active seats g(h)/h of attacks that
reach admission. V is the net utility on entry against j other auditors.
Idle utility is zero. Enter strictly above the break-even prior.
If neither enters profitably alone, both abstain. If only one can enter
profitably, use the pure profile with seat 0 active. If both gain
against a rival, both audit. This solves the two binary entry decisions
for exogenous risk. It does not predict an endogenous attack frequency.
If credible deterrence drives r to zero, fee-free monitoring collapses.

Per attempted attack the sample catches 1-u, timely watchers catch
u g(h), and replay rejects u(1-g(h)). Conditional on a bad admission,
the watcher probability alone is g(h). An attacked producer loses
B in every admitted case, hence -B u per attempted attack and -r B u
over the mixture. Any private benefit of cheating is unspecified.
An honest producer's stake delta is zero. All forecasts and scores
use exact rationals. Tabular decimals and CPU clocks are diagnostics.

## 5. Worked examples

* With u=1/2 and r=1/16, q=1/31. Auditing alone pays 372/31-2=10.
  Against one rival it pays 3069/496-2=2077/496. Both enter.
  At r=1/4096 even a lone entrant would lose in expectation.
* A slot-1 post has no effect. Seat 0 submits a truncated proof in
  slot 2, losing 9. Seat 1 proves the error in slot 6. Final balances
  (producer, seat 0, seat 1, reserve) are (0,0,393,137). A duplicate
  changes nothing. If both falsely contest a correct child, the final
  balances are (512,0,0,18). Silence on a bad admission gives
  (0,9,9,512) after replay.
* A bad claim with both copies of one chunk absent cannot enter.
  Availability of every chunk does not make a bad transition valid.

Implementation lives in src/simtheory/contracts/watcher_incentives.py,
src/simtheory/watcher_court.py and src/simtheory/data_availability.py.
See tests/test_watcher_incentives.py and the two NC run notes.
