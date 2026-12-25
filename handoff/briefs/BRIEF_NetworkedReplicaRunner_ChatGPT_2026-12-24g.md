# Brief SB (ChatGPT): a networked replica runner for the lattice-gas ledger (useful proof of work, step two)

Repo ChapmIndustries/simulation-theory, commit 6626aea. Read experiments/pos_procs.py (several worker processes on
one machine compute regions and an auditor spot-checks), experiments/pos_net_pilot.py, src/simtheory/ledger.py,
src/simtheory/fast.py, docs/WHITEPAPER.md section 6.

## Goal
Today every worker runs on one computer. Build the version where workers are separate programs that may run on
different computers and talk only over TCP, so the project can run the same protocol on two real machines (Chris's
PC and a cloud container).

## Deliverable (complete files)
1. `experiments/pos_tcp.py` with three roles from one CLI: `coordinator` (assigns regions per block, collects each
   worker's committed Merkle root before revealing which cells it will check, verifies the checked cells by
   recomputation from the previous committed state, appends the block), `worker` (computes its region with
   simtheory.fast, commits, answers openings with Merkle proofs) and `local` (spawns coordinator + N workers on
   127.0.0.1 for tests). Standard library sockets + JSON lines only; no new dependencies; deterministic seeds.
2. Message format and timeouts documented in the module docstring; a worker that times out or sends an opening that
   does not match its commitment is recorded as such in the block, and the block is recomputed by the coordinator.
3. Tests (pytest, localhost only, under 60 s): 3 workers x 20 blocks on a 64x64 lattice give a final state root
   identical to the single-process reference; a worker whose reply disagrees with its commitment is detected;
   a killed worker produces a timeout record, not a hang.
4. `runs/2026-12-25_pos_tcp_DESIGN.md`: how to run it across two machines (exact commands), what it measures
   (bytes on the wire per block, coordinator check time, wall time), and what it does not show.

## Format and acceptance
Every new file COMPLETE after a line FILE: path, one fenced block, then its SHA-256 (UTF-8, LF, final newline).
One attachment SB-handoff.txt, also saved byte-for-byte as plain text to Drive folder
1Asj5WLJhbKTPoz7B-srPEV0zMjjSAln- named SB-handoff_ChatGPT_2026-12-24.txt; give the file id. Paste real pytest output.
No real cryptocurrency, no external hosts in tests, no secrets.
