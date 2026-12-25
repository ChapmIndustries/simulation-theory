# Second outside review: engineering + Roadmap v1.9.9 (ChatGPT, brief QG, 2026-12-24) — saved by Claude

Chat: https://chatgpt.com/c/6b2d2258-4560-83e9-b26c-a0b35c06b9ae · reviewed commit da3393e. Page text capture; the chat tail after finding B28 was cut by the reader (about 7 KB).

ChatGPT said:
Simulation Theory — Independent outside review QG

Reviewed for Chris Chapman and Claude · December 24, 2026

Review My WHOLE score Previous outside score Lower-of-two score
A. Engineering quality 7/10 Grok 8.5 7/10
B. Roadmap v1.9.9 8/10 Gemini 8.4 8/10

Engineering verdict — HOLD on the next live Schwinger submission pending targeted fixes. The shared-helper refactor itself is sound. The surrounding execution machinery has several independently reproducible defects affecting registration compliance, evidence preservation and reproducibility.

Roadmap verdict — ACCEPT WITH REVISIONS. The scientific results are considerably better supported than the remaining documentation inconsistencies might suggest. I independently recovered the central numerical conclusions. The protocol qualifications, reviewer independence and statistical design of the proposed network trial need attention before I would award a 9.

The existing Kingston FAIL remains valid. I found no justification for changing any published scientific verdict on the basis of the numerical recomputations below.

1. Scope and evidence

I reviewed commit da3393ecc5072e89744b486fcd0948e957834228.

The brief internally specifies f221cbd08d9798f2c1fd9878b70e033baf2dc8af. I compared the two revisions. The newer commit adds three handoff briefs and changes no implementation, tests, run records, roadmap or white paper. The review applies to both.

I fetched the requested material from raw.githubusercontent.com, verified 125 individually fetched files against the pinned checkout, inspected the repository tree and obtained the historical commits needed for archive checks.

Primary references:

Engineering rules
CI workflow
README
Archive
Roadmap v1.9.9
Roadmap evidence
White paper v1.0.23
Grok's PR 104 engineering review

All line references below refer to that pinned source.

Execution results

I used Python 3.12.16 locally, the repository's hash-checked dependency lock, a separate environment with the quantum dependencies, Go 1.24.13, Node and Chromium.

Check Result
Hash-checked CI dependency installation PASS
ruff check src tests experiments PASS
mypy src PASS, 47 source files
Local full coverage run 1,819 passed, 8 skipped, 2 expected failures, 1 browser environment failure
Local coverage 92.72%
Browser failure rerun with Chromium available PASS
Quantum, Schwinger, record-characterization and documentation sample 130 passed
Schwinger noise-control tests with Aer installed All 22 passed
C/FHP sanitizer sample 96 passed, 2 intentional skips
Additional C and tamper-vector sanitizer sample 243 passed
Corrected Go, browser and documentation sample 35 passed, 1 opt-in skip
Python stand-alone validator 510/510
JavaScript stand-alone validator 510/510
JavaScript golden checks 57 passed
Tamper-vector generator consistency PASS
Explorer lesson 7 browser check PASS
Explorer quiz tests 5 passed
Independent browser exercise of all 96 answer choices PASS for mechanics, including scoring, locking and restart
Stored quantum-record replays 14 runs, 73 records, all valid under their applicable registrations

The samples overlap. They should not be added together to produce a larger test count.

My initial unrestricted environment also exposed a machine-specific Go executable collision and a missing browser binary. I corrected those dependencies and reran the affected checks. LeakSanitizer was incompatible with this execution environment, so the local sanitizer checks used leak detection disabled. The hosted sanitizer job supplies separate evidence.

Hosted CI verification

I independently inspected GitHub Actions run 51597584476, including its job logs. The PR merge checkout has the same Git tree as the requested commit.

All nine jobs succeeded.

Hosted Python job Passed Skipped Expected failures Coverage
3.11 1,819 9 2 92.72%
3.12 1,819 9 2 92.72%
3.13 1,819 9 2 92.72%

The other six successful jobs covered lint, C, Go, JavaScript, browser execution and quantum dry runs.

I did not submit an IBM job, consume quantum hardware time, run a new registered production measurement, modify the repository or write to Google Drive.

Severity convention
Rank Meaning
P0 Demonstrated corruption of a central published conclusion or equivalent critical failure
P1 Can compromise a registered execution, its evidence, or a required release check
P2 Material correctness, reproducibility, maintainability or documentation weakness
P3 Local cleanup, efficiency or clarity improvement

I found no demonstrated P0.

A. Engineering quality
A1. Scorecard
Dimension Score Assessment
Tests 8/10 Excellent breadth, genuine independent implementations and meaningful negative tests. Important execution boundaries remain uncovered.
CI and reproducibility 7/10 Strong multi-version and multi-language workflow. Dependency gaps, ineffective failure propagation and incomplete replay instructions reduce confidence.
Code structure 7/10 The new shared quantum helpers are a good improvement. Experiment-to-experiment dependencies and duplicated execution responsibilities remain substantial.
Documentation-to-code match 6/10 Published numerical results generally survive checking. Several operational instructions and current-status claims are inaccurate.
WHOLE 7/10 Equal-weight assessment, rounded to a whole score.
A2. What is already strong
The helper move is successful

I compared src/simtheory/quantum/schwinger_hw.py:19–152 with the preceding experiment implementations.

The seven moved functions preserve their substantive behavior. Five have identical function trees after parsing. The remaining differences are local typing or equivalent variable naming.

Both runners now consume the shared implementation:

experiments/schwinger_run.py:49–57
experiments/schwinger_noise_run.py:91–96,114–132

