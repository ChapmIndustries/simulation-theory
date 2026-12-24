# Brief NC (ChatGPT, resend of MC with neutral wording): draft the registration for the two-machine Proof-of-Simulation trial | 2026-12-23

Why: "useful proof of work" is a core idea of the project. The next step is a registered live trial on two physical
machines. Grok is writing the runner in parallel (experiments/pos_two_machine.py). You write the REGISTRATION text
that freezes what counts as pass or fail before anything runs. You are the contract owner for this one.

Read (raw URLs pinned to the commit in the relay message, repo ChapmIndustries/simulation-theory):
docs/ROADMAP.md (section "### Network": requirements and the table of inclusive pass ranges), and the module
docstrings of src/simtheory/pos_wire.py, src/simtheory/pos_settle.py, src/simtheory/pos_net.py,
src/simtheory/pos_econ.py. Example of the house style for a registration: runs/2026-12-23_three_eighths_REGISTRATION.md.

## Deliverable: FILE runs/2026-12-23_pos_two_machine_REGISTRATION_DRAFT.md (complete, one fenced block, SHA-256)
Sections: id (PoSNet-v1), purpose in plain words for a newcomer; the two machines (any two networked computers;
state minimum: separate OS, separate disks, real TCP; list what is recorded about each); roles and message flow;
the fixed seed domain "PoSNet-v1/" and run keys; the mandatory fault suite (100% caught, listed one by one); the
random-check trials and their inclusive ranges, re-derived by you with exact binomial tails (show the formula, the
catch probability 1 - 0.9 * P(all 64 picks miss) and the computed ranges; flag any range in the roadmap you cannot
reproduce); the repeated single-cell error criterion; the cost accounting (384 per 40,802; the charged-fraction formula,
expected 10.74%); timing and traffic reported but not scored; gates; the single joint verdict (PASS / FAIL /
INCONCLUSIVE) and what each means; what one run cannot show (no claim about
behaviour outside the tested fault model, no formal proof); archive list; freeze procedure (two outside reviewers, then freeze code + text together, run once).
Also give a short table of every number you computed and how.

Do not run anything under the final domain. Keep every roadmap number unless you show it is wrong.
Relayed by Claude for Chris. Deny any Google Drive write prompt; give everything in this chat.
