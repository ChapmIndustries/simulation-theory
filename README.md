# Simulation Theory

A universe simulation where **space-time is a ledger**:

- every lattice site is a *cell account* with a keyless address derived from its coordinates,
- matter is integer *tokens* held in those accounts (in Phase 1, lattice-gas particles: one byte per cell),
- each block is one *time tick*, summarised by a Merkle state root and chained by hash,
- the laws of physics are *contracts*: deterministic functions that read a cell and its nearest neighbours
  at tick t and produce tick t + 1, with mass and momentum conserved exactly.

Phase 1 runs on a 2D hexagonal lattice. Genesis is a seeded *airdrop* (every cell gets particles from a hash
of a public seed) rather than all matter in one wallet at (0, 0, 0): one cell cannot hold unlimited
density, the "expansion" would only be tokens spreading at light speed, and real cosmological simulations
also start shortly after the Big Bang from a nearly uniform, fluctuating state (white paper section 7). Both choices were decided by the team; Chris may override. See `docs/WHITEPAPER.md`.

Because every law is local, we never need to compute the whole universe at once: one region's history
needs only that region's past light cone. The exact integer quantum walk and the four-site Schwinger model both
have [verifiable hardware records](runs/quantum/).

## Explore it in your browser

Open [`viewer/explorer.html`](viewer/explorer.html) in any modern browser (download the `viewer/` folder,
or clone the repo, then double-click the file; no install, no server, no network). It runs the same ledger
in JavaScript, block hashes identical to the Python reference, with seven short lessons: accounts, tokens,
laws as contracts, blocks, *cheat and get caught* (forge a block three ways and watch which rule rejects
it), light cones, and driven flow (a channel pushed by a body force that is part of the chain), plus a closing
summary and a [30-question quiz](viewer/quiz_v0.2.json) based on the white paper and roadmap.
The [45-minute teacher guide](docs/TEACHER_GUIDE_Explorer_v0.1.md) includes three activities and an answer key.
Use the **Question** menu in **9. Quiz** to jump to any item. `tests/test_explorer_quiz.py` checks the quiz,
and `tests/test_js_viewer.py`
checks the JavaScript against the Python golden vectors in CI, including 1,000 blocks on a 32 x 32 box, and
`viewer/check_forced_chains.js` rebuilds the four published 5,136-block forced chains to their published hashes.
The driven-flow lesson explains why the flow is a parabola, draws a prediction with nothing fitted, and shows a
pre-computed 20,000-block run of the page's own channel (`viewer/make_channel_reference.js`; the Python ledger
rebuilds the same hashes with `experiments/explorer_channel_reference.py`): the flow comes out 16% faster than the
textbook no-slip prediction; slip at the walls is the reading that fits (`runs/2026-12-13_explorer_channel_reference.md`).
Its width laboratory asks the reader to predict a channel half as wide, then reveals a pre-computed 12-row run
(`viewer/make_width_lab.js`): two predictions registered beforehand, the textbook one and one carrying the wall
correction over from the 24-row run, both fail, the narrow channel flowing faster than either. A second stage
(16 and 20 rows) tests a two-number model tuned on the first two widths: it predicts both, and the lesson shows why
that still does not make it an explanation. The mean free path is measured (about 9.5 cells, so these channels are
one to two mean free paths wide; `viewer/make_width_lab_supplement.js`, `viewer/embed_width_lab.py`,
`runs/2026-12-13_width_lab.md`).

This is a collaborative, educational project built by several AI agents (Claude, Grok, ChatGPT, Gemini) under Chris's direction.

## Where things live

| What | Where |
|---|---|
| Vision, specs, changelog, physics contract specs, research | Google Drive folder "Simulation Theory – AI Collaboration" |
| Code and tests | This repository |
| Rules for coding agents | [AGENTS.md](AGENTS.md) |

## Layout

```
src/simtheory/            core ledger (ledger.py), fast and cone engines, Proof of Simulation, rollback
src/simtheory/contracts/  one module per physical law, matching a CONTRACT spec in Drive
tests/                    pytest tests; every contract needs worked-example tests
runs/                     small, reproducible run outputs (large outputs go to Drive)
docs/                     white paper, roadmap, specs and contract specs (mirrors of the Drive docs)
viewer/                   browser explorer: stledger.js (third ledger implementation) and explorer.html
impl/go/                  fourth ledger implementation, written by Grok from the spec alone (see impl/go/README.md)
```

## Roadmap