The v1 registration remains closed. The v2 frozen registration preserves the previous numerical thresholds and excludes Kingston. The regression checks in tests/test_schwinger_v2.py:26–57 are particularly valuable.

I would retain this refactor.

The archive discipline is real

The archive tests found all 39 files from the first retirement and all four files from the Schwinger bootstrap retirement at their designated historical commits. Those paths are absent from the live tree.

I also checked the 290 tracked handoff entries. The repository is successfully using that directory as a delivery record.

The historical steering experiments retained under docs/ARCHIVE.md:47–54 have an explicit rationale and exercise current code. I would preserve them while that rationale remains true.

The test suite catches meaningful faults

The independent implementations, archived golden vectors, mutation matrix, registered-result checks and explicit expected failures provide unusually useful evidence for a research repository.

The mutation suite's treatment of the four known survivors is especially good. It distinguishes unreachable and equivalent changes from unexplained surviving defects.

The quantum records replay
Stored evidence Runs Reproduced outcome
Position-walk snapshots 2 PASS, PASS
Position-walk hardware 2 PASS, PASS
Momentum v1 snapshots 2 PASS, PASS
Momentum v1 Kingston hardware 1 FAIL
Momentum v2 snapshots 3 PASS, PASS, PASS
Momentum v2 Fez hardware 1 PASS
Schwinger v1 candidate snapshots 2 PASS, PASS
Schwinger v1 Kingston hardware 1 FAIL

For Schwinger, I also ran the circuit-level audits, including the stored logical, transpiled and two readout circuits at each tick.

The two early candidate snapshots require their original registration status when replayed. The documented checker accommodates that history. Forcing them through a different frozen registration correctly produces a mismatch.

This is a valuable distinction between a valid experimental failure and an invalid evidence record.

A3. Ranked engineering findings

For brevity, Q/ below means src/simtheory/quantum/, and CI means .github/workflows/tests.yml.

P1 — Resolve before relying on the affected execution paths
A01 — A failed conservation audit can still publish a positive scientific verdict

Location: experiments/fhp_tail_box.py:101–103,482–492,655–669

The experiment specifies:

Any failure voids the run.

The overall decision checks G0. G1 is subsequently appended to the report, and publication proceeds even when G1 failed or was never run.

A reduced synthetic-data reproduction produced the overall result “tail seen at the predicted size” alongside a failed replay audit.

Required repair: Require a successful audit covering the exact expected seed set before producing an authoritative verdict. Missing G1 should produce INCOMPLETE. Failed G1 should produce VOID.

experiments/fhp_tail_box3.py:476–482 already provides a useful pattern.

Impact on history: The published December 12 result records a successful 90-seed audit at runs/2026-12-12_fhp_tail_box.md:84. This finding does not establish that the historical result was invalid.

A02 — Schwinger resubmission exceeds the frozen retry permission

Location: experiments/schwinger_run.py:164–173, Q/schwinger_v1.py:99–109

The frozen registration permits another submission after DONE with fewer than 18 results.

The runner uses an inequality test that treats any count other than 18 as partial.

I exercised the actual retry state machine with fake provider jobs.

First job's returned result count Submissions observed Required behavior
17 2 Retry permitted
18 1 Use completed job
19 2 Stop and investigate

A surplus response is outside the registered retry conditions.

Required repair: Separate undersized, exact and oversized responses. Preserve oversized evidence and stop without another submission. Add boundary tests for 17, 18 and 19.

A03 — One-registration protection depends on the output filename

Location: experiments/schwinger_run.py:176–199,210–239, Q/schwinger_v1.py:113–119

A closed v1 ID is properly refused. For active v2, however, attempt recovery and completion detection depend on the selected --out path.

Using a simulated provider, I completed one run, repeated it against the same filename and then supplied another filename.

Operation Result
First output path Submitted
Same path again Refused
Different path, same registration Submitted again

The registration states that the first completed job is binding. Preventing duplicate runs currently depends on the operator and subsequent code closure.

Required repair: Persist the registration's execution state independently of the chosen report filename. Require a single authoritative attempt journal, exclusive acquisition and explicit reconciliation of unresolved attempts. Test concurrent launches and changed paths.

I would resolve A02 and A03 before spending the next 80 seconds of QPU allocation.

A04 — Snapshot commands can overwrite archived evidence

Location: experiments/schwinger_run.py:246–264, Q/record.py:196–199, Q/momentum_run.py:112–126, experiments/walk_momentum_plan.py:143–160

The Schwinger snapshot path writes the JSONL and calibration before finish() establishes the verdict. Existing files can be overwritten. I confirmed replacement using temporary sentinel files and simulated output.

Separately, the README's momentum commands default to dated output names that coincide with five tracked snapshot files.

Required repair: Make fresh output locations the default. Refuse collisions with records and sidecars before starting work. Keep explicit historical replay read-only.

A05 — The README's replication command can submit a new hardware job

Location: README.md:133, experiments/walk_hardware_run.py:64–67,91, runs/2026-12-13_walk_replication_registration.md:21–25

The reproduction table provides an IBM execution command for an already-completed registered replication.

The original registration binds the first completed job. The existing command can initiate another hardware experiment when supplied credentials.

Required repair: Replace the primary command with the offline verification command already provided in runs/2026-12-13_walk_replication_ibm_kingston.md:8–10. I verified that this returns an empty problem list.

Close consumed hardware registrations consistently across the experiment families.

A06 — A clean-source check can report the wrong checkout state

Location: Q/hardware.py:70–77, experiments/schwinger_run.py:186–191

