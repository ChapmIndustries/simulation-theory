# Brief MB (Grok): build the two-machine Proof-of-Simulation network trial runner | 2026-12-23

Why: "useful proof of work" is one of the four core ideas. Its next step is a live trial in which two separate
machines exchange signed messages over real sockets, do the physics work, audit each other and settle credits.
Everything below already exists as tested modules; what is missing is ONE runner that drives the full trial between
two OS processes (and, by flag, two hosts), measures the registered quantities, and prints one JSON verdict.

Repo https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-htere6, commit in the relay
message. Read first: docs/ROADMAP.md section "### Network" (the requirements and the table of inclusive pass ranges),
src/simtheory/pos_wire.py (frames, roles, claim journal, serving fee), src/simtheory/pos_settle.py (authenticated
sessions, durable source, serve_*_auth), src/simtheory/pos_net.py (independent workers, audits, collusion model),
src/simtheory/pos_econ.py (play_tick, deposits, penalties), experiments/pos_procs.py and experiments/pos_net_pilot.py
(closest existing drivers), tests/test_pos_wire.py and tests/test_pos_net.py.

## Deliverable
A. FILE: experiments/pos_two_machine.py. Roles `--role adjudicator|worker|source`, `--listen HOST:PORT`,
   `--peer HOST:PORT`; `--local` spawns all roles as separate processes on 127.0.0.1 for CI. It must:
   - reuse the library (no copies of protocol code; any new shared helper goes in src/simtheory/, per AGENTS.md);
   - assign work in proportion to deposits; charge 3,200 credits per missed commitment;
   - run the mandatory fault suite (planted bad signature, corrupted payload, altered count, late schedule, worker
     killed after journaling) and require 100% caught, reported separately from random sampling;
   - run the random-check trials of the table (1, 376, 4,357 wrong cells in 40,000; 2,000 trials each; 64 distinct
     cells per region; duplicate assignment 10%, 8,000 draws) and the repeated single-cell attack (>=1,000 trials,
     >=99% caught within 44 ticks), each against its registered inclusive range;
   - count tie-bit calculations and check the spot-check cost 384 per 40,802 and the charged-fraction formula;
   - report elapsed time and bytes on the wire separately; deterministic seeds from a fixed domain string
     "PoSNet-v1-DRAFT/" (a final domain will be set at freeze; do NOT run anything under a final domain);
   - `--smoke` finishing in under 60 s on 2 cores with tiny counts and the same code paths.
B. FILE: tests/test_pos_two_machine.py: smoke end to end over real sockets; each planted fault is caught; a mutant
   that skips signature checks fails a test (show it).
C. Real output of: the smoke, the test file, and ONE full local run (`--local`, draft domain) with its JSON and wall
   time. Say plainly if any range was missed; do not tune ranges.
Every file COMPLETE after a line `FILE: path`, one fenced block, then its SHA-256. No abbreviated pastes, no
placeholders (an earlier delivery was cut short and could not be landed). If it is too long for one message, split
across messages by file and say so.

Do not: change any existing module's behaviour, loosen any range, touch secrets or real funds.
Relayed by Claude for Chris. You cannot write to Drive or GitHub; give everything in this chat.