The current plan is `docs/ROADMAP.md` (v1.9.10, written for a first-time reader) with its technical record in `docs/ROADMAP_EVIDENCE.md` (older long-form text and change lists are in `docs/HISTORY.md`), which gives the status of every exit
test. In short: Phase 1, the exact 2D lattice-gas ledger with preregistered physics tests, is done apart
from one cross-machine replay at full size; Phase 2 (lazy light-cone rendering) is done on CPU in 2D, with
the GPU engine and 3D not started; Phase 3 (Proof of Simulation) passes its tests in simulation and has not
yet run on separate machines; the position walk passed on IBM hardware. The [Schwinger v1 run](runs/2026-12-23_schwinger_v1_ibm_kingston.md)
failed the density test at tick 4. The [archived bootstrap study](docs/ARCHIVE.md#schwinger-bootstrap-draft-pr-104-review)
used calibration snapshots only. Ethereum is optional.

## Getting started

```
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,fast]"
pytest
```

The quickstart does not need Qiskit. To exercise the circuit and local calibration tests too, install
`pip install -e ".[dev,fast,hardware-plan]"`. The registered position walk, its replication, both momentum
walks and both Schwinger hardware runs have finished. Use the offline checks below for those results.

## Reproduce every result

Every number in the run notes comes from one script. Commands assume the repo root and
`PYTHONPATH=src` (or an editable install). Times are for one laptop-class core unless noted.

- For the two-box tail, `all` runs the conservation audit before analysis. If a previous G1 pass records
  only a count, run `python experiments/fhp_tail_box.py audit` before `analyse`. Analysis requires the
  exact list of replayed box sizes, seeds and tick counts. A missing audit leaves the run incomplete.
  A failed audit voids the run.
- Momentum plans use fresh directories under `runs/snapshots/`. With `--outdir`, choose unused paths.
  Each snapshot needs room for the JSONL and its calibration file on a filesystem supporting hard links.
- A future Schwinger hardware registration uses one journal per ID under `runs/quantum/.attempts/`.
  Use one checkout on a filesystem with working file locks and hard links. Retain the JSON, its lock
  file and the original calibration. To resume, use the same checkout, commit, software and output path.
  If submission is uncertain, check the provider's job list and follow the runner's reconciliation
  instructions. A second checkout cannot see the journal. Never recover by deleting it or starting over.
  Reconcile any legacy output-specific state before switching runners.

| Result | Command | Run note | Time |
|---|---|---|---|
| FHP-I sound speed (preregistered) | `python experiments/fhp_sound_prereg.py` | `runs/2026-12-12_fhp_sound_prereg.md` | ~20 min |
| FHP-I sound pilot | `python experiments/fhp_sound_pilot.py` | `runs/2026-12-12_fhp_sound_pilot.md` | ~5 min |
| FHP-I shear viscosity (preregistered) | `python experiments/fhp_viscosity_prereg.py` | `runs/2026-12-12_fhp_viscosity_prereg.md` | ~40 min |
| Where the viscosity excess comes from (preregistered) | `python experiments/fhp_viscosity_sources.py --workers 4` | `runs/2026-12-12_fhp_viscosity_sources.md` | ~25 min on 4 cores |
| Viscosity: box size versus wavelength (preregistered) | `python experiments/fhp_viscosity_boxsize.py --workers 4` | `runs/2026-12-12_fhp_viscosity_boxsize.md` | ~40 min on 4 cores |
| Forced channel flow as a replayable chain (ruleset 3): reference replay of every block, forged forcing rejected | `python experiments/forced_channel_chain.py --workers 4` (`--quick` in CI) | `runs/2026-12-12_forced_channel_chain.md` | ~3 min on 4 cores |
| Independent replication: the C ledger rebuilds the four published forced chains from their parameters; tip hashes equal | `python experiments/forced_chain_c_replication.py` (`--quick` and `--tips` in CI) | `runs/2026-12-12_forced_chain_c_replication.md` | ~6 min on 1 core |
| The JavaScript ledger (the browser explorer's) rebuilds the same four forced chains; tip hashes equal | `node viewer/check_forced_chains.js runs/2026-12-12_forced_channel_chain.json` (full run and `--quick` in CI) | `runs/2026-12-13_forced_chain_js_replication.md` | ~6 min on 4 cores |
| Viscosity by a second method: forced Poiseuille channel (preregistered) | `python experiments/fhp_poiseuille.py --workers 4` (`--quick` in CI) | `runs/2026-12-12_fhp_poiseuille.md` | ~15 min on 4 cores |
| Poiseuille follow-up: widest channel, 16 fresh seeds (preregistered) | `python experiments/fhp_poiseuille_followup.py --workers 4` | `runs/2026-12-12_fhp_poiseuille.md` | ~15 min on 4 cores |
| Green-Kubo prediction of the viscosity growth rate and held-out shear waves (preregistered; prediction failed) | `python experiments/fhp_green_kubo.py all --workers 4` (`--quick` in CI) | `runs/2026-12-12_fhp_green_kubo.md` | ~36 min on 4 cores |
| Follow-up at twice the wavelength, L = 1024 (preregistered) | `python experiments/fhp_green_kubo_followup.py --workers 4` | `runs/2026-12-12_fhp_green_kubo.md` | ~70 min on 4 cores |
| Controls: drive amplitude, same-box contrast (preregistered) | `python experiments/fhp_green_kubo_controls.py c1` then `c2` | `runs/2026-12-12_fhp_green_kubo.md` | ~7 and ~25 min on 4 cores |
| Kinetic-theory viscosity at finite wavelength (exact, no simulation) | `python experiments/fhp_boltzmann_dispersion.py` | `runs/2026-12-12_fhp_anisotropy.md` | seconds |
| Exploratory fit of viscosity against wavelength (seed-block bootstrap; not a registered test) | `python experiments/fhp_viscosity_k2_fit.py` | `runs/2026-12-12_fhp_green_kubo.md` | seconds |
| Viscosity depends on direction: predicted, then measured (preregistered; prediction confirmed) | `python experiments/fhp_anisotropy.py --workers 4` | `runs/2026-12-12_fhp_anisotropy.md` | ~2 min on 4 cores |
| Hidden conserved quantities (staggered momenta): the stress they carry and their 9 to 1 diffusion (preregistered; both predictions confirmed) | `python experiments/fhp_staggered.py all --workers 4` | `runs/2026-12-12_fhp_staggered.md` | ~3 min on 4 cores |
| Stress memory on the ledger's own tie bits against the fast kernel's (preregistered, with a registered replication) | `python experiments/fhp_tie_source.py` then `--replication` | `runs/2026-12-12_fhp_tie_source.md` | ~15 and ~16 min on 4 cores |
| The slow tail of the stress correlation, looked for in two small boxes with a parameter-free finite-box prediction (preregistered; mixed result: seen in the large box, box-to-box difference 61% of predicted) | `ST_FHP_NATIVE=1 python experiments/fhp_tail_box.py all --workers 4` | `runs/2026-12-12_fhp_tail_box.md` | ~90 min on 4 AVX-512 cores (3.6 x 10^10 ticks) |
| The box law of the stress tail re-tested: window fixed at lags 64..256, fresh seeds, three boxes (preregistered; clean failure: the box dependence is there with the predicted shape but 0.71 ± 0.29 of the predicted size) | `ST_FHP_NATIVE=1 python experiments/fhp_tail_box3.py all --workers 4` | `runs/2026-12-12_fhp_tail_box3.md` | ~4.5 h on 4 AVX-512 cores (6.7 x 10^10 ticks) |
| Which step of mode coupling loses the third? The quadratic projection Q of the stress measured directly (registered, reviewed and amended before unblinding): the registered amplitude of the four-point function of the retained slow modes is 0.993 ± 0.026 of its Wick value on the box difference, so it cannot carry the 36% shortfall; the steps involving the stress outside Q are undecided (-0.18 ± 0.33 and -0.17 ± 0.42) | `ST_FHP_NATIVE=1 python experiments/fhp_tail_fourpoint.py measure --workers 4`, then `analyse` | `runs/2026-12-13_fhp_tail_fourpoint.md` | ~56 min on 4 cores (1.3 x 10^8 ticks) |
| Light-cone cost (exact counts) | `python experiments/cone_cost.py` | `runs/2026-12-12_cone_cost.md` | <1 min |
| Cone versus whole-box crossover | `python experiments/cone_crossover.py` (`--quick` in CI) | `runs/2026-12-12_cone_crossover.md` | ~10 min |
| Observer flight: a camera's whole viewing history costs one light cone | `python experiments/observer_flight.py` (`--quick` in CI) | `runs/2026-12-12_observer_flight.md` | ~1 min |
| Skin eviction: keep only a cone's surface, never recompute | `python experiments/skin_eviction.py` (`--quick` in CI) | `runs/2026-12-12_skin_eviction.md` | ~3 min |
| Flow past a disc with an exact momentum ledger (picture) | `python experiments/obstacle_flow.py` (needs matplotlib for the image; `--quick` in CI) | `runs/2026-12-12_obstacle_flow.md` | ~1 min |
| Lazy tie bits (13x faster, bit-exact) | `python experiments/lazy_tiebits.py` | `runs/2026-12-12_lazy_tiebits.md` | ~1 min |
| Tie-bit PRF speed (ruleset-2 proposal) | `python experiments/tiebit_prf.py` | `docs/PROPOSAL_TieBitPRF_v0.1.md` | ~1 min |
| Proof of Simulation audit arithmetic | `python experiments/pos_audit.py` (`--quick` in CI) | `runs/2026-12-12_pos_audit.md` | ~40 s |
| Proof of Simulation, independent workers | `python experiments/pos_net_pilot.py` | `runs/2026-12-12_pos_net.md` | ~1 min |
| Proof of Simulation, adaptive cheating (registered) | `python experiments/pos_adaptive.py` | `runs/2026-12-12_pos_adaptive.md` | ~4 min |
| Proof of Simulation, accountable serving: signed sources, fraud proofs, signature canaries (registered) | `python experiments/pos_serve.py` | `runs/2026-12-12_pos_serve.md` | ~5 min |
| Proof of Simulation between three processes: byte encodings, sockets, cut and slow connections, a killed worker's claim, serving fee and costs (registered) | `python experiments/pos_procs.py` | `runs/2026-12-12_pos_procs.md` | ~3 min |
| Proof of Simulation, claim window on the tick clock: reserves per window, late claims, withdrawal during the window (registered) | `python experiments/pos_window.py` | `runs/2026-12-12_pos_window.md` | ~15 s |
| Proof of Simulation, authenticated settlement: tampering on the wire, key exhaustion and restarts, recovery of 150 claims, claim delivery in the deterring bond, honest crashes, the whole cost account (registered) | `python experiments/pos_settle.py` | `runs/2026-12-13_pos_settle.md` | ~15 min |
| Coupled ledger v0.2/v0.3. Replay the WA-1 packet control, its charged six-tick limit, an active sheet and a seeded two-sign plasma | `PYTHONPATH=src python experiments/coupled_ledger_chain.py --output yc-replay` | [YC-1 results and --verify --coupled instructions](runs/2026-12-26_coupled_ledger.md) | ~40 s |
| File of tampered chains every validator must reject (510 cases) | `python experiments/tamper_vectors.py --check`, then `python impl/check_validator.py tests/golden/tampered_chains_v0_1.json <your verify tool>` | `docs/SPEC_CORE_LEDGER.md` section 10 | ~1 s, ~20 s |
| Mutation matrix: 81 validators with one consensus rule broken each; the file of tampered chains and seven command lines catch 77 (two unreachable, two equivalent programs, each listed with its reason) | `python experiments/validator_mutation_matrix.py` | `runs/2026-12-14_validator_mutation_matrix.md` | ~15 s |
| Quantum block (synthetic histograms, no hardware): a measured histogram selects the next state of a four-site charge-conserving region; replay, ten refused forgeries, golden file | `PYTHONPATH=src python experiments/quantum_block_demo.py --check` | `runs/2026-12-14_quantum_block_and_checkpoints.md` | ~1 s |
| Checkpoint validation with one check removed at a time: 7 of 9 faults let a forged checkpoint through, 2 are redundant checks | `PYTHONPATH=src python experiments/checkpoint_mutation_matrix.py` | `runs/2026-12-14_quantum_block_and_checkpoints.md` | ~1 s |
| Steering the quantum block: for each of the six neutral states, an exact search finds a histogram that passes the acceptance rule and selects it; 10,000 honest draws for comparison (written by Grok, run and checked by Claude) | `PYTHONPATH=src:experiments python experiments/qblock_steering.py` | `runs/2026-12-14_qblock_steering_and_settlement_court.md` | under a minute |
| Quantum block checked in a second language: a Go program written by ChatGPT from the Python source alone reproduces all six block hashes and refuses the ten bad records | `go build -o /tmp/qblock impl/go/qblock/main.go && /tmp/qblock verify tests/golden/quantum_block_v0_1.json` | `runs/2026-12-14_qblock_steering_and_settlement_court.md` | under a second |
| Rollback cost after a late-detected cheat | `python experiments/rollback_cost.py` | `runs/2026-12-12_rollback_cost.md` | ~2 min |
| Quantum walk on noisy IBM device models | `python experiments/walk_hardware_plan.py` (needs `.[hardware-plan]`) | `runs/2026-12-12_walk_hardware_plan.md` | ~5 min |
| Pre-registered quantum-hardware run as verifiable quantum blocks (dry run on IBM snapshots) | `python experiments/walk_hardware_run.py --backend fake_fez` (needs `.[hardware-plan]`, no account required. The registered Fez job is closed) | `runs/2026-12-12_walk_hardware_run.md` | ~1 min |
| Replication of the hardware run on a second IBM device (IBM Kingston, 5 of 5 pass) | `PYTHONPATH=src python -c "from simtheory.quantum import record as R; print(R.verify_replication(R.load('runs/quantum/2026-12-13_ibm_kingston.jsonl')))"` (offline check of the stored records, prints `[]`; the registration is consumed, so do not submit it again) | `runs/2026-12-13_walk_replication_ibm_kingston.md` | ~1.5 min |
| Phase-sensitive walk witness: momentum measurement and interference contrast (frozen registration, dry runs on IBM snapshots, boundary rates) | `python experiments/walk_momentum_plan.py` (needs `.[hardware-plan]`) | `runs/2026-12-13_walk_momentum_plan.md` | ~3 min |
| Same witness as one recorded run | `python experiments/walk_momentum_run.py --backend fake_fez` (both hardware registrations are closed) | `runs/2026-12-13_walk_momentum_plan.md` | ~1 min |
| Phase-sensitive witness on IBM Kingston: registered verdict FAIL (contrast passes at all five ticks, distance to the prediction fails at t = 2) | re-check the records with `momentum_record.verify`, no account needed | `runs/2026-12-13_walk_momentum_ibm_kingston.md` | seconds |
| Second registration of the phase-sensitive witness (`hwalk-momentum-L-v2`: same limits, a device other than Kingston, a phase check in the same job); dry runs on three IBM snapshots | `python experiments/walk_momentum_plan.py --registration v2 --backends fake_fez,fake_torino,fake_marrakesh` | `runs/2026-12-14_walk_momentum_v2_registration.md` | ~3 min |
| Phase-sensitive witness, second registration, on IBM Fez: registered verdict PASS at t = 2, 3, 4 (one of two devices; Kingston failed) | re-check the records with `momentum_record.verify(recs, PREREG_V2)`, no account needed | `runs/2026-12-14_walk_momentum_v2_ibm_fez.md` | seconds |
| Schwinger v1 on IBM Kingston, 16 of 17 tests passed, registered verdict FAIL | `python experiments/schwinger_run.py --registration v1 --check runs/quantum/2026-12-23_schwinger_v1_ibm.jsonl` (needs `.[hardware-plan]`, no account) | `runs/2026-12-23_schwinger_v1_ibm_kingston.md` | seconds |
| Bootstrap coverage of the quantum pass rule at its boundary | `python experiments/quantum_bootstrap_coverage.py` | `runs/2026-12-12_walk_hardware_run.md` | ~20 s |
| Integer Yee: checkerboard mode at Courant 1 | `python experiments/integer_yee_1d.py` | `docs/WHITEPAPER.md` section 4.2 | ~1 min |
| Integer Yee: rounding bias causes the drift | `python experiments/integer_yee_rounding.py` | `docs/WHITEPAPER.md` section 4.2 | ~45 s |
| Lattice EM contract: light speed, anisotropy, energy, capacitor | `python experiments/lattice_em_run.py` | `runs/2026-12-25_lattice_em_first.md` | ~1.5 min |

## Two independent implementations

`impl/c/stledger.c` is a second implementation of the core ledger (SPEC_CoreLedger v0.3) in C99 with
no dependencies: its own BLAKE2b from RFC 7693, the collision rule written from the spec text, and no
code shared with the Python reference. `tests/test_c_impl.py` compiles it and requires every header
field of every block to match the reference on the golden vectors (including 1,000 blocks recorded
on another machine) and on 45 boxes; its `--verify` mode recomputes a chain and rejects any tampered
field; the full collision table and BLAKE2b block boundaries are checked exhaustively. CI builds it with `-Werror` under the address and
undefined-behaviour sanitizers. To run it by hand:

```
cc -std=c99 -O2 -o stledger impl/c/stledger.c
./stledger $(printf '%064x' 42) 8 8 1 2 10 "3,3"   # one line per block: height hash root mass p1 p2 i1 i2
```

The main Python jobs use the hash-checked `requirements/ci.lock` and require `mypy src` to pass.
The separate quantum job pins four SDK versions without a hash lock.

`tests/test_docs_match.py` fails CI if a doc cites a file that does not exist, if a contract's key
numbers drift from the code, or if an experiment has no entry here or in a run note.

## Licence

Code is licensed under the Apache License 2.0 ([LICENSE](LICENSE)). Documents, run notes and figures
(`docs/`, `runs/` and the lesson text in `viewer/`) are licensed under Creative Commons Attribution 4.0
International ([LICENSE-docs](LICENSE-docs)). See [NOTICE](NOTICE). Decided by the team with Chris's go-ahead on 2026-12-12.