The Git calls run in the caller's working directory. The dirty-file pathspecs are relative to that directory, and subprocess return codes are ignored.

A temporary repository containing a modified source file reported +dirty when called from its root and a bare 40-character commit when called from inside src/.

That bare commit is sufficient for the runner's present cleanliness check.

Required repair: Locate the actual source checkout from the imported module, anchor Git operations to its root, check return codes and refuse ambiguous provenance. Cover nested working directories in tests.

A07 — INVALID can exit successfully

Location: experiments/schwinger_run.py:267–274,318–328, CI:145

The --check path converts INVALID to a nonzero process exit. Normal snapshot and hardware execution discard the returned verdict.

I reproduced a snapshot returning INVALID while main() returned normally.

A CI job can therefore finish successfully despite an invalid generated record.

Required repair: Give INVALID a nonzero exit status on every path. Preserve a distinct, documented treatment for a valid scientific FAIL, which should remain publishable.

A08 — The documented fresh installation fails its own test suite

Location: README.md:76–80, pyproject.toml:13–17, tests/test_experiments_import.py:15,34–44

The quickstart installs .[dev,fast] and then runs pytest.

I reproduced this in a clean virtual environment. Seven scripts failed the experiment import check because Qiskit was absent.

Fresh installation Sample result
.[dev,fast] 12 passed, 1 failed
.[dev,fast,quantum] 13 passed

Required repair: Either make the documented development installation sufficient, or make genuinely optional experiment imports lazy and test both dependency configurations in CI.

A09 — A failing Go pytest invocation can satisfy its CI gate

Location: CI:78,80,82

These steps pipe pytest output through tee and grep -q to confirm the expected number of tests passed.

The hosted job uses Bash with -e. The pipeline's final command can succeed while pytest fails.

I reproduced the same pipeline structure with an isolated five-test fixture. Pytest reported 1 failed, 4 passed. The pipeline returned status zero.

Required repair: Preserve the pytest exit code independently, then verify the expected test count and zero skips through structured test output. This also avoids substring matches such as 14 passed satisfying 4 passed.

The current hosted Go job did pass its tests. The defect concerns future failure detection.

P2 — Material gaps
ID Location Finding and recommended repair
A10 CI:136–148, requirements/ci.lock:486, tests/test_schwinger_noise.py:103–129 The ordinary matrix lacks Aer. The quantum job installs Aer but omits the noise test module. Consequently, the depolarizing conversion and synthetic end-to-end audit tests escape both jobs. Add the module to the quantum job. Both tests passed locally.
A11 CI:97–100,136–148, README.md:159 The main dependency set is hash-pinned. The quantum job installs floating versions of Qiskit, Aer, Runtime and QASM import. Supply a separate hash-checked quantum lock and retain an optional compatibility job for new releases.
A12 CI:100,141–148, Q/schwinger_hw.py:22–152, Q/momentum_run.py:21–127 All three hosted coverage reports show 0% for the two shared modules, covering 109 and 97 statements respectively. The separate quantum job exercises the code without measuring its coverage. Collect and merge quantum coverage, or impose a separate module threshold.
A13 tests/test_schwinger_noise.py:91–94, experiments/schwinger_noise_run.py:103–132 The draft-refusal test invokes the actual non-dry-run entry point and assumes the global registration remains a draft. After freeze it may reach the production path. Inject a draft fixture and make the test fail immediately if sampling is attempted.
A14 experiments/schwinger_run.py:292–304,313–319 An explicit --registration v2 --check against Kingston v1 prints the v2 registration hash and then audits v1 successfully, returning its historical FAIL. The selected registration never reaches check(). Enforce explicit selections and print the registration actually audited.
A15 experiments/schwinger_run.py:267–289, Q/schwinger_v1.py:435 Reporting precedes validation. A missing result can cause KeyError before the checker returns INVALID. Malformed nested qubit entries can also raise TypeError. Validate structure first and return controlled diagnostics.
A16 Q/schwinger_hw.py:68–86,121–122 A test copy of the Torino snapshot carrying impossible negative gate counts and circuit depth still passed the record and circuit audits after consistent record reconstruction. The distribution was unaffected. Validate these metadata fields against the stored circuit or label them unaudited.
A17 Q/record_engine.py:52–55, Q/schwinger_v1.py:409–411,445–448 Python booleans satisfy the current positive-integer count test. JSON true can consequently act as one shot. Require exact integer types. The characterization fixtures at tests/test_record_characterization.py:39–40,85,101 document the inherited behavior and should be migrated deliberately.
A18 experiments/fhp_tail_box.py:358–360,425–429,589–596 Existing raw results are reused by box size, seed and tick count. Published provenance comes from the current kernel source and compiler. A reused cache may have been generated differently. Record and check provenance when each cache is produced.
A19 README.md:101, experiments/fhp_green_kubo_controls.py:147–153, experiments/fhp_green_kubo_followup.py:46 The C2 analysis requires a gitignored follow-up partial-results file. A fresh reproduction can finish its calculations and then fail reading that prerequisite. Validate it before starting or consume the committed equivalent data.
A20 README.md:109, experiments/fhp_tail_fourpoint.py:606–612,854, experiments/fhp_tail_measured.py:177–178 The published cross-run E1 estimate requires an external per-seed kernel archive. The fresh repository command can omit E1. Supply a verifiable acquisition or regeneration procedure and identify the missing input explicitly.
A21 AGENTS.md:25, experiments/fhp_tail_fourpoint.py:188–191, experiments/pos_window.py:62, experiments/pos_settle.py:179 My Python AST scan found 32 direct experiment-to-experiment imports across 18 scripts. Shared-helper migration is incomplete. Extract the reusable functions by research family and prevent new dependencies of this kind.
A22 README.md:82–142,161–162, tests/test_docs_match.py:14–15,34–51 The reproduction table has 54 rows naming 48 distinct Python scripts out of 78. All 30 omitted scripts have at least one run-note mention, so they are discoverable. The documentation guard accepts substring mentions and CI references, and checks only a restricted backtick-path format. Generate an actual result-to-command index and validate ordinary Markdown links and anchors.
A23 README.md:66–70, docs/ROADMAP.md:1,348, docs/WHITEPAPER.md:918 The README calls the roadmap v1.3.1 and says Phase 3 passes its simulation tests. The current roadmap records a failed two-source detection test, and the replacement settlement catches 34/36 planted faults. Update the README's phase summary.
A24 README.md:148–151, tests/golden/xmachine_1000.json:32–43, tests/test_cross_machine.py:22–44, tests/test_c_impl.py:76–83, docs/WHITEPAPER.md:1945 The cross-machine file contains 10 recorded block hashes, at heights 100 through 1,000. The local fast-vs-reference test checks 1,000 state roots. These are different evidence sets. Describe the sampled cross-machine checkpoints accurately or publish all 1,000 external hashes and require every height.
P3 — Cleanup and efficiency
ID Location Finding and recommended repair
A25 CI:29, tests/test_validator_mutation_matrix.py:33–40, README.md:125 The workflow still calls the mutation matrix 44 validators. The current matrix contains 81, with 77 caught and four explained survivors. Remove the stale count or derive it automatically.
A26 experiments/schwinger_run.py:313–314, tests/test_schwinger_v2.py:1,50–52 Help text and test documentation still describe v2 as a draft. Its status is frozen.
A27 tests/test_ibm_readonly_attacks_grok.py:53–64 The expected-failure explanation says the extra job field is visible through raw_equal=False. The following test correctly establishes raw_equal is True because it compares result bytes only. Fix the explanation.
A28 tests/test_quantum_record.py:183–192, Q/record.py:166–188 A metadata-only replication test took 459.05 seconds under local coverage because each changed field triggers full statistical recomputation. Separate metadata checks from the expensive evaluator while retaining genuine full replay tests. This one case consumed about 20% of my coverage run.
A29 tests/test_go_impl.py:35–37, tests/test_go_qblock.py:23–25, tests/test_qblock5_go.py:13–17 Finding a program named go is insufficient. The local machine initially resolved an unrelated board game. Use a shared Go toolchain probe that verifies the compiler version, as the chain-5 test already partly does.
A30 tests/test_explorer_quiz.py:42–47 When Playwright exists but Chromium is missing, the test indexes an empty stdout list and reports IndexError. Check process status and stderr before parsing the result. Keep browser availability mandatory in its dedicated CI job.

