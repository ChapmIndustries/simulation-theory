# Roadmap evidence record v1.9 (2026-12-20)

Use the [roadmap](ROADMAP.md#four-weeks) for assignments and the [scoring appendix](ROADMAP.md#appendix-exact-scoring-rules) for unchanged thresholds. The [complete earlier record](https://github.com/ChapmIndustries/simulation-theory/blob/5611d2136c8b1b9fbe6f1f34df52b1e50ffde6dc/docs/ROADMAP_EVIDENCE.md) preserves the numbered requirements, archived work items, risks, execution instructions and score history. Its dated status statements are historical. The links below point to the original phase sections.

## Pilot order

The [Q2 plan](../runs/2026-12-20_fhp_residual_stress_REGISTRATION.md) and [Q4 plan](../runs/2026-12-20_tiebit_correlation_map_REGISTRATION.md) were published at `2b0f872`. The [Q2 report](../runs/2026-12-20_fhp_residual_stress.md) and [Q4 report](../runs/2026-12-20_tiebit_correlation_map.md) record execution at `49d1394`. ChatGPT wrote the plans, Grok reviewed them and Claude ran them. Both used Python 3.13.18 instead of 3.12. The calendar keeps the original deadlines.

## Q2 follow-up

The [one-hour draft](../runs/2026-12-20_q2_followup_REGISTRATION_DRAFT.md) required positive counts and projected standard error at most 6.270144814466887e-7. The [design pilot](../runs/2026-12-20_q2_followup_pilot.md) selected zero centering and a 2:1 allocation by precision per CPU second. Its projection was 8.18e-7. This ruled out the initial budget.

After both reviews the [frozen plan](../runs/2026-12-20_q2_followup_REGISTRATION.md) at `e41f907` used a two-hour budget, 2,272 starts at width 64 and 1,136 at 128. RQ compares slow stress earlier with residual stress later. Average delays 64 through 256 equally and subtract the smaller box from the larger. Divide each box's stress products by its area times 0.5625. The [main run](../runs/2026-12-20_q2_followup_main.md) took 6,972 seconds against a 7,800-second wall limit. Worker CPU time reached 27,694 seconds against 25,920 planned. Conservation held and the largest reconstruction error was 8.1e-20 against 1e-10.

To check the uncertainty, open the [16 jackknife estimates](../runs/2026-12-20_q2_followup_jackknife.json). Each omits the same group number at both widths. Multiply their population standard deviation by the square root of 15. This gives SE = 7.41156115169447e-7. Use the full estimate d = −5.499318726038559e-7 from the [run data](../runs/2026-12-20_q2_followup_main.json), not the average of the repeats.

1. A difference required abs(d) > 3 SE, about 2.22e-6. The observed magnitude was about a quarter of that.
2. A negligible difference required abs(d) + 2.131 SE < 2.0705614578339132e-7. The left side was about 2.13e-6. Exact ties are inconclusive.
3. **INCONCLUSIVE.** Noise exceeded the revised projection of 5.74e-7. Even at d = 0, equivalence would need SE below about 9.7e-8, roughly 58 times the computing work at the observed variance. That estimate is descriptive. No additional run is planned.

## Pair test

The [research note](research/excess_viscosity_v0.1.md) and [draft registration](../runs/2026-12-20_excess_viscosity_REGISTRATION_DRAFT.md) test how much stress memory exceeds a prediction that ignores returning pairs. The model keeps pairs and drops higher correlations. Agreement would leave other mechanisms possible.

- [Review A](../handoff/briefs/BRIEF_ExcessViscosity_RegistrationReview_Grok_2026-12-20f.md) requires an independent calculation through tick 64, agreement within 1e-12 or explained differences, checks on assumptions and seed separation, smoke and unit tests, and at least five effective code faults caught with unchanged controls passing.
- [Review B](../handoff/briefs/BRIEF_ExcessViscosity_ReadAndLiterature_Gemini_2026-12-20f.md) requires exact repairs for ambiguous rules, a check for choices after measurement and a literature check distinguishing verified claims from gaps. Each reviewer gives a freeze verdict. Resolve required edits and publish the final plan and code before measurement. A refusal keeps the run on hold.

For width 128 and occupancy 1/4, use 512 independent starts of 2,000,000 updates each. Check all 514 keys including two smoke keys. Require complete ordered records, finite kernels, conserved mass and momentum, and each stress mean at delays 0, 1 and 2 within 0.001 of baseline. Invalid data or timeout means INCONCLUSIVE. No early looks or replacement starts.

Sum measured memory minus baseline from tick 3 through each checkpoint. At 16 the predicted excess is 0.020102148033645 with margin 0.002. At 64 it is 0.032737627517163 with margin 0.003. Use the full recursion. For each mean error m, take half-width h = 2.26 times the sample standard deviation of the seed errors divided by √512. With valid data, CONFIRM if both abs(m) + h are within their margins inclusive. REFUTE if either abs(m) − h strictly exceeds its margin. Otherwise report INCONCLUSIVE. Publish both intervals when calculable.

The [scheduling brief](../handoff/briefs/BRIEF_Roadmap_v1.9_ChatGPT_2026-12-20f.md) targets about 30 minutes on four cores. The draft assumes 50,000 updates per worker second and projects 85.3 minutes before overhead. Its external timeout is 6,400 seconds plus 10 seconds of grace on four dedicated cores. The shorter estimate is neither a measured runtime nor a stopping rule.

## Root comparisons

Both experiments checked 384 state and change comparisons and 768 roots. Each caught both deliberate omissions and accepted both intact controls. Times cover 16 ticks per replay. For the sparse grid, require a lower median and a negative tenth-smallest new-minus-scan time among 12 pairs. The intervals below use ranks 3 and 10.

- [Change marks](../runs/2026-12-20_dirty_set.md), [rules](../runs/2026-12-20_dirty_set_REGISTRATION.md), [pairs](../runs/2026-12-20_dirty_set_registered.json). Frozen at `ef1477d`. A yes/no mark per cell matched direct comparison of the stored grids. Median 152.3 versus 151.3 ms, interval +1.6 to +11.2 ms. Correctness PASS, speed FAIL.
- [Sparse positions](../runs/2026-12-20_sparse_root.md), [rules](../runs/2026-12-20_sparse_root_REGISTRATION.md), [pairs](../runs/2026-12-20_sparse_root_registered.json). Frozen at `b26e20f`. Median 166.8 versus 160.4 ms, interval +4.5 to +6.9 ms. The median of paired scan/index ratios was 0.964 against [1.01, 1.15]. The reported 3.6% loss is the shortfall from one in that ratio. Dividing the separate time medians gives a different statistic. Dense times were 697.6 versus 686.4 ms and the interval for 20 times index minus 21 times scan was [−569, −214] ms, within the 5% limit. Correctness PASS, speed FAIL.

Keep scanning on this evidence. Neither benchmark identifies the cause of the loss or establishes performance on another host.

## Phase 0

[Original §0](https://github.com/ChapmIndustries/simulation-theory/blob/5611d2136c8b1b9fbe6f1f34df52b1e50ffde6dc/docs/ROADMAP_EVIDENCE.md#phase-0-agree-the-design). The design cleared the original consecutive outside reviews. The [worked examples](../tests/test_lattice_gas_contract.py) check collision and wall rules.

## Phase 1

[Original §1](https://github.com/ChapmIndustries/simulation-theory/blob/5611d2136c8b1b9fbe6f1f34df52b1e50ffde6dc/docs/ROADMAP_EVIDENCE.md#phase-1-a-2d-fluid-on-a-ledger-box-mode). Tests 1 and 1b cover conservation including wall and force impulses. Test 2 still needs the large replay. Tests 3 and 4 cover [sound](../runs/2026-12-12_fhp_sound_prereg.md) and [channel friction](../runs/2026-12-12_fhp_poiseuille.md). Test 5 covers rejection of altered records. The [JavaScript checker](../tests/test_js_verify_tool.py) runs outside the page. Test 6 requires advance predictions and published failures. The [box retest](../runs/2026-12-12_fhp_tail_box3.md) and [four-point study](../runs/2026-12-13_fhp_tail_fourpoint.md) leave the mechanism open.

## Phase 2

[Original §2](https://github.com/ChapmIndustries/simulation-theory/blob/5611d2136c8b1b9fbe6f1f34df52b1e50ffde6dc/docs/ROADMAP_EVIDENCE.md#phase-2-gpu-speed-and-lazy-light-cones). Tests 2, 6 and 7 cover [flat queries](../runs/2026-12-12_cone_crossover.md), [moving viewers](../runs/2026-12-12_observer_flight.md) and [storage](../runs/2026-12-12_skin_eviction.md). Tests 1 and 3–5 still need RTX 5070 agreement, both three-dimensional fluids, bandwidth and fingerprint cost. Compare [recording overhead](../runs/2026-12-19_ledger_overhead.md), [full rebuild](../runs/2026-12-19_fast_state_root.md) and [incremental update](../runs/2026-12-19_incremental_root.md) before interpreting the two newer comparisons.

## Phase 3

[Original §3](https://github.com/ChapmIndustries/simulation-theory/blob/5611d2136c8b1b9fbe6f1f34df52b1e50ffde6dc/docs/ROADMAP_EVIDENCE.md#phase-3-proof-of-simulation). Tests 1–4 and 6 have local evidence for [sampling and cost](../runs/2026-12-13_pos_audit_region.md) and [intermittent attacks](../runs/2026-12-12_pos_adaptive.md). The local worker reads a one-cell border. The proposed network formula charges a duplicate for 40,000 cells even though an independent worker reads the border too. Report traffic separately.

Test 5 covers [repair](../runs/2026-12-12_pos_window.md) with overlapping dependencies still open. Test 7 remains partial after [copying](../runs/2026-12-13_pos_predict.md) and [payment faults](../runs/2026-12-14_qblock_steering_and_settlement_court.md). The [round-six record](../handoff/briefs/BRIEF_SettlementCourt_Round7_Grok_2026-12-15.md) explains the two missed faults. Start from draft five and require a reviewer independent of that code. Test 8 still requires separate physical machines.

## Phase 4

[Original §4](https://github.com/ChapmIndustries/simulation-theory/blob/5611d2136c8b1b9fbe6f1f34df52b1e50ffde6dc/docs/ROADMAP_EVIDENCE.md#phase-4-light-and-gravity). All six remain open. They cover wave speed, reversal, energy stability, coupled fields, force and orbit accuracy, and a demonstration of where simplified gravity fails.

## Phase 5

[Original §5](https://github.com/ChapmIndustries/simulation-theory/blob/5611d2136c8b1b9fbe6f1f34df52b1e50ffde6dc/docs/ROADMAP_EVIDENCE.md#phase-5-quantum-contracts). Tests 1 and 3 cover the [Fez](../runs/2026-12-12_walk_hardware_ibm_fez.md) and [Kingston](../runs/2026-12-13_walk_replication_ibm_kingston.md) walks and replay. The [Kingston interference miss](../runs/2026-12-13_walk_momentum_ibm_kingston.md) and [Fez pass](../runs/2026-12-14_walk_momentum_v2_ibm_fez.md) leave test 1 partial. Test 2 is the separate [16,384-shot Schwinger run](../runs/2026-12-23_schwinger_v1_ibm_kingston.md), which failed the density test at tick 4. The proposed 4,096-measurement block follows the [hardware contract](CONTRACT_QRG6_Hardware_v0.2.md).

### Review accounting

[Original accounting](https://github.com/ChapmIndustries/simulation-theory/blob/5611d2136c8b1b9fbe6f1f34df52b1e50ffde6dc/docs/ROADMAP_EVIDENCE.md#review-accounting). The first review found 12 issues including three blockers. Ten tested remedies plus the [paired correction](../runs/2026-12-17_qblock_steer_v7.md) make eleven. P2-C5-12 still needs independent clearance. The [second assessment](../runs/2026-12-16_qblock_beacon_go_second_review.md) at an earlier revision counted seven closed, three partial and two open, then added eleven findings including four blockers.

Follow the progression from [selection bias](../runs/2026-12-15_qblock_select2_audit_frozen_circuits.md) through [retries](../runs/2026-12-15_qblock_chain2_select3_abort_retry.md), [backdating](../runs/2026-12-15_qblock_chain3_backdate.md), [multiple promises](../runs/2026-12-15_qblock_chain4_presign.md), [late schedules](../runs/2026-12-16_qblock_chain5_review_fixes.md) and [registration replay](../runs/2026-12-17_qblock_registration6_beacon_attack.md). Historical pulses and an artificial publication list cannot establish advance publication.

The [initial profile](../runs/2026-12-18_qrg6_hardware_profile.md), [revision](../runs/2026-12-19_qrg6_hw_v0.2.md) and [offline rehearsal](../runs/2026-12-19_ibm_readonly_rehearsal.md) leave live retrieval open. Require authenticated draws, persistent conflict records, independent time proofs and disclosure of every attempt. A rehearsal may tolerate formatting differences. The hardware audit requires identical original bytes.

## Phase 6

[Original §6](https://github.com/ChapmIndustries/simulation-theory/blob/5611d2136c8b1b9fbe6f1f34df52b1e50ffde6dc/docs/ROADMAP_EVIDENCE.md#phase-6-education-and-write-up). Compare the [quiz data](../viewer/quiz_v0.1.json) with the [checked answer key](../tests/test_explorer_quiz.py). Timed visits and independent accuracy review of every explainer remain open.

## Record conventions

The [newcomer review](../handoff/briefs/REVIEW_NewcomerTest_Roadmap_v1.8_Gemini_2026-12-20.md) covers the original four-week table. The Q2 follow-up was added when v1.8 landed. The [documentation tests](../tests/test_docs_match.py) check cited repository paths, so future reports use bare filenames until published. The dates and proposed assignments are planning decisions. Run notes establish measurements.
