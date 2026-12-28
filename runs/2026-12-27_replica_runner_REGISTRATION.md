# ID | Loopback replication plan | 2026-12-27

Base 0d8b73636689591cdb4a0afcdff2a8f570508d6d. Freeze these bytes with
SHA-256 before computing fixtures, developing against live chains, running
tests or measuring. This is an engineering registration. No new physics
law, fitted parameter, randomness or performance threshold is proposed.

## Inputs and order

Use the existing public ledger transitions. In a fresh producer and replica
session for each row, start both from the same fixed recipe, built separately.
One block is one tick. Run radiate first, then EM. For each law use square
sides 16, 32 and 64 in that order, 32 accepted blocks per clean session.

* Radiate is the existing XB-9 seam fixture generalized to side n, q=16,
  gauge=1, feedback on. In a zero integer launch set the four real
  coefficients at (y,x)=(n-1,n-1) to (-5,5,5,5), imaginary port 2 at
  (n-1,1) to 2 and real port 0 at (0,n-2) to -1. Ports start at 0.
  Derive and pin the three genesis roots from these arrays before the sweep.
  The existing test_radiate_ledger.py control at n=16 gives genesis
  eefd8be4df8103f716deb63c3def4cbb44afbb5ce1f7d64b6bffb1d2dbed397e
  and tick 32
  957239a2f1eb55ac8f7bbe322e21ec56fd899478b1753d873f783a3495d588f4.
* EM is LatticeEM v0.1 drift, rule 2. Start in vacuum, set both species
  to 8 and Ex to 4 everywhere, Bz at (n//2,n//2) to 128. No sheet drive.

## Decisions

Require two distinct OS processes, stop-and-wait over IPv4 loopback TCP,
one exact ledger header and reversible snapshot delta per proposal. Validate
the next height and parent, execute the law locally with its ledger audits,
compare the entire reconstructed snapshot and reply with the accepted tip.
Only a fully checked transition can advance a replica. Require exact agreement
on genesis, every response and final root, clean stop acknowledgement and
child exit zero. The 16-side historical radiate control must also match.

Additionally run each fault separately for each law at n=16 with three
honest heights. After accepting 1, (a) flip one bit of the uncompressed XOR
delta for 2 and recompress, keeping the true header, or (b) send the genuine
proposal for 3 before 2. Require one rejection for delta mismatch or height
mismatch respectively, still at the root of 1. Then require acceptance of
2 and 3 in order, with the same final root in both controls for a law.

Replay every recorded session from its recipe and framed messages in a
fresh invocation without a network peer. Require identical decisions, reasons,
roots and termination. Reject a damaged or incomplete record. Time, process
IDs and ports stay outside the deterministic record. Fail on any mismatch,
missing row or failed shutdown. Retain failed attempts and explain reruns.

## Measurements and scope

Report the first complete clean sweep, one observation per row. Use monotonic
nanoseconds. Wall time runs from before preparing block 1 through receipt and
checking of the last reply, including request and response I/O. Exclude
initialization, teardown, disk writes and offline replay. Divide 32 by wall
seconds. Count framed producer block bytes per accepted block, separately
account for replies. Exclude setup, shutdown and TCP/IP overhead. Measure
mean producer time for advance, serialization and delta construction, mean
replica time for proposal checks, ledger recomputation, snapshot comparison
and decision, and their ratio. No timing gate except fast runner tests
under 60 seconds. Keep clocks out of the ledger.

Single host, shared implementation, no adversarial network, no consensus.
Full replay does not test spot-check efficiency, worker incentives or security.