Engineering finding total: 30, comprising 9 P1, 15 P2 and 6 P3.

A4. Where I differ from Grok

I agree with Grok that the underlying helper moves are sound, the v1 result remains unchanged and the registration hashes are appropriately protected by regression tests.

My score is lower because I reviewed a wider engineering boundary and reproduced failures outside the central mathematical evaluators.

The most consequential differences are the retry boundary, duplicate-registration execution, output preservation, invalid-result exit status and G1 publication behavior.

A research system can calculate the correct answer and still have inadequate control over which execution becomes its published result. Given the project's emphasis on preregistration and independently verifiable evidence, those defects deserve substantial weight.

A5. What engineering needs for a 9

I would reconsider a 9 after the following acceptance criteria are met.

Registered execution integrity. All nine P1 findings fixed, with regression tests reproducing the original behavior and demonstrating the repair.
Single authoritative execution history. Multiple processes, filenames, interrupted submissions and restarts cannot produce an unauthorized additional hardware attempt.
Mandatory quantum testing. Hash-pinned quantum dependencies, the full noise-control test module, measured shared-helper coverage and explicit INVALID exit handling.
Reproducible research outputs. A clean machine can reproduce each claimed result from its documented inputs, with unavailable external data clearly identified before computation.
Enforced structure. No new experiment-to-experiment imports and a staged removal of existing shared dependencies.
Evidence-based documentation. Automatically checked status summaries, run commands, links, archived paths and external checkpoint counts.
Independent record assurance. A short record threat model, mutation coverage for each stated check and explicit treatment of coherent whole-record replacement.

I would also schedule the four expensive IA_FULL tests on appropriately provisioned infrastructure, with their result visible on the reviewed revision.

B. Roadmap v1.9.9
B1. Scorecard
Dimension Score Assessment
Clarity 8/10 Strong opening, approachable explanations and clear separation of most scientific questions. Some current and historical statements remain mixed.
Accuracy 8/10 The checked quantitative results hold. Several protocol and status statements need qualification.
Structure 7/10 Useful calendar and appendix. Sorting, duplicated dates, missing failure responses and indirect evidence links impede execution.
Honesty 9/10 Failed predictions, inconclusive results, adverse hardware outcomes and unresolved verification limitations are disclosed unusually well.
WHOLE 8/10 Equal-weight assessment.
Overall judgment

The roadmap succeeds at explaining why the project exists, what has been measured and what could change the team's mind.

Its strongest feature is the willingness to publish failures. Its weakest feature is that the calendar sometimes asks the reader to infer the precise experimental rule, independent reviewer or evidence artifact from another document.

That weakness becomes consequential when the next step involves hardware time, independent operators or a network trial.

B2. Ownership and testability of every dated row

I counted 28 dated calendar rows, comprising 14 finished rows and 14 upcoming rows.

All 28 have a builder.
All 28 have a populated reviewer field.
Twenty-seven identify a reviewer by name.
The January 19 reviewer remains an unnamed outside volunteer.
Several proposed reviewers have overlapping authorship responsibilities.
The calendar's own line 63 correctly says that proposed assignments do not establish completed sign-off.

The following audit covers every dated row.

Finished results
Roadmap line Target Builder → reviewer Assessment
75 Dec 20 ChatGPT → Grok Supported. Registration and execution ordering are documented in the evidence record.
76 Dec 20 Claude → Gemini Supported. The selected pilot exceeds its noise ceiling.
77 Dec 20 Claude → Grok Supported. Neither registered decision threshold was reached.
78 Dec 21 ChatGPT → Grok Needs receipt. The row describes review instructions. Link the completed calculation, mutant results and decision.
79 Dec 21 ChatGPT → Gemini Needs receipt. Link the actual edits and freeze decision, including any unresolved wording.
80 Dec 21 Claude → Grok Numerically supported. The registration header and reported execution times conflict. Reconcile the timeline.
81 Dec 21 Claude → Grok, Gemini Supported. The score confirms. Correct the inclusive threshold wording and identify the different box size.
82 Dec 22 Claude → Grok Supported. The original Q2 result remains inconclusive. The Python version deviation is disclosed.
83 Dec 23 Claude → Grok Supported. The copied-bit control and all 64 fresh comparisons meet the stated criteria.
84 Dec 22 ChatGPT → Grok, Gemini Supported. Both registered margins are satisfied. Distinguish theory authorship from execution responsibility in the evidence record.
85 Dec 22 ChatGPT → Grok, Gemini Numerically supported, protocol qualification required. The completed result followed an interrupted launch.
86 Dec 23 ChatGPT → Grok, Gemini Supported from the committed summary. Improve the blindness disclosure and restore the joint decision rule.
103 Dec 20 ChatGPT → Grok Supported. Correctness passes and speed fails. Define what the 3.6% represents.
104 Dec 27 ChatGPT → Grok Supported. Correctness passes and speed fails. The appendix has misleading present-tense wording.
Upcoming checks
Roadmap line Target Builder → reviewer Assessment
92 Dec 24 Gemini → Claude Currently fails content acceptance. Question 20 is stale. Existing browser tests do not establish every-choice correctness or eight-lesson coverage.
93 Jan 19 Claude → outside volunteer Incomplete ownership and specification. Recruit the reviewer, pin the exact commands, inputs and expected outputs, and define the outcome if nobody is recruited.
110 Dec 29 Chris → Claude Testable with the contract. Require the exact job declaration, independent identities and separate read-only access evidence.
111 Dec 30 Chris → Claude Partially specified. Pin genesis, seed, world parameters, obstacles, software versions and the precise 1,000 heights.
112 Jan 3 Claude → Grok, Gemini Scientifically testable. Resolve reviewer independence, execution defects and typed approval before submission.
113 Jan 3b ChatGPT, Claude → Grok, Gemini Nearly testable. Include NONE, invalid-data handling, all seven output rows and a real date or task identifier.
114 Jan 2 Claude → Gemini Testable. Pin the replacement implementation and exact command. Require the signed conservation report and all 36 detected mutants.
115 Jan 4 Chris → Gemini Testable after content repair. Fix quiz version, visitor eligibility, timer endpoints and the actual prediction exercise.
131 Jan 6 Chris → Claude Mostly testable. Define timing equality, paired inputs, warm-up policy and how CPU-only fallback is classified.
132 Jan 8 Grok → Claude Mostly testable. The 50 paired runs add up correctly. Freeze the five seeds and timing order per point.
133 Jan 10 Claude → Grok Needs stronger evidence definition. Require production publication proofs, durable restart checks and an independently authenticated retrieval record.
134 Jan 12 Chris → Grok Not ready for registration. Resolve the separate 44-tick statistical gate, cost definition, sampling design and reviewer assignment.
135 Jan 14 Claude → Chris Testable with the hardware contract. Identify both timestamp systems, their verification policy and the exact first eligible pulse.
136 Jan 17 Chris → Gemini Testable conditionally. Name the independent credential holder, require the first complete 4,096-shot sample and define permanent beacon failure.

Conclusion: Every dated row has an intended owner. Several still lack enough information for an independent person to execute and judge them without further interpretation.

B3. Link audit and numerical verification

I programmatically examined the Markdown links in the roadmap and checked their destinations against the pinned repository.

Link check Result
Link occurrences 72
Distinct targets 62
Section-fragment links 24
Distinct directly linked run notes 33
Missing referenced paths 0
Missing referenced section anchors 0

This establishes navigation integrity at the reviewed revision. The following checks establish whether the destinations actually support the associated claims.

Seventeen numerical cross-checks

The linked filenames below point to the reviewed commit. Values marked recomputed were independently derived from committed numerical data.

# Roadmap line Linked evidence Independent result
1 37, 338 Incremental root, lines 18–21 Dense 0.959, sparse 3.64, additional costs 87.4 and 23.3 steps. Match.
2 43 Settlement, line 25 Missed commitment costs 3,200 credits against the 20,000-credit bond. Match.
3 76 Q2 pilot, lines 28–39 Projected SE 8.18×10⁻⁷ exceeds 6.27×10⁻⁷. Match.
4 77 Q2 follow-up, lines 19–22 Recomputed from the 16 jackknife estimates. SE 7.41156×10⁻⁷ and standardized difference −0.741992. INCONCLUSIVE.
5 80 CC-v1 result, lines 24–27 Recomputed from 512 records. Measured E16 0.020511565 and E64 0.033808562. Predictions 0.020102148 and 0.032737628. CONFIRM.
6 81 CD-v1 result, lines 32–36 Recomputed mean 0.0005374321, half-width 0.0000939001 and score 0.0001290566 ≤ 0.000150. CONFIRM.
7 82, 209 Original Q2, lines 26–32 Largest residual difference +2.21 SE, below the required 3. Match.
8 83, 224 Q4, lines 14–20 Copied excess +0.5, 0/64 alarms, largest departure 0.63 of limit. Match.
9 84 CE-v1, lines 29–38 Recomputed scores 0.000094070 and 0.000196241, below 0.00017 and 0.00038. CONFIRM.
10 84 CF-v1, lines 29–38 Recomputed scores 0.00058249 and 0.00088780, below 0.0025 and 0.0075. CONFIRM.
11 85 CG-v1, lines 15–27 Recomputed score 0.000207223185 ≤ 0.000220. Degree-three difference 10.0933 SE. Numerical CONFIRM.
12 86 CH-v1, lines 26–30 Recomputed from the summary. Primary scores 0.0000569972 and 0.000164543. Both confirm. Pair-only at 64 refutes.
13 103 Sparse indices, lines 18–27 Recomputed from all tick timings. 11/12 slower, median paired speed ratio 0.964021, interval +4.532 to +6.877 ms. Speed FAIL.
14 104 Change marks, lines 16–26 Recomputed 10/12 slower, 0.6903% increase in separate medians, interval +1.589 to +11.214 ms. Speed FAIL.
15 159, 351 Kingston Schwinger, lines 23–33 Replayed six records. Tick 4 density deviation 0.0401 exceeds 0.0371. 16 passed, 1 missed, registered FAIL.
16 334 Cone crossover, lines 18–25 One-cell crossover at 65 ticks for width 128 and 396 for width 512. Match, subject to the reported timing uncertainty.
17 357 Schedule selection, lines 19–26 With 16 schedules, late choice 0.9820 versus early registration 0.2210. Match.

The root-overhead and faster-rebuild summaries also agree with their respective reports at runs/2026-12-19_ledger_overhead.md:26–28 and runs/2026-12-19_fast_state_root.md:16–17.

The CH-v1 complete 9,000-record stdout is held outside the repository. My independent CH calculation therefore verifies the decision from the committed summary. It does not independently establish all underlying per-seed gates.

Three scientific observations worth preserving

The 97% statement is supported.

0.0327376275
0.0338085624
=
0.96832356
0.0338085624
0.0327376275
​

=0.96832356

The pair prediction accounts for approximately 96.83% of the measured 64-tick excess in that registered experiment.

CG-v1 is genuinely close to its limit.

0.000220
−
0.000207223185
=
0.000012776815
0.000220−0.000207223185=0.000012776815

The remaining room is about 5.81% of the allowed margin. The roadmap's caution is justified.

CH-v1's pair-only rejection is stronger than a simple comparison of point estimates.

The recomputed lower uncertainty-adjusted discrepancy is approximately 0.00054510, exceeding the 0.000290 margin. The registered pair-only REFUTE follows.

B4. Ranked roadmap findings and contradictions

In this section R means docs/ROADMAP.md, W means docs/WHITEPAPER.md, and E means docs/ROADMAP_EVIDENCE.md.

P1 — Scientific record and approval issues
B01 — CG-v1's launch history conflicts with the literal registration rule

R:85,177

The roadmap describes a confirmed experiment and the historical change entry says:

run once: CONFIRM.

runs/2026-12-22_degree_four_REGISTRATION.md:71,76–79

No retries, extensions or replacement seeds.

runs/2026-12-22_degree_four_RESULT.md:6–9

It was relaunched unchanged at 9:40 PM ET

The result note explains that the first process was stopped by a tool timeout, wrote no results and exposed no partial outcome. The successful launch used the same commit.

That is persuasive evidence against outcome selection. It still leaves an ambiguity under the literal execution rule.

The registration also states a 27,760 CPU-second cap. The result note does not establish the CPU accounting across the two launches.

Recommendation: Preserve the calculated CONFIRM, add “one completed run after an interrupted first launch,” and request a recorded independent ruling on registration compliance and CPU accounting. White paper line 464 already discloses the interrupted launch.

Also label the 10.1-SE degree-three observation as post hoc, as its result note does.

B02 — The second-device reviewer independence requirement is not fully met

R:63

The independent reviewer checks it without having written it.

R:112 assigns Grok and Gemini as reviewers.

runs/2026-12-24_schwinger_n4_v2_REGISTRATION_DRAFT.md:3–8

Text drafted by Grok

The same passage records that Grok reviewed the protocol and recommended freezing it.

Claude implemented the registration and changed the proposed device-selection rule. That creates a legitimate opportunity for Grok to review Claude's implementation. It does not create independence from Grok's own original protocol text.

Recommendation: Distinguish protocol authorship, code review and independent scientific review. Obtain one additional documented non-author review of the frozen protocol before execution.

Apply the same principle to January 12 if Grok's commissioned two-machine runner is used.

B03 — The quiz is described as ready while teaching an obsolete hardware result

R:17

The quiz is ready.

viewer/quiz_v0.1.json:317–330

The correct option says the experiment is:

frozen and awaiting hardware execution

Its explanation adds:

no real hardware data exists yet.

R:16 and W:697

16 of 17 tests passed

The Kingston job already occurred on December 23.

All current browser mechanics can pass while presenting this obsolete answer. My independent exercise of all 96 choices confirmed the mechanical behavior.

Recommendation: Mark the current quiz as awaiting factual revision. Complete the v0.2 update and repeat the content review before the newcomer trial.

B04 — The proposed 44-tick network gate has a high false-failure probability

R:142,291

at least 99% of repeated single-cell attacks to be caught within 44 ticks over at least 1,000 trials

The expected single-tick detection probability is 0.10144 under the proposed uniform model.

The 44-tick success probability is therefore:

𝑞
=
1
−
(
1
−
0.10144
)
44
=
0.990962015374512.
q=1−(1−0.10144)
44
=0.990962015374512.

At 1,000 independent trials, the observed pass condition requires at least 990 successes.

𝑃
(
fail
)
=
𝑃
(
𝑋
≤
989
)
,
𝑋
∼
Binomial
⁡
(
1000
,
𝑞
)
P(fail)=P(X≤989),X∼Binomial(1000,q)

My computed result is 29.8003%.

A conforming implementation has nearly a three-in-ten chance of failing this gate at the stated minimum sample size.

The wording “at least 1,000” also leaves the final sample size open unless the registration fixes it.

Recommendation: Freeze an exact sample size and decide whether this is an operational performance requirement or a statistical model-validation test. Publish prospective power and error rates before testing.

B05 — The hardware-steering summary claims more protection than the evidence establishes

R:158

We measured and blocked each attack.

W:920

late schedule selection can still steer the outcome

R:352

Advance publication remains unproved

runs/2026-12-17_qblock_registration6_beacon_attack.md:16

The advance-publication proof is:

only checked against a synthetic trusted list

The simulation demonstrates the value of enforcing an independently fixed schedule. Real advance publication remains a dependency.

Recommended replacement:

Fixed schedules blocked the tested steering methods in simulation. Choosing a schedule after seeing the draw can still steer the outcome. The hardware trial must independently establish when the schedule became public.

P2 — Accuracy, interpretation and execution
B06 — One white-paper sentence reverses the Kingston result

R:159

16 of 17 checks passed

W:1833

failed 16 of 17

The roadmap is correct. White paper line 697 is also correct.

Repair: Change the historical appendix sentence to “failed one of 17 checks.” Use the same explicit formulation at R:351, where “registered FAIL, 16 of 17” remains unnecessarily ambiguous.

B07 — The white paper still asks for a completed registration task

R:112

status-only freeze commit b4a3ba4

W:931

Register a second Schwinger run on another device

W:697

is frozen and has not yet run

The registration exists. The outstanding task is authorized execution and publication.

Repair: Update the forward-looking white-paper row while preserving the historical timeline.

B08 — The CC-v1 registration header appears later than the experiment

runs/2026-12-20_excess_viscosity_REGISTRATION.md:3

Frozen 2026-12-21 ~2:30 AM ET

runs/2026-12-21_excess_viscosity.md:15–18

about 2:06 to 2:25 AM ET

R:80 says the execution followed public registration.

I checked the registration commit 3445dbe1679af80586122239cdc6ffc236222f19. Its recorded Git timestamp is 07:06:16 UTC, or 02:06:16 Eastern.

This supports a mistaken approximate header time. The commit timestamp alone cannot establish the exact public push time.

Repair: Add an explicit chronology correction and link the public publication receipt if available. Preserve the original registration history.

B09 — CH-v1's blindness language is broader than necessary

R:86

Nothing had been measured at density 3/8

runs/2026-12-23_three_eighths_REGISTRATION.md:20–31

no empirical E16 or E64 at 3/8

The registration discloses the earlier 113-update equivalence test using CE-v1/9000. No target was computed or seen, and that seed was excluded.

I agree with the coordinator's decision that this does not compromise the blind prediction.

Repair: Say “No previous empirical E16 or E64 value at density 3/8 was available.” Use the same precision at R:12 and W:534.

B10 — The change-mark scoring appendix reads like a successful result

R:234

median sparse time including reporting is lower than scanning

R:104

Marking cells took about 0.7% longer

runs/2026-12-20_dirty_set.md:19

The registered medians are 152.3 versus 151.3 ms, with a positive paired interval.

The appendix is stating the required condition. Its grammar makes it sound like the observed result.

Repair: Begin that paragraph with “To pass, the implementation had to…” and finish with an explicit link to the failed timing result.

B11 — The two reported slowdown percentages use different statistics

R:103–104 and E:36–41

The 3.6% value is the shortfall of the median paired speed ratio from one.

The 0.7% value is the increase calculated using separate run medians.

I reproduced both.

Method Median new time Median scan time Increase from separate medians
Sparse indices 166.785 ms 160.435 ms 3.958%
Change marks 152.301 ms 151.257 ms 0.690%

The evidence document already explains the distinction. The roadmap should make it visible at the comparison point.

B12 — Cross-machine replay lacks a complete input specification

R:111

The row specifies a 256×256 world and 1,000 successive matching roots.

It does not identify the precise seed encoding, initialization parameters, obstacles, ruleset, height range or canonical output format.

The earlier cross-machine fixture containing ten stored hashes cannot independently fulfill this requirement.

Repair: Publish a small immutable replay manifest and require both machines to produce all 1,000 explicitly numbered roots from heights 1 through 1,000.

B13 — The January 19 reproduction trial is underspecified

R:93

the one-command ledger verification and one registered result replay

There is no unique command or named replay artifact.

Repair: Freeze the commit, installation command, input fixture, exact verification commands, expected roots, expected verdict and assistance policy.

I recommend including Kingston v1 as the registered-result replay. An independent volunteer should succeed by correctly reproducing its FAIL.

B14 — The noise-control row omits legitimate outcomes

R:113

the lowest tested error rate that fails the registered rule

runs/2026-12-24_schwinger_noise_REGISTRATION_DRAFT.md:23–27

or NONE if all three pass

The draft also requires all seven rows and prohibits a decision with missing or invalid data.

Repair: Include NONE, no-decision handling and full output publication in the calendar. Avoid implying that three discrete settings estimate a continuous failure threshold.

B15 — The newcomer exercise asks for an interaction the explorer does not clearly provide

R:7

Start a disturbance several cells away

viewer/explorer.html:370–379,449–461,834,847–850

The existing interaction supports selecting and inspecting cells, examining causal reach and displaying a forged alternative. The forged-world rendering explicitly says:

the chain itself is untouched

I could not establish a normal user action that injects and evolves the requested physical disturbance.

Repair: Give visitors an exact supported exercise, such as predicting the first delay at which a selected cell enters the observer's past light cone, and then checking their prediction in the visualization.

B16 — The quiz acceptance test covers less than the roadmap requires

R:92

correct scores and explanations for every choice

viewer/check_quiz_browser.js:16–27

The committed test chooses one option per question, alternates correct and incorrect selections and checks the first 40 characters of the explanation.

That covers 24 of 96 selection combinations.

tests/test_explorer_quiz.py:26–37,50–57 protects structure and the existing answer key. It does not independently establish contemporary factual accuracy.

Repair: Add all-choice traversal, full explanation comparison, required lesson coverage and a versioned answer-to-source map.

The separate QF brief adds six questions. Update both December 24 and January 4 acceptance rows when that version lands.

B17 — The proposed network sampling model needs an explicit distinction from the current implementation

R:291

Check 64 distinct random cells per region

W:887

Our current audit reserves half the checks for cells active before the tick

The reported binomial ranges assume uniform sampling without replacement.

A partially activity-directed audit can have a different detection probability for the same number of corrupt cells.

Repair: Freeze uniform sampling for the proposed experiment or preregister the correct detection distribution for the implemented stratified sampling method. State how the erroneous cells are chosen.

B18 — The charged network cost and actual duplication work differ

R:293 gives expected cost 10.74%.

runs/2026-12-13_pos_audit_region.md:92–95

a real duplicate reads the halo too, 40,802

The registered charge model uses 40,000 calculations per duplicate. A fully independent duplicate also reads the border.

The two calculations are:

384
+
0.1
(
40000
)
40802
=
10.7446
%
40802
384+0.1(40000)
​

=10.7446%
384
+
0.1
(
40802
)
40802
=
10.9411
%
40802
384+0.1(40802)
​

=10.9411%

Repair: Report the charged tie-calculation fraction and the actual duplicate-work fraction separately. Retain direct elapsed-time and traffic measurements.

B19 — The hardware-block and Schwinger approval gates need clearer separation

R:112,135–136,148–150,299–301

The roadmap contains two distinct hardware activities.

Property Schwinger v2 Verified hardware block
Estimated device time About 80 seconds At most 60 seconds
Shots 16,384 per circuit 4,096
Scientific decision 17 registered tests Charge retention and two accuracy gates
Advance publication Frozen experiment registration Independent dual publication proofs before the draw
Retry handling Restricted provider-failure policy First attempt, no automatic resubmission

These conditions are compatible. Their proximity creates an avoidable risk of applying one experiment's policy to the other.

Repair: Give both tasks distinct identifiers, approval receipts and dedicated command links. Make Chris's typed execution approval explicit in the January 3 row, consistent with the v2 registration at lines 52–55.

B20 — Permanent beacon loss requires a separate outcome

R:55,150,319

The roadmap correctly directs the operator to wait for a delayed pulse and resume using saved results.

docs/CONTRACT_QRG6_Hardware_v0.2.md:46

Permanent gap or beacon conflict quarantines registration.

Repair: Include the quarantine outcome in the roadmap's failure table. A delayed pulse and a permanently missing or conflicting pulse require different handling.

B21 — Finished review rows lack completed review evidence

R:78–79 and E:25–26

The evidence entries primarily describe what each review was commissioned to do.

The registration at runs/2026-12-20_excess_viscosity_REGISTRATION.md:3–10 records both FREEZE WITH EDITS decisions and five Grok mutants.

Repair: Link the completed review receipts, results and accepted edits directly from the finished rows. Preserve the commissioned briefs as background.

P3 — Structure and presentation
ID Location Finding and repair
B22 R:67,82–86,112–114 The roadmap promises date ordering. December 23 precedes December 22 in one table, and January 3 precedes January 2 in another. Sort the rows.
B23 R:113,305–319 January 3b is an ambiguous calendar label. Introduce stable task IDs and use January 3 as the actual date where intended.
B24 R:305–319 The missed-check table omits explicit handling for January 3, January 3b and January 19. Several older same-date tasks also share a generic response. Key responses by task ID.
B25 R:31 “The next test” describes a pair experiment already completed. Change to past tense and identify the remaining open question.
B26 R:81, runs/2026-12-21_pair_closure_long_lag_REGISTRATION.md:74 “Under the margin” suggests strict inequality. The actual confirmation rule permits equality. Say “at or below the margin.”
B27 R:97,245–249 “Range of paired time differences” can imply the minimum and maximum. The actual interval uses ordered differences 3 and 10. Name the interval explicitly.
B28 R:86,173 The changelog says the CH row states the actual rule. The current row gives point errors and verdicts without the joint decision precedence. Restore a short plain-language version.

[output truncated at 50000 of 57346 characters. Pass a larger max_chars (default 50000) to see more, or use read_page with a ref_id to focus on a smaller section.]