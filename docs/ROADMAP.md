# Roadmap v1.9.60 (2027-01-02)

## Changes since last version

**At the same launch energy, one pair escaped and another turned back.** Both started 0.085 meV above the same barrier. The head-on pair escaped at tick 358. The pair approaching at an angle turned at that tick and stayed inside through tick 720.

- [RM-53 passed the 3D capture test](#when-do-two-ions-stay-together). The forecast got all 28 outcomes right. [Grok QF found a spurious force](#can-an-ion-push-itself) on an isolated ion. Check that force before extending the result to ions in different cells.
- [RM-54 failed the barrier test](#what-did-law-32-fix). The ammonia result improved, but three of eight required connections were missing. Keep experimental law 32 out of mixture predictions.
- [RM-55 failed the nitrogen test](#did-law-33-leave-enough-free-nitrogen). Hydrogen moved in both directions. The two complete groups still produced too little nitric oxide. Law 33 remains experimental.

[What the 3D universe can do today](#what-the-3d-universe-can-do-today) · [Molecules](#what-molecules-form-today) · [Rules and branches](#which-chemistry-rule-was-used) · [Next tests](#upcoming-checks) · [Previous changes](#changes-since-v1958) · [White paper v1.0.74](WHITEPAPER.md#changes-in-v1074)

## What the 3D universe can do today

**Light.** A pulse travels through a box and weakens as it spreads. In the [new field rule](#which-field-should-a-new-run-use), every tiny cube that starts with as much magnetic flux coming in as going out keeps that balance exactly. Physicists call this **zero magnetic divergence**, or **div B = 0**. Energy can still drift.

**Ions.** Two charged particles can move in all three directions, send out a wave and either separate or swing back together. Here [capture](#when-do-two-ions-stay-together) means they stayed inside a boundary for the rest of the test. Both kept their charges. This rule cannot turn them into a neutral hydrogen molecule.

**Molecules.** In [separate 3D atom simulations](#what-molecules-form-today), we see water, carbon dioxide and nitric oxide form. A rule fitted to methane and ammonia makes both in hydrogen-rich gas. Some expected products have yet to appear. When NH met OH in [the latest collision sample](../runs/2027-01-02_rm55_outcomes.tsv), all 402 scored reactions made water and a nitrogen atom. None made nitroxyl (HNO) and hydrogen. We still cannot reliably predict how much of each gas will be left.

> **Current blocking items**
>
> - **Mixed gas.** Resolve [how nitrogen atoms become bound](#did-law-33-leave-enough-free-nitrogen). Separate energy removed by a third atom from repeated encounters and cooling by the bath. Keep incomplete samples visible.
> - **Carbon chemistry.** Keep [law 28 for static energies](#why-restrict-the-rule-to-static-energies) and [law 31 out of mixtures](#why-keep-law-31-out-of-mixtures). Check the [off-plane minimum under law 32](#what-did-law-32-fix) and require verified reaction paths.
> - **Charged pairs.** Test [self-force](#can-an-ion-push-itself) before trusting general pair forces. Repeat the capture grid after the change. Measure the maximum sideways offset for capture at fixed energy separately from the [planar boundary](#what-changed-at-the-resistive-boundary).
> - **Light.** Check [weak-field drift](#which-field-should-a-new-run-use) under a sustained current and measure wave speed and radiation in more directions.
> - **Molecular lifetimes.** The [thermal lifetime](#how-long-should-hoco-last), [OH supply](#why-are-there-too-few-oh-pairs), [HO₂ escape](#what-if-hydrogen-and-oxygen-share-the-same-temperature) and final water yield remain open. The [prepared HOCO study](#why-does-the-hoco-reference-matter) passed only against a modified reference.
> - **Nitric oxide.** The [2,500 K cell](#what-changed-at-2500-k) missed both benchmarks. The continuous gas and the [effect of the heat bath](#can-two-starts-reach-the-same-no-count) remain open.
> - **Quantum chemistry.** [QuantumHeH v0.2](WHITEPAPER.md#did-reducing-the-bias-help) needs a new measurement design and review. The hydrogen proposal has separate calibration and approval requirements.
> - **Recoil.** Does [XB-17](#xb-17-when-does-the-third-stroke-matter) work on new launches? The [XB-12 dipole error](../runs/2026-12-28_walk_reaction.md#independent-check-after-the-registered-runs) remains open.
> - **Plasma.** [XB-11b](#xb-11b-can-we-predict-a-fresh-echo) checked the echo given the measured current. Can we predict both current and echo from the launch? Specify which starts the simulator accepts and which qualify for measurement. [LB](#lb-which-starts-count) and [MB](#mb-can-we-reproduce-the-walk) show why this matters.
> - **Drift.** Can the [XB-8c forecast](#xb-8c-can-we-predict-a-reversal) handle new launches and observation times? Flag large relative errors on small signals. Before testing a rate, fix the weak-field window or predict the transition to stronger fields.
> - **How far does growth go?** [EA](../runs/2026-12-27_walk_instability.md) stopped the growing runs at a limit on the turn angle. Test what happens beyond the fitted interval under a new plan. A wave could level off, change shape or keep growing. The current data cannot decide.
> - **How far does the result extend?** The packet travelled along one diagonal. Its speed at other angles remains open. [SZ](../handoff/reviews/REVIEW_SZ_XB5_Gemini_2026-12-26.md) also asks for a drive test with an absorbing boundary so lingering oscillations can die away without a model fit.
> - **Who watches?** [NC-B](../runs/2026-12-28_watcher_incentives.md#what-was-actually-verified) assumes a verified copy, a full audit in one slot and independent deliveries. Test shared outages and selective service. Keep [full replay](../runs/2026-12-28_watcher_incentives.md) before finality.
> - **Two computers.** [Loopback](#two-computers) checks one machine. The network trial (NET) still needs matching replay logs (REPLAY), tested payments (SETTLE) and independent review before the rules are fixed. The [draft caught 34 of 36 planted faults](../handoff/briefs/BRIEF_SettlementCourt_Round7_Grok_2026-12-15.md).
> - **Independent checks.** The overdue quiz review (QUIZ) holds up first visits (VISITS). The gas test CG-v1 needs a ruling on its interrupted launch. The Fez test (SCH2) lacks a documented independent scientific review of the frozen plan. Both reviewers have read the [third Schwinger draft](#two-different-hardware-decisions), and the team has revised its wording. It still needs a freeze and Chris’s separate typed approval for hardware.
> - **Gauge walk.** [ED](../runs/2026-12-27_ED_WEAB1_comparison.md) leaves the hardware sign-off on hold. Obtain an independent provider record, the witness archive and evidence of the specific approval required by the [operator guide](RUNBOOK_GaugeWalkHardware.md). Separately, [WE-AB-2](../runs/2026-12-27_WE-AB-2_REGISTRATION.md) is frozen. Its one attempt requires a reviewed release, a witness, current calibration and time checks, and Chris’s explicit approval. The [WE-AB-3 sign test](#we-ab-3-which-way-did-the-phase-turn) has its own freeze and remains on hold. The [WE-AB-4 position readout](#we-ab-4-where-did-the-walker-go) passed offline. [AA](../runs/2026-12-30_gauge_walk_hw4_AA_GO_HOLD.md) confirmed the calculation. [BC](../scripts/hw4_preflight.py) checks the proposed job without submitting it. [CE](../runs/2026-12-30_hw4_ce.md) keeps the calibration probe and the walk on hold. Both need independent timing evidence, a current balance and separate approvals.
> - **Live quantum block.** Independent retrieval (READ), a hardware audit (REVIEW) and advance publication (PLAN) must pass in order. BLOCK also needs Chris’s separate approval. The Schwinger jobs give no clearance.
>
> [Owners, dates and evidence](#upcoming-checks) · [What to do if a check misses](#if-a-check-misses)

**Direction set on 2026-12-24.** Under the [new research plan](https://github.com/ChapmIndustries/simulation-theory/blob/5d4ead605b59757f9e5eed15f58d53f4ec2d726e/handoff/briefs/BRIEF_TD_Docs_v1.9.12_WP1.0.26_ChatGPT_2026-12-25.md), the six-direction lattice gas (FHP-I) takes a small share of new work. Keep it as a replay benchmark and resolve the outstanding review. In the [second combined test](#fields-and-the-quantum-walk), a quantum walker crosses a changing electromagnetic field. For one input, reading the field one tick late sends all the weight to a detector that should get half. In [combined test 3](#wa-1-can-the-walker-change-its-own-odds), the walker changed the field on its way out. That changed which exit was more likely on its return. [XA-1](../runs/2026-12-25_closed_system.md) traced energy after one packet turned. [YA-1](../runs/2026-12-26_recoiling_walker.md) let the object that turned it move. [XB-3](../runs/2026-12-26_walk_plasma3.md) asked whether a current can generate the field that turns it back. [XB-4](../runs/2026-12-26_walk_plasma4.md) then varied that field from place to place.

[XB-5](../runs/2026-12-26_walk_light5.md) turned the field across the direction of travel. [XB-6](../runs/2026-12-26_walk_light6.md) then turned the wave itself and found that its direction matters. [DB](#db-which-mirrors-preserve-the-beat) explains that dependence. [EA](#ea-which-waves-grow) shows that some small waves grow. A separate sequence, [XB-7 and XB-8](#xb-7-can-the-walker-turn-back), follows the centre of a packet in prescribed fields. [XB-9](#xb-9-who-pays-for-the-wave) lets the turning packet act on the field and feel the result.

[XB-10](#xb-10-what-gets-through-the-slab) asks a different question. Can a wave from a guided charge return from a plasma layer and change the charge’s next move?

[XB-10b](#xb-10b-where-did-the-heat-come-from) used the original walker’s rule with a new starting wave and a layer that can absorb energy. [XB-9f](#xb-9f-how-far-did-the-pulse-travel) instead replayed the current in one direction only, so the field could carry a pulse away without changing the source.

[LB](#lb-which-starts-count) checked the heat record. [XB-11](#xb-11-why-did-the-echo-fail) put the walker inside a magnetized medium. [XB-9g](#xb-9g-where-does-the-power-go) returned to vacuum to ask how the direction of radiation depends on its frequency. [XB-11b](#xb-11b-can-we-predict-a-fresh-echo) tested the returning pulse on new data. [XB-12](#xb-12-can-the-walker-pay-for-the-wave) asked how a walker in vacuum could supply the energy for its own wave.

[NB](../runs/2026-12-28_nb_recoil.md) checked the original refusals. [XB-13](../runs/2026-12-28_massive_walker.md#how-the-forecast-was-made) changed the source so its energy could change even if its position repeated. [XB-14](../runs/2026-12-28_near_far.md) followed the energy across successively larger squares. [XB-15](../runs/2026-12-28_free_recoil.md) let the centre recoil. [XB-16](../runs/2026-12-29_xb16_momentum_ledger.md) measured the momentum that crossed each square. [XB-17](#xb-17-when-does-the-third-stroke-matter) predicted the first signed impulse. [ReactiveMD](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/docs/contracts/CONTRACT_ReactiveMD_v0.1.md) asks a separate question about matter. Can local forces among atoms reproduce a predictable mixture of molecules?

[Combined test 4](#can-ions-set-the-pace-of-a-wave) connects the atom and field rules. Each ion carries a fixed charge as it moves. We can predict how long a wave takes to repeat when we change the mass of the negative ion.

## Can you check a world without running all of it?

Watch one cell with six neighbours. One **tick** (a step of simulated time) brings two particles into the cell from opposite sides. On the next tick the rules send them out along one of the other two axes. A **tie bit**, a coin flip that always comes out the same for the same run, tick and cell, chooses the axis. The particles still move in opposite directions, so their total motion stays zero.

How far could a change travel? Open the [explorer](../viewer/explorer.html) offline. The [page works on its own](../runs/2026-12-25_explorer_lesson8.md). Choose **Gas, 40 x 40, density 1/4**, then press **New genesis**. Predict the first delay **T** at which a cell three steps to the right (23, 20) could affect the centre cell (20, 20). Open **6. Light cones**, leave the centre selected, set T to 1 and raise it one tick at a time. When does the shading first reach that cell? The shading shows where an influence could come from.

## Where we are today, in one minute

- **0. Rules.** Computers can check the same history independently. This toy world cannot tell us whether our universe is simulated.
- **1. Gas.** Sound and friction passed. Tracking pairs of particles explained about 97% of the extra friction over 64 ticks. How box size affects memory remains unsettled. A [four-particle result](#gas-and-lessons) needs a ruling on its interrupted launch.
- **2. Speed.** Local answers matched the full grid for the gas, the [field alone](../runs/2026-12-25_em_cone.md) and walks with [one-way](../runs/2026-12-25_coupled_cone.md) and [two-way coupling](../runs/2026-12-26_coupled_local_replay.md#work-at-the-crossover). Reading fewer cells sometimes took longer. The two-way test counted updates and reads only.
- **3. Shared work.** Two [electromagnetic (EM) chains](../runs/2026-12-25_em_ledger.md), [four field-and-walk chains](../runs/2026-12-26_coupled_ledger.md) and a [uniform walk](../runs/2026-12-26_rphase_ledger.md) passed full replay. For the [turning walker](#hd-can-we-replay-the-turning-packet), [IC](#ic-which-total-goes-in-the-block) exposed a missing definition. [JB](#jb-can-a-second-program-reproduce-the-ledger) matched the ledger after clarification. On one computer, a [second process](#two-computers) checked all steps. [Spot checks](#jc-what-does-a-spot-check-buy) missed most isolated errors. [KC](#kc-when-was-sampling-ten-times-as-fast) reduced checking time while leaving most cells unchecked. [LC](../runs/2026-12-28_sampled_challenge.md) made those decisions provisional and checked each surviving step in full. [MC](#mc-what-if-the-data-are-missing) required a verified local copy before queueing and missed one cost limit. [NC-A](../runs/2026-12-28_publication.md) cut the cost of copying at the largest size. [NC-B](../runs/2026-12-28_watcher_incentives.md#why-the-seats-entered) found a reward may attract nobody. [OD](../runs/2026-12-28_availability_square.md) tested recovery from missing pieces on one machine. Copying another worker’s answer still paid in earlier trials. Replacement payments and a two-machine trial remain open.
- **4. Fields.** In the [fluid model](../runs/2026-12-25_light_in_plasma.md), making the plasma denser could stop a wave from crossing the ring. In the [walk model](#xb-5-will-light-travel-or-fade), a slower beat faded at both densities and a faster beat produced travelling peaks. [Two tilted waves](../runs/2026-12-26_walk_light6.md) of equal wavelength had different frequencies. [Three axis waves grew](#ea-which-waves-grow) when charge and field could affect each other. [XB-10](#xb-10-what-gets-through-the-slab) measured how much power crossed a finite layer and how much came back. [XB-10b](#xb-10b-where-did-the-heat-come-from) measured absorption as well. [LB](../runs/2026-12-28_grover_slab_cleanroom.md) reproduced the heat. [XB-11](../runs/2026-12-28_walker_magnetized_plasma.md) missed the returning pulse. [MB](#mb-can-we-reproduce-the-walk) reproduced the walk. [XB-11b](#xb-11b-can-we-predict-a-fresh-echo) predicted new echoes given the current. [XB-9g](../runs/2026-12-28_walk_radiate9g.md) predicted the power pattern in vacuum. [RM-49](#how-will-the-ledger-handle-light-in-three-dimensions) measured the faster fall in field amplitude when light spreads through a volume. [RM-49b](#which-field-should-a-new-run-use) keeps magnetic flux in balance. Gravity remains open.
- **5. Quantum tests.** In software, we tested a walker first in a fixed field and then in a changing field. In [test 3](#wa-1-can-the-walker-change-its-own-odds), its own current changed the field and swapped the detector odds. In [a later test](#xa-1-what-travels-away-from-a-turn), reversing one packet sent a disturbance out across the grid. In [YA-1](../runs/2026-12-26_recoiling_walker.md) recoil changed what the next detector saw. [A new turning rule](#xb-7-can-the-walker-turn-back) produced circular motion in a fixed field. In [XB-9](#xb-9-who-pays-for-the-wave) the packet changed its own motion, but the signed measure failed its loss test. [XB-9b](#xb-9b-can-the-same-wave-accompany-opposite-changes-in-k) shows why that measure cannot tell us whether the motion lost energy. [XB-12](#xb-12-can-the-walker-pay-for-the-wave) found that neither unsupported orbit could start. [NB](../runs/2026-12-28_nb_recoil.md) confirmed the refusals. A [bound walker with stored energy](../runs/2026-12-28_massive_walker.md) completed both runs. Under [weaker coupling](../runs/2026-12-28_near_far.md) the smaller charge paid without a measurable change of turn. With a [moving centre and finer turns](../runs/2026-12-28_free_recoil.md#motion-changed-the-current), both charges responded. The [momentum check](#xb-16-where-did-the-momentum-go) also counts the wave still inside each boundary. The [reported Fez job](#we-ab-1-can-one-qubit-show-the-switch) tested a different question, whether two paths would switch the favoured exit.
  - On IBM hardware, Fez and Kingston passed the earlier walk along a line. Only Fez passed the interference test. [Both Schwinger runs failed](#what-failed-in-one-place) one check out of 17. The third plan remains **DRAFT**. The [six-qubit test](#we-ab-2-can-we-keep-track-of-position) passed locally. Its plan is frozen and awaits one Fez run. A verified hardware block is still open. [WE-AB-3](#we-ab-3-which-way-did-the-phase-turn) distinguishes a left turn from a right turn in simulation. [WE-AB-4](#we-ab-4-where-did-the-walker-go) follows the walker around a ring in simulation. Both remain on hold for hardware.
- **6. Learning.** Open the [offline explorer](../viewer/explorer.html). [Lesson 9](../runs/2026-12-26_explorer_lesson9.md) changes detector odds. [Lesson 10](../runs/2026-12-26_explorer_lesson10.md) shows recoil. In [lesson 11](../runs/2026-12-26_explorer_lesson11.md#see-it-in-a-minute), predict which way charge moves when the field first crosses zero. In [lesson 12](../runs/2026-12-26_explorer_lesson12.md) compare stripe spacings. In [lesson 13](../runs/2026-12-26_explorer_lesson13.md#try-it) compare the beat at two distances. In [lessons 14 and 15](#two-predictions-to-try-offline) compare mirrored waves and track a drifting orbit. In [16. Molecules](../viewer/explorer.html), pause a movie and pick out a water molecule. The 48 questions are on tab 17. Independent review and timed first visits remain open.
- **Chemistry.** [Atoms change partners](#what-molecules-form-today). Water, nitric oxide and carbon dioxide form. [Methane and ammonia](#what-the-valence-law-can-and-cannot-do-yet) formed under a rule fitted to both molecules. We still struggle to predict how much of each product a mixture will contain. [Law 28 is for static energies only until fixed](#why-restrict-the-rule-to-static-energies). It passed a [binding test on prepared molecules](#can-we-predict-the-energy-of-eight-new-molecules). [Law 31 can falsely bind other molecules to HOCO](#why-keep-law-31-out-of-mixtures).

[Finished results](#finished-results) · [Upcoming checks](#upcoming-checks) · [If a check misses](#if-a-check-misses) · [Changes since v1.9.59](#changes-since-last-version)

### What molecules form today

Seeing a molecule form is the first check. A harder test asks how often it forms or how long it lasts. Each verdict below grades the prediction in that row. The experiments use different rules and starting mixtures. Rows labelled **prepared** or **path** start from chosen arrangements. They add no new observation of a molecule forming in a gas. See [which branch contains each rule](#which-chemistry-rule-was-used).

**Reading the latest results.** NH is a short-lived pair of one nitrogen and one hydrogen atom. Ammonia (NH₃) contains three hydrogens. A test of how quickly NH reacts asks a different question from a count of ammonia in a chamber.

| Molecule or pair studied | Rule in use | What the test checked | Verdict for that test |
| --- | --- | --- | --- |
| Water (H₂O) | 9 · `TRANSFER` | [RM-15](../runs/2026-12-29_rm15.md) counted water in 29 of 2,800 H₂ + OH collisions at 1,500 K. | **PASS** for this rate. The estimate was 2.88 times the reference, just inside the allowed factor of three. |
| Water in a cooling gas | [ReactiveMD v0.2](../runs/2026-12-29_rm9_REGISTRATION.md) | [RM-9](../runs/2026-12-29_rm9.md) started one box with hydrogen and oxygen and another with water. | **FAIL** on final agreement. The boxes ended with 46 and 78 water molecules. |
| Hydroperoxyl (HO₂) and hydrogen peroxide (H₂O₂) | 7 · `PEROXIDE` | [RM-10](../runs/2026-12-29_reactive_md_rm10.md) saw counts rise from 6 to 14 and 2 to 3 in the ignited gas. | **FAIL** on the forecast for water and HO₂. The test recorded H₂O₂ without predicting its count. |
| Two hydroxyl radicals (OH) or hydrogen and oxygen (H₂ + O₂) | 17 · `SINGLET_CAPTURE` | [RM-25](../runs/2026-12-30_rm25.md) followed H + HO₂. [RM-29](../runs/2026-12-31_rm29.md) extended the observation window on a subset. | **FAIL** for the RM-25 rate and product ratio (66/58). RM-29 correctly predicted the ratio would stay low. Its subset gave 22/21 at both deadlines. |
| Nitric oxide (NO) in a gas | 16 · `ZELDOVICH_ENTRY` | [RM-26c](../runs/2026-12-31_rm26c.md) counted early production. [RM-32](../runs/2026-12-31_rm32.md) followed two boxes longer. | RM-26c **PASS** early. RM-32 **INCONCLUSIVE** for the final mixture because the gas heated up. |
| NO going forward, nitrogen (N₂) or oxygen (O₂) in reverse | 21 · `ZELDOVICH_SADDLE` | [RM-31](../runs/2026-12-31_rm31.md) tested isolated collisions in both directions. | **PASS** on forward rates and balance. The N + O₂ temperature trend remains too steep. |
| NO, N₂ and O₂ in isolated collisions | 22 · `ZELDOVICH_SURFACES` | [RM-34](../runs/2026-12-31_rm34.md) kept one electronic label through each encounter and its reversal. | **PASS** on six rates, two slopes, four balance ratios and 64 exact returns. N + O₂ still runs high. |
| NO in a gas held near the chosen temperature | 21 · `ZELDOVICH_SADDLE` | [RM-33](../runs/2026-12-31_rm33.md) started with no NO. All eight boxes had NO at the end of the common interval. | **INCONCLUSIVE** for equilibrium. Both late counts passed the factor-of-two test. Zero exchanges qualified in either direction. |
| NO, N₂ and O₂ in a single collision cell | 22 · `ZELDOVICH_SURFACES` | [RM-35](../runs/2026-12-31_rm35.md) counted 260 late exchanges at 4,500 K, with one free atom and 20 pairs. | **PASS** for the restricted cell. Mean NO was 2.417 against 2.706 predicted. Equilibrium in the cooler continuous gas remains open. |
| NO with one free atom and 20 pairs | 22 · `ZELDOVICH_SURFACES` | [RM-38](../runs/2026-12-31_rm38.md) started with 0 or 8 NO. Pooled means were 0.8524 at 3,000 K and 1.3082 at 3,500 K. | **PASS** at both temperatures against model means of 0.9661 and 1.5455. The separate [prediction from early rates](#do-cooler-cells-agree) was unscored. |
| NO in the cooler cell | 22 · `ZELDOVICH_SURFACES` | [RM-38b](#what-changed-at-2500-k) measured 0.177 NO per cell at 2,500 K. The two forecasts gave 0.484 and 0.271. | **FAIL** on both comparisons. The fresh 4,500 K control passed. |
| A temporary group (HOCO) and carbon dioxide (CO₂) | 20 · `HOCO_PATH` | [RM-27d](../runs/2026-12-31_rm27d.md) followed the 352 lingering groups. Another 23 produced CO₂. | **FAIL** only on how long HOCO lasted at 1,000 K. All three CO₂ rates passed. |
| HOCO and CO₂ in fresh CO + OH collisions | 20 · `HOCO_PATH` | [RM-27e](../runs/2026-12-31_rm27e.md) found 1,019 HOCO groups in 52,000 starts. Of these, 91 yielded H + CO₂. | **INCONCLUSIVE** against the literature. Rates and slope passed. Comparable lifetimes and product fractions remain unverified. |
| Excited HOCO breaking into OH + CO or H + CO₂ | 20 · `HOCO_PATH` | [RM-27f](../runs/2026-12-31_rm27f.md) started with 960 prepared groups at three fixed energies. | **FAIL** on all three decay rates. Product fractions **INCONCLUSIVE** at all three energies with 447 endings unknown. |
| Excited HOCO with an easier way out | 26 · `HOCO_ESCAPE` | [RM-27g](#did-hoco-break-apart-fast-enough) followed 960 groups. Of these, 27 formed H + CO₂ and 185 remained unresolved. | **FAIL** on three breakup rates and the separate thermal slope. Product split **PASS** at the two higher energies and **INCONCLUSIVE** at the lowest. |
| Prepared HOCO, classical comparison | 26 · `HOCO_ESCAPE` | [RM-27h](#why-does-the-hoco-reference-matter) timed 960 fresh starts at each of three energies. | **PASS** for total decay in the ZPE-stripped classical RRKM comparison. Quantum-reference **FAIL** retained. |
| CO₂ and water in one mixed gas | 23 · `MIXED_CHEMISTRY` | [RM-36](../runs/2026-12-31_rm36.md) started with no CO₂ or water. The final counts were 17 CO₂ and 7 H₂O. | **FAIL** overall, 8/12. All three CO₂ counts were high. The last water count was low. |
| OH and NO in the same gas | 23 · `MIXED_CHEMISTRY` | [RM-36 counts](../runs/2026-12-31_rm36_scores.tsv) ended with 13 OH and one NO. | **PASS** on these six counts only. RM-36 **FAIL** overall. Every NO interval included zero. |
| CO₂, OH, H₂O and NO in a fresh mixture | 24 · `SCREENED_OXIDATION` | [RM-36b](../runs/2026-12-31_rm36b_gates.tsv) compared one matched pair of starts at 2,000 K. The final CO₂ count fell from 12 to 1. | **FAIL** overall, 16/20. CO₂ 7/7 and water 3/3 **PASS**. OH 4/7 and NO 2/3 **FAIL**. No CO₂ group stayed together for 200 consecutive femtoseconds under observation. |
| CO₂, OH, H₂O and NO across four matched starts | 24 and 25 · screened and activated oxidation | [RM-36c](#did-the-rates-predict-the-mixture) found 14 and 8 CO₂ at the end. The allowed total was 0–7. | Both **FAIL**, 9/12. Law 25 also made too much CO₂ and NO early. All OH and water checks passed. |
| NO and CO₂ traced by atom | 25 · `ACTIVATED_OXIDATION` | [RM-36d](#which-routes-did-the-forecast-miss) replayed the four law 25 boxes. Ten of 11 early NO groups had histories outside the forecast. | **Diagnosis** of the same three misses. No change to the score. |
| Persistent CO₂ and late NO | 25 · `ACTIVATED_OXIDATION` | [RM-36e](#why-did-the-mixture-still-fail) required the same three atoms to stay together for more than 200 fs to count as CO₂. Both panels ended with 14 NO. | **FAIL**, 10/12 on replay and 11/12 on four held-out draws. Law 24 comparison 7/12. |
| NO formation and loss | 25 · `ACTIVATED_OXIDATION` | [RM-36f](#where-did-the-free-nitrogen-go) traced 8 and 9 N + OH episodes against 24 expected per panel. | **FAIL** on isolated loss rates. The RM-36e scores for both panels stand. |
| NO after changing the N + NO reaction | 30 · `NITROGEN_COMPETITION`, experimental | [RM-36g](#did-slower-no-loss-restore-the-count) passed the isolated loss test. [OA](../runs/2027-01-02_oa.md) reproduced all 43 tables across RM-36d–g. | **Mixture FAIL.** The groups finished with 11, 16 and 14 NO. Each needed 16–63. |
| Nitrogen pairs (N₂) and NH in the same gas | 30 · experimental | [RM-52 census](#what-removed-the-free-nitrogen) tracked 12 boxes. Free N fell from 192 to 20. There were 45 more N₂ molecules and 40 more NH at the end. | **Observed totals.** Partners can meet repeatedly. The counts alone cannot tell us which collision held them together. |
| N₂ made with a third N atom nearby | 30 · isolated at 2,000 K | [RM-52](../runs/2027-01-02_rm52.md) saw 52 successes in 16,384 launches. | **FAIL.** About 1.6% of the reference rate. Other third partners remain untested here. |
| NH + H from N + H₂, and the reverse | 30 · isolated at 2,000 K | [RM-52](#what-removed-the-free-nitrogen) saw neither outcome in 32,768 forward and 4,096 reverse attempts. | **FAIL** in both directions. The samples limit how fast these reactions can be. They do not rule them out. |
| NO or water from reactions with oxygen or OH | 30 · isolated at 2,000 K | [RM-52 rates](../runs/2027-01-02_rm52_rates.tsv) for NH + O, NH + OH and N + OH were 0.67, 2.09 and 1.08 times their references. | **PASS** for those three rates. The NH + OH test combined products. Their relative shares remain open. |
| H transfer between N + H₂ and NH + H | 33 · experimental | [RM-55](#did-law-33-leave-enough-free-nitrogen) recorded 1 forward and 10 reverse reactions. | Both samples **INCOMPLETE**. Neither rate passed. |
| N₂ and NO | 33 · experimental | [Atomic N as third body](../runs/2027-01-02_rm55_rates.tsv) gave 49 N₂ formation events in 16,384 attempts. | **FAIL** at 0.015× target. [Both complete groups](../runs/2027-01-02_rm55_panels.tsv) missed the NO minimum. |
| Methane (CH₄) | 27 · `VALENCE_CHEMISTRY` | [Hydrogen-rich chamber](#how-many-hydrogens-can-one-atom-hold) at 2,000 K. On average 12.2 of the 16 carbon atoms were in methane. | **Demonstration**, no registered yield test. |
| Ammonia (NH₃) | 27 · `VALENCE_CHEMISTRY` | [Same four chambers](#how-many-hydrogens-can-one-atom-hold). On average 3.4 of the four nitrogen atoms were in ammonia. | **Demonstration**, no registered yield test. |
| Methane losing H | 27 · `VALENCE_CHEMISTRY` | [RM-41](#who-can-take-hydrogen-from-methane) measured removal by OH, H and O. | **FAIL** for all three. |
| Binding beyond the fit | 27 · `VALENCE_CHEMISTRY` | [RM-43](#how-well-do-the-binding-energies-transfer) retained 10 of 12 target structures. | **FAIL** for acetylene despite a mean absolute percentage error of 9.61%. |
| Eight prepared molecules, from cyanogen to allene | 28 · `BOND_ORDER_VALENCE`, [static energies only until fixed](#why-restrict-the-rule-to-static-energies) | [RM-44](#can-we-predict-the-energy-of-eight-new-molecules) retained 40/40 starts across 8/8 identities. Law 27 retained only allene. | **PASS** on static atomization energy and connectivity. No formation or rate measurement. |
| Methane losing H along a constrained path | 27 · `VALENCE_CHEMISTRY`, PR 151 patch | [RM-46](#can-the-barriers-explain-the-rate-errors) compared barrier errors with the existing RM-41 rate errors. | **FAIL** overall. OH error explained, O missed, H untested. All three RM-41 rates still fail. |
| Methane losing H in collisions | 29 · `ABSTRACTION`, experimental | [RM-47](#what-did-fitting-the-methane-barriers-change) used the OH, H and O barriers as fit inputs. | **FAIL** on the combined rate and temperature test for all three. Test new transition states. |
| Prepared trans-HOCO and carbon-side approaches to CO | 31 · `CO_ENTRY`, experimental on PR 151 | [RM-48](#what-did-the-co-entry-repair-change) recovered a 29.592 kcal/mol well. The C and N entry barriers fell to zero on the sampled paths. | **Static PASS.** H entry stayed 0.133 eV high. HCO depth was 0.835 eV. No formation rate or yield measured. |
| Ammonia losing H to a hydrogen atom | 31 · prepared path on PR 151 | [RM-51](#how-high-is-the-barrier-for-ammonia) followed NH₃ + H toward NH₂ + H₂. | **FAIL** on the barrier, 41.67 versus 15.20 kcal/mol. This does not measure how often ammonia forms. |
| Molecular hydrogen near HOCO | 31 · review of a prepared arrangement | [Grok PF](#why-keep-law-31-out-of-mixtures) found a false 3.38 eV attraction even with H₂ intact. | **Model defect.** Do not count this as a product or use law 31 in mixed boxes. |
| Ammonia losing H and H₂ approaching HOCO | 32 · experimental on PR 151 | [RM-54](#what-did-law-32-fix) improved the ammonia barrier. A search outside the plane still found an artificial attraction to intact H₂ near HOCO. | **FAIL** on barrier coverage. Neither static result measures synthesis. |
| A temporary O–H bond | `CHEMISTRY_EM` · `0x454D0006` | [RM-37 contact](../runs/2026-12-31_rm37_chem_em.md#unscored-checks-involving-short-range-forces) counted the pair as bonded at 151 of 256 steps with and without charge. | **Unscored.** No stable new product established. The **PASS** concerns two plasma periods in separate, dilute tests. |
| A confined H⁺/H⁻ pair in a separating field | `CHEMISTRY_EM` · `0x454D0006` | [RM-39](../runs/2026-12-31_rm39.md) saw the pair turn back at tick 294 and remain inside the barrier through tick 720. | **FAIL** on energy drift. Both controls escaped. The separate **PASS** for replay establishes software agreement only. Permanent H₂ formation remains unproven. |
| Radiative capture of an H⁺/H⁻ pair | `SUBCYCLE32` · `0x454D0007` | [RM-39b](#did-light-carry-the-energy-away) followed a wave leaving the pair. With the initial field bias the pair stayed trapped on both grids. | **PASS** through the observed time. The matched pair without bias escaped. The ions kept their charges throughout. |
| Ion pair on three grids and at different speeds | `SUBCYCLE32` · `0x454D0007` | [RM-40](#how-often-did-the-pair-stay-together) tested one launch at three resolutions, then 48 head-on launches on the original grid. | **PASS** for convergence and energy balance over the tested range. **32/48** met the finite capture rule. |
| Ion pair with absorbing edges | RM-40 planar model · 16, 32 or 64 substeps | [RM-42](#when-could-an-echo-return) varied box width and step size. | **PASS** through 720 ticks. [RM-45](#why-did-three-runs-stop) extends the window. |
| H⁺/H⁻ pair after a wave can return | `SUBCYCLE32` · `0x454D0007` | [RM-45](#why-did-three-runs-stop) followed one biased launch across seven combinations of boundary and width. | **Primary FAIL** on three rejected steps. Periodic and centred controls stayed trapped for the observed time. No neutral H₂ established. |
| Same charged pair with sideways momentum | Planar experiment with unchanged `SUBCYCLE32` | [RM-45b](#how-much-of-the-wave-came-back) kept the original offset boundaries. | **Dynamics and net return PASS. Isolated pulse FAIL.** |
| H⁺/H⁻ pair with a resistive boundary | Planar `SUBCYCLE32` experiment | [RM-45c](#what-changed-at-the-resistive-boundary) captured at tick 293 at all three widths. No escape through tick 4,000. | **PASS** for finite capture and boundary tests. The ions keep their charges. This does not demonstrate neutral H₂. |
| H⁺/H⁻ in a 3D field, head-on launch | ChemistryEM3D v0.1 · `0x454D000A` | [RM-50](#why-did-the-pair-escape-in-three-dimensions) started 0.350 meV above the barrier. The ions touched at tick 153 and crossed outward at tick 299, still 0.270 meV above it. | **Capture FAIL.** A slower, unscored control stayed inside through tick 720 at less than the depth required of the main pair. Both ions kept their charges. |
| H⁺/H⁻ in a 3D field at four headings | ChemistryEM3D v0.2 · `0x454D000B` | [RM-53](#when-do-two-ions-stay-together) found nine captures in 28 launches, with four larger-box checks. | **PASS** through tick 720 in the tested geometry. [Self-force remains open](#can-an-ion-push-itself). |

### Which chemistry rule was used?

Each row describes a separate choice of forces. A larger number does not combine all earlier changes.

| Law | Name | Ruleset | What changes |
| ---: | --- | --- | --- |
| 24 | [`SCREENED_OXIDATION`](../src/simtheory/contracts/reactive_md/screened_oxidation.py) | `0x434D0017` | Adds a barrier when oxygen approaches carbon with its O–O bond intact. |
| 25 | [`ACTIVATED_OXIDATION`](../src/simtheory/contracts/reactive_md/activated_oxidation.py) | `0x434D0018` | Replaces that barrier with separate conditions for CO reacting with O₂, HO₂ or O. |
| 26 | [`HOCO_ESCAPE`](../src/simtheory/contracts/reactive_md/hoco_escape.py) | `0x434D0019` | Changes the energy along the path out of the HOCO well in law 20. |
| 27 | [`VALENCE_CHEMISTRY`](https://github.com/ChapmIndustries/simulation-theory/blob/769fa898d611b0726d5f98d76c1bc491acd23515/src/simtheory/contracts/reactive_md/valence.py) | `0x434D001A` | Changes how C–H and N–H bonds share attraction in law 23. Carbon can hold four hydrogen atoms and nitrogen three. |
| 28 | [`BOND_ORDER_VALENCE`](../handoff/patches/MA-ME_2027-01-01d/0001-land-MA-ME-on-PR151-7f1ba65.patch) | `0x434D001B` | **[Static energies only until fixed](#why-restrict-the-rule-to-static-energies).** Shares capacity for multiple bonds. [NF](reviews/REVIEW_NF_Grok_2027-01-01e.md) found excessive HOCO binding and artificial barriers on approach to CO. |
| 29 | [`ABSTRACTION`](#what-did-fitting-the-methane-barriers-change) | `0x434D001C` | **Experimental, PR 151.** Fits three methane barriers on law 28. No partner passed both kinetic checks. |
| 30 | [`NITROGEN_COMPETITION`](../src/simtheory/contracts/reactive_md/nitrogen_competition.py) | `0x434D001D` | **Experimental, in this tree.** Alters N + NO encounters on law 25. [OA](../runs/2027-01-02_oa.md) reproduced the [mixed-gas failure](#did-slower-no-loss-restore-the-count). |
| 31 | [`CO_ENTRY`](../handoff/patches/OB_2027-01-02a/0001-Land-OB-law-31-CO_ENTRY-0x434D001E-fixes-law-28-HOCO.patch) | `0x434D001E` | **Experimental on PR 151. Do not use in mixed boxes.** The [isolated fit](#what-did-the-co-entry-repair-change) fails on [outside contact](#why-keep-law-31-out-of-mixtures). |
| 32 | [`VALENCE_SCREEN`](../handoff/patches/QC_2027-01-02c/0001-Land-QC-law-32-VALENCE_SCREEN-experimental-RM-54-reg.patch) | `0x434D001F` | **Experimental, PR 151 patch.** Screens competing contacts at HOCO and adds a shared-H term for nitrogen. [RM-54 failed](#what-did-law-32-fix) on saddle coverage. |
| 33 | [`NITROGEN_RECOMBINATION`](../src/simtheory/contracts/reactive_md/nitrogen_recombination.py) | `0x434D0020` | **Experimental, in this tree.** Extends law 30 with a changed NH well, a transfer term and a penalty for sharing N between two neighbours. [RM-55 failed](#did-law-33-leave-enough-free-nitrogen) on recombination and NO counts. |

The [PR 151 chamber note](https://github.com/ChapmIndustries/simulation-theory/blob/769fa898d611b0726d5f98d76c1bc491acd23515/runs/2027-01-01_nature_chamber.md) uses the earlier number 24 and filenames containing `v24` for the valence experiment. Its [contract](https://github.com/ChapmIndustries/simulation-theory/blob/769fa898d611b0726d5f98d76c1bc491acd23515/docs/contracts/CONTRACT_ValenceChemistry_v0.1.md) and code now assign **27** to that rule. In this table **24** always means screened oxidation. The chamber results come from [PR 151](https://github.com/ChapmIndustries/simulation-theory/pull/151), separate from [the January collection](https://github.com/ChapmIndustries/simulation-theory/tree/2f767ae5e748753e37160d61c29568ce02d87796).

[Law 25](../runs/2027-01-01_rm36e.md) remains experimental. RM-27h left laws 20 and 26 unchanged.

**Where to find the results.** The two branches share [main at 5ff36f1](https://github.com/ChapmIndustries/simulation-theory/tree/5ff36f19dbd0cdaebbc29070d9a246b4cab20742). That snapshot includes RM-36d, RM-27h and RM-40. Neither branch’s later work was on that main snapshot.

| Revision | What a checkout contains |
| --- | --- |
| [Collection at 8016899](https://github.com/ChapmIndustries/simulation-theory/tree/80168999593e0d7bd382f6ab97765fea651fa8fe), built on [PR 155](https://github.com/ChapmIndustries/simulation-theory/pull/155) | Live run notes for [RM-36e](../runs/2027-01-01_rm36e.md), [RM-42](../runs/2027-01-01_rm42.md), [RM-36f](../runs/2027-01-01_rm36f.md) and [RM-45](../runs/2027-01-01_rm45.md), plus [MF](reviews/REVIEW_LA-LE_Collection_MF_Grok_2027-01-01.md) and [MG](reviews/REVIEW_RM36e-43_MG_Gemini_2027-01-01.md). The valence work is stored here as handoff material. |
| [PR 151 at 7f1ba65](https://github.com/ChapmIndustries/simulation-theory/tree/7f1ba65c065fd89fd48344f48087f01799631241) | Law 27, the chamber demonstration, [RM-41](https://github.com/ChapmIndustries/simulation-theory/blob/7f1ba65c065fd89fd48344f48087f01799631241/runs/2027-01-01_rm41.md) and [RM-43](https://github.com/ChapmIndustries/simulation-theory/blob/7f1ba65c065fd89fd48344f48087f01799631241/runs/2027-01-01_rm43.md). |
| [MA/ME patch](../handoff/patches/MA-ME_2027-01-01d/0001-land-MA-ME-on-PR151-7f1ba65.patch) applied to that PR 151 checkout | Adds `bond_order.py` and the RM-44 and RM-46 files. RM-44 compares law 27 with law 28 ([static energies only until fixed](#why-restrict-the-rule-to-static-energies)). RM-46 uses law 27 alone. This patch targets the earlier checkout. |
| [Collection at 3870a0b](https://github.com/ChapmIndustries/simulation-theory/tree/3870a0bd73f476bd6ca9c1f85c25b81e32265f14) | [RM-45b](../runs/2027-01-01_rm45b.md) is a live run note. [NF](reviews/REVIEW_NF_Grok_2027-01-01e.md) and [NG](reviews/REVIEW_NG_Gemini_2027-01-01e.md) review the preceding studies. The [two newer patches](https://github.com/ChapmIndustries/simulation-theory/tree/3870a0bd73f476bd6ca9c1f85c25b81e32265f14/handoff/patches/NA-NB_2027-01-01e) contain the methane and reproduction reports. |
| [PR 151 at 61d08a3](https://github.com/ChapmIndustries/simulation-theory/tree/61d08a3be2a0b1f270868ca81e2fae6d040e9a1d) | Apply 0001 (NA) then 0002 (NB) from that collection. Read [RM-47](#what-did-fitting-the-methane-barriers-change) and the [clean-room comparison](#why-restrict-the-rule-to-static-energies) in those patches. They are separate from the live run directory at 3870a0b. |
| Collection at `5a95801` | [RM-36g](../runs/2027-01-01_rm36g.md) and the [OA port](../runs/2027-01-02_oa.md) are in this checkout alongside [RM-45c](../runs/2027-01-02_rm45c.md), [RM-49](../runs/2027-01-02_rm49.md) and the [OF and OG reviews](#what-did-of-and-og-review). |
| PR 151 at `8210ea0` plus the [OB patch](../handoff/patches/OB_2027-01-02a/0001-Land-OB-law-31-CO_ENTRY-0x434D001E-fixes-law-28-HOCO.patch) | Apply this patch once with `git am` on that revision. It contains the law 31 implementation, both RM-48 plans, run note, tables, replay driver and tests. Law 31 follows law 29 on this branch. Law 30 extends law 25 separately. |
| Collection at `33ca732` | [RM-49b](../runs/2027-01-02_rm49b.md), [RM-50](../runs/2027-01-02_rm50.md) and [RM-52](../runs/2027-01-02_rm52.md) run here. The [RM-51 material](../handoff/patches/PC_2027-01-02b/0001-Land-PC-RM-51-held-out-barrier-panel-on-laws-28-29-3.patch) is a patch. |
| PR 151 at `b1fdb71` | Law 31 is already present from `8a291ae`. Apply only the [PC patch](../handoff/patches/PC_2027-01-02b/0001-Land-PC-RM-51-held-out-barrier-panel-on-laws-28-29-3.patch) for the RM-51 driver, three plans, report, seven tables and tests. The earlier OB patch belongs to the older checkout above. |
| Collection at `51818d7` (PR 160) | [RM-53](../runs/2027-01-02_rm53.md), [QB](../runs/2027-01-02_qb.md) and [RM-55](../runs/2027-01-02_rm55.md) are live. [Claude’s verification](reviews/VERIFY_QA-QE_Claude_2027-01-02.md) identifies the patch and replay scope. |
| PR 151 at `f887380` | This checkout already contains PC. Apply the [QC patch](../handoff/patches/QC_2027-01-02c/0001-Land-QC-law-32-VALENCE_SCREEN-experimental-RM-54-reg.patch) once here to obtain law 32, the RM-54 report, registrations, tables and tests. Law 33 belongs to the separate nitrogen branch. |

#### What the valence law can and cannot do yet

Law 27 lets carbon hold four hydrogen atoms and nitrogen hold three. We fitted the rule to the binding energies of methane (CH₄) and ammonia (NH₃). Both formed in the chamber. Those runs did not test how much of each should form. For acetylene (C₂H₂), which has a carbon–carbon triple bond, the model [underestimated the energy needed to separate all the atoms by 31%](#how-well-do-the-binding-energies-transfer). In [three tests of hydrogen removal from methane](#who-can-take-hydrogen-from-methane), the OH reaction ran too fast and the H and O reactions ran too slowly.

The [next panel](#can-we-predict-the-energy-of-eight-new-molecules) tests law 28 ([static energies only until fixed](#why-restrict-the-rule-to-static-energies)) on prepared structures. The [methane barrier test](#can-the-barriers-explain-the-rate-errors) asks why law 27 missed the rates. Only the chamber shows methane and ammonia forming from separate atoms in this comparison.

#### How many hydrogens can one atom hold?

In the earlier chamber, carbon and nitrogen each held just one hydrogen, making CH and NH. With the valence rule, carbon could keep four hydrogens at once and nitrogen three. In [four runs](https://github.com/ChapmIndustries/simulation-theory/blob/769fa898d611b0726d5f98d76c1bc491acd23515/runs/2027-01-01_nature_chamber.md) at 2,000 K we averaged the last 62.5 picoseconds of each 125.1-picosecond run. That is why a chamber can average **12.2 methane** and **3.4 ammonia** molecules even though each count is a whole number.

Each 256-atom chamber held 208 H, 28 O, 16 C and 4 N. The ratio among oxygen, carbon and nitrogen followed solar proportions. The experiment enriched them about 275-fold relative to hydrogen. At the original solar proportions the small chamber contained only hydrogen. The rule used methane and ammonia binding energies in its fit. These counts show [what formed under that rule](WHITEPAPER.md#what-did-the-chamber-make), with no independent test of the yields.

#### What did the extra hydrogen do?

[KE’s independent check](../handoff/patches/KE_valence_clean_room_2027-01-01b/2027-01-01_valence_clean_room.md) found two different limits. First, the written instructions for law 27 left the order of rounding unclear. Two programs could agree on the bonds and still disagree on the last digits of energy or force. The original text **failed** exact reproduction in 1,358 of 2,074 cases. The [v0.1.1 rounding corrections on PR 151](https://github.com/ChapmIndustries/simulation-theory/blob/55ac74463812ed1ca48ac66097da7169f2c778d2/docs/contracts/CONTRACT_ValenceChemistry_v0.1.md) specify the missing steps without changing the forces.

Second, an extra H can sit in a shallow dip in energy even when the bond counter sees only four C–H or three N–H bonds. After the atoms relaxed, the dips were about **20 meV beside methane** and **28 meV beside ammonia**. A millielectronvolt (meV) is one thousandth of an electronvolt. These [static examples](WHITEPAPER.md#can-an-extra-hydrogen-stay-nearby) give no lifetime for the extra atom.

#### Who can take hydrogen from methane?

**[LB / RM-41 · FAIL on all three channels](../handoff/patches/LB_2027-01-01c/runs_2027-01-01_rm41.md.txt).** A partner removes one H from methane, leaving CH₃. The test counted products only after they separated. At 1,500 K the rate had to lie between one third and three times the value tabulated by Baulch and colleagues.

| Partner | Successful transfers | Rate relative to the reference |
| --- | ---: | ---: |
| OH | 192 / 3,840 | 8.06× |
| H | 0 / 9,216 | 0 observed, one-sided 95% upper limit 0.215× |
| O(³P) | 1 / 3,840 | 0.030× |

Only OH gave a measurable [temperature trend](../handoff/patches/LB_2027-01-01c/runs_2027-01-01_rm41_scores.tsv.txt) across 1,000, 1,500 and 2,000 K. Its apparent activation energy was **55% high** against a 50% tolerance. Even counting every unresolved encounter as a success would leave all three [1,500 K rates](../handoff/patches/LB_2027-01-01c/runs_2027-01-01_rm41_rates.tsv.txt) outside the allowed range.

#### How well do the binding energies transfer?

**[LE / RM-43 · FAIL](../handoff/patches/LE_2027-01-01c/runs_2027-01-01_rm43.md.txt).** Pulling acetylene apart into atoms cost **12.12 eV** in the model against **17.55 eV** in the reference. The shortfall of **30.9%** exceeded the 25% limit on any one molecule. The mean absolute percentage error across [ten retained structures](../handoff/patches/LE_2027-01-01c/runs_2027-01-01_rm43.tsv.txt) was **9.61%**, inside the 10% limit.

None of the five starts for hydrazine (N₂H₄) or the five for methanol (CH₃OH) retained the required structure. We excluded both molecules from the average. The [white paper](WHITEPAPER.md#how-well-do-the-binding-energies-transfer) explains why a molecule has to pass this identity check first. Both LB and LE used unchanged law 27 on [PR 151 at 9e7c857](https://github.com/ChapmIndustries/simulation-theory/tree/9e7c857ac8bab99380da72699d18327afbd90c72).

#### Can we predict the energy of eight new molecules?

**[MA / RM-44 · PASS](../handoff/patches/MA-ME_2027-01-01d/0001-land-MA-ME-on-PR151-7f1ba65.patch).** Start with atoms close to their intended positions and let them move downhill in energy. Check which atoms stay connected. Then ask how much energy it would take to pull them all apart. This is the atomization energy, *Dₑ*.

Law 28 ([static energies only until fixed](#why-restrict-the-rule-to-static-energies)) lets neighbouring atoms share the capacity for a second or third bond. MA used RM-43 to set three constants, then held them fixed. On the [eight different molecules](WHITEPAPER.md#can-we-predict-the-energy-of-eight-new-molecules), **all five starts per molecule qualified**. The mean absolute percentage error was **4.59%** against a 10% limit. The largest miss was **cyanogen**, 18.745 eV against 21.729 eV, **13.73% low** against a 25% limit. With the same procedure law 27 kept only **one of eight**, allene, in three of its five starts.

The original [RM-43 failure](#how-well-do-the-binding-energies-transfer) stands. Its molecules now count as calibration for the new rule. RM-44 tests neither the time needed to form a molecule nor its lifetime in hot gas. For propyne and allene, the model gave only about one ninth of the reference energy difference.

#### Why restrict the rule to static energies?

**Law 28 is for static energies only until fixed.** [Grok NF’s P1 review](reviews/REVIEW_NF_Grok_2027-01-01e.md) found that relaxed trans-HOCO lies **160.9 kcal/mol below CO + OH**, compared with **29.6** on law 27. A correction fitted to the older attraction remained in place when the new attraction became stronger. This could hold CO and OH together for too long. NF also found artificial barriers for C, N and H approaching CO of **1.53, 1.39 and 1.84 eV** respectively. Leave reaction rates, lifetimes and mixed-gas yields off limits. Even static results apply only to the tested structures.

**[NB · arithmetic PASS](https://github.com/ChapmIndustries/simulation-theory/blob/3870a0bd73f476bd6ca9c1f85c25b81e32265f14/handoff/patches/NA-NB_2027-01-01e/0002-Land-NB-CONTRACT_BondOrderValence_v0.1-clean-room-im.patch#L1864-L1945).** The clean-room implementation of [`CONTRACT_BondOrderValence_v0.1`](https://github.com/ChapmIndustries/simulation-theory/blob/3870a0bd73f476bd6ca9c1f85c25b81e32265f14/handoff/patches/NA-NB_2027-01-01e/0002-Land-NB-CONTRACT_BondOrderValence_v0.1-clean-room-im.patch#L35-L676) agreed on all **100/100** starting frames from RM-43 and RM-44, including integer energies, momentum changes and bond lists. Use the rule for static energies only until fixed.

#### Can the barriers explain the rate errors?

**[ME / RM-46 · FAIL](../handoff/patches/MA-ME_2027-01-01d/0001-land-MA-ME-on-PR151-7f1ba65.patch).** At 1,500 K, a low barrier makes it easier to remove H from methane. ME kept law 27 fixed and followed a constrained path for each partner. The peaks for **OH, O and H** were **0.109, 20.80 and 42.17 kcal/mol**. The [reference barriers used for scoring](WHITEPAPER.md#can-the-barriers-explain-the-rate-errors) were **6.30, 14.08 and 14.82 kcal/mol**. [MG’s recollections](#what-did-mf-and-mg-review) of roughly 6.7, 14.1 and 15.0 were unverified and played no part in that calculation.

The test asked how large the [RM-41 rate errors](#who-can-take-hydrogen-from-methane) should be. For OH it predicted 7.98 times the reference rate and the measured ratio was 8.06. **The explanation passed while the rate still failed.** For O the predicted ratio was 0.105 against 0.0302, a **3.48-fold miss** against a factor-of-two limit. A single event leaves wide uncertainty. For H the zero count could rule out a large prediction but could never confirm the tiny one. The magnitude of the H prediction remains **untested**. [RM-47](#what-did-fitting-the-methane-barriers-change) tests the newer rules separately.

#### What did fitting the methane barriers change?

**[NA · RM-47 FAIL](https://github.com/ChapmIndustries/simulation-theory/blob/3870a0bd73f476bd6ca9c1f85c25b81e32265f14/handoff/patches/NA-NB_2027-01-01e/0001-Land-NA-RM-47-law-28-methane-abstraction-barriers-FA.patch#L272-L416).** On law 28 (**static energies only until fixed**), the peak along each prepared path missed by more than 3 kcal/mol. Experimental law 29 fitted all three peaks within **0.006 kcal/mol**. A collision can still end with the atoms separating unchanged.

At 1,500 K the fitted rule gave **12.84 times** the reference rate for OH. H and O fell inside the allowed factor of three but failed the temperature test. [Neither rule passed both tests for any partner](WHITEPAPER.md#what-did-fitting-the-methane-barriers-change). Keep the fit experimental. Check which approach angles lead to products and what happens to encounters that time out.

[Gemini OG](reviews/REVIEW_OG_Gemini_2027-01-02a.md) points out that the three target heights set the fit. Freeze an independent set of transition states, the configurations at the barriers between reactants and products, before testing how well the rule transfers.

#### What did the CO entry repair change?

**[OB · RM-48 PASS on static checks](../handoff/patches/OB_2027-01-02a/0001-Land-OB-law-31-CO_ENTRY-0x434D001E-fixes-law-28-HOCO.patch).** In experimental law 31, `CO_ENTRY`, the same attraction no longer contributes twice to the HOCO well. The relaxed trans form lies **29.592 kcal/mol** below CO + OH, down from 160.892 under law 28. A stress test found a second minimum in the first candidate. The delivered correction recovered the bonded form from four stretched starts.

On the tested carbon-side paths, C and N now approach CO without a barrier. H still faces **0.274 eV** against **0.141 eV** expected. The difference fits inside the ±0.2 eV tolerance. The HCO well is **0.835 eV** deep. The [eight prepared molecules](#can-we-predict-the-energy-of-eight-new-molecules) retained their structures and the three fitted methane peaks stayed unchanged. [Check other angles and new reactions](WHITEPAPER.md#what-did-the-co-entry-repair-change) before drawing conclusions about rates. Law 28 remains restricted to static energies.

#### Why keep law 31 out of mixtures?

**[Grok PF · P1](reviews/REVIEW_PF_Grok_2027-01-02b.md). Do not use law 31 in mixed boxes.** An isolated HOCO group has a correction worth about +1.9 eV. Another molecule can switch it off simply by getting close. The calculated energy drops even if no atom changes partners. In one relaxed example the group containing intact H₂ and HOCO lay **3.38 eV below** the separated molecules. Counting that arrangement as a new product would reward a defect in the rule.

The review also found acid bonds too strong. Breaking H–COOH cost 7.57 eV and breaking CH₃–COOH cost 7.34 eV, against the reviewer’s approximate 4.3 and 4.1 eV. [RM-54](#what-did-law-32-fix) tested both bonds and found a second way for intact H₂ to bind too strongly.

#### How high is the barrier for ammonia?

**[PC · RM-51 FAIL](../handoff/patches/PC_2027-01-02b/0001-Land-PC-RM-51-held-out-barrier-panel-on-laws-28-29-3.patch).** The proposed reaction would let an incoming hydrogen atom take H from ammonia and leave as H₂. Three searches found a crossing between the intended starting and ending arrangements at **41.67 kcal/mol**. The reference was **15.20**. The error of **+26.47** exceeds the entire allowance of 24 for eight reactions.

Across [eight constrained paths](WHITEPAPER.md#how-high-is-the-barrier-for-ammonia) the mean absolute error was 5.76 kcal/mol. Only five of eight reactions had a verified saddle connecting the intended starting and ending arrangements. At the constrained ammonia peak, two bonds compete for the moving H under law 28. That competition accounts for the high energy. The corrections in laws 29 and 31 contribute zero at that geometry. Repairing the HOCO contact alone gives no reason to expect this barrier to improve.

#### What did law 32 fix?

**[QC · RM-54 FAIL](../handoff/patches/QC_2027-01-02c/0001-Land-QC-law-32-VALENCE_SCREEN-experimental-RM-54-reg.patch).** A reaction barrier is the energy needed to get over the high point on a route between two arrangements of atoms. Starting at that point and following the slope downhill in both directions should lead to the intended reactants and products. That check verified only **5 of 8** requested barriers and **3 of 8** in the second set. Both sets had to be complete.

| Test of experimental `VALENCE_SCREEN` | Outcome |
| --- | --- |
| H takes a hydrogen from ammonia | The connected barrier fell from 41.67 to **14.41 kcal/mol** against 15.20. This checks a step in ammonia loss. |
| Acid bonds and eight prepared molecules | Both acid depths came within 1.5% of their reference values. Mean absolute percentage error in atomization energy was 4.59%, below 5%. |
| H or H₂ approaching HOCO | Both flat grids passed. A separate [three-dimensional search](WHITEPAPER.md#what-did-law-32-fix) found intact H₂ and HOCO **0.450 eV** below their separated energy. No new bond appeared. |

**Decision.** Keep law 32 experimental. Start the next contact tests outside the plane as well as in it. Check whether the rule keeps rewarding hydrogen transfer when both hydrogen atoms already have partners. Preserve the acid and methane comparisons.

### Project scorecard

| Area | Previous / 10 | v1.9.14 / 10 | What changed | What would test the limit |
| --- | ---: | ---: | --- | --- |
| Science | 8.5 | **9.0** | The timing control changed the detector split as predicted. The dense plasma gave the predicted decay length. | Does a [packet travelling off the diagonal](../runs/2026-12-26_walk_light6.md#following-a-wave-packet) move at the speed the grid predicts? |
| Engineering | 8.0 | **8.5** | Local EM answers matched the full box. Both EM chains replayed from fixed starting states. | How much time does [local replay](../runs/2026-12-26_coupled_local_replay.md#work-at-the-crossover) save after authenticating the data? |

These are the [project ratings from v1.9.14](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a028ccf49e578be5408ff611bb75cb4978/handoff/briefs/BRIEF_VD_Docs_ChatGPT_2026-12-25.md). We carry them forward without rescoring. [Grok SJ](../handoff/reviews/REVIEW_PR109_Grok_SJ_2026-12-25.md) reviewed PR 109. [Grok SL](../handoff/reviews/REVIEW_PR110_Grok_SL_2026-12-25.md) rated PR 110 **8/10 overall and 7/10 for tests**. [Grok later supplied the three edits that reportedly escaped detection](#what-happened-to-the-three-reported-survivors). The historical scores stand.

**Where does the push go?** In [CoupledBlock v0.3](../runs/2026-12-25_closed_system.md#energy-and-recoil), the **support** is the fixed steering apparatus and surrounding medium. Its account records a push even though it stays put. In [v0.4](../runs/2026-12-26_recoiling_walker.md#where-the-momentum-went), the **tag** is the neutral body that turns a packet and takes its recoil. A **grain** is a neutral body that takes the remaining local impulse and work. The **shadow energy** is the grid’s signed energy tally for fields and moving charges evaluated at staggered times. Its value can be negative. The [complete balance](WHITEPAPER.md#checking-recoil) includes the bodies’ motion and internal energy.

| Review | Scope and overall rating | What changed |
| --- | --- | --- |
| [Grok SO](../handoff/reviews/REVIEW_PR111_Grok_SO_2026-12-25.md) | PR 111 at `1eab575`. **WHOLE 8.5/10**. Tests caught all 18 new deliberate edits. | The later [v0.3 rule](contracts/CONTRACT_CoupledBlock_v0.3.md) accounts for energy and momentum. [SQ](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Grok_SQ_2026-12-26.md) supplied the requested bound on walk weights. |
| [Gemini SP](../handoff/reviews/REVIEW_HardwareDraft_Backreaction_Gemini_SP_2026-12-25.md) | Hardware draft, two-way walk v0.2 and mobile ions. **WHOLE 9/10**, hardware draft 8/10. | **Not ready to freeze** at review. All [three changes](#we-ab-1-can-one-qubit-show-the-switch) entered the revised draft. [CC](../runs/2026-12-26_gauge_walk_hw_REHEARSAL.md) later rehearsed the packet offline. |
| [Grok SQ](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Grok_SQ_2026-12-26.md) | PR 112 at `656009b`. **WHOLE 9/10**. Reproduced [XA-1](../runs/2026-12-25_closed_system.md), [XB-1](../runs/2026-12-25_walk_plasma.md), [XC](../runs/2026-12-25_viewer_em.md) and [XE-1](../runs/2026-12-25_backreaction_ref.md). No P0. | The weight bound appears in [v0.3](contracts/CONTRACT_CoupledBlock_v0.3.md) and below. The [XB-1 explanation](../runs/2026-12-25_walk_plasma.md#why-the-dilute-comparison-stops-here) covers the other P1. [Source pins](../runs/2026-12-26_recoiling_walker_cleanroom.md#claude-acceptance-rerun-2026-12-26-4-am-et) kept v0.4 and the v0.3 program unchanged. |
| [Gemini SR](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Gemini_SR_2026-12-26.md) | PR 112 at `fb7433d`. **WHOLE 9/10**. Checked the energy, momentum and flux identities. Rated newcomer clarity 8/10. | Defined [shadow energy and the donor limit](../runs/2026-12-25_closed_system.md#energy-and-recoil) and added a [three-tick example](../runs/2026-12-25_walk_plasma.md#why-the-dilute-comparison-stops-here). |
| [Grok SS](../handoff/reviews/REVIEW_PR113_Grok_SS_2026-12-26.md) | PR 113 at `cc75598`. **WHOLE 8/10**. Tests caught all 13 new code changes. The checker rejected three damaged chains. | **Timing P1 invalid.** The runner sends [spot-check times](../experiments/coupled_ledger_chain.py#L102-L106) and [block times](../experiments/coupled_ledger_chain.py#L149) to the diagnostic stream (`stderr`). Combining it with standard output (`stdout`) added lines absent from the [saved result](../runs/2026-12-26_coupled_ledger/stdout.txt). |
| [Gemini ST](../handoff/reviews/REVIEW_PR113_Gemini_ST_2026-12-26.md) | PR 113 at `cc75598`. **WHOLE 9/10, clarity 7/10**. Rechecked recoil, the earlier phase limit and the proposed finer rotation. | [YA-1](../runs/2026-12-26_recoiling_walker.md) and [XB-2](../runs/2026-12-26_walk_plasma2.md) open with the result. The [glossary](WHITEPAPER.md#glossary) explains signed shadow energy without editing the pinned rule. |
| [Grok SU](../handoff/reviews/REVIEW_SU_PR114_Grok_2026-12-26.md) | PR 114 at `fb12df0`. **WHOLE 9/10**. Five reruns matched. Behaviour tests detected all 15 new edits. | No P0 or P1. The [walk story](#how-a-walk-makes-its-own-electric-field-oscillate) names the slow oscillation and the angle limit. [Lesson 10](../runs/2026-12-26_explorer_lesson10.md) uses CoupledBlock. [Lesson 11](../runs/2026-12-26_explorer_lesson11.md) uses RationalPhaseWalk. |
| [Gemini SV](../handoff/reviews/REVIEW_SV_XB3_Gemini_2026-12-26.md) | XB-3 at `fb12df0`. **WHOLE 8.5/10**, physics 8, exactness 10, design 9, clarity 7. | **P0 answered** by nonuniform charge balance in [XB-4](../runs/2026-12-26_walk_plasma4.md#controls-and-exact-identities) at one density. The suggested second density remains untested there. [BC](../runs/2026-12-26_spectral_xb34.md) separated the rhythms. Its exact reversal test failed. |
| [Grok SW](../handoff/reviews/REVIEW_SW_PR115_Grok_2026-12-26.md) | PR 115 at `cf13eee`. **WHOLE 9.1/10**. Four replays matched. Tests caught 11 of 12 deliberate changes. | **P1 addressed.** The [added test](../tests/test_rphase_audit.py#L235-L253) checks published rows at heights 1–3 and the bytes for a known cell. Claude reports that it caught the remaining change to the cell index. |
| [Gemini SX](../handoff/reviews/REVIEW_SX_XB4_Gemini_2026-12-26.md) | XB-4. **WHOLE 9/10**, physics 9, exactness 10, design 9, clarity 8. Recovered all four ranges. | [XB-5](../runs/2026-12-26_walk_light5.md) answers the transverse question on one diagonal. [XB-4](../runs/2026-12-26_walk_plasma4.md) now explains its timing and controls. Predicting the finite recording’s timing range in advance and testing a doubled pulse in XB-4 remain open. |
| [Grok SY](../handoff/reviews/REVIEW_SY_PR116_Grok_2026-12-26.md) | PR 116 at `8f21374`. **WHOLE 9.2/10**, engineering **9.0/10**. Five outputs matched, including BC’s exit 1. No P0 or P1. | Confirmed the cell-index fix and checked the XB-5 cubic. [CE-1](../runs/2026-12-26_sign_symmetry.md) explains why exact reversal on the same link asked too much. |
| [Gemini SZ](../handoff/reviews/REVIEW_SZ_XB5_Gemini_2026-12-26.md) | XB-5. **WHOLE 9/10**, physics 9, exactness 10, design 9, clarity 8. Recovered the decay lengths and signed work balance. | [XB-6](../runs/2026-12-26_walk_light6.md) adds axial and oblique standing waves. An independent steady-state test with an absorbing buffer and public timing evidence remain open. |
| [Grok TA](../handoff/reviews/REVIEW_TA_PR117_Grok_2026-12-26.md) | PR 117. The packet moved from NO-GO to GO after the pinned Python 3.12 replay. Overall 7 to 8 out of 10. | The review covered the packet. [ED](../runs/2026-12-27_ED_WEAB1_comparison.md) separately examines the launch record. |
| [Gemini TB](../handoff/reviews/REVIEW_TB_XB6_Gemini_2026-12-26.md) | XB-6, 9/10 overall. Asked about symmetry and stability. | DB tested the mirrors and EA corrected the stability count. An alternative rule with all square symmetries and a speed check on each tilt remain open. |
| [Grok TE](../handoff/reviews/REVIEW_TE_XB7_Grok_2026-12-26.md) | XB-7, 9/10 overall. | Keep the failed orbit and coefficient tests visible alongside the turning result. |
| [Grok TF](../handoff/reviews/REVIEW_TF_PR119_Grok_2026-12-27.md) | Reviewed `9adeaa0`, 8.7/10 overall. Reproduced DB and the Fez counts. | Its raw instability count predates [EA’s correction](../runs/2026-12-27_walk_instability.md). |
| [Gemini TG](../handoff/reviews/RESEARCH_TG_WEAB1_Placement_Gemini_2026-12-27.md) | The one-qubit phase switch is standard interferometry. | Document how the rule leads to the counts. No new physics claim. The review’s bibliography remains unchecked. |
| [Grok TH](../handoff/reviews/REVIEW_PR120_WEAB2_Grok_TH_2026-12-27.md) | PR 120 and WE-AB-2. **WHOLE 8.5/10**. XB-8 output matched. The EA verdict agreed, but the 6,847 bytes had a different hash on Python 3.10.21. [GB](#shared-code-for-xb-6-and-ea) traced the difference to NumPy rounding. | **NO-GO for live use at review.** The packet was a draft with no live mode. The Python 3.12 requirement blocked the reviewer’s local rehearsal. These are procedural limits. |
| [Gemini TI](../handoff/reviews/REVIEW_XB8_EA_Gemini_TI_2026-12-27.md) | Document review only. **XB-8 8.5/10, EA 9/10** overall. | Two sizes with several settings changing together cannot measure a convergence rate. EA stopped before it could show whether growth levels off. |
| [Grok TJ](../handoff/reviews/REVIEW_TJ_PR121_Grok_2026-12-27.md) | PR 121. **WHOLE 8/10**. No P0. Reproduced FB’s nine cases in both gauges and the lesson checks. | P1 asks for a lower-memory runner. On about 2 GiB the parallel XB-9 run stopped. TJ reported no complete XB-9 or EA replay. |
| [Gemini TK](../handoff/reviews/REVIEW_TK_XB9_Gemini_2026-12-27.md) | XB-9. **WHOLE 7/10**. Registration physics 4/10, run-note honesty 10/10, value of the FAIL 9/10. | P0. The damping prediction was ill-posed. A signed measure in an open system need not fall. Keep the original FAIL. Test the phase steps, timing and flow around a full boundary. |
| [Grok TL](reviews/REVIEW_PR122_Grok_TL_2026-12-27.md) | PR 122 at `4ea780e`. **WHOLE 8.5/10**. No P0. Reproduced the offline rehearsal and verification, XB-8b and XB-6. | P1. The [early refusal test](#we-ab-2-can-we-keep-track-of-position) now catches the missing guard. The [reported EA difference](#running-with-less-memory) remains unconfirmed. |
| [Gemini TM](reviews/REVIEW_XB8b_XB9b_Gemini_TM_2026-12-27.md) | XB-8b and XB-9b. **WHOLE 8.8/10**. The drift identity held. Its size assumptions failed. The sign reversal explains why K cannot diagnose damping. | **P0.** Test a power law only inside a declared weak-field window or register a model for the crossover. P1. Try finer phase steps or smoother averaging. P2. Check how weighting by radius affects XB-7 frequency estimates. |
| [Grok TN](reviews/REVIEW_PR123_Grok_TN_2026-12-27.md) | PR 123 at `0d8b736`. **WHOLE 8.7/10**. No P0 or new P1. Reproduced the order-16 replay and XB-8c. | [Two gaps closed](#ic-which-total-goes-in-the-block) in the size and reserved-field checks. The earlier EA discrepancy remains unconfirmed. |
| [Gemini TO](reviews/REVIEW_XB9c_XB8c_Gemini_TO_2026-12-27.md) | XB-9c and XB-8c at `0d8b736`. **WHOLE 8.5/10**. The work failure stands. The drift forecasts preceded measurement. | P0 for a future test. Measure local work with physical fields. P1. Flag relative drift errors. P2. The timing evidence is local. |
| [Grok TP](reviews/REVIEW_PR124_Grok_TP_2026-12-28.md) | PR 124 at `dcdc5b8`. **WHOLE 8.5/10**. No P0. Tests caught eight of eight deliberate changes to the replica runner’s behaviour. | P1 addressed. The [contract](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md#bytes) now labels IC’s older convention as historical. TP upheld XB-9d INVALID. |
| [Gemini TQ](reviews/REVIEW_PR124_Gemini_TQ_2026-12-28.md) | PR 124 materials at `7ea25eb`. **WHOLE 8.5/10**. Document review only. Upheld the XB-9c diagnosis and XB-9d INVALID. | The worksheet and byte rules were clarified. For the next pulse, check each control’s reach from tick one and how switching the source spreads power across frequencies. A real network still needs independent checks. |
| [Grok TR](reviews/REVIEW_PR125_Grok_TR_2026-12-28.md) | PR 125 at `f8d3072`. **WHOLE 9/10**. Physics 9, exactness 10, engineering 8, tests 9, clarity 8, honesty 10. | No P0 or P1. The JC cost failure stands separately from detection (P2). Grok reported catching 12 deliberate changes. Claude repeated four and behavioural tests caught all four. |
| [Gemini TS](reviews/REVIEW_PR125_Gemini_TS_2026-12-28.md) | Seven PR 125 documents at `f8d3072`. **WHOLE 8/10**. XB-10 8.5, XB-9e 8.0, JC01 7.0. | Document review only. Gemini could not check the source, raw logs, hashes, test counts or Claude’s replay. The priorities below refer to this earlier work. |
| [Grok TT](reviews/REVIEW_PR126_Grok_TT_2026-12-28.md) | PR 126 at `d80a725`. **WHOLE 9/10**. Repeated XB-10b. No P0. | M03 reversed the cold kick. The targeted heat test skipped that branch. [Claude checked the wider suite](reviews/REVIEW_PR126_Grok_TT_2026-12-28.md#claude-check-of-the-m03-survivor) without the slow registration test. `test_east_plasma_boundary` caught it. P1 closed without a code change. |
| [Gemini TU](reviews/REVIEW_PR126_Gemini_TU_2026-12-28.md) | PR 126 documents. **WHOLE 9/10**. No execution or hash check. | Compare sampling at a fixed fraction of bad cells. Require access to the data before finality. Control host load for timings. Tighten future heat limits and sweep radiation frequencies. |
| [Grok TV](reviews/REVIEW_PR127_Grok_TV_2026-12-28.md) | PR 127 at [`df7f80e`](https://github.com/ChapmIndustries/simulation-theory/tree/df7f80e661592b1eb8e798a5d50daef9bdefaff4). **WHOLE 9/10**. Reproduced XB-11 FAIL. Skipped the XB-9g measurement for memory. | No P0 or P1. Four of 14 deliberate changes escaped the selected tests. [Claude’s new tests](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md#grok-tv-survivors) caught all four. The phase drift check tests the calculation. Even noise can pass it. |
| [Gemini TW](reviews/REVIEW_PR127_Gemini_TW_2026-12-28.md) | PR 127 at [`df7f80e`](https://github.com/ChapmIndustries/simulation-theory/tree/df7f80e661592b1eb8e798a5d50daef9bdefaff4). **WHOLE 8.5/10**. Read six files without running code. | P0 on solver choice and residuals. [MA](../runs/2026-12-28_stable_echo.md#n--numerical-acceptance) checked both. P1 on availability, corrupt fractions and incentives. [MC](#mc-what-if-the-data-are-missing) tested the first two locally. [NC-B](../runs/2026-12-28_watcher_incentives.md) covers incentives under a fixed attack rate. See [remaining limits](WHITEPAPER.md#what-did-the-pr-127-reviewers-check). |
| [Grok TX](reviews/REVIEW_TX_MA-MD_Grok_2026-12-28.md) | MA–MD at 852717b. **WHOLE 9/10**. Physics, exactness, tests and honesty 9. Engineering and clarity 8. | P2. Tests caught 14 changes. All 24 echo tests still passed when the square solver’s relative error ceiling rose from 10⁻¹⁰ to 10⁻⁸. [OC caught the change](../runs/2026-12-28_near_far.md#independent-checks-and-limitations) with a new rejection test. The solver stayed unchanged. |
| [Gemini TY](reviews/REVIEW_TY_XB11b_XB12_DA_Gemini_2026-12-28.md) | At 4d4dd01, XB-11b 9.5, XB-12 and availability 8.5 each. **WHOLE 9/10**. No P0. | P1. [XB-13](../runs/2026-12-28_massive_walker.md) adds stored energy. [OC](../runs/2026-12-28_near_far.md) measured finite-distance transport and [OD](../runs/2026-12-28_availability_square.md) tested local recovery. Remote access remains open. P2. The ±π/4 echoes share information. [NC-A](../runs/2026-12-28_publication.md) profiles publication. Independent timestamps remain open. |
| [Grok TZ](reviews/REVIEW_TZ_PR129_XB13_Grok_2026-12-28.md#scores) | ReactiveMD v0.1 **WHOLE 8.3** and XB-13 **WHOLE 7.8**, scored separately. No P0. | P1. The [energy band](../runs/2026-12-28_reactive_md_hydrogen.md) was empirical and the [walker’s store](../runs/2026-12-28_massive_walker.md) is a model choice. [Claude’s check](reviews/REVIEW_TZ_PR129_XB13_Grok_2026-12-28.md) confirmed that tests caught one changed impulse, but the failure counts differed. Treat the full mutation tally as unconfirmed. |
| [Gemini UA](reviews/REVIEW_UA_ReactiveMD_XB13_Gemini_2026-12-28.md#scores) | ReactiveMD v0.1 **7.5**, XB-13 **8.5**, combined **WHOLE 8.0**. | Compare like-for-like molecule counts, include attraction outside the bond window and distinguish brief encounters by lifetime. [RM-2](../runs/2026-12-28_reactive_md_rm2.md#signed-energy-budget) tests the attraction. Rounding as a cause of slow drift remains a hypothesis. [XB-15](../runs/2026-12-28_free_recoil.md) tests free recoil and finer turns under a new rule. |
| [Grok UB](reviews/REVIEW_OA-OD_UB_Grok_2026-12-28.md) | OA–OD. Overall scores out of ten were 8.2 for ReactiveMD v0.2, 8.3 for XB-14, 8.8 for the coded square and 8.0 for the independent atom program. | PA fixed the v0.1 overflow. Of 21 deliberate changes, two escaped. [Claude reproduced both](reviews/REVIEW_OA-OD_UB_Grok_2026-12-28.md#claude-verification-2026-12-29). New tests catch the lower bond threshold and the unbalanced dipole. The project gives credit for reporting failures accurately. |
| [Gemini UC](reviews/REVIEW_ReactiveMD_v0.2_UC_Gemini_2026-12-28.md) | Overall 7.0/10. The review covered v0.2, RM-2 and part of XB-14. It ended before XB-15. | UC flagged a close collision and the attraction beyond the counting distance. [PB](../runs/2026-12-28_reactive_md_rm3.md) addresses both in research. [RM-4](../runs/2026-12-29_reactive_md_rm4.md), [RM-6](../runs/2026-12-29_reactive_md_rm6.md) and [XB-16](../runs/2026-12-29_xb16_momentum_ledger.md) tested block admission, water calibration and momentum transfer separately. |
| [Grok UD](reviews/REVIEW_PA-PD_UD_Grok_2026-12-29.md) | PA guards **8.8**, PB RM-3 **8.7**, PC fast code and RM-H₂O **8.2**, PD free recoil **8.5** out of ten. No P0. | Tests caught 12 of 16 deliberate changes. P1 covers the halo margin (C12) and cell divisor (C13). P2 covers equality in the drift (B9) and halo (C10) checks. [RD](reviews/VERIFY_UD_survivors_RD_2026-12-29.md) found a legal step rejected by B9, a changed candidate set under C10 and a changed kick and root under C12. C13 preserved the specified pairs and physics. |
| [Gemini UE](reviews/REVIEW_RMH2O_RM3_XB15_UE_Gemini_2026-12-29.md) | RM-H₂O **7**, RM-3 **9**, XB-15 **9**, overall **8** out of ten. | P0 is a local bath with exact accounts at 1,200–1,500 K. P1 compares molecular and dissociated starts over longer runs. P2 uses local adaptive steps without softening the core. UE accepts XB-15’s accounting and leaves far-field behaviour open. |
| [Grok UF](reviews/REVIEW_QA-QD_UF_Grok_2026-12-29.md) | QA **8.5**, QB **8.7**, QC **7.7**, QD **8.0** out of ten. | One of 17 deliberate changes passed. [SC](../runs/2026-12-29_sc_clean_room.md) added a test for the doubled increment bound. The peak accumulated error belongs to the experiment’s checks. |
| [Gemini UG](reviews/REVIEW_RM5_RM6_RM4_XB16_UG_Gemini_2026-12-29.md) | RM-5 **6.5**, RM-6 **9.0**, RM-4 **8.5**, XB-16 **9.5**, overall **8.2**. | The short hold could hide slow reactions. [RM-9](../runs/2026-12-29_rm9.md) extended the run and tested both starts. The gap persisted. |
| [Grok UH](reviews/REVIEW_UH_RA-RD_Grok_2026-12-29.md) | RM-7 **8.5**, RM-8 **8.2**, XB-17 **8.5**, boundary tests **8.7**. | Python path only in this review. Two changes survived, at the forecast cutoff and in the bin divisor. [TD](../runs/2026-12-29_td.md) now catches both. |
| [Gemini UI](reviews/REVIEW_UI_RM7-RM8-XB17_Gemini_2026-12-29.md) | RM-7 **5**, RM-8 **8**, XB-17 **9**, overall **7**. | Separate implementation speed from scheduling, test fresh launches and check why so much HO₂ remains. A one-qubit calculation leaves entangling operations untested. |
| [Grok UJ](reviews/REVIEW_SA-SD_UJ_Grok_2026-12-29.md) | RM-9 **6**, RM-10 **6**, SC **9**, QuantumH2 v0.1 **8**. | The review counted two failed predictions against delivery. The failures remain scientific results. Native checks skipped without the GMP C++ header. [VD added tests](WHITEPAPER.md#which-errors-do-the-new-tests-catch) for the missed cases. |
| [Gemini UK](reviews/REVIEW_RM9-RM10-QH2_UK_Gemini_2026-12-29.md) | RM-9 **5**, RM-10 **5**, QuantumH2 v0.1 **7**. Overall **5**, with **9** for rigor and **4** for physical realism. | This dense gas may take longer to settle. Test the energy along a reaction path before extending the run. Keep the small electronic model’s overly strong H–H bond out of the classical fit. |
| [Grok UL](reviews/REVIEW_UL_Grok_TB-TE_2026-12-29.md) | TD **9**, TB **8**, TC **9**, overall **8.5**. | Individual test files caught 14 of 20 deliberate changes. [ZC’s targeted tests](https://drive.google.com/file/d/1Mva6XexEwmQm1BnhyUiyFucJBepVPPD9/view?usp=drivesdk) later caught the four forecast and block changes on its own base. Missing GMP headers limited the native checks. No long runs. |
| [Gemini UM](reviews/REVIEW_UM_Gemini_RM11-RM12-QH2_2026-12-29.md) | RM-11 **7.5**, RM-12 **9**, QuantumH2 v0.2 **8.5**, overall **8.3**. | Test a four-atom collision before extending the cooling runs. Keep the strict counts and also time how long partners stay together across brief interruptions. [What the follow-ups found](WHITEPAPER.md#what-did-ul-and-um-find). |
| [Grok UN](reviews/REVIEW_UN_Grok_VA-VC_2026-12-30.md) | RM-13 **8.2**, RM-14 **7.2**, QuantumHeH v0.1 **7.2**, overall **7.6/10**. | Praised local integer forces and separate rule identifiers. No native build or long runs. Of 16 deliberate changes reportedly caught, [Claude checked two](reviews/VERIFY_WA-WE_Claude_2026-12-30.md#reviews). Full test summaries were missing. |
| [Gemini UO](reviews/REVIEW_UO_Gemini_RM13-RM14-HeH_2026-12-30.md) | RM-13 **8**, RM-14 **8**, QuantumHeH v0.1 **9**, overall **8/10**. | Check where the energy peaks as H₂ stretches. Vary cooling frequency separately from gas temperature. [Four rates](WHITEPAPER.md#what-did-un-and-uo-check) supplied a cross-check. Keep helium hydride on hold. |
| [Grok UP](reviews/REVIEW_UP_Grok_WA-WC_2026-12-30.md) | WA and WC **8/10** overall. Four deliberate changes passed the selected tests without the compiled observer. | [YD](WHITEPAPER.md#what-did-up-and-uq-check) caught all four changes with Python tests of the point, overlap, precision and survival rules. |
| [Gemini UQ](reviews/REVIEW_UQ_Gemini_RM15-HeH_2026-12-30.md) | RM-15 **7**, QuantumHeH v0.2 **9**, overall **7.5/10**. | Separate capture from stabilization. Compare the product split with longer observation and reference data in range. Keep HeH⁺ on hold. |
| [Grok UR](reviews/REVIEW_XA-XD_Collection_UR_Grok_2026-12-30.md) | **WHOLE 7.0–9.0 by part.** RM-17 8.0, RM-18 and references 9.0, RM-16 7.8, hw3 8.4, XD 7.0, UP/UQ review 9.0. | Without the compiled kernel, seven changes survived. Six changed the saddle code (M2, M3, M7, M8, M10, M11) and one changed the replay radii (M18). [ZC](https://github.com/ChapmIndustries/simulation-theory/blob/e540394/handoff/briefs/BRIEF_ZC_RebaseWD_Helpers_ChatGPT_2026-12-30c.md) [reported seven of seven detected](https://drive.google.com/file/d/1Mva6XexEwmQm1BnhyUiyFucJBepVPPD9/view?usp=drivesdk) on its pre-merge base. YC supplied start digests. The force constants still need individual source notes. |
| [Gemini US](reviews/REVIEW_RM16-18_hw3_US_Gemini_2026-12-30.md) | **WHOLE 7.5/10** for RM-16 through RM-18 and hw3. | P0. Match H and O temperatures separately, allow brief bond interruptions or require escape, and compare H + HO₂ at several deadlines. P1. Test spin weighting and nearly head-on H₂ + OH encounters by energy. P2. Defer the single-qubit demonstration in favour of a design that tracks position. |
| [Grok UT](reviews/REVIEW_YA-YD_Collection_UT_Grok_2026-12-30.md) | **WHOLE 7/10** for YA, YC, YD and the hand merge at `57b2411`. No P0. | The P1 concerned short rows from combining `--rm19` and `--start-digest`. [e001045](https://github.com/ChapmIndustries/simulation-theory/commit/e001045dcb66d79f25007b0585fdd3ba4adc6f3b) already rejects the pair. Tests caught 9 of 12 deliberate changes. [M8, M9 and M11](WHITEPAPER.md#what-escaped-the-ut-tests) survived even with the native kernel. [AC](../runs/2026-12-30_ac.md#three-ut-mutations) later caught all three. |
| [Grok UV](reviews/REVIEW_ZA-ZE_Collection_UV_Grok_2026-12-30.md) | **WHOLE / 10** by part. RM-20 **8**, RM-21 **7**, RM-22 **8**, WE-AB-4 **8**, integration **8**. No P0. | Two P1 gaps concerned the OH + HO₂ force constants and distance windows, and the bath defaults. Without the compiled kernel or Qiskit, 125 tests passed and 60 skipped. Seven of 13 changes were caught. [BC](https://drive.google.com/file/d/1XR_AKCaGzjXUtf8YRlUgtHRUdjtFsPWw/view?usp=drivesdk) subsequently reported detecting all six specified edits. The original review did not supply exact patches. |
| [Gemini UW](reviews/REVIEW_RM20-22_Zeldovich_UW_Gemini_2026-12-30.md) | **WHOLE / 10** by study. RM-20 **7**, RM-21 **5**, RM-22 **7**. | P0. Test whether weak attraction and spin selection together suppress the two-OH route. P1. The argon sample is too small to rule out rare stabilization. Estimate uncertainty across starting seeds for RM-22. The nitrogen review motivates a separate electronic-state check. [RM-24](#what-brought-both-rates-into-range) and [RM-25](#did-more-contacts-make-enough-oh) tested those ideas. |
| [Grok UX](reviews/REVIEW_AA-AD_ZC_Collection_UX_Grok_2026-12-30.md) | **WHOLE about 8.5/10**. Nitrogen **8.6**, shared routines **8.6**, independent checks **8.4**. | No P0 or P1. The targeted tests caught 10 of 15 edits. [CB’s new tests](../runs/2026-12-30_cb.md#grok-ux-mutations) catch all five remaining edits. |
| [Gemini UY](reviews/REVIEW_RM-23_UY_Gemini_2026-12-30.md) | RM-23 **WHOLE 6/10**. Physics **5**, method **8**, interpretation **7**. | P0. Check electronic weights and the entrance barrier. [The two tests](#what-brought-both-rates-into-range) distinguish their effects. |
| [Grok CF](reviews/REVIEW_BA-BE_Collection_CF_Grok_2026-12-30.md) | **WHOLE / 10** for BA–BE. Law 16 **8.6**, law 17 **8.2**, BE and BC **7.8**. | [Six of twelve edits](#what-did-cf-and-cg-find) escaped the targeted tests. |
| [Gemini CG](reviews/REVIEW_RM24-25_CG_Gemini_2026-12-30.md) | **WHOLE / 10** by study. RM-24/24b **7**, RM-25 **6**. | Conditional support for RM-24b. Check product vibrations and the H + HO₂ observation time. |
| [Grok DF](reviews/REVIEW_CA-CE_Collection_DF_Grok_2026-12-31.md) | **WHOLE 8/8/9** (three scores out of ten) for RM-26, RM-27 and the law 15 erratum, reference and hardware preflight together. | No P0 or P1. [Three of five missed changes](#what-did-df-and-dg-review) still escaped the later check. |
| [Gemini DG](reviews/REVIEW_RM26-27_DG_Gemini_2026-12-31.md) | **WHOLE 6/6** (two scores out of ten) for RM-27 and the RM-26 box design respectively. | P0 on the nearly flat law 18 rates. Examine both barriers. Pool boxes to limit depletion in each. |
| [Grok EF](reviews/REVIEW_EF_Grok_2026-12-31.md) | **WHOLE 9/8/8/8** out of ten for RM-28, law 19 / RM-27b, RM-29 and RM-26b, respectively. | [Five edits escaped detection](#what-did-ef-and-eg-review). [FC](../runs/2026-12-31_fc.md) later caught all five and checked the law 19 cutoff. |
| [Gemini EG](reviews/REVIEW_EG_Gemini_2026-12-31.md) | **WHOLE 8/7/7/7** out of ten for RM-28, law 19 / RM-27b, the H + HO₂ limit and RM-26b, respectively. | Investigate the gas deficit before scaling. Track the fate of unfinished HOCO groups. |
| [Grok FF](reviews/REVIEW_FF_Grok_2026-12-31.md) | **WHOLE / 10** for EA–EE. RM-27c **7.6**, RM-26c **7.4**, single Zeldovich reference **8.0**, RM-30 **7.2**. | Detected all 13 deliberate changes. Some compiled tests were unavailable. |
| [Gemini FG](reviews/REVIEW_FG_Gemini_2026-12-31.md) | **WHOLE / 10** for RM-27c **7**, RM-26c **9** and RM-30 **8**. | Flagged the law 16 reverse failure and the unfinished HOCO sample. [Follow-up and limits](#what-did-ff-and-fg-review). |
| [Grok GF](reviews/REVIEW_FA-FE_Collection_GF_Grok_2026-12-31.md) | **WHOLE / 10** for law 21 **8.5**, RM-27d **8**, RM-32 **7**, FC tests and drafts **8**. | No P0. The selected tests caught 11 of 13 deliberate changes. [HB later proved both boundary edits equivalent](#can-another-program-follow-law-22). |
| [Gemini GG](reviews/REVIEW_RM31_RM27d_RM32_GG_Gemini_2026-12-31.md) | **WHOLE / 10** for RM-31 **8**, RM-27d **8** and RM-32 **7**. | P0 on the overheated equilibrium comparison. Retain RM-32 as a heating control. The suggested longer HOCO limit leaves the original test intact. |
| [Grok HF](reviews/REVIEW_GA-GE_Collection_HF_Grok_2026-12-31.md) | **WHOLE / 10** for law 22 **8.7**, GC law 21 replay **8.8**, RM-33 **7.8** and RM-27e **7.6**. | Two law 22 changes were caught on retest. A [different law 21 cutoff change](#what-did-hf-and-hg-review) still passed all 122 selected tests. |
| [Gemini HG](reviews/REVIEW_RM34_RM33_RM27e_HG_Gemini_2026-12-31.md) | **WHOLE / 10** for RM-34 **6.7**, RM-33 **5.2** and RM-27e **6.0**. | P0 on inferring equilibrium from zero qualifying events. Compare both starts at the same temperature and density. [Scores by criterion](WHITEPAPER.md#what-did-hf-and-hg-review). |
| [Grok IF](reviews/REVIEW_IF_Grok_ReviewCollection_2026-12-31f.md) | **WHOLE / 10** for RM-35 **9.1**, law 22 replay **9.5**, RM-36 **7.9** and RM-37 **9.2**. | Removing 3,000 K from the allowed temperatures passed the selected tests. [JA added the missing test](../tests/test_screened_oxidation.py#L136). |
| [Gemini IG](reviews/REVIEW_IG_Gemini_RM35-37_2026-12-31f.md) | **WHOLE / 10** for RM-35 **7.3**, RM-36 **6.8** and RM-37 **8.2**. | [Scope limits](#what-did-if-and-ig-review) include fixed pair counts, missing CO₂ routes and the distinction between contact and lasting capture. |
| [Grok JF](reviews/REVIEW_JF_Grok_ReviewCollection_2027-01-01a.md) | **WHOLE / 10** for RM-38 **9.0**, law 24 / RM-36b **8.0**, ChemistryEM / RM-39 **8.7** and RM-27f **7.2**. | [IA–IE review](#what-did-jf-find). Tests caught 11 of 12 deliberate changes. [KC tested the half-limit change](#what-did-jf-find). |
| [Grok KF](reviews/REVIEW_KF_Grok_ReviewCollection_2027-01-01b.md) | **WHOLE / 10** for RM-36c **7.6**, RM-38b **7.2**, RM-39b **9.1** and RM-27g **7.4**. | [JA–JE software review](#what-did-kf-and-kg-review). Ten of 13 edits detected at `54eac60`. |
| [Gemini KG](reviews/REVIEW_KG_Gemini_2027-01-01b.md) | **WHOLE / 10** for RM-36c **6.0**, RM-38b **7.5**, RM-39b **6.5** and RM-27g **6.2**. | [Physics review](#what-did-kf-and-kg-review) of supplied results. No independent rate or binding-energy verification. |
| [Grok LF](reviews/REVIEW_KA-KC_Collection_LF_Grok_2027-01-01.md) | **WHOLE / 10** for RM-36d **8.2**, RM-27h **8.6** and RM-40 **8.6**. | [Five of 16 edits escaped detection](#what-did-lf-and-lg-review). |
| [Gemini LG](reviews/REVIEW_RM36d_RM27h_RM40_LG_Gemini_2027-01-01.md) | **WHOLE / 10** for RM-36d **6.0**, RM-27h **6.6** and RM-40 **7.3**. | [Limits on interpretation](#what-did-lf-and-lg-review). The recalled values lack source verification. |
| [Grok MF](reviews/REVIEW_LA-LE_Collection_MF_Grok_2027-01-01.md) | **WHOLE / 10** for RM-36e **7**, RM-42 **8.5** and RM-43 **6**. | [Two of 13 edits escaped](#what-did-mf-and-mg-review). The forecast assumes the starting mix in an 18 Å box. |
| [Gemini MG](reviews/REVIEW_RM36e-43_MG_Gemini_2027-01-01.md) | **WHOLE / 10** for RM-36e **8.0**, RM-41 **7.7**, RM-42 **8.0** and RM-43 **7.2**. | [Physics questions](#what-did-mf-and-mg-review) from pasted material. All external numbers recalled and unverified. |

**Gemini TS on PR 125.** The review predates KA–KD. Its suggested tests leave the original scores intact.

| Priority | Recommendation | Where it stands |
| --- | --- | --- |
| P0 | Increase the detector radii **and** delay scoring until the initial disturbance has passed. | [XB-9f](../runs/2026-12-28_walk_radiate9f.md) counted a complete pulse. [XB-9g](../runs/2026-12-28_walk_radiate9g.md#matched-observation-ticks) aligned its windows by flight time at each frequency. |
| P0 | Keep JC01 separate. Sampled acceptance alone must never advance the canonical chain. Require a fraud proof with full-node fallback or a complete proof. | [LC](../runs/2026-12-28_sampled_challenge.md) added challenges and retained full replay before finality. |
| P1 | Tighten future XB-10 spectral tolerances toward 10⁻⁴ to 10⁻⁵. | [XB-11](../runs/2026-12-28_walker_magnetized_plasma.md) kept the earlier verdicts. Its own [spectrum](../runs/2026-12-28_walker_magnetized_plasma.md#s--driven-spectrum) limit was 10⁻⁶. The [echo](../runs/2026-12-28_walker_magnetized_plasma.md#o--oblique-harmonic-scattering-passed-transient-echo-failed) missed 10⁻⁵. |
| P1 | Use processor time for the cost gates on grids of at least 256 × 256. | KC scored elapsed time. [LC](../runs/2026-12-28_sampled_challenge.md#b-cpu-producer-work-and-bandwidth) scored provisional CPU ratios on sides 256, 512 and 1,024. The full check cost extra. |
| P2 | Distinguish the guided rule from a magnetic orbit. Measure tree construction separately. | XB-10 leaves the orbit open. KC reports the producer’s costs and traffic separately. |

**What was tested?** [SQ](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Grok_SQ_2026-12-26.md) reports that tests caught six changes to the closed rule and five to the viewer. Five changes to the separate reference program tripped only the check on the source file’s fingerprint. We cannot count those as tests of behaviour. SQ and SR reviewed PR 112. SS and ST reviewed PR 113. SU covers PR 114 and SV focuses on XB-3. SW reviews PR 115. SX covers XB-4. SY covers PR 116 and SZ examines XB-5. These scores apply to the work named in each review. [Grok’s second review](../handoff/reviews/REVIEW_TA_PR117_Grok_2026-12-26.md) cleared the packet after the pinned replay. The [Fez audit](../runs/2026-12-27_ED_WEAB1_comparison.md) still requires external evidence.

**How large do the numbers get?** In the quarter-turn CoupledBlock rules, a mix replaces a pair of amplitudes by their sum and difference. Adding the squared magnitudes gives twice the previous weight, as in [lesson 9](../runs/2026-12-26_explorer_lesson9.md#what-changed-the-odds). For each sign, the total after m mixes is `n0 << m`, which takes exactly `bit_length(n0) + m` bits for initial weight n0 > 0. [SQ](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Grok_SQ_2026-12-26.md) checked through 12 mixes. [Version 0.3](contracts/CONTRACT_CoupledBlock_v0.3.md) counts each sign separately. [Version 0.4](contracts/CONTRACT_CoupledBlock_v0.4.md) allows swaps only, so its mix count stays zero. This count applies to raw walk weight. The [hardware decision](#we-ab-1-can-one-qubit-show-the-switch) also depends on the packet review.

## What would change our minds?

### Phase 0. What makes two worlds identical?

For the gas, compute a short code, or **fingerprint**, from each cell. Combine codes in pairs and repeat until one remains, the **state root**. Editing a cell should change every code on its path to the root. Compare roots tick by tick to find the first disagreement.

The **ledger** records the history. Each new page includes the previous page's fingerprint. Edit an old page and the next page still points to its old contents. Keep a trusted copy of the latest fingerprint to detect a rewritten history.

### Phase 1. Where does a push survive?

Particles transfer motion between neighbouring layers of gas. We call that transfer **stress**. Broad flows that fade slowly can keep carrying motion long after a push. Estimate their share of stress and subtract it. Does the remainder (the **residual**) still track earlier motion differently in a larger box? That was **Q2**.

The pair test (finished, CONFIRM on 2026-12-21) asked a different question. If two particles meet, can traces of that encounter return and explain extra friction (**viscosity**)? The [run record](#gas-and-lessons) says the team registered the test by publishing predictions and scoring rules before measurement. Early and late totals test when the effect appears. How much of the longer-lived memory can these groups explain as the box grows?

### Phase 2. How much can a viewer skip?

Trace possible causes backwards from a cell. This **past light cone** widens with each tick. Allow one step per tick for the gas and two for [drift and the original plasma](../runs/2026-12-25_em_cone.md). The [one-way walk](../runs/2026-12-25_coupled_cone.md#why-the-two-laws-fit-in-one-cone) uses that same field region once its links and instructions are available. A two-step bound also holds for the prepared [two-way walk](contracts/CONTRACT_CoupledBlock_v0.2.md) and [mobile ions](contracts/CONTRACT_LatticeEM_v0.5.md). [ZC-1](../runs/2026-12-26_coupled_local_replay.md#work-at-the-crossover) counted local work for the two-way chains. The cost for mobile ions remains open. The separate [magnetized fluid](contracts/CONTRACT_LatticeEM_v0.4.md#3-crossings-circuits-and-locality) can need four steps. A timing **crossover** occurs when one method overtakes the other. Count the cells read, the updates made and the time spent separately.

On a mostly empty (**sparse**) grid, updating just the affected branches of the fingerprint tree was [3.64 times as fast](../runs/2026-12-19_incremental_root.md) as rebuilding it. On a busy (**dense**) grid, rebuilding won. Finding the changes is a separate cost. Should we scan the grid, mark changed cells as we go, or record their positions? The timing tests below favour scanning.

### Phase 3. Who did the work?

Workers submit fingerprints before learning which cells face inspection. But a worker can copy two others and calculate only where they disagree. It can then earn credit for a full check while doing little independent work.

**Settlement** tracks deposits, rewards and fines in play credits with no cash value. In the [local test](../runs/2026-12-13_pos_settle.md), workers put up a 20,000-credit refundable deposit (a **bond**). For each tick’s finalised region the worker paid a 3,200-credit **serving fee** to the source that supplied the starting grid data. A worker that missed its fingerprint deadline lost 3,200 credits from its deposit and kept the rest. The [auditors received that fine](../src/simtheory/pos_settle.py). The source received no fee for that tick.

### Phase 4. Can waves carry energy correctly?

In the [v0.1 draft](contracts/CONTRACT_LatticeEM_v0.1.md), a cell holds counts of positive and negative charges. Electric fields live on links between cells and magnetic fields pass through the squares they surround. The same local current changes the electric field and moves charge. That keeps the net outward field minus the charge (the **Gauss residual**) unchanged.

The [first measurements](../runs/2026-12-25_lattice_em_first.md) distinguish the reach of an update from the speed of a wave. A change can reach up to 2 cells in one tick through successive neighbour updates. Long waves travel at 1/2 cell per tick. At the same wavelength the speed depends on direction (**anisotropy**). The eight measured frequencies agree with the grid formula to better than 4e-6 in relative error. Evaluating that formula at equal wave number gives diagonal/axis speed ratios from 1.0002 at 0.1 to 1.0517 at 1.5.

[RM-49](#how-will-the-ledger-handle-light-in-three-dimensions) extends the drift test to a volume. The electric balance still holds at each node. Magnetic flux can fail to balance when neighbouring faces round their changes independently in v0.1. [Shared-edge rounding in v0.2](#which-field-should-a-new-run-use) preserves the starting magnetic balance.

Why did the first pair of charged sheets stop? The drift rule has no momentum. We can recover the field’s work as heat from consecutive states. In v0.2 the electrons form a fluid with momentum, so they can keep moving when the electric field falls to zero. The [white paper](WHITEPAPER.md#contract-3-lattice-electromagnetism) works through the energy totals. The [slab test](#fields-and-the-quantum-walk) measures an oscillation along the electric field. The [light test](contracts/CONTRACT_LatticeEM_v0.3.md) uses a uniform ring instead. A wave moving along the ring shakes the electrons sideways. Increasing the density raises the lowest frequency that can travel. In [v0.4](../runs/2026-12-25_magnetized_plasma.md), a magnetic field can turn the flow. Can the rule tell clockwise motion from anticlockwise motion when both have the same energy? In a separate test we let both signs of charge move. How much does the oscillation slow when the positive charges get heavier?

### Phase 5. Can a supplier choose our future?

Like waves, paths can reinforce or cancel each other. This **interference** can distinguish two machines that spread particles equally well.

A **hardware block** records measurements from a quantum computer. Publish the experiment plan (the **schedule**) before a specified public random draw (the **pulse**). Choosing the schedule afterwards could steer the result.

The pulse, current state and step number determine the next state. Wait for a delayed pulse. A permanent gap or conflicting pulse quarantines the registration, blocking further use. Measurements determine whether a block earns a verified label. Hiding poor results could make published successes look more representative of the device than they are. Hiding them leaves the next state unchanged.

### Phase 6. Can a newcomer predict what a cell can affect?

Try the [opening exercise](#can-you-check-a-world-without-running-all-of-it). Write your prediction before testing it. Where did you hesitate? We want to see both the first answer and the time it takes to start the demo unaided.

## Four weeks

December dates are in 2026, January dates in 2027. Both tables are sorted by **target date**. An early result keeps its target. Unscheduled observations use the date of the report. Cite the **ID** in reports and [responses to missed checks](#if-a-check-misses), even if the date changes. A finished row means the work has a record. Read the verdict and any open review questions alongside it.

The builder produces the work. Codes CC-v1 through CH-v1 name gas tests. The Dec 26 assignments CC, CD and CE refer to the hardware packet, documents and sign test respectively. A reviewer may sign only for work they did not write. Record who drafted the protocol, who implemented it and who checked each part. New dates and assignments are planning targets until a linked record confirms them. An outside reviewer must be named in the report before signing. Chris controls access, merges and spending. Spending needs his explicit approval. Claude checks deadlines every six hours and records misses.

A **pilot** is a small trial. **PASS** requires all listed checks. **FAIL** means a required check missed. **INCONCLUSIVE** means the evidence cannot decide. Each registered test governs its own outcomes, including missing evidence. A freeze fixes the plan before execution. A **standard error** estimates uncertainty from sampling. See the [evidence record](ROADMAP_EVIDENCE.md), [scoring rules](#appendix-exact-scoring-rules) and [phase results](#exit-tests). Italicised, dated filenames identify planned records in [runs](../runs/). The EM and walk studies below identify **local registrations** where the authors report writing and hashing a plan before its run. This includes VA, VB-1 and its later sparse supplement, VC, VE, WA-1, WB, XA-1, XB-1, XC, XE-1, [YA-1](../runs/2026-12-26_recoiling_walker.md#provenance), [XB-2](../runs/2026-12-26_walk_plasma2.md#reproduction-and-provenance), [YC-1](../runs/2026-12-26_coupled_ledger.md#predictions-and-measurements) and [YE-1](../runs/2026-12-26_explorer_lesson9.md#reproduction-and-provenance). The same limitation applies to [XB-3](../runs/2026-12-26_walk_plasma3_REGISTRATION.md), [ZB-1](../runs/2026-12-26_recoiling_walker_cleanroom_REGISTRATION.md), [ZC-1](../runs/2026-12-26_coupled_local_replay_REGISTRATION.md) and [ZE-1](../runs/2026-12-26_explorer_lesson10_REGISTRATION.md). The [wave](../runs/2026-12-26_walk_plasma4_REGISTRATION.md), [independent replay](../runs/2026-12-26_rational_phase_walk_cleanroom_REGISTRATION.md), [chain](../runs/2026-12-26_rphase_ledger_REGISTRATION.md) and [lesson](../runs/2026-12-26_explorer_lesson11_REGISTRATION.md) plans in PR 115 also have local timing records. The same applies to the PR 116 plans for [XB-5](../runs/2026-12-26_walk_light5_REGISTRATION.md), [BB](../runs/2026-12-26_walk_waves_cleanroom_REGISTRATION.md), [BC](../runs/2026-12-26_spectral_xb34_REGISTRATION.md) and [BE-1](../runs/2026-12-26_explorer_lesson12_REGISTRATION.md). PR 117 adds local plans for [XB-6](../runs/2026-12-26_walk_light6_REGISTRATION.md), [CB](../runs/2026-12-26_walk_light_cleanroom_REGISTRATION.md), [CC](../runs/2026-12-26_gauge_walk_hw_REGISTRATION.md), [CE-1](../runs/2026-12-26_sign_symmetry_REGISTRATION.md) and [CE-2](../runs/2026-12-26_explorer_lesson13_REGISTRATION.md). The hash identifies the text but supplies no external timestamp. We reserve **registered** without qualification for a repository record that predates collection.

[DB](../runs/2026-12-26_walk_light_chiral_REGISTRATION.md), [XB-7](../runs/2026-12-26_walk_landau7_REGISTRATION.md) and [XB-8](../runs/2026-12-27_walk_crossed8_REGISTRATION.md) also report local freezes. The [four EA targets](../runs/2026-12-27_xb6_linear_instability_map_REGISTRATION.md) were already in Git at `9adeaa0`. The [detailed EA plan](../runs/2026-12-27_walk_instability_REGISTRATION.md) records a local freeze. The [Fez plan](../runs/2026-12-26_gauge_walk_hw_REGISTRATION.md) precedes the reported job. Reviewing the plan and verifying who ran it require different records.

[XB-9](../runs/2026-12-27_walk_radiate9_REGISTRATION.md), [FB](../runs/2026-12-27_FB_cleanroom_REGISTRATION.md), [FD](../runs/2026-12-27_explorer_fd_REGISTRATION.md) and [FE](../runs/2026-12-27_FE_REGISTRATION.md) report local ordering without an outside timestamp. FE planned the [paired shot check](../runs/2026-12-27_FE_BARRIER_CHECK.md) after seeing the code difference and before drawing the second builder’s samples.

[XB-8b](../runs/2026-12-27_walk_crossed8b_REGISTRATION.md) and [XB-9b](../runs/2026-12-27_walk_radiate9b_REGISTRATION.md) also used local registrations. XB-9b predicted a new starting state and two controls. The [analysis of the old tracks](../runs/2026-12-27_XB9_DIAGNOSIS.md) came after the fact. [GB](../runs/2026-12-27_xb6_helper_move_REGISTRATION.md) tested software against known outputs. [WE-AB-2](../runs/2026-12-27_WE-AB-2_REGISTRATION.md) fixes the hardware test in advance.

The [worker comparison](../runs/2026-12-27_lowmem_landau7_move_REGISTRATION.md), [radiation test](../runs/2026-12-27_walk_radiate9c_REGISTRATION.md), [drift forecasts](../runs/2026-12-27_walk_crossed8c_REGISTRATION.md) and [ledger replay](../runs/2026-12-27_radiate_ledger_REGISTRATION.md) also have local plans without independent timestamps. The diagnosis of XB-8b uses old data. The breakdown of the missed work limit in XB-9c came after scoring.

[IA](../runs/2026-12-27_ia_xb9b_weab2_REGISTRATION.md) checks software against known answers. [IB’s diagnosis](../runs/2026-12-27_XB9C_DIAGNOSIS.md) is retrospective. Its [pulse plan](../runs/2026-12-27_walk_radiate9d_REGISTRATION.md) covered one new attempt. [IC](../runs/2026-12-27_radiate_ledger_cleanroom_REGISTRATION.md) froze its reference before inspecting the ledger. Its [second comparison](../runs/2026-12-27_radiate_ledger_cleanroom_DIAGNOSTIC.md) came after inspection but before running the histories. [ID](../runs/2026-12-27_replica_runner_REGISTRATION.md) fixed the replay and recovery checks in advance. These records establish local order only.

The midnight collection adds local plans for [JA](../runs/2026-12-27_walk_radiate9e_REGISTRATION.md), [JB](../runs/2026-12-27_radiate_ledger_cleanroom2_REGISTRATION.md), [JC](../runs/2026-12-27_em_spot_REGISTRATION.md) and [JD](../runs/2026-12-27_walk_slab_REGISTRATION.md). The [separate CPU control](../runs/2026-12-27_em_spot_control_REGISTRATION.md) followed JC’s two cost misses. It leaves both in the record. [Claude’s reruns](https://github.com/ChapmIndustries/simulation-theory/blob/dea7bcf36c66acb94cf5f7c7feb15e74907b630e/handoff/briefs/BRIEF_KE_Docs_ChatGPT_2026-12-28a.md) check reproducibility without adding observations.

The 4 AM collection adds the local plans for [KA](../runs/2026-12-28_grover_slab_REGISTRATION.md), [KB](../runs/2026-12-28_walk_radiate9f_REGISTRATION.md), [KC](../runs/2026-12-28_spot_crossover_REGISTRATION.md) and [KD](../runs/2026-12-28_walk_slab_cleanroom_REGISTRATION.md). The hashes identify what each team says it fixed before testing. They provide no independent timestamp.

The [8 AM collection](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md) adds local plans for [LA](../runs/2026-12-28_walker_magnetized_plasma_REGISTRATION.md), [LB](../runs/2026-12-28_grover_slab_cleanroom_REGISTRATION.md), [LC](../runs/2026-12-28_sampled_challenge_REGISTRATION.md) and [LD](../runs/2026-12-28_walk_radiate9g_REGISTRATION.md). Claude’s replays check the results. They cannot date the original forecasts. The [LB reference](../runs/2026-12-28_grover_slab_cleanroom.md#evidence-and-coverage) was frozen separately before comparison.

The [noon collection](https://github.com/ChapmIndustries/simulation-theory/tree/852717b4d4b0bf05739ad3aeabf5baddc81f8b31) adds four local plans and a separate [MB reference](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md#reproduction). [Claude verified the delivered hashes](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md?plain=1#L3-L4). The [replay guide](WHITEPAPER.md#checking-the-noon-collection) distinguishes matching decisions, matching bytes and measurements Claude did not repeat.

The [afternoon records](https://github.com/ChapmIndustries/simulation-theory/tree/35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a) include [NA](../runs/2026-12-28_massive_walker_REGISTRATION.md), [NB](../runs/2026-12-28_nb_recoil_REGISTRATION.md), [NC-A](../runs/2026-12-28_publication_REGISTRATION.md) and [NC-B](../runs/2026-12-28_watcher_incentives_REGISTRATION.md). These are local commitments. [NB’s reference](../runs/2026-12-28_nb_recoil.md#scope-of-independence) has a separate digest. The [chemistry plan](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md) distinguishes the original registration, an amendment after launch and a follow-up registered after the first result.

The [evening collection](https://github.com/ChapmIndustries/simulation-theory/tree/3ebfda1ffbbb368444404d12f92e9cf671355626) adds [RM-2](../runs/2026-12-28_reactive_md_rm2_REGISTRATION.md), [the independent chemistry plan](https://github.com/ChapmIndustries/simulation-theory/blob/3ebfda1ffbbb368444404d12f92e9cf671355626/handoff/raw/2026-12-28e/OB-handoff_ChatGPT_2026-12-28e.txt#L7-L56), [XB-14](../runs/2026-12-28_near_far_REGISTRATION.md) and [the square](../runs/2026-12-28_availability_square_REGISTRATION.md). The [collision replay](../runs/2026-12-28_rm2_collision_plan.md) followed the energy failure. The [replay guide](WHITEPAPER.md#checking-the-december-28-evening-results) distinguishes these local records from independent timestamps.

The [PA–PE collection](https://github.com/ChapmIndustries/simulation-theory/tree/5c8f0ea85220430b4f74cada02fbdcf71232685d) adds [PA’s repeat on known cases](../runs/2026-12-28_reactive_md_pa_REGISTRATION.md), [RM-3](../runs/2026-12-28_reactive_md_rm3_REGISTRATION.md), [RM-H₂O](../runs/2026-12-28_rm_h2o_REGISTRATION.md) with a [separate numerical forecast](../runs/2026-12-28_rm_h2o_forecast.json), and [XB-15](../runs/2026-12-28_free_recoil_REGISTRATION.md). All four have local timing records. The [white paper](WHITEPAPER.md#checking-the-pa-to-pd-results) lists the digests. [Claude’s PA–PD check](reviews/VERIFY_PA-PD_Claude_2026-12-29.md) matched all 37 handoff file hashes across PA–PE. He checked the guards and prior suites but did not repeat PA’s 96-trajectory comparison. He reproduced **RM-3 PASS**, **RM-H₂O FAIL** with all three hashes, and **XB-15 PASS** with all eight transcripts. The [OA–OD verification](reviews/VERIFY_OA-OD_Claude_2026-12-28.md) and [UB test repairs](reviews/REVIEW_OA-OD_UB_Grok_2026-12-28.md#claude-verification-2026-12-29) concern earlier work.

The [December 29 collection](https://github.com/ChapmIndustries/simulation-theory/tree/d17d6736d990cbc0e51366a867e35a068f46c80a) includes the local plans for [RM-4](../runs/2026-12-29_reactive_md_rm4_REGISTRATION.md), [RM-5](../runs/2026-12-29_rm5_REGISTRATION.md) with its [numerical forecast](../runs/2026-12-29_rm5_forecast.json), [RM-6](../runs/2026-12-29_reactive_md_rm6_REGISTRATION.md) and [XB-16](../runs/2026-12-29_xb16_momentum_ledger_REGISTRATION.md). Their [five hashes](WHITEPAPER.md#checking-the-qa-to-qd-results) identify the inputs. The timing records are local. [Claude’s rerun](reviews/VERIFY_QA-QD_Claude_2026-12-29.md) confirmed the four decisions, including both misses.

The [next two collections](https://github.com/ChapmIndustries/simulation-theory/tree/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db) include [seven local plans and two forecasts](WHITEPAPER.md#checking-the-december-29-follow-ups). [Claude](reviews/VERIFY_RA-RD_Claude_2026-12-29.md) reproduced RM-7, RM-8 and XB-17. The earlier RC comparison of HeatBath v0.1 and ReactiveMD v0.4 was reported in chat only and was absent from that collection. [SC](../runs/2026-12-29_sc_clean_room.md) checked different rules, HeatBath v0.2 and ReactiveMD v0.6.

[TB–TD](https://github.com/ChapmIndustries/simulation-theory/tree/f3c79cc3bb82a885d0c19ab7f689236678cfc7e2) recorded the cooling tests, two-qubit hydrogen benchmark and software replay. [VA–VD](https://github.com/ChapmIndustries/simulation-theory/tree/aa725ef34d509fe607f9554555cfdb56356916d7) added the [RM-11 port](#rm-11-source), the transfer test, the HO₂ tracker, the helium hydride study and regression tests. [Claude’s earlier verification](reviews/VERIFY_TA-TE_Claude_2026-12-29.md) reproduced the staged cooling runs, the original transfer scan and the hydrogen forecast. The [plan hashes](WHITEPAPER.md#checking-the-chemistry-follow-ups) identify the local records. They cannot establish when a run began.

[WA and WC](https://github.com/ChapmIndustries/simulation-theory/tree/0cdfbb2adf578732ce10f5bca0122b088dcb7d5a) added two [locally hashed plans](WHITEPAPER.md#checking-the-chemistry-follow-ups). [Claude](reviews/VERIFY_WA-WE_Claude_2026-12-30.md) reproduced both collision tables with zero row differences, checked the helium hydride software and verified the previous document pair. WB and WD were outside that earlier collection.

[The next collection](https://github.com/ChapmIndustries/simulation-theory/tree/4fb88418eb35f95c3ad24e1b964102db3a013d3e) includes WB and the December 30 collision, bath, independent replay and gauge-walk studies. The [plan hashes](WHITEPAPER.md#checking-the-chemistry-follow-ups) identify the local versions. They do not independently date them.

[The collection at 57b2411](https://github.com/ChapmIndustries/simulation-theory/tree/57b241126e53f1f7e0f75f55c16b1c4213eb9d1b) added YA, YC, YD and the UR and US reviews.

[The collection at d04067e](https://github.com/ChapmIndustries/simulation-theory/tree/d04067ec5874ba95161eaaa8f4c809d154cbdb26) integrates ZA, ZB, ZD, ZE and the ZF documents. [Claude’s verification](reviews/VERIFY_ZA-ZE_Claude_2026-12-30.md) reproduced RM-21 and the offline walk. It checked legacy bath draws without repeating the full RM-22 campaign. [The plans and their hashes](WHITEPAPER.md#checking-the-chemistry-follow-ups) identify the tests.

[The collection at 2d8db97](https://github.com/ChapmIndustries/simulation-theory/tree/2d8db97c21977fe142944b277604b79fa93eea67) brings together AA–AD, ZC and the UV and UW reviews. [Claude](reviews/VERIFY_AA-AD_ZC_Claude_2026-12-30.md) reproduced the RM-23 failure and the AC comparison byte for byte. The AA rerun covered the checks that work without Qiskit. [The local plans](WHITEPAPER.md#checking-the-chemistry-follow-ups) identify the records without independently dating them.

[The collection at f429d0f](https://github.com/ChapmIndustries/simulation-theory/commit/f429d0f95e4fa380fa213f0b8a350442af391db9) adds BA–BE and the UX and UY reviews. Claude moved the [shared nitrogen routines](../src/simtheory/zeldovich_core.py) and reproduced the BA results. The [white paper](WHITEPAPER.md#checking-the-chemistry-follow-ups) links each local registration to its evidence.

[The CA–CE collection at 8ca7460](https://github.com/ChapmIndustries/simulation-theory/commit/8ca7460f88b832d4475a3c7854bc6b3858e4d163) adds the hot-air and carbon experiments, the law 15 erratum and replay, the Fez calibration review and the CF and CG reports. CD supplied [Roadmap v1.9.45](https://github.com/ChapmIndustries/simulation-theory/blob/8ca7460f88b832d4475a3c7854bc6b3858e4d163/docs/ROADMAP.md) and [white paper v1.0.59](https://github.com/ChapmIndustries/simulation-theory/blob/8ca7460f88b832d4475a3c7854bc6b3858e4d163/docs/WHITEPAPER.md). The [registration table](WHITEPAPER.md#checking-the-chemistry-follow-ups) links the four new plans to their records.

[DA–DE at 3a3a03f](https://github.com/ChapmIndustries/simulation-theory/commit/3a3a03ff401ea96b0a589a39f0175fd1cf5bcf87) adds four chemistry studies and the DF and DG reviews. DE supplied [Roadmap v1.9.46](https://github.com/ChapmIndustries/simulation-theory/blob/3a3a03ff401ea96b0a589a39f0175fd1cf5bcf87/docs/ROADMAP.md) and [white paper v1.0.60](https://github.com/ChapmIndustries/simulation-theory/blob/3a3a03ff401ea96b0a589a39f0175fd1cf5bcf87/docs/WHITEPAPER.md). The [six local plans](WHITEPAPER.md#checking-the-chemistry-follow-ups) include two separate carbon diagnostics. [Claude](reviews/VERIFY_DA-DD_Claude_2026-12-31.md) verified all 58 delivered files and reproduced all three RM-28 tables byte for byte. The other three studies had software checks without a new campaign in that review.

[EA–EE at 5d05fd0](https://github.com/ChapmIndustries/simulation-theory/commit/5d05fd0e60a4b13bc29466ef2ddae3d65ec04fec) adds three chemistry studies, the single live law 15 reference and the EF and EG reviews. ED supplied [Roadmap v1.9.47](https://github.com/ChapmIndustries/simulation-theory/blob/5d05fd0e60a4b13bc29466ef2ddae3d65ec04fec/docs/ROADMAP.md) and [white paper v1.0.61](https://github.com/ChapmIndustries/simulation-theory/blob/5d05fd0e60a4b13bc29466ef2ddae3d65ec04fec/docs/WHITEPAPER.md). The [plan table](WHITEPAPER.md#checking-the-chemistry-follow-ups) separates the path diagnosis from the law 20 campaign and EC’s replay rules.

[FA–FE at 0ab0d45](https://github.com/ChapmIndustries/simulation-theory/commit/0ab0d45339e46bd02bf667bee81b1cb6ed9f0f5c) adds the law 20 continuation, the first reversible nitrogen barrier tested in both directions, the H + HO₂ and software checks, the hot-air heating control and the FF and FG reviews. FD supplied [Roadmap v1.9.48](https://github.com/ChapmIndustries/simulation-theory/blob/0ab0d45339e46bd02bf667bee81b1cb6ed9f0f5c/docs/ROADMAP.md) and [white paper v1.0.62](https://github.com/ChapmIndustries/simulation-theory/blob/0ab0d45339e46bd02bf667bee81b1cb6ed9f0f5c/docs/WHITEPAPER.md). The [four local plans](WHITEPAPER.md#checking-the-chemistry-follow-ups) have no independent timestamps.

[GA–GE at ee0b5fa](https://github.com/ChapmIndustries/simulation-theory/commit/ee0b5fa95f5b8e8b7d1e8f92cdcea9592817777c) adds the law 21 gas test and independent replay, the law 22 collision test, fresh HOCO measurements and the GF and GG reviews. GD supplied [Roadmap v1.9.49](https://github.com/ChapmIndustries/simulation-theory/blob/ee0b5fa95f5b8e8b7d1e8f92cdcea9592817777c/docs/ROADMAP.md) and [white paper v1.0.63](https://github.com/ChapmIndustries/simulation-theory/blob/ee0b5fa95f5b8e8b7d1e8f92cdcea9592817777c/docs/WHITEPAPER.md). The [plan table](WHITEPAPER.md#checking-the-chemistry-follow-ups) distinguishes the four studies from their supplements and the unrun follow-up.

[HA–HE at 0f5706e](https://github.com/ChapmIndustries/simulation-theory/commit/0f5706e345814574d52908c474a83f7cb6426ad9) adds the hot NO cell, independent law 22 replay, mixed gas and ion–field tests, plus HF and HG on the previous collection. HD supplied [Roadmap v1.9.50](https://github.com/ChapmIndustries/simulation-theory/blob/0f5706e345814574d52908c474a83f7cb6426ad9/docs/ROADMAP.md) and [white paper v1.0.64](https://github.com/ChapmIndustries/simulation-theory/blob/0f5706e345814574d52908c474a83f7cb6426ad9/docs/WHITEPAPER.md). The [local plans](WHITEPAPER.md#checking-the-chemistry-follow-ups) distinguish the primary tests from the supplementary contact replay and later diagnostics.

[IA–IE at 0a7734f](https://github.com/ChapmIndustries/simulation-theory/tree/0a7734f6d54ee410efebf9ba95252d33e87d07e8) adds the cooler NO cells, the mixed-gas comparison, the ChemistryEM contract and replay, a capture test and the HOCO decay test. ID supplied [Roadmap v1.9.51](https://github.com/ChapmIndustries/simulation-theory/blob/0a7734f6d54ee410efebf9ba95252d33e87d07e8/docs/ROADMAP.md) and [white paper v1.0.65](https://github.com/ChapmIndustries/simulation-theory/blob/0a7734f6d54ee410efebf9ba95252d33e87d07e8/docs/WHITEPAPER.md). The [local plans](WHITEPAPER.md#checking-the-chemistry-follow-ups) record what each team decided before measuring.

[The collection at 54eac60](https://github.com/ChapmIndustries/simulation-theory/tree/54eac608dc459ea2cb0159e0a891976639159e23) supplied the four [run records](WHITEPAPER.md#checking-the-chemistry-follow-ups) and the [JF review of IA–IE](reviews/REVIEW_JF_Grok_ReviewCollection_2027-01-01a.md). JD’s [Roadmap v1.9.52](#changes-since-v1951) and [white paper v1.0.66](WHITEPAPER.md#changes-in-v1066) provide the preceding text. The [valence demonstration](https://github.com/ChapmIndustries/simulation-theory/blob/769fa898d611b0726d5f98d76c1bc491acd23515/runs/2027-01-01_nature_chamber.md) comes from a separate branch.

[KA–KE at 2f767ae](https://github.com/ChapmIndustries/simulation-theory/tree/2f767ae5e748753e37160d61c29568ce02d87796) add [three studies and their plans](WHITEPAPER.md#checking-the-chemistry-follow-ups), the [law 27 handoff](../handoff/patches/KE_valence_clean_room_2027-01-01b/2027-01-01_valence_clean_room.md) and the [KF and KG reviews](#what-did-kf-and-kg-review). KD supplied [Roadmap v1.9.53](#changes-since-v1952) and [white paper v1.0.67](WHITEPAPER.md#changes-in-v1067).

[LA–LE at b6c2c1d](https://github.com/ChapmIndustries/simulation-theory/tree/b6c2c1d1e981c4331a8be31c08900f1e3fe8b06c) include the [mixed-gas](../runs/2027-01-01_rm36e.md) and [capture](../runs/2027-01-01_rm42.md) results. The [methane](../handoff/patches/LB_2027-01-01c/runs_2027-01-01_rm41.md.txt) and [atomization](../handoff/patches/LE_2027-01-01c/runs_2027-01-01_rm43.md.txt) files preserve work on [PR 151](https://github.com/ChapmIndustries/simulation-theory/tree/9e7c857ac8bab99380da72699d18327afbd90c72) as text. The [plan hashes](WHITEPAPER.md#checking-the-chemistry-follow-ups) identify each test. LD supplied [Roadmap v1.9.54](#changes-since-v1953) and [white paper v1.0.68](WHITEPAPER.md#changes-in-v1068).

[MA–ME at 8016899](https://github.com/ChapmIndustries/simulation-theory/tree/80168999593e0d7bd382f6ab97765fea651fa8fe) include the [NO histories](../runs/2027-01-01_rm36f.md), [late capture test](../runs/2027-01-01_rm45.md) and [patch for PR 151](../handoff/patches/MA-ME_2027-01-01d/0001-land-MA-ME-on-PR151-7f1ba65.patch). See the [branch guide](#which-chemistry-rule-was-used) and [registration hashes](WHITEPAPER.md#checking-the-chemistry-follow-ups).

[The records at 3870a0b](https://github.com/ChapmIndustries/simulation-theory/tree/3870a0bd73f476bd6ca9c1f85c25b81e32265f14) include [the planar follow-up](../runs/2027-01-01_rm45b.md), [two patches for PR 151](https://github.com/ChapmIndustries/simulation-theory/tree/3870a0bd73f476bd6ca9c1f85c25b81e32265f14/handoff/patches/NA-NB_2027-01-01e) and [outside reviews](#what-did-nf-and-ng-review).

At `51818d7` the [branch guide](#which-chemistry-rule-was-used) separates the live nitrogen and electromagnetic results from the PR 151 chemistry patches.

### Finished results

| Target | ID | Builder | Review | Result and record |
| --- | --- | --- | --- | --- |
| Dec 20 | Q2-PLAN | ChatGPT | Grok | **Registered.** The [gas memory plan](../runs/2026-12-20_fhp_residual_stress_REGISTRATION.md) fixed inputs, controls, commands and scoring at `2b0f872`. The [run record](../runs/2026-12-20_fhp_residual_stress.md) records FREEZE AS IS and subsequent execution at `49d1394`. |
| Dec 20 | Q4-PLAN | ChatGPT | Grok | **Registered.** The [collision plan](../runs/2026-12-20_tiebit_correlation_map_REGISTRATION.md) fixed the copied-bit control and the simultaneous limits at `2b0f872`. The [run record](../runs/2026-12-20_tiebit_correlation_map.md) records FREEZE AS IS and execution at `49d1394`. |
| Dec 20 | Q2-BUDGET | Claude | Gemini | **One-hour design infeasible.** The [design pilot](../runs/2026-12-20_q2_followup_pilot.md) required positive sample counts and projected noise at most 6.27 × 10⁻⁷. The selected design gave 8.18 × 10⁻⁷. It used no main samples. |
| Dec 20 | Q2-FOLLOW | Claude | Grok | **INCONCLUSIVE.** The [two-hour study](../runs/2026-12-20_q2_followup_main.md) under the [revised plan](../runs/2026-12-20_q2_followup_REGISTRATION.md) found a difference of −0.74 standard errors. It needed more than 3 in either direction or an interval entirely within the negligible-effect band. Neither held. [Stop here](ROADMAP_EVIDENCE.md#q2-follow-up). |
| Dec 20 | INDEX | ChatGPT | Grok | **Sparse positions. Correctness PASS, speed FAIL.** The [index run](../runs/2026-12-20_sparse_root.md) stayed within the 5% dense limit but lost 11 of 12 sparse pairs. Its median paired speed ratio was 0.964, about 3.6% below one, outside the predicted 1.01–1.15. |
| Dec 21 | CC-CALC | ChatGPT | Grok | **Review A. FREEZE WITH EDITS.** Grok's independent calculation matched exactly. The [freeze record](../runs/2026-12-20_excess_viscosity_REGISTRATION.md) records three rewrites and [five planted faults with clean controls](../tests/test_fhp_excess_viscosity_grok.py). The [test report](../runs/2026-12-21_excess_viscosity.md) records 10 passes. [Original brief](../handoff/briefs/BRIEF_ExcessViscosity_RegistrationReview_Grok_2026-12-20f.md). |
| Dec 21 | CC-TEXT | ChatGPT | Gemini | **Review B. FREEZE WITH EDITS.** Eight rewrites proposed, applied where consistent with the code. Compare the [draft](../runs/2026-12-20_excess_viscosity_REGISTRATION_DRAFT.md) with the [decision and final text](../runs/2026-12-20_excess_viscosity_REGISTRATION.md). The edits specify absolute margins, equal weights and diagnostic intervals after a failed lag check. Literature claims without verification remain open. [Original brief](../handoff/briefs/BRIEF_ExcessViscosity_ReadAndLiterature_Gemini_2026-12-20f.md). |
| Dec 21 | CC-v1 | Claude | Grok | **Pair test CONFIRM.** In [one run](../runs/2026-12-21_excess_viscosity.md) of 19 minutes on 4 cores, excess over the **Boltzmann prediction** (friction with independent incoming particles) was 0.0205 at 16 ticks and 0.0338 at 64. Predictions were 0.0201 and 0.0327. Both intervals fit. See the [independent calculation](../handoff/briefs/REVIEW_CCv1Result_Grok_2026-12-21.md) and [timing correction](#gas-and-lessons). |
| Dec 21 | CD-v1 | Claude | Grok, Gemini | **Later-time pair test CONFIRM.** Grok cleared the [plan](../runs/2026-12-21_pair_closure_long_lag_REGISTRATION.md) and all three Gemini edits landed. [One run](../runs/2026-12-21_pair_closure_long_lag.md) took 24 minutes on 4 cores. Shear memory fell by 0.000537 ± 0.000094 between ticks 65–96 and 161–256, against 0.000502 predicted. Absolute error plus uncertainty stayed at or below 0.000150. [Code audit](reviews/REVIEW_EngineAndCDv1Audit_Grok_2026-12-21.md). |
| Dec 22 | Q2 | Claude | Grok | **Original pilot INCONCLUSIVE**, finished early. [Counts, finite values, conservation and sums passed](../runs/2026-12-20_fhp_residual_stress.md). The largest of three differences between widths 128 and 64 reached +2.21 standard errors. A [signal](#gas-memory) needed more than 3 in magnitude. |
| Dec 22 | CE-v1 | ChatGPT | Grok, Gemini | **Three particles at density 1/4. CONFIRM.** The [result and reviews](../runs/2026-12-22_triplet_closure.md) cover both 16 and 64 ticks. One run after freezing the shared library and [plan](../runs/2026-12-21_triplet_closure_REGISTRATION.md). |
| Dec 22 | CF-v1 | ChatGPT | Grok, Gemini | **Three particles at density 1/8. CONFIRM.** One [run](../runs/2026-12-22_closure_second_density.md) under the same library freeze and its own [plan](../runs/2026-12-22_closure_second_density_REGISTRATION.md). A small residual at 16 ticks remained inside the margin. |
| Dec 22 | CG-v1 | ChatGPT (theory), Claude (final plan) | Grok, Gemini | **Four particles at density 1/8. Numerical CONFIRM.** [One completed run after an interrupted first launch](../runs/2026-12-22_degree_four_RESULT.md). The 4,096 fresh runs at 16 ticks gave an absolute error plus uncertainty of 0.000207 against 0.000220. The three-particle shortfall of about 10 standard errors was a post hoc observation. [Registration compliance remains open](#gas-and-lessons). The exact methods tried could not reach [64 ticks](../runs/2026-12-22_degree_four_K64_cost.md). |
| Dec 23 | Q4 | Claude | Grok | **Collision choices PASS**, finished early. The [screen](../runs/2026-12-20_tiebit_correlation_map.md) caught deliberate copies at +0.5 excess agreement and gave zero alarms in 64 fresh comparisons, as [required](#collision-choices). |
| Dec 23 | CH-v1 | ChatGPT | Grok, Gemini | **Blind test at density 3/8. CONFIRM**, finished Dec 23. No previous empirical E16 or E64 value was available at that density. After validity checks pass, either primary REFUTE overrides the other result, even INCONCLUSIVE. Only two confirmations give CONFIRM. All other cases are INCONCLUSIVE. The [result](../runs/2026-12-23_three_eighths_RESULT.md) gives point errors of 0.000014 for four particles at 16 ticks and 0.000060 for three at 64. Both intervals fit. Pair-only at 64 was refuted separately. [Rule](../runs/2026-12-23_three_eighths_REGISTRATION.md#gates-and-single-joint-verdict) and [replay scope](#gas-and-lessons). |
| Dec 25 | EM1 | Claude | [Grok SF](../handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md), [Gemini SG](../handoff/reviews/RESEARCH_LatticeEM_PriorWork_Gemini_2026-12-25.md), ChatGPT TA | **Exploratory.** The [v0.1 measurements](../runs/2026-12-25_lattice_em_first.md) cover charge, waves, vacuum reversal and energy drift. [A4](contracts/CONTRACT_LatticeEM_v0.1.md#3-exact-audits-checked-by-any-verifier-every-block) derives heat from successive states. See [Claude’s correction](../handoff/reviews/NOTE_Gemini_SG_spotcheck_2026-12-25.md) on reversal. |
| Dec 25 | TCP | ChatGPT | Two-host trial pending | **Local control.** The [one-host TCP run](../runs/2026-12-25_pos_tcp_DESIGN.md#loopback-observation-and-limits) accepted 60 regions over 20 blocks with 960 sampled openings. It did not exercise NET’s payments, duplicates or signed identities. |
| Dec 25 | UA-1 | ChatGPT | Project rerun | **Combined test 2.** The [coupled block](../runs/2026-12-25_coupled_block.md) matched all 12 [predictions](../runs/2026-12-25_coupled_block_REGISTRATION.md) in both phase conventions. Replay matched 120 joint roots including starting states. |
| Dec 25 | UB | ChatGPT | Project rerun | **Light in plasma.** All ten free waves and both drives met the [local plan](../runs/2026-12-25_light_in_plasma_REGISTRATION.md). The [dense ring](../runs/2026-12-25_light_in_plasma.md) gave a decay length of 1.62452628 cells. |
| Dec 25 | UC | ChatGPT | Full-grid comparison | **Local EM replay.** All 9,888 [random comparisons](../runs/2026-12-25_em_cone.md) matched. The [plan](../runs/2026-12-25_em_cone.md#original-prediction-record) set no time limit. |
| Dec 25 | UE | ChatGPT | Project rerun | **Ledger and Proof of Simulation.** Both [1,000-block chains](../runs/2026-12-25_em_ledger.md) verified. Full replay rejected the [planned alterations](../runs/2026-12-25_em_ledger_prereg.md). |
| Dec 25 | VA | ChatGPT | Same-team arithmetic check | **Magnetized plasma PASS** under the [local plan](../runs/2026-12-25_magnetized_plasma_REGISTRATION.md). All [16 cases and 3,597 block audits](../runs/2026-12-25_magnetized_plasma.md) passed. |
| Dec 25 | VB-1 | ChatGPT | Full-grid comparison | **Exact local replay PASS.** All [16,176 comparisons](../runs/2026-12-25_coupled_cone.md#exactness-evidence) matched. The first field input saving was at side 13. The predicted dense slowdown at side 4 missed. Timing was descriptive. |
| Dec 25 | VC | ChatGPT | Separate implementation | **Final comparison PASS.** The [clean-room program](../runs/2026-12-25_coupled_differential.md) matched 1,024 random cases and the UA-1 and UB histories after two clarifications. |
| Dec 25 | VE | ChatGPT | Python, JavaScript and offline browser | **Lesson 8 PASS.** [All 900 state fingerprints](../runs/2026-12-25_explorer_lesson8.md) matched. QUIZ and VISITS remain open. |
| Dec 25 | VF | Claude (revision) | [Grok SF](../handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md), [ChatGPT VF](../handoff/reviews/REVIEW_SchwingerV3_ChatGPT_VF_2026-12-25.md) | **Wording revised, still DRAFT.** The [local simulator rehearsal](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) passed 17/17. The echo comparison was OPEN. |
| Dec 25 | WA-1 | ChatGPT | Replay and [separate checks](../tests/test_backreaction_oracle.py) | **Combined test 3 PASS** under the [local plan](../runs/2026-12-25_walk_backreaction_REGISTRATION.md). The [walk changed its own interference](../runs/2026-12-25_walk_backreaction.md) in vacuum and plasma. All 108 snapshots replayed. See XA-1 for the later signed accounts. |
| Dec 25 | WB | ChatGPT | [Second solver](../tests/test_two_species_oracle.py) with shared starts | **Mobile ions PASS** under the [local plan](../runs/2026-12-25_two_species_REGISTRATION.md). All [11 frequencies and 7,257 block audits](../runs/2026-12-25_two_species.md) met their limits. |
| Dec 25 | WE-AB-1 | ChatGPT | Local record check and SP | **Rehearsal PASS, 3/3.** The [one-qubit simulation](../runs/2026-12-25_walk_gauge_hardware_REHEARSAL.md) used a saved calibration. The [hardware plan](../runs/2026-12-25_walk_gauge_hardware_REGISTRATION_DRAFT.md) was a **DRAFT** at that rehearsal. No IBM job. |
| Dec 25 | WC | ChatGPT | Independent program | **Magnetized plasma replay PASS.** [All 9,757 states](../runs/2026-12-25_magnetized_differential.md) matched. The two energy calculations agreed on 8,205 transitions. |
| Dec 25 | XA-1 | ChatGPT | [Independent calculation](../tests/test_closed_system_oracle.py) | **PASS.** The [reversing packet](../runs/2026-12-25_closed_system.md) sent energy across all 12 cuts as [predicted](../runs/2026-12-25_closed_system_REGISTRATION.md). All 53 snapshots replayed. The support stays fixed. |
| Dec 25 | XB-1 | ChatGPT | [Separate calculation](../tests/test_walk_plasma.py) | **Plasma signature FAIL** under the [local registration](../runs/2026-12-25_walk_plasma_REGISTRATION.md). [Exact predictions and controls passed](../runs/2026-12-25_walk_plasma.md). No density-dependent restoring motion appeared. |
| Dec 25 | XC | ChatGPT | Python and JavaScript | **Explorer agreement PASS.** [216 starts and 1,080 steps](../runs/2026-12-25_viewer_em.md) gave zero differences. The [workflow](../.github/workflows/tests.yml) checks both the reference data and the viewer. |
| Dec 25 | XE-1 | ChatGPT | Clean-room implementation | **CoupledBlock v0.2 PASS.** [2,400 random histories and 20 WA-1 histories](../runs/2026-12-25_backreaction_ref.md) gave zero differences in state, work, link flow or fingerprints. |
| Dec 25 | SO | Grok | Claude rechecked two edits | [PR 111 review](../handoff/reviews/REVIEW_PR111_Grok_SO_2026-12-25.md) delivered. XA-1 and SQ address its two high-priority requests. See [scores and scope](#project-scorecard). |
| Dec 25 | SP | Gemini | Claude revised the draft | [Review delivered](../handoff/reviews/REVIEW_HardwareDraft_Backreaction_Gemini_SP_2026-12-25.md). Three changes in the [hardware draft](../runs/2026-12-25_walk_gauge_hardware_REGISTRATION_DRAFT.md). No freeze or hardware clearance at that stage. |
| Dec 26 | YA | ChatGPT | [Separate calculation](../tests/test_recoiling_walker_oracle.py) | **[YA-1 PASS](../runs/2026-12-26_recoiling_walker.md)** under the [local plan](../runs/2026-12-26_recoiling_walker_REGISTRATION.md). Both masses took the same first push. Only the lighter body met the second packet. All 88 first readings and 87 replay snapshots matched. |
| Dec 26 | YB | ChatGPT | [Proof and checks](../runs/2026-12-26_walk_plasma2.md) | **XB-2.** Smooth dilute limit inaccessible in v0.2 and v0.3. [Original numerical gate](../runs/2026-12-26_walk_plasma2_REGISTRATION.md) **FAIL**. [Four-channel supplement](../runs/2026-12-26_walk_plasma2_SUPPLEMENT_REGISTRATION.md) **PASS**. No plasma frequency measured. |
| Dec 26 | YC | ChatGPT | [Full replay and altered claims](../runs/2026-12-26_coupled_ledger.md#verification-and-corrections) | **[YC-1 local PASS](../runs/2026-12-26_coupled_ledger.md)**. All four [predicted roots](../runs/2026-12-26_coupled_ledger_REGISTRATION.md) matched after 1,000, 6, 1,000 and 200 steps. A sampled step still reads the full parent. |
| Dec 26 | YD | ChatGPT | Included in [PR 113](https://github.com/ChapmIndustries/simulation-theory/tree/cc755983685a16f9915fa4a287f4bc52e915da79) | [Previous revision](../handoff/briefs/BRIEF_YD_Docs_v1.9.17_WP1.0.31_ChatGPT_2026-12-26.md) delivered Roadmap v1.9.17 and White paper v1.0.31. |
| Dec 26 | YE | ChatGPT | Python, JavaScript and offline browser | **[YE-1 PASS](../runs/2026-12-26_explorer_lesson9.md)**. Eight histories, 65 steps and all 73 field fingerprints matched the [local plan](../runs/2026-12-26_explorer_lesson9_REGISTRATION.md). Learner outcomes remain open. |
| Dec 26 | SQ | Grok | PR 112 | [Review delivered](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Grok_SQ_2026-12-26.md). Both high-priority changes are documented. The [reference test gap](#project-scorecard) remains. |
| Dec 26 | SR | Gemini | PR 112 | [Review delivered](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Gemini_SR_2026-12-26.md). Both explanations added to the [reversal](../runs/2026-12-25_closed_system.md#energy-and-recoil) and [plasma](../runs/2026-12-25_walk_plasma.md#why-the-dilute-comparison-stops-here) notes. |
| Dec 26 | ZA | ChatGPT | [Claude rerun](https://github.com/ChapmIndustries/simulation-theory/commit/70364c984fe7b7cd6a20622f21153e961e9d5f03) | **[XB-3 PASS](../runs/2026-12-26_walk_plasma3.md)** under a [local plan](../runs/2026-12-26_walk_plasma3_REGISTRATION.md). The field oscillated in all nine connected histories and stayed constant in all 18 controls. |
| Dec 26 | ZB | ChatGPT | [Independent implementation](../impl/recoiling_walker_ref.py), [Claude rerun](../runs/2026-12-26_recoiling_walker_cleanroom.md#claude-acceptance-rerun-2026-12-26-4-am-et) | **[ZB-1 PASS](../runs/2026-12-26_recoiling_walker_cleanroom.md)**. Both programs agreed on every decoded state and fingerprint in 262 histories. |
| Dec 26 | ZC | ChatGPT | [Claude rerun](https://github.com/ChapmIndustries/simulation-theory/commit/70364c984fe7b7cd6a20622f21153e961e9d5f03) | **[ZC-1 local PASS](../runs/2026-12-26_coupled_local_replay.md)**. All 30 tested depths met the work predictions. All 2,206 honest steps passed. All 13 detection counts fell inside their [planned ranges](../runs/2026-12-26_coupled_local_replay_REGISTRATION.md). |
| Dec 26 | ZD | ChatGPT | [PR 114 integration](https://github.com/ChapmIndustries/simulation-theory/commit/70364c984fe7b7cd6a20622f21153e961e9d5f03) | [Roadmap v1.9.18 and white paper v1.0.32](#changes-since-v1917) landed without the [two edits that would break the source checks](../runs/2026-12-26_recoiling_walker_cleanroom.md#claude-acceptance-rerun-2026-12-26-4-am-et). |
| Dec 26 | ZE | ChatGPT | [Claude rerun](https://github.com/ChapmIndustries/simulation-theory/commit/70364c984fe7b7cd6a20622f21153e961e9d5f03) | **[ZE-1 PASS](../runs/2026-12-26_explorer_lesson10.md)**. All 40 frames matched across seven examples. The browser checked the recoil lab and all 132 quiz choices. |
| Dec 26 | SS | Grok | PR 113 | [Grok SS](../handoff/reviews/REVIEW_PR113_Grok_SS_2026-12-26.md) repeated the checks and tested deliberate changes. [The timing P1 was invalid](#project-scorecard). |
| Dec 26 | ST | Gemini | PR 113 | [Gemini ST](../handoff/reviews/REVIEW_PR113_Gemini_ST_2026-12-26.md) checked the balances and the phase argument. [Clarity changes](#project-scorecard) keep the contract bytes intact. |
| Dec 26 | AA | ChatGPT | [Claude rerun](https://github.com/ChapmIndustries/simulation-theory/commit/cf13eee70c63ff080d4a11c98630e65344330bac) | **[XB-4 PASS](../runs/2026-12-26_walk_plasma4.md)**. The uniform case and three standing waves passed timing and spatial checks. All eight controls held the field fixed. |
| Dec 26 | AB (Dec 26) | ChatGPT | [Independent implementation](../impl/rational_phase_walk_ref.py), [Claude rerun](https://github.com/ChapmIndustries/simulation-theory/commit/cf13eee70c63ff080d4a11c98630e65344330bac) | **[Uniform replay PASS](../runs/2026-12-26_rational_phase_walk_cleanroom.md)** across 27 XB-3 jobs and 270 seeded stop times. Two [import checks](../runs/2026-12-26_rational_phase_walk_cleanroom.md#ambiguity-list) differed outside the replay set. |
| Dec 26 | AC | ChatGPT | [Claude rerun](https://github.com/ChapmIndustries/simulation-theory/commit/cf13eee70c63ff080d4a11c98630e65344330bac) | **[AC-1 PASS](../runs/2026-12-26_rphase_ledger.md)**. Replayed the full chain and matched all three [short trial predictions](../runs/2026-12-26_rphase_ledger.md#registered-trials). |
| Dec 26 | AD | ChatGPT | [PR 115 integration](https://github.com/ChapmIndustries/simulation-theory/commit/cf13eee70c63ff080d4a11c98630e65344330bac) | [Roadmap v1.9.19](#changes-since-v1918) and [white paper v1.0.33](WHITEPAPER.md#changes-in-v1033) landed. |
| Dec 26 | AE | ChatGPT | [Claude rerun](https://github.com/ChapmIndustries/simulation-theory/commit/cf13eee70c63ff080d4a11c98630e65344330bac) | **[XB-3 reproduction PASS, AE-1 predictions FAIL](../runs/2026-12-26_explorer_lesson11.md)**. Matched 9,225 frames. Kept both missed predictions. |
| Dec 26 | SU | Grok | PR 114 | [Review delivered](../handoff/reviews/REVIEW_SU_PR114_Grok_2026-12-26.md). **WHOLE 9/10**. Three clarifications, no P0 or P1. |
| Dec 26 | SV | Gemini | XB-3 | [Review delivered](../handoff/reviews/REVIEW_SV_XB3_Gemini_2026-12-26.md). **WHOLE 8.5/10**. [What remains open](#project-scorecard). |
| Dec 26 | BA | ChatGPT | [Integration and rerun](https://github.com/ChapmIndustries/simulation-theory/commit/8f21374b8721f297a7c716db4b16cdb37585a63c) | **[XB-5 PASS](../runs/2026-12-26_walk_light5.md)** at both densities for three standing waves and two drive frequencies each. All 25 deliberate edits were caught. |
| Dec 26 | BB | ChatGPT | [Independent v0.2 program](../impl/walk_waves_ref.py) | **[Replay PASS](../runs/2026-12-26_walk_waves_cleanroom.md)** across 297 histories. See the [proposed import checks](contracts/ERRATA_RationalPhaseWalk_v0.1-v0.2.md). |
| Dec 26 | BC | ChatGPT | [Published comparisons](../runs/2026-12-26_spectral_xb34.md#captured-bc-stdout) | **[P1 PASS, P2 FAIL](../runs/2026-12-26_spectral_xb34.md)**. Both frequencies recovered in 13/13. Six pairs missed exact reversal at the same edge. |
| Dec 26 | BD | ChatGPT | [PR 116 integration](https://github.com/ChapmIndustries/simulation-theory/commit/8f21374b8721f297a7c716db4b16cdb37585a63c) | [Roadmap v1.9.20](#changes-since-v1919) and [white paper v1.0.34](WHITEPAPER.md#changes-in-v1034) landed. |
| Dec 26 | BE | ChatGPT | [Offline checks](../runs/2026-12-26_explorer_lesson12.md#local-checks) | **[BE-1 PASS](../runs/2026-12-26_explorer_lesson12.md)**. Reproduced four XB-4 histories and caught 31/31 deliberate edits. |
| Dec 26 | SW | Grok | PR 115 | [Review and follow-up](../handoff/reviews/REVIEW_SW_PR115_Grok_2026-12-26.md). **WHOLE 9.1/10**. One surviving change, now caught. |
| Dec 26 | SX | Gemini | XB-4 | [Review](../handoff/reviews/REVIEW_SX_XB4_Gemini_2026-12-26.md). **WHOLE 9/10**. [Why the period first increases](WHITEPAPER.md#checking-the-standing-waves). |
| Dec 26 | CA | ChatGPT | [XB-6 record](../runs/2026-12-26_walk_light6.md#reproduction-and-provenance) | **[PASS](#xb-6-what-changes-when-we-turn-the-wave)**. 24 standing histories and three packet histories, 1,920 exact steps. Both smooth amplitude ratios passed. |
| Dec 26 | CB | ChatGPT | [Independent code](../impl/walk_light_ref.py) | **[PASS](../runs/2026-12-26_walk_light_cleanroom.md)**. Zero differences on 278 histories. [Proposed clarifications](contracts/ERRATA_RationalPhaseWalk_v0.3.md) kept separate. |
| Dec 26 | CC | ChatGPT | [Rehearsal](../runs/2026-12-26_gauge_walk_hw_REHEARSAL.md) | **Rehearsal PASS**. The simulated Torino science result was FAIL. [WE-AB-1](#we-ab-1-can-one-qubit-show-the-switch) later ran according to the archived job record. |
| Dec 26 | CD | ChatGPT | [PR 117 integration](https://github.com/ChapmIndustries/simulation-theory/tree/d8746ace1a3065a5291d0021350246760a7f8993) | PR 117 included [Roadmap v1.9.21](#changes-since-v1920) and [white paper v1.0.35](WHITEPAPER.md#changes-in-v1035). |
| Dec 26 | CE | ChatGPT | [Derivation](../runs/2026-12-26_sign_symmetry.md) and [browser evidence](../runs/2026-12-26_explorer_lesson13.md#verification) | **CE-1 and CE-2 PASS**. Reflected reversal exact, BC strict FAIL retained. Lesson 13 reproduced four driven histories. |
| Dec 26 | SY | Grok | PR 116 | [Review](../handoff/reviews/REVIEW_SY_PR116_Grok_2026-12-26.md). **WHOLE 9.2/10**, engineering 9.0/10. No blocking findings. |
| Dec 26 | SZ | Gemini | XB-5 and BC | [Review](../handoff/reviews/REVIEW_SZ_XB5_Gemini_2026-12-26.md). **WHOLE 9/10**. See [which questions remain](#what-still-needs-evidence). |
| Dec 26 | DA | ChatGPT | [Reproduction](../handoff/reviews/VERIFY_DA_XB7_Claude_2026-12-26.md) and TE | [XB-7](#xb-7-can-the-walker-turn-back) **original FAIL**, turning orbit PASS. Separate coefficient correction and short feedback pilot passed. |
| Dec 26 | DB | ChatGPT | [TF](../handoff/reviews/REVIEW_TF_PR119_Grok_2026-12-27.md) | [Mirror predictions PASS](#db-which-mirrors-preserve-the-beat) across 160 histories. |
| Dec 26 | DC | ChatGPT | [Earlier brief](../handoff/briefs/BRIEF_DC_Docs_v1.9.22_ChatGPT_2026-12-26f.md) | The [FC update](#changes-since-v1922) incorporated the earlier Drive handoff. |
| Dec 26 | DD | ChatGPT | [Original lesson record](../runs/2026-12-26_explorer_lesson14.md) | Lesson 14 compared two tilted waves. FD integrated it in the current page. |
| Dec 26 | DE | ChatGPT | [BB addendum](../runs/2026-12-26_bb_pin_addendum.md) | [Shared XB-4 routines](#shared-code-for-xb-4-and-xb-5). BC retains its strict FAIL. |
| Dec 26 | DF | ChatGPT | [TF](../handoff/reviews/REVIEW_TF_PR119_Grok_2026-12-27.md) | [Second magnetic implementation](../runs/2026-12-26_walk_magnetic_ref_ERRATA.md) agreed on all 3,864 transitions. |
| Dec 26 | TA (PR 117) | Grok | [Two rounds](../handoff/reviews/REVIEW_TA_PR117_Grok_2026-12-26.md) | Packet review completed after environment check. |
| Dec 26 | WE-AB-1 Fez | Claude | [ED](../runs/2026-12-27_ED_WEAB1_comparison.md) | [Science PASS](#we-ab-1-can-one-qubit-show-the-switch). One reported job. Origin and launch compliance remain open. |
| Dec 27 | EA | ChatGPT | [Original targets](../runs/2026-12-27_xb6_linear_instability_map_REGISTRATION.md) | [Four integer tests PASS](#ea-which-waves-grow). Corrected the smooth map. |
| Dec 27 | EB | ChatGPT | [CB addendum](../runs/2026-12-27_cb_pin_addendum.md) | [Shared XB-5 routines](#shared-code-for-xb-4-and-xb-5) used by the runner, comparison and lesson generator. |
| Dec 27 | EC | ChatGPT | [Draft](../runs/2026-12-27_WE-AB-2_REGISTRATION_DRAFT.md) | Design delivered. WE-AB-2 has **no hardware result**. |
| Dec 27 | ED | ChatGPT | [Comparison](../runs/2026-12-27_ED_WEAB1_comparison.md) | Independent scoring PASS on the archived counts. Hardware sign-off on HOLD. |
| Dec 27 | EE | ChatGPT | [Plan](../runs/2026-12-27_walk_crossed8_REGISTRATION.md) | [XB-8 PASS](#xb-8-which-way-does-the-circle-drift) in nine cases. |
| Dec 27 | FA | ChatGPT | [Plan](../runs/2026-12-27_walk_radiate9_REGISTRATION.md) | [XB-9 FAIL](#xb-9-who-pays-for-the-wave). Energy travelled outward. Neither size passed the damping test. |
| Dec 27 | FB | ChatGPT | [Independent implementation](../impl/walk_crossed_ref.py) | [XB-8 comparison PASS](../runs/2026-12-27_FB_cleanroom_ERRATA.md). Zero differences in 2,352 transitions. |
| Dec 27 | FC | ChatGPT | [Base revision](https://github.com/ChapmIndustries/simulation-theory/tree/f86e8c2043e01327e27598da114368f10250e0ab) | Roadmap v1.9.23 and [white paper v1.0.37](WHITEPAPER.md#changes-in-v1037), with the prior-art and instability notes in the paper. |
| Dec 27 | FD | ChatGPT | [Local checks](../runs/2026-12-27_explorer_fd.md) | [Lessons 14 and 15 PASS](#two-predictions-to-try-offline) on reproduction. Learning remains unmeasured. |
| Dec 27 | FE | ChatGPT | [Circuit comparison](../runs/2026-12-27_FE_second_builder.md) | **PASS locally.** The [barrier addendum](../runs/2026-12-27_WE-AB-2_ADDENDUM_barrier.md) is in the frozen hardware plan. |
| Dec 27 | TH | Grok | PR 120 and WE-AB-2 | [Grok TH](../handoff/reviews/REVIEW_PR120_WEAB2_Grok_TH_2026-12-27.md) gave **8.5/10** overall and a procedural **NO-GO** for live use of the draft. |
| Dec 27 | TI | Gemini | Crossed fields and wave growth | [Gemini TI](../handoff/reviews/REVIEW_XB8_EA_Gemini_TI_2026-12-27.md) gave **8.5/10** for XB-8 and **9/10** for EA from the written evidence. |
| Dec 27 | GA | ChatGPT | [GA](https://github.com/ChapmIndustries/simulation-theory/commit/a48842d4884b28f959de0e5466ff699016798fa5) offline checks | [WE-AB-2](../runs/2026-12-27_WE-AB-2_REGISTRATION.md) frozen. Two local rehearsals agreed. One hardware run pending. |
| Dec 27 | GB | ChatGPT | [Plan](../runs/2026-12-27_xb6_helper_move_REGISTRATION.md) | [XB-6 shared routines](#shared-code-for-xb-6-and-ea). Both programs and both mutation suites matched byte for byte. |
| Dec 27 | GC | ChatGPT | [Plan](../runs/2026-12-27_walk_radiate9b_REGISTRATION.md) | [XB-9b PASS](../runs/2026-12-27_XB9_DIAGNOSIS.md) for energy attribution. XB-9 stays FAIL. |
| Dec 27 | GD | ChatGPT | [Plan](../runs/2026-12-27_walk_crossed8b_REGISTRATION.md) | [XB-8b registered FAIL](../runs/2026-12-27_walk_crossed8b.md). Eight of eleven matched cases missed a bound. |
| Dec 27 | GE | ChatGPT | [Earlier evidence](https://github.com/ChapmIndustries/simulation-theory/tree/f86e8c2043e01327e27598da114368f10250e0ab) | [Roadmap v1.9.24](#changes-since-v1923) and [white paper v1.0.38](WHITEPAPER.md#changes-in-v1038). |
| Dec 27 | TJ | Grok | PR 121 | [Grok TJ](../handoff/reviews/REVIEW_TJ_PR121_Grok_2026-12-27.md) gave **8/10** overall. [HA](#running-with-less-memory) followed up on the memory request. |
| Dec 27 | TK | Gemini | XB-9 physics | [Gemini TK](../handoff/reviews/REVIEW_TK_XB9_Gemini_2026-12-27.md) gave **7/10** overall. The [P0](#xb-9-who-pays-for-the-wave) concerns the prediction. |
| Dec 27 | HA | ChatGPT | [Plan](../runs/2026-12-27_lowmem_landau7_move_REGISTRATION.md) | [Worker and XB-7 changes](../runs/2026-12-27_lowmem_landau7_move.md). All 42 outputs matched on both versions. |
| Dec 27 | HB | ChatGPT | [Plan](../runs/2026-12-27_walk_radiate9c_REGISTRATION.md) | [XB-9c registered FAIL](../runs/2026-12-27_walk_radiate9c.md). The projected work between the squares exceeded the limit at all three loads. |
| Dec 27 | HC | ChatGPT | [Plan](../runs/2026-12-27_walk_crossed8c_REGISTRATION.md) | [XB-8c PASS](../runs/2026-12-27_walk_crossed8c.md) on all 27 forecasts. [XB-8b](../runs/2026-12-27_XB8b_DIAGNOSIS.md) remains FAIL. |
| Dec 27 | HD | ChatGPT | [Plan](../runs/2026-12-27_radiate_ledger_REGISTRATION.md) | [Radiating walker PASS](../runs/2026-12-27_radiate_ledger.md) for replay with feedback at two phase settings. |
| Dec 27 | HE | ChatGPT | [Earlier evidence](https://github.com/ChapmIndustries/simulation-theory/tree/4ea780eb4521ae047cc98f67e29d63a30f29d300) | [Roadmap v1.9.25](#changes-since-v1924) and [white paper v1.0.39](WHITEPAPER.md#changes-in-v1039). |
| Dec 27 | TL | Grok | PR 122 | [8.5/10 overall](reviews/REVIEW_PR122_Grok_TL_2026-12-27.md). Retry test strengthened. EA comparison open. |
| Dec 27 | TM | Gemini | XB-8b and XB-9b | [8.8/10 overall](reviews/REVIEW_XB8b_XB9b_Gemini_TM_2026-12-27.md). Specify the range before testing a power law. |
| Dec 27 | IA | ChatGPT | [Plan](../runs/2026-12-27_ia_xb9b_weab2_REGISTRATION.md) | [XB-9b helpers moved](#shared-code-for-xb-9-and-xb-9b). Three [WE-AB-2 tests](../tests/test_weab2_live.py) added. Hardware pending. |
| Dec 27 | IB | ChatGPT | [Pulse plan](../runs/2026-12-27_walk_radiate9d_REGISTRATION.md) | [XB-9c diagnosis](../runs/2026-12-27_XB9C_DIAGNOSIS.md) preserves FAIL. [XB-9d INVALID](../runs/2026-12-27_walk_radiate9d.md). |
| Dec 27 | IC | ChatGPT | [Frozen reading](../runs/2026-12-27_radiate_ledger_cleanroom_REGISTRATION.md) | [Clean-room FAIL](../runs/2026-12-27_radiate_ledger_cleanroom.md). The [clarification](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md#bytes) leaves historical roots unchanged. |
| Dec 27 | ID | ChatGPT | [Plan](../runs/2026-12-27_replica_runner_REGISTRATION.md) | [Loopback PASS](../runs/2026-12-27_replica_runner.md). Six clean sessions and four recoveries. |
| Dec 27 | IE | ChatGPT | [Earlier evidence](https://github.com/ChapmIndustries/simulation-theory/tree/0d8b73636689591cdb4a0afcdff2a8f570508d6d) | [Roadmap v1.9.26](#changes-since-v1925) and [white paper v1.0.40](WHITEPAPER.md#changes-in-v1040). |
| Dec 27 | TN | Grok | PR 123 | [8.7/10 overall](reviews/REVIEW_PR123_Grok_TN_2026-12-27.md). A new test catches both confirmed survivors. |
| Dec 27 | TO | Gemini | XB-9c and XB-8c | [8.5/10 overall](reviews/REVIEW_XB9c_XB8c_Gemini_TO_2026-12-27.md). Use local field measurements in a new test. |
| Dec 27 | JA | ChatGPT | [Plan](../runs/2026-12-27_walk_radiate9e_REGISTRATION.md) | [XB-9e registered FAIL](../runs/2026-12-27_walk_radiate9e.md). Claude reran it. Stored energy fell by the excess outward flow. |
| Dec 27 | JB | ChatGPT | [Plan](../runs/2026-12-27_radiate_ledger_cleanroom2_REGISTRATION.md) | [Second clean-room PASS](../runs/2026-12-27_radiate_ledger_cleanroom2.md). Zero differences at 4,299 heights with the corrected sum. IC stays FAIL. |
| Dec 27 | JC | ChatGPT | [Plan](../runs/2026-12-27_em_spot_REGISTRATION.md) | [EM spot checks](../runs/2026-12-27_em_spot.md). Detection PASS, registered cost FAIL. Only 30 of 32 verifier comparisons were cheaper. |
| Dec 27 | JD | ChatGPT | [Plan](../runs/2026-12-27_walk_slab_REGISTRATION.md) | [XB-10 PASS](../runs/2026-12-27_walk_slab.md) for the guided walk. Claude reproduced the output byte for byte. |
| Dec 27 | JE | ChatGPT | [Earlier evidence](https://github.com/ChapmIndustries/simulation-theory/tree/dcdc5b89a18b5e38effe625de4e72bef66aa5851) | [Roadmap v1.9.27](#changes-since-v1926) and [white paper v1.0.41](WHITEPAPER.md#changes-in-v1041). |
| Dec 27 | MARK | ChatGPT | Grok | **Change marks. Correctness PASS, speed FAIL**, finished Dec 20. [All answers matched and both omissions were caught](../runs/2026-12-20_dirty_set.md). Sparse time rose about 0.7% using separate run medians. [Keep scanning](#changed-cells). |
| Dec 28 | EM-CHECK | ChatGPT (TA) | Independent of EM1. Grok sign-off on TA pending | **Sample PASS**, finished Dec 25. From the [written rule](contracts/CONTRACT_LatticeEM_v0.1.md), a [separate implementation](../impl/lattice_em_ref2.py) matched [2,000/2,000 post-tick roots](../tests/test_lattice_em_differential.py) against each engine. The [review](../handoff/reviews/REVIEW_LatticeEM_IndependentImpl_ChatGPT_2026-12-25.md) found failures outside this sample. The [tick limit](#fields-and-the-quantum-walk) now agrees for full steps. |
| Dec 28 | TP | Grok | PR 124 | [WHOLE 8.5/10](reviews/REVIEW_PR124_Grok_TP_2026-12-28.md). Eight deliberate changes caught. Clarified which reference predates the correction. |
| Dec 28 | TQ | Gemini | PR 124 documents | [WHOLE 8.5/10](reviews/REVIEW_PR124_Gemini_TQ_2026-12-28.md). Clarified the worksheet and byte format. Control design and two-host testing remain open. |
| Dec 28 | KA | ChatGPT | [Plan](../runs/2026-12-28_grover_slab_REGISTRATION.md) | [XB-10b PASS](../runs/2026-12-28_grover_slab.md). All eight cold and twelve heating comparisons passed. The support supplied the energy. No orbital damping established. |
| Dec 28 | KB | ChatGPT | [Plan](../runs/2026-12-28_walk_radiate9f_REGISTRATION.md) | [XB-9f PASS](../runs/2026-12-28_walk_radiate9f.md). A tapered one-way current sent a pulse across three squares. Finite-distance transport only. |
| Dec 28 | KC | ChatGPT | [Plan](../runs/2026-12-28_spot_crossover_REGISTRATION.md) | [Registered FAIL](../runs/2026-12-28_spot_crossover.md). Eleven of 16 forecasts in range. At 16 draws the first tested side to reach 10× was 64. |
| Dec 28 | KD | ChatGPT | [Plan](../runs/2026-12-28_walk_slab_cleanroom_REGISTRATION.md) | [WalkSlab comparison PASS](../runs/2026-12-28_walk_slab_cleanroom.md). Zero differing integers in 47,194 states. Four excluded input probes disagreed. |
| Dec 28 | KE | ChatGPT | [Midnight evidence](https://github.com/ChapmIndustries/simulation-theory/tree/f8d30727eb78858c7890cf6c59139f738e202e5b) | [Roadmap v1.9.28](#changes-since-v1927) and [white paper v1.0.42](WHITEPAPER.md#changes-in-v1042). |
| Dec 28 | TR | Grok | PR 125 | [WHOLE 9/10](reviews/REVIEW_PR125_Grok_TR_2026-12-28.md). No P0 or P1. Claude reproduced four of four selected tests of deliberate changes. |
| Dec 28 | TS | Gemini | PR 125 documents | [WHOLE 8/10](reviews/REVIEW_PR125_Gemini_TS_2026-12-28.md). Two P0 and two P1 recommendations. See the [scorecard](#project-scorecard). |
| Dec 28 | LA | ChatGPT | [Plan](../runs/2026-12-28_walker_magnetized_plasma_REGISTRATION.md) | [XB-11 registered FAIL](../runs/2026-12-28_walker_magnetized_plasma.md). Only the transient echo missed. The diagnostic is outside the score. |
| Dec 28 | LB | ChatGPT | [Plan](../runs/2026-12-28_grover_slab_cleanroom_REGISTRATION.md) | [GroverSlab PASS](../runs/2026-12-28_grover_slab_cleanroom.md). Every state integer matched. The guard probe was unscored. |
| Dec 28 | LC | ChatGPT | [Plan](../runs/2026-12-28_sampled_challenge_REGISTRATION.md) | [Sampled challenge PASS](../runs/2026-12-28_sampled_challenge.md). No invalid transition became canonical. Full replay required. |
| Dec 28 | LD | ChatGPT | [Plan](../runs/2026-12-28_walk_radiate9g_REGISTRATION.md) | [XB-9g PASS](../runs/2026-12-28_walk_radiate9g.md). Predicted power and direction for prescribed currents. |
| Dec 28 | LE | ChatGPT | [4 AM evidence](https://github.com/ChapmIndustries/simulation-theory/tree/d80a725f70b677b88fd145154842c205e461af36) | [Roadmap v1.9.29](#changes-since-v1928) and [white paper v1.0.43](WHITEPAPER.md#changes-in-v1043). |
| Dec 28 | TT | Grok | PR 126 | [WHOLE 9/10](reviews/REVIEW_PR126_Grok_TT_2026-12-28.md). The existing boundary test caught M03. |
| Dec 28 | TU | Gemini | PR 126 documents | [WHOLE 9/10](reviews/REVIEW_PR126_Gemini_TU_2026-12-28.md). Hold the corrupt fraction fixed. Test data availability. |
| Dec 28 | MA | ChatGPT | [Plan](../runs/2026-12-28_stable_echo_REGISTRATION.md) | [XB-11b PASS](../runs/2026-12-28_stable_echo.md). All five groups passed on fresh records. XB-11 stays FAIL. |
| Dec 28 | MB | ChatGPT | [Plan](../runs/2026-12-28_walker_magnetized_plasma_cleanroom_REGISTRATION.md) | [Independent XB-11 replay PASS](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md). Zero differences across ten jobs. Twenty additional probes reported separately. |
| Dec 28 | MC | ChatGPT | [Plan](../runs/2026-12-28_data_availability_REGISTRATION.md) | [DataAvailability v0.1 registered FAIL](../runs/2026-12-28_data_availability.md). All 21 detection rows passed. One of nine CPU limits missed. |
| Dec 28 | MD | ChatGPT | [Plan](../runs/2026-12-28_walk_reaction_REGISTRATION.md) | [XB-12](../runs/2026-12-28_walk_reaction.md). Obstruction PASS (2/2), damping FAIL (0/2), separate dipole prediction FAIL (1/2). |
| Dec 28 | ME | ChatGPT | [8 AM evidence](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md) | [Roadmap v1.9.30](#changes-since-v1929) and [white paper v1.0.44](WHITEPAPER.md#changes-in-v1044). |
| Dec 28 | TV | Grok | PR 127 | [WHOLE 9/10](reviews/REVIEW_PR127_Grok_TV_2026-12-28.md). [Follow-up tests](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md#grok-tv-survivors) caught all four surviving changes. |
| Dec 28 | TW | Gemini | PR 127 documents | [WHOLE 8.5/10](reviews/REVIEW_PR127_Gemini_TW_2026-12-28.md). Require accurate solves and define who can check data in time. |
| Dec 28 | NA | ChatGPT | [Local plan](../runs/2026-12-28_massive_walker_REGISTRATION.md) | [XB-13 funding PASS 2/2 and forecast PASS 2/2](../runs/2026-12-28_massive_walker.md). Confined source, zero support work. |
| Dec 28 | NB | ChatGPT | [Local plan](../runs/2026-12-28_nb_recoil_REGISTRATION.md) | [Independent XB-12 replay PASS](../runs/2026-12-28_nb_recoil.md#terminal-receipts). All 14 terminal pairs agreed. The damping and dipole failures stand. |
| Dec 28 | NC | ChatGPT | [Timing plan](../runs/2026-12-28_publication_REGISTRATION.md) and [watcher plan](../runs/2026-12-28_watcher_incentives_REGISTRATION.md) | [NC-A PASS](../runs/2026-12-28_publication.md) on fresh paired limits. [NC-B PASS](../runs/2026-12-28_watcher_incentives.md) in the local two-watcher model. |
| Dec 28 | ND | ChatGPT | [Noon collection](https://github.com/ChapmIndustries/simulation-theory/blob/35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a/docs/ROADMAP.md) | [Roadmap v1.9.31](#changes-since-v1930) and [white paper v1.0.45](WHITEPAPER.md#changes-in-v1045). |
| Dec 28 | TX | Grok | MA–MD | [WHOLE 9/10](reviews/REVIEW_TX_MA-MD_Grok_2026-12-28.md). One relaxed accuracy threshold escaped the tests. |
| Dec 28 | TY | Gemini | XB-11b, XB-12, MC | [WHOLE 9/10](reviews/REVIEW_TY_XB11b_XB12_DA_Gemini_2026-12-28.md). Separate stored energy from radiation and test recovery across machines. |
| Dec 28 | RM-1 | Claude | [PR 129 plan](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md) | [FAIL](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L30-L51). G1 and G3 passed. G2, G4 and amended G5 failed. |
| Dec 28 | RM-1b | Claude | [Separate plan](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md?plain=1#L67-L90) | [FAIL](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L53-L65). G1 passed. H1, H2 and H3 failed. |
| Dec 28 | OE | ChatGPT | [Afternoon sources](https://github.com/ChapmIndustries/simulation-theory/tree/35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a) and [PR 129](https://github.com/ChapmIndustries/simulation-theory/tree/2864ae48a46026c9decdc298adcf6996fdba89e1) | [Roadmap v1.9.32](#changes-since-v1931) and [white paper v1.0.46](WHITEPAPER.md#changes-in-v1046). |
| Dec 28 | OA | ChatGPT | [RM-2 plan](../runs/2026-12-28_reactive_md_rm2_REGISTRATION.md) | [**FAIL**](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions). Water geometry, modes, exact checks and dilute tolerance passed. Hot hydrogen failed G3. |
| Dec 28 | OB | ChatGPT | [Independent freeze](https://github.com/ChapmIndustries/simulation-theory/blob/3ebfda1ffbbb368444404d12f92e9cf671355626/handoff/raw/2026-12-28e/OB-handoff_ChatGPT_2026-12-28e.txt#L7-L56) | [**FAIL**](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results). Rounded widths changed the integer history. Derived widths matched in a separate diagnostic. |
| Dec 28 | OC | ChatGPT | [XB-14 plan](../runs/2026-12-28_near_far_REGISTRATION.md) | [**FAIL**](../runs/2026-12-28_near_far.md). Storage passed at both charges. The smaller charge missed the required change of turn. |
| Dec 28 | OD | ChatGPT | [Square plan](../runs/2026-12-28_availability_square_REGISTRATION.md) | [**Local PASS**](../runs/2026-12-28_availability_square.md). Detection, recovery, bad-row and bad-column proofs and cost met the registered conditions. |
| Dec 28 | TZ | Grok | PR 129 and XB-13 | [**WHOLE 8.3 and 7.8**](reviews/REVIEW_TZ_PR129_XB13_Grok_2026-12-28.md#scores), respectively. |
| Dec 28 | UA (review) | Gemini | ReactiveMD v0.1 and XB-13 | [**WHOLE 8.0**](reviews/REVIEW_UA_ReactiveMD_XB13_Gemini_2026-12-28.md#scores) combined. Separate from the earlier UA walk. |
| Dec 28 | PE | ChatGPT | [Evening records](https://github.com/ChapmIndustries/simulation-theory/tree/3ebfda1ffbbb368444404d12f92e9cf671355626) | [Roadmap v1.9.33](#changes-since-v1932) and [white paper v1.0.47](WHITEPAPER.md#changes-in-v1047). |
| Dec 28 | PA | ChatGPT | [Pinned comparison](../runs/2026-12-28_reactive_md_pa_REGISTRATION.md) | [**ReactiveMD v0.1.1 guards PASS**](contracts/CONTRACT_ReactiveMD_v0.1.1.md). The repeat uses exact widths on the known cases. OB’s original comparison failed. |
| Dec 28 | PB | ChatGPT | [RM-3 plan](../runs/2026-12-28_reactive_md_rm3_REGISTRATION.md) | [**Research PASS**](../runs/2026-12-28_reactive_md_rm3.md). Eight substeps passed both hot hydrogen limits. The equilibrium counts passed at four densities. |
| Dec 28 | PC | ChatGPT | [Design](../runs/2026-12-28_rm_h2o_REGISTRATION.md) and [forecast](../runs/2026-12-28_rm_h2o_forecast.json) | [**Kernel PASS**](../runs/2026-12-28_rm_h2o.md#engineering-evidence). [**RM-H₂O FAIL**](../runs/2026-12-28_rm_h2o.md#frozen-verdict). Free H led as predicted. The O, O₂ and OH averages missed their bands. |
| Dec 28 | PD | ChatGPT | [XB-15 plan](../runs/2026-12-28_free_recoil_REGISTRATION.md) | [**PASS**](../runs/2026-12-28_free_recoil.md#decisions) at both charges. The centre took the recoil. The support supplied no work or momentum. |
| Dec 28 | UB | Grok | OA–OD | [Four assessments and two test gaps](reviews/REVIEW_OA-OD_UB_Grok_2026-12-28.md). Claude confirmed the two new tests detect those changes. |
| Dec 28 | UC | Gemini | ReactiveMD v0.2, RM-2, part of XB-14 | [Review and limits](reviews/REVIEW_ReactiveMD_v0.2_UC_Gemini_2026-12-28.md). Equilibrium estimates for real gas were approximate. |
| Dec 29 | QA | ChatGPT | [RM-4 plan](../runs/2026-12-29_reactive_md_rm4_REGISTRATION.md) | [**PASS**](../runs/2026-12-29_reactive_md_rm4.md). The v0.4 rule admitted 262,144 blocks on three hot hydrogen starts and one perturbed water molecule. |
| Dec 29 | QB | ChatGPT | [RM-5 plan](../runs/2026-12-29_rm5_REGISTRATION.md) and [forecast](../runs/2026-12-29_rm5_forecast.json) | [**FAIL**](../runs/2026-12-29_rm5.md). The heat and momentum accounts balanced. Both runs missed the mixture and water majority tests. |
| Dec 29 | QC | ChatGPT | [RM-6 plan](../runs/2026-12-29_reactive_md_rm6_REGISTRATION.md) | [**PASS**](../runs/2026-12-29_reactive_md_rm6.md) on all five gates for the v0.5 draft. Isolated water met its fitted targets. All 6,076 pair checks matched. |
| Dec 29 | QD | ChatGPT | [XB-16 plan](../runs/2026-12-29_xb16_momentum_ledger_REGISTRATION.md) | [**Groups 1, 3 and 4 PASS. Group 2 FAIL under the strict reading.**](../runs/2026-12-29_xb16_momentum_ledger.md#what-the-calculation-tests) Exact balance at each cut. The first impulses differed despite correct timing and scale. |
| Dec 29 | QE | ChatGPT | [Documentation brief](https://github.com/ChapmIndustries/simulation-theory/blob/68f2b13f694d6d70f823cd690711f81adb6ac525/handoff/briefs/BRIEF_QE_Docs_v1934_v1048_ChatGPT_2026-12-29a.md) | [Roadmap v1.9.34](#changes-since-v1933) and [white paper v1.0.48](WHITEPAPER.md#changes-in-v1048). Scores unchanged. |
| Dec 29 | UD (review) | Grok | PA–PD | [Four assessments](reviews/REVIEW_PA-PD_UD_Grok_2026-12-29.md). The test suite missed four of 16 changes. |
| Dec 29 | UE (review) | Gemini | RM-H₂O, RM-3, XB-15 | [Physics review](reviews/REVIEW_RMH2O_RM3_XB15_UE_Gemini_2026-12-29.md). The hot box favours atoms. The mixture forecast still failed. |
| Dec 29 | RE | ChatGPT | [Documentation brief](https://github.com/ChapmIndustries/simulation-theory/blob/eae6914b52e2dda759067ea4c0fa4f1ad3ef352e/handoff/briefs/BRIEF_RE_Docs_v1935_v1049_ChatGPT_2026-12-29b.md) | [Roadmap v1.9.35](#changes-since-v1934) and [white paper v1.0.49](WHITEPAPER.md#changes-in-v1049). Scores unchanged. |
| Dec 29 | UF / UG | Grok / Gemini | [QA–QD](reviews/REVIEW_QA-QD_UF_Grok_2026-12-29.md) and [physical interpretation](reviews/REVIEW_RM5_RM6_RM4_XB16_UG_Gemini_2026-12-29.md) | One missed increment check. Proposed longer runs from both sides. |
| Dec 29 | RA | ChatGPT | [RM-7 plan](../runs/2026-12-29_rm7_REGISTRATION.md) and [forecast](../runs/2026-12-29_rm7_forecast.json) | [**FAIL**](../runs/2026-12-29_rm7.md). Both keys missed the mixture and water majority tests. End counts 39 and 31. |
| Dec 29 | RB | ChatGPT | [RM-8 plan](../runs/2026-12-29_reactive_md_rm8_REGISTRATION.md) | [**PASS**](../runs/2026-12-29_reactive_md_rm8.md). 278,528 admitted blocks. The 3.94× comparison changed implementations. |
| Dec 29 | RD | ChatGPT | [XB-17 plan](../runs/2026-12-29_xb17_first_impulse_REGISTRATION.md) | [**PASS**](../runs/2026-12-29_xb17_first_impulse.md). 48/48 charged rows. [Four boundary findings](reviews/VERIFY_UD_survivors_RD_2026-12-29.md) resolved separately. |
| Dec 29 | UH / UI | Grok / Gemini | [Code review](reviews/REVIEW_UH_RA-RD_Grok_2026-12-29.md) and [physics review](reviews/REVIEW_UI_RM7-RM8-XB17_Gemini_2026-12-29.md) | Two changes escaped the tests. The native forced-eight control measured 1.44×. |
| Dec 29 | SA | ChatGPT | [RM-9 plan](../runs/2026-12-29_rm9_REGISTRATION.md) and [forecast](../runs/2026-12-29_rm9_forecast.json) | [**FAIL**](../runs/2026-12-29_rm9.md). The gap was 32 at the end and 31.67 in the late means. |
| Dec 29 | SB | ChatGPT | [RM-10 plan](../runs/2026-12-29_reactive_md_rm10_REGISTRATION.md) | [**FAIL**](../runs/2026-12-29_reactive_md_rm10.md). Calibration and box checks passed. Both ignited count changes missed. |
| Dec 29 | SC | ChatGPT | [Independent comparison plan](../runs/2026-12-29_sc_clean_room_REGISTRATION.md) | [**PASS**](../runs/2026-12-29_sc_clean_room.md). Zero differences across six histories. [Empty-input disagreement](reviews/ERRATA_SC_HeatBath2_ReactiveMD06_2026-12-29.md) outside the comparison. |
| Dec 29 | SD | ChatGPT | [QuantumH2 plan](../runs/2026-12-29_quantum_h2_REGISTRATION.md) | [**Offline PASS**](../runs/2026-12-29_quantum_h2.md). A–C passed. [Hardware draft](QuantumH2_Hardware_DRAFT.md) unrun. |
| Dec 29 | TE | ChatGPT | [Evidence cutoff](https://github.com/ChapmIndustries/simulation-theory/tree/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db) | Roadmap v1.9.37 and [white paper v1.0.51](WHITEPAPER.md#changes-in-v1051) incorporate both rounds. |
| Dec 29 | TA | ChatGPT | [RM-11 plan](../runs/2026-12-29_reactive_md_rm11_REGISTRATION.md) and [replay](#rm-11-source) | **FAIL.** Six fits and eight stretches passed. Both late counts missed after ignition. |
| Dec 29 | TB | ChatGPT | [RM-12 plan](../runs/2026-12-29_rm12_REGISTRATION.md) | [**FAIL**](../runs/2026-12-29_rm12.md). None of three pairs met the endpoint or late agreement test. The RM-9 replay and barrier scan were exploratory. |
| Dec 29 | TC | ChatGPT | [Two-qubit plan](../runs/2026-12-29_quantum_h2_v02_REGISTRATION.md) | [**Offline PASS**](../runs/2026-12-29_quantum_h2_v02.md). All 512 simulated jobs passed. Hardware unrun. |
| Dec 29 | TD | ChatGPT | [Replay plan](../runs/2026-12-29_td_REGISTRATION.md) | [Shared laws](../runs/2026-12-29_td.md) preserved the sampled histories. The [archive](ARCHIVE.md#chemistry-laws-on-29-december-2026) identifies 14 retired files. |
| Dec 29 | UJ / UK | Grok / Gemini | [Software](reviews/REVIEW_SA-SD_UJ_Grok_2026-12-29.md) and [physics](reviews/REVIEW_RM9-RM10-QH2_UK_Gemini_2026-12-29.md) | [Review findings](WHITEPAPER.md#what-did-uj-and-uk-find) cover RM-9, RM-10 and the first QuantumH2 study. UJ also reviewed SC. |
| Dec 29 | VE | ChatGPT | [Evidence cutoff](https://github.com/ChapmIndustries/simulation-theory/tree/f3c79cc3bb82a885d0c19ab7f689236678cfc7e2) and [TA](#rm-11-source) | Roadmap v1.9.38 and [white paper v1.0.52](WHITEPAPER.md#changes-in-v1052). |
| Dec 29 | VA | ChatGPT | [RM-13 plan](../runs/2026-12-29_rm13_REGISTRATION.md) | [**FAIL**](../runs/2026-12-29_rm13.md). The v0.8 replay matched. v0.9 met all seven path targets but missed two of three changes in the gas. |
| Dec 29 | VB | ChatGPT | [RM-14 plan](../runs/2026-12-29_rm14_REGISTRATION.md) | [**FAIL**](../runs/2026-12-29_rm14.md). Lifetime and most frequent breakup passed. The count prediction failed. |
| Dec 29 | VC | ChatGPT | [QuantumHeH plan](../runs/2026-12-29_quantum_heh_REGISTRATION.md) | [**Offline FAIL**](../runs/2026-12-29_quantum_heh.md). No simulated job qualified. Hardware **HOLD, UNRUN**. |
| Dec 29 | VD | ChatGPT | [UJ regression plan](../runs/2026-12-29_vd_REGISTRATION.md) | [New tests](WHITEPAPER.md#which-errors-do-the-new-tests-catch) cover the ten changes that can affect results. Adding zero is the control. |
| Dec 29 | UL / UM | Grok / Gemini | [Software](reviews/REVIEW_UL_Grok_TB-TE_2026-12-29.md) and [physics](reviews/REVIEW_UM_Gemini_RM11-RM12-QH2_2026-12-29.md) | [Scoped reviews](WHITEPAPER.md#what-did-ul-and-um-find) of TD, TB, TC and the refit. Project ratings unchanged. |
| Dec 29 | WE | ChatGPT | [Evidence cutoff](https://github.com/ChapmIndustries/simulation-theory/tree/aa725ef34d509fe607f9554555cfdb56356916d7) | Roadmap v1.9.39 and [white paper v1.0.53](WHITEPAPER.md#changes-in-v1053). |
| Dec 29 | WA / RM-15 | ChatGPT | [Collision plan](../runs/2026-12-29_rm15_REGISTRATION.md) and [Claude’s replay](reviews/VERIFY_WA-WE_Claude_2026-12-30.md) | [**PASS** on the 1,500 K comparison](../runs/2026-12-29_rm15.md). TRANSFER met 6/7 against a minimum of five. Precision met for only 6/21 across all laws. |
| Dec 29 | WB / RM-16 | ChatGPT | [Matched encounters](../runs/2026-12-29_rm16_REGISTRATION.md) | [**FAIL**](../runs/2026-12-29_rm16.md). Direction passed. Neither rule produced a scored return. |
| Dec 29 | WC | ChatGPT | [QuantumHeH v0.2 plan](../runs/2026-12-29_quantum_heh_wc_REGISTRATION.md) | [**Offline FAIL**](../runs/2026-12-29_quantum_heh_wc.md). Both energies close in 99/512 jobs. None precise enough. Hardware **HOLD, UNRUN**. |
| Dec 30 | UN / UO | Grok / Gemini | [Software](reviews/REVIEW_UN_Grok_VA-VC_2026-12-30.md) and [physics](reviews/REVIEW_UO_Gemini_RM13-RM14-HeH_2026-12-30.md) | [Reviews of VA, VB and VC](WHITEPAPER.md#what-did-un-and-uo-check) and a partial check of the reference rates. |
| Dec 30 | XE | ChatGPT | [Evidence cutoff](https://github.com/ChapmIndustries/simulation-theory/tree/0cdfbb2adf578732ce10f5bca0122b088dcb7d5a) | Roadmap v1.9.40 and [white paper v1.0.54](WHITEPAPER.md#changes-in-v1054). |
| Dec 30 | XA / RM-17 | ChatGPT | [Saddle plan](../runs/2026-12-30_rm17_REGISTRATION.md) | [**FAIL**](../runs/2026-12-30_rm17.md). Five point matches against six required. Precision met on four. |
| Dec 30 | XB / RM-18 | ChatGPT | [Bath plan](../runs/2026-12-30_rm18_REGISTRATION.md) | [**PASS**](../runs/2026-12-30_rm18.md) for capped HO₂ duration at matched bulk temperature. [Rate sources](../src/simtheory/kinetics_reference.py) recorded separately. |
| Dec 30 | XC / WE-AB-3 | ChatGPT | [Frozen phase test](../runs/2026-12-30_gauge_walk_hw3_REGISTRATION.md) | [**Offline PASS**](../runs/2026-12-30_gauge_walk_hw3.md). No hardware run. |
| Dec 30 | XD | ChatGPT | [Independent replay plan](../runs/2026-12-30_xd_REGISTRATION.md) | [**FAIL**](../runs/2026-12-30_xd.md) at launch. Published clocks recover the labels. |
| Dec 30 | UP / UQ | Grok / Gemini | [Software](reviews/REVIEW_UP_Grok_WA-WC_2026-12-30.md) and [physics](reviews/REVIEW_UQ_Gemini_RM15-HeH_2026-12-30.md) | [Scope and findings](WHITEPAPER.md#what-did-up-and-uq-check). |
| Dec 30 | YA / RM-19 | ChatGPT | [Protocol](../runs/2026-12-30_rm19_REGISTRATION.md) and [law](../runs/2026-12-30_rm19_LAW.md) | [**FAIL**](../runs/2026-12-30_rm19.md). Both rate checks passed. COUPLED missed the required product ratio. The longer replay used TRANSFER alone. |
| Dec 30 | YB → ZA / RM-20 | ChatGPT | [Original plan](../runs/2026-12-30_rm20_REGISTRATION.md) and [integrated IDs](../runs/2026-12-30_rm20.md#integration-on-the-rm-19-base) | [**Point PASS**](#can-an-oh-group-make-water) on OH + HO₂. The argon trend remains unresolved. |
| Dec 30 | YC | ChatGPT | [Replay plan](../runs/2026-12-30_yc_REGISTRATION.md) | [**Offline PASS**](../runs/2026-12-30_yc.md) on the signed phase. The programs agreed on status and product mask in [456/456 cases](../runs/2026-12-30_yc_summary.tsv). |
| Dec 30 | YD | ChatGPT | [UP test plan](../runs/2026-12-30_yd_REGISTRATION.md) | [Four of four detected](https://drive.google.com/file/d/1FvPflc7o9PTMBfSmMvNoEygpAnAqlEx8/view?usp=drivesdk) by [Python tests](../tests/test_rm15.py) without the compiled observer. Roadmap v1.9.41 and [white paper v1.0.55](WHITEPAPER.md#changes-in-v1055). |
| Dec 30 | UR / US | Grok / Gemini | [Software](reviews/REVIEW_XA-XD_Collection_UR_Grok_2026-12-30.md) and [physics](reviews/REVIEW_RM16-18_hw3_US_Gemini_2026-12-30.md) | [Review findings](WHITEPAPER.md#what-did-ur-and-us-find). No change to the project ratings. |
| Dec 30 | ZB / RM-21 | ChatGPT | [Decision table](../runs/2026-12-30_rm21_gate.tsv) and [Claude’s replay](reviews/VERIFY_ZA-ZE_Claude_2026-12-30.md) | [**FAIL**](#did-spin-weighting-help) on the rate of making two OH groups and their frequency relative to abstraction. |
| Dec 30 | ZE / RM-22 | ChatGPT | [Plan](../runs/2026-12-30_rm22_REGISTRATION.md) and [box data](../runs/2026-12-30_rm22_cells.tsv) | [Temperature **PASS**, buffered HO₂ **FAIL**, escape **UNRESOLVED**](#what-if-hydrogen-and-oxygen-share-the-same-temperature). |
| Dec 30 | ZD / WE-AB-4 | ChatGPT | [Plan](../runs/2026-12-30_gauge_walk_hw4_REGISTRATION.md) and [Claude’s replay](reviews/VERIFY_ZA-ZE_Claude_2026-12-30.md) | [**Offline PASS**](#we-ab-4-where-did-the-walker-go). Hardware **HOLD**. |
| Dec 30 | UT | Grok | [Collection review](reviews/REVIEW_YA-YD_Collection_UT_Grok_2026-12-30.md) and [native check](reviews/VERIFY_ZA-ZE_Claude_2026-12-30.md) | [Three test gaps](WHITEPAPER.md#what-escaped-the-ut-tests) were later caught by AC. The command-line P1 was fixed before collection. |
| Dec 30 | AB / RM-23 | ChatGPT | [Plan](../runs/2026-12-30_rm23_REGISTRATION.md) and [Claude’s rerun](reviews/VERIFY_AA-AD_ZC_Claude_2026-12-30.md) | [**FAIL**](#how-often-does-nitric-oxide-form). Two of three requirements passed. The N + O₂ rate was 33.9 times the reference at 2,500 K. |
| Dec 30 | AA / WE-AB-4 | ChatGPT | [Offline check](../runs/2026-12-30_gauge_walk_hw4_AA_GO_HOLD.md) | [**Zero differences**](#we-ab-4-where-did-the-walker-go). Numerical GO for one Fez candidate. Hardware **HOLD**. |
| Dec 30 | AC | ChatGPT | [Replay table](../runs/2026-12-30_ac.tsv) and [verification](reviews/VERIFY_AA-AD_ZC_Claude_2026-12-30.md) | [**Zero differences**](#can-we-check-the-forces-step-by-step) in two force additions. All three UT changes detected. |
| Dec 30 | AD / ZC | ChatGPT, Claude | [Integration record](reviews/VERIFY_AA-AD_ZC_Claude_2026-12-30.md) | [Previous documents](#changes-since-v1942) and shared chemistry routines. [ZC](https://drive.google.com/file/d/1Mva6XexEwmQm1BnhyUiyFucJBepVPPD9/view?usp=drivesdk) reports detection of the seven UR changes before integration. |
| Dec 30 | UV / UW | Grok / Gemini | [Software](reviews/REVIEW_ZA-ZE_Collection_UV_Grok_2026-12-30.md) and [physics](reviews/REVIEW_RM20-22_Zeldovich_UW_Gemini_2026-12-30.md) | [Review findings](WHITEPAPER.md#what-did-uv-and-uw-change) informed the next tests. Scores apply to the parts reviewed. |
| Dec 30 | BA / RM-24 | ChatGPT | [Electronic weights](../runs/2026-12-30_rm24.md) and [UY](reviews/REVIEW_RM-23_UY_Gemini_2026-12-30.md) | **FAIL**. N + O₂ still ran at 5.65 times the evaluated rate. |
| Dec 30 | BA / RM-24b | ChatGPT | [Separate plan](../runs/2026-12-30_rm24b_REGISTRATION.md) and [decision](../runs/2026-12-30_rm24b_gate.tsv) | [**PASS at 2,500 K**](#what-brought-both-rates-into-range). Both NO rates met the factor-of-three requirement. |
| Dec 30 | BB / RM-25 | ChatGPT | [Matched encounters](../runs/2026-12-30_rm25.md) | [**FAIL**](#did-more-contacts-make-enough-oh) on both split rate and branching. |
| Dec 30 | BC | ChatGPT | [Offline preflight](../tests/test_hw4_preflight.py) and [UV follow-up](https://drive.google.com/file/d/1XR_AKCaGzjXUtf8YRlUgtHRUdjtFsPWw/view?usp=drivesdk) | **Numerical GO only**. Hardware **HOLD**. The targeted checks detect all six specified UV edits. |
| Dec 30 | BE | ChatGPT | [Independent replay](../runs/2026-12-30_be.md) | [**FAIL**](#why-did-the-kicks-disagree) on exact kicks and paths. All sampled outcomes agreed. |
| Dec 30 | UX / UY | Grok / Gemini | [Code](reviews/REVIEW_AA-AD_ZC_Collection_UX_Grok_2026-12-30.md) and [kinetics](reviews/REVIEW_RM-23_UY_Gemini_2026-12-30.md) | [Review findings](WHITEPAPER.md#what-did-ux-and-uy-check) apply to the parts reviewed. |
| Dec 30 | CA / RM-26 | ChatGPT | [Hot-air box](../runs/2026-12-30_rm26.md) | [**FAIL**](#why-did-zero-and-one-both-fail) at both temperatures. No whole count could pass. The positive control formed NO. |
| Dec 30 | CB / law 15 | ChatGPT | [Erratum](drafts/PROPOSAL_NITROGEN_ZELDOVICH.md#erratum-2026-12-30) and [replay](../runs/2026-12-30_cb.md) | [**PASS**](#why-did-the-kicks-disagree) on the clarified arithmetic. All five UX edits now trigger assertions. |
| Dec 30 | CC / RM-27 | ChatGPT | [Carbon study](../runs/2026-12-30_rm27.md) | [**FAIL HIGH**](#how-often-did-carbon-dioxide-form) for CO + OH despite bound, linear CO₂. |
| Dec 30 | CD | ChatGPT | [Roadmap](https://github.com/ChapmIndustries/simulation-theory/blob/8ca7460f88b832d4475a3c7854bc6b3858e4d163/docs/ROADMAP.md) and [white paper](https://github.com/ChapmIndustries/simulation-theory/blob/8ca7460f88b832d4475a3c7854bc6b3858e4d163/docs/WHITEPAPER.md) | Documented BA–BE and the UX and UY reviews. |
| Dec 30 | CE / WE-AB-4 | ChatGPT | [Calibration preflight](../runs/2026-12-30_hw4_ce.md) | [**HOLD**](#we-ab-4-where-did-the-walker-go) for both jobs. Offline review complete. No QPU time used. |
| Dec 31 | CF / CG | Grok / Gemini | [Software](reviews/REVIEW_BA-BE_Collection_CF_Grok_2026-12-30.md) and [physics](reviews/REVIEW_RM24-25_CG_Gemini_2026-12-30.md) | [Reviews completed](#what-did-cf-and-cg-find). Scores apply to the parts reviewed. |
| Dec 31 | DA / RM-28 | ChatGPT | [Rates and slopes](../runs/2026-12-31_rm28.md) | [**PASS**](#how-did-the-no-rates-change-with-temperature) on all eight raw checks. Reused launches. |
| Dec 31 | DB / RM-27b | ChatGPT | [Two saddles](../runs/2026-12-31_rm27b.md) | [**FAIL**](#what-did-law-19-fix) on the lower temperature interval and HOCO residence. |
| Dec 31 | DC / RM-29 | ChatGPT | [Paired deadlines](../runs/2026-12-31_rm29.md) | [Low branching confirmed](#did-waiting-longer-produce-more-oh) at 1,500 K. RM-25 remains a failure. |
| Dec 31 | DD / RM-26b | ChatGPT | [Eight boxes](../runs/2026-12-31_rm26b.md) | [**FAIL LOW**](#how-much-no-stayed-in-the-gas). Eleven retained NO against 17–66 required. |
| Dec 31 | DE | ChatGPT | [Roadmap](https://github.com/ChapmIndustries/simulation-theory/blob/3a3a03ff401ea96b0a589a39f0175fd1cf5bcf87/docs/ROADMAP.md) and [white paper](https://github.com/ChapmIndustries/simulation-theory/blob/3a3a03ff401ea96b0a589a39f0175fd1cf5bcf87/docs/WHITEPAPER.md) | Recorded CA–CE and the CF and CG reviews. |
| Dec 31 | DF / DG | Grok / Gemini | [Software](reviews/REVIEW_CA-CE_Collection_DF_Grok_2026-12-31.md) and [physics](reviews/REVIEW_RM26-27_DG_Gemini_2026-12-31.md) | [Earlier work reviewed](#what-did-df-and-dg-review). Scores apply to the parts reviewed. |
| Dec 31 | EA / RM-27c | ChatGPT | [HOCO path](../runs/2026-12-31_rm27c.md) | [**FAIL**](#what-did-law-20-change). All rates in range, slope too steep, cold median unresolved. |
| Dec 31 | EB / RM-26c | ChatGPT | [Seeded gas](../runs/2026-12-31_rm26c.md) | [**PASS**](#when-did-the-box-match-the-rate) on early net formation at both temperatures. |
| Dec 31 | EC | ChatGPT | [Replay addendum](../runs/2026-12-31_ec_REGISTRATION_ADDENDUM.md) | [One live reference](#which-reference-is-live). BE and CB keep their separate decisions. |
| Dec 31 | ED | ChatGPT | [Roadmap](https://github.com/ChapmIndustries/simulation-theory/blob/5d05fd0e60a4b13bc29466ef2ddae3d65ec04fec/docs/ROADMAP.md) and [white paper](https://github.com/ChapmIndustries/simulation-theory/blob/5d05fd0e60a4b13bc29466ef2ddae3d65ec04fec/docs/WHITEPAPER.md) | Recorded DA–DE and the DF and DG reviews. |
| Dec 31 | EE / RM-30 | ChatGPT | [Reverse reactions](../runs/2026-12-31_rm30.md) | [**FAIL**](#why-does-detailed-balance-matter). Both N + NO points passed and both O + NO points failed. |
| Dec 31 | EF / EG | Grok / Gemini | [Software](reviews/REVIEW_EF_Grok_2026-12-31.md) and [physics](reviews/REVIEW_EG_Gemini_2026-12-31.md) | [Reviews of the preceding work](#what-did-ef-and-eg-review). |
| Dec 31 | FA / RM-27d | ChatGPT | [Longer CO + OH observations](../runs/2026-12-31_rm27d.md) | [**FAIL**](#where-did-the-352-hoco-groups-go) only on the cold median. All 352 HOCO cases resolved. |
| Dec 31 | FB / RM-31 | ChatGPT | [Law 21](../runs/2026-12-31_rm31.md) | [**PASS**](#can-one-barrier-work-both-ways) on six forward rates, four balance points and 64 returns. One slope remains poor. |
| Dec 31 | FC | ChatGPT | [Tests and energy comparisons](../runs/2026-12-31_fc.md) | Caught all five EF changes. The [OH shortfall](#why-are-there-too-few-oh-pairs) has several possible causes. |
| Dec 31 | FD | ChatGPT | [Roadmap](https://github.com/ChapmIndustries/simulation-theory/blob/0ab0d45339e46bd02bf667bee81b1cb6ed9f0f5c/docs/ROADMAP.md) and [white paper](https://github.com/ChapmIndustries/simulation-theory/blob/0ab0d45339e46bd02bf667bee81b1cb6ed9f0f5c/docs/WHITEPAPER.md) | Recorded EA–EE and the EF and EG reviews. |
| Dec 31 | FE / RM-32 | ChatGPT | [Isolated gas](../runs/2026-12-31_rm32.md) | [**INCONCLUSIVE**](#why-did-the-gas-get-so-hot) for equilibrium. Both temperature and stability checks failed. |
| Dec 31 | FF / FG | Grok / Gemini | [Software](reviews/REVIEW_FF_Grok_2026-12-31.md) and [physics](reviews/REVIEW_FG_Gemini_2026-12-31.md) | [Scores for the preceding collection](#what-did-ff-and-fg-review). |
| Dec 31 | GA / RM-33 | ChatGPT | [Gas with a heat bath](../runs/2026-12-31_rm33.md) | [**INCONCLUSIVE**](#how-can-no-form-without-a-counted-exchange). Temperature and NO abundance passed. The exchange count was too low. |
| Dec 31 | GB / RM-34 | ChatGPT | [Law 22](../runs/2026-12-31_rm34.md) | [**PASS**](#why-carry-an-electronic-label) on all 12 kinetic checks and 64 labelled returns in isolated collisions. |
| Dec 31 | GC | ChatGPT | [Independent law 21 implementation](../runs/2026-12-31_gc_clean_room.md) | [**PASS**](#can-another-program-follow-law-21). Zero differences across 65,856 blocks. Caught 20 of 20 changes. |
| Dec 31 | GD | ChatGPT | [Roadmap](https://github.com/ChapmIndustries/simulation-theory/blob/ee0b5fa95f5b8e8b7d1e8f92cdcea9592817777c/docs/ROADMAP.md) and [white paper](https://github.com/ChapmIndustries/simulation-theory/blob/ee0b5fa95f5b8e8b7d1e8f92cdcea9592817777c/docs/WHITEPAPER.md) | Recorded FA–FE and the FF and FG reviews. |
| Dec 31 | GE / RM-27e | ChatGPT | [Fresh CO + OH sample](../runs/2026-12-31_rm27e.md) | [**INCONCLUSIVE**](#how-long-should-hoco-last) against published lifetimes and product fractions. The temperature slope passed. |
| Dec 31 | GF / GG | Grok / Gemini | [Software](reviews/REVIEW_FA-FE_Collection_GF_Grok_2026-12-31.md) and [physics](reviews/REVIEW_RM31_RM27d_RM32_GG_Gemini_2026-12-31.md) | [Reviews of FA–FE](#what-did-gf-and-gg-review). |
| Dec 31 | HA / RM-35 | ChatGPT | [Exchange cell](../runs/2026-12-31_rm35.md) | [**PASS**](#can-two-starts-reach-the-same-no-count) at 4,500 K. A separate replay kept 0/6 original product assignments. |
| Dec 31 | HB | ChatGPT | [Independent law 22 implementation](../runs/2026-12-31_hb_clean_room.md) | [**PASS**](#can-another-program-follow-law-22) on 1,088 local cases and 64 round trips. Two earlier GF edits proved equivalent. |
| Dec 31 | HC / RM-36 | ChatGPT | [Mixed gas](../runs/2026-12-31_rm36.md) | [**FAIL**](#where-did-the-extra-carbon-dioxide-come-from) on four of twelve counts despite exact replay. |
| Dec 31 | HD | ChatGPT | [Roadmap](https://github.com/ChapmIndustries/simulation-theory/blob/0f5706e345814574d52908c474a83f7cb6426ad9/docs/ROADMAP.md) and [white paper](https://github.com/ChapmIndustries/simulation-theory/blob/0f5706e345814574d52908c474a83f7cb6426ad9/docs/WHITEPAPER.md) | Recorded GA–GE and the GF and GG reviews. |
| Dec 31 | HE / RM-37 | ChatGPT | [Ions and fields](../runs/2026-12-31_rm37_chem_em.md) | [**Combined test 4 PASS**](#can-ions-set-the-pace-of-a-wave) for both cold oscillations. |
| Dec 31 collection | HF / HG | Grok / Gemini | [Software](reviews/REVIEW_GA-GE_Collection_HF_Grok_2026-12-31.md) and [physics](reviews/REVIEW_RM34_RM33_RM27e_HG_Gemini_2026-12-31.md) | [Reviews of GA–GE](#what-did-hf-and-hg-review). |
| Dec 31 | IA / RM-38 | ChatGPT | [Cooler cells](../runs/2026-12-31_rm38.md) | [**PASS** at both temperatures](#do-cooler-cells-agree). [JB](#what-changed-at-2500-k) revisited the rate comparison. |
| Dec 31 | IB / RM-36b | ChatGPT | [Matched gas](../runs/2026-12-31_rm36b.md) | [**FAIL**](#did-the-barrier-fix-the-mixture) despite seven passing CO₂ checks. |
| Dec 31 | IC / ChemistryEM | ChatGPT | [Independent replay](../runs/2026-12-31_rm39.md#independent-implementation) | **PASS**, 0 differences in 9,600 transitions. |
| Dec 31 | IC / RM-39 | ChatGPT | [Radiative capture](../runs/2026-12-31_rm39.md) | [**FAIL** on energy transfer](#could-the-ions-escape), 9/10 groups passed. |
| Dec 31 | ID | ChatGPT | [Roadmap](https://github.com/ChapmIndustries/simulation-theory/blob/0a7734f6d54ee410efebf9ba95252d33e87d07e8/docs/ROADMAP.md) and [white paper](https://github.com/ChapmIndustries/simulation-theory/blob/0a7734f6d54ee410efebf9ba95252d33e87d07e8/docs/WHITEPAPER.md) | Recorded HA–HE and the HF and HG reviews. |
| Dec 31 | IE / RM-27f | ChatGPT | [Prepared HOCO](../runs/2026-12-31_rm27f.md) | [**FAIL** on decay](#how-fast-does-prepared-hoco-break-apart). Branching **INCONCLUSIVE**. |
| Jan 1 | IF / IG | Grok / Gemini | [Software](reviews/REVIEW_IF_Grok_ReviewCollection_2026-12-31f.md) and [physics](reviews/REVIEW_IG_Gemini_RM35-37_2026-12-31f.md) | [Reviews of HA–HE](#what-did-if-and-ig-review). |
| Jan 1 | JA / RM-36c | ChatGPT | [Four matched starts](../runs/2027-01-01_rm36c.md) | [**FAIL**](#did-the-rates-predict-the-mixture), 9/12 each for laws 24 and 25. |
| Jan 1 | JB / RM-38b | ChatGPT | [NO cells and independent rates](../runs/2027-01-01_rm38b.md) | [**FAIL** at 2,500 K](#what-changed-at-2500-k). The 4,500 K control passed. |
| Jan 1 | JC / RM-39b | ChatGPT | [Capture with smaller steps](../runs/2027-01-01_rm39b.md) | [**PASS** on two grids](#did-light-carry-the-energy-away). The earlier drift failure stands. |
| Jan 1 | JD | ChatGPT | [Roadmap v1.9.52](#changes-since-v1951) and [white paper v1.0.66](WHITEPAPER.md#changes-in-v1066) | Recorded IA–IE and reviews IF and IG. |
| Jan 1 | JE / RM-27g | ChatGPT | [HOCO escape](../runs/2027-01-01_rm27g.md) | [**FAIL**](#did-hoco-break-apart-fast-enough) on decay and the thermal slope. |
| Jan 1 | JF | Grok | [Software review](reviews/REVIEW_JF_Grok_ReviewCollection_2027-01-01a.md) | [One change went undetected](#what-did-jf-find) in IA–IE. |
| Jan 1 | PR 151 | Claude | [Valence chamber](https://github.com/ChapmIndustries/simulation-theory/blob/769fa898d611b0726d5f98d76c1bc491acd23515/runs/2027-01-01_nature_chamber.md) | [Methane and ammonia](#how-many-hydrogens-can-one-atom-hold) formed in a separate, unscored demonstration. |
| Jan 1 | KA / RM-36d | ChatGPT | [Atom histories](../runs/2027-01-01_rm36d.md) | [Diagnosis](#which-routes-did-the-forecast-miss). Keep law 25 experimental and RM-36c at 9/12. |
| Jan 1 | KB / RM-27h | ChatGPT | [Fresh HOCO groups](../runs/2027-01-01_rm27h.md) | [Classical **PASS**](#why-does-the-hoco-reference-matter). The ZPE-stripped comparison leaves the quantum **FAIL** in place. |
| Jan 1 | KC / RM-40 | ChatGPT | [Ion pair](../runs/2027-01-01_rm40.md) | [**PASS**](#how-often-did-the-pair-stay-together) on three grids in a classical 2D model. Capture in 32 of 48 seeded launches. |
| Jan 1 | KD | ChatGPT | [Roadmap v1.9.53](#changes-since-v1952) and [white paper v1.0.67](WHITEPAPER.md#changes-in-v1067) | Recorded JA–JE, the chamber demonstration and JF. |
| Jan 1 | KE | ChatGPT | [Independent law 27 calculation](../handoff/patches/KE_valence_clean_room_2027-01-01b/2027-01-01_valence_clean_room.md) | [Exact reproduction **FAIL**](#what-did-the-extra-hydrogen-do) from the original wording. Rounding order explains all differences. |
| Jan 1 | KF / KG | Grok / Gemini | [Software](reviews/REVIEW_KF_Grok_ReviewCollection_2027-01-01b.md) and [physics](reviews/REVIEW_KG_Gemini_2027-01-01b.md) | [Scores for the preceding studies](#what-did-kf-and-kg-review). KF’s tests missed three changes. |
| Jan 1 | LA / RM-36e | ChatGPT | [Revised forecast](../runs/2027-01-01_rm36e.md) | [**FAIL**](#why-did-the-mixture-still-fail), late NO low on replay and on four fresh draws. |
| Jan 1 | LB / RM-41 | ChatGPT | [PR 151 methane](../handoff/patches/LB_2027-01-01c/runs_2027-01-01_rm41.md.txt) | [**FAIL**](#who-can-take-hydrogen-from-methane) for OH, H and O. |
| Jan 1 | LC / RM-42 | ChatGPT | [Absorbing boundaries](../runs/2027-01-01_rm42.md) | [**PASS**](#when-could-an-echo-return) for the first 720 ticks. |
| Jan 1 | LD | ChatGPT | [Roadmap v1.9.54](#changes-since-v1953) and [white paper v1.0.68](WHITEPAPER.md#changes-in-v1068) | Recorded KA–KE, KF and KG. |
| Jan 1 | LE / RM-43 | ChatGPT | [PR 151 binding energies](../handoff/patches/LE_2027-01-01c/runs_2027-01-01_rm43.md.txt) | [**FAIL**](#how-well-do-the-binding-energies-transfer) on acetylene. Two other identities lost. |
| Jan 1 | LF / LG | Grok / Gemini | [Software](reviews/REVIEW_KA-KC_Collection_LF_Grok_2027-01-01.md) and [physics](reviews/REVIEW_RM36d_RM27h_RM40_LG_Gemini_2027-01-01.md) | [Earlier studies reviewed](#what-did-lf-and-lg-review). |
| Jan 1 | MA / RM-44 | ChatGPT | [PR 151 patch](../handoff/patches/MA-ME_2027-01-01d/0001-land-MA-ME-on-PR151-7f1ba65.patch) | [**PASS**](#can-we-predict-the-energy-of-eight-new-molecules) on 8/8 held-out static energies and identities under law 28 ([static energies only until fixed](#why-restrict-the-rule-to-static-energies)). |
| Jan 1 | MB / RM-36f | ChatGPT | [Law 25 reactions](../runs/2027-01-01_rm36f.md) | [**FAIL**](#where-did-the-free-nitrogen-go) on isolated NO loss rates. N + OH had the largest formation deficit. |
| Jan 1 | MC / RM-45 | ChatGPT | [Longer runs](../runs/2027-01-01_rm45.md) | [**Primary FAIL**](#why-did-three-runs-stop) on completion. Five LF edits caught. |
| Jan 1 | MD | ChatGPT | [Roadmap v1.9.55](#changes-since-v1954) and [white paper v1.0.69](WHITEPAPER.md#changes-in-v1069) | Recorded LA–LE, LF and LG. |
| Jan 1 | ME / RM-46 | ChatGPT | [PR 151 patch](../handoff/patches/MA-ME_2027-01-01d/0001-land-MA-ME-on-PR151-7f1ba65.patch) | [**FAIL**](#can-the-barriers-explain-the-rate-errors) on the law 27 rate explanation for O. |
| Jan 1 | MF / MG | Grok / Gemini | [Software](reviews/REVIEW_LA-LE_Collection_MF_Grok_2027-01-01.md) and [physics](reviews/REVIEW_RM36e-43_MG_Gemini_2027-01-01.md) | [Earlier studies reviewed](#what-did-mf-and-mg-review). |
| Jan 1 | NA / RM-47 | ChatGPT | [PR 151 patch](#what-did-fitting-the-methane-barriers-change) | **FAIL** on joint kinetics. Law 29 remains experimental. |
| Jan 1 | NB | ChatGPT | [Clean-room check](https://github.com/ChapmIndustries/simulation-theory/blob/3870a0bd73f476bd6ca9c1f85c25b81e32265f14/handoff/patches/NA-NB_2027-01-01e/0002-Land-NB-CONTRACT_BondOrderValence_v0.1-clean-room-im.patch#L1902-L1945) | **PASS** on 100 initial frames and 4,096 random graphs. [Static energies only until fixed](#why-restrict-the-rule-to-static-energies). |
| Jan 1 | NC / RM-36g | ChatGPT | [Nitrogen competition](../runs/2027-01-01_rm36g.md) | [**FAIL**](#did-slower-no-loss-restore-the-count) in two of three groups. Law 30 remains experimental. |
| Jan 1 | ND | ChatGPT | [Roadmap v1.9.56](#changes-since-v1955) and [white paper v1.0.70](WHITEPAPER.md#changes-in-v1070) | Recorded MA–ME, MF and MG. |
| Jan 1 | NE / RM-45b | ChatGPT | [Original offset absorbers](../runs/2027-01-01_rm45b.md) | [Motion and net return **PASS**, isolated pulse **FAIL**](#how-much-of-the-wave-came-back). |
| Jan 1 | NF / NG | Grok / Gemini | [Software and physics reviews](#what-did-nf-and-ng-review) | [HOCO and CO entry defects](#why-restrict-the-rule-to-static-energies), nine surviving changes in NF’s selected tests. |
| Jan 1 | NH | ChatGPT | [PR 156](https://github.com/ChapmIndustries/simulation-theory/pull/156) | Shared helpers now live in [mixed_box_core](../src/simtheory/mixed_box_core.py) and [mixed_sources_core](../src/simtheory/mixed_sources_core.py). |
| Jan 2 | OA | ChatGPT | [Port and replays](../runs/2027-01-02_oa.md) | **Engineering PASS** on 43 tables. RM-36g remains **FAIL**. |
| Jan 2 | OB / RM-48 | ChatGPT | [PR 151 patch](../handoff/patches/OB_2027-01-02a/0001-Land-OB-law-31-CO_ENTRY-0x434D001E-fixes-law-28-HOCO.patch) | [**Static PASS**](#what-did-the-co-entry-repair-change). H entry remains high. |
| Jan 2 | OC / RM-49 | ChatGPT | [3D field contract](contracts/CONTRACT_LatticeEM3D_v0.1.md) | [**PASS**](#how-will-the-ledger-handle-light-in-three-dimensions) on three panels. Magnetic divergence can arise. |
| Jan 2 | OD | ChatGPT | [Roadmap v1.9.57](#changes-since-v1956) and [white paper v1.0.71](WHITEPAPER.md#changes-in-v1071) | Recorded the methane fit, NO shortfall and planar echo. |
| Jan 2 | OE / RM-45c | ChatGPT | [Resistive boundary](../runs/2027-01-02_rm45c.md) | [**PASS**](#what-changed-at-the-resistive-boundary) on pulse, flux and finite capture. |
| Jan 2 | OF / OG | Grok / Gemini | [Software and physics reviews](#what-did-of-and-og-review) | Eight edits escaped the original tests. One is now caught. Test methane barriers on new reactions. |
| Jan 2 | PA / RM-50 | ChatGPT | [3D ion pair](../runs/2027-01-02_rm50.md) | [Capture **FAIL**](#why-did-the-pair-escape-in-three-dimensions). Radiation and planar checks passed. |
| Jan 2 | PB / RM-49b | ChatGPT | [Shared-edge field](../runs/2027-01-02_rm49b.md) | [**PASS**](#which-field-should-a-new-run-use) on all four checks. Exact magnetic balance is now available. |
| Jan 2 | PC / RM-51 | ChatGPT | [PR 151 patch](../handoff/patches/PC_2027-01-02b/0001-Land-PC-RM-51-held-out-barrier-panel-on-laws-28-29-3.patch) | [**FAIL**](#how-high-is-the-barrier-for-ammonia) on the ammonia barrier and the eight paths. |
| Jan 2 | PD | ChatGPT | [Roadmap v1.9.58](#changes-since-v1957) and [white paper v1.0.72](WHITEPAPER.md#changes-in-v1072) | Recorded the OA port, RM-45c, RM-48 and RM-49. |
| Jan 2 | PE / RM-52 | ChatGPT | [Nitrogen reactions](../runs/2027-01-02_rm52.md) | [**FAIL**](#what-removed-the-free-nitrogen) on three isolated rates. |
| Jan 2 | PF / PG | Grok / Gemini | [Reviews](#what-did-pf-and-pg-review) | Keep law 31 out of mixed boxes. Check the launch distribution. |
| Jan 2 | QA / RM-53 | ChatGPT | [3D launch grid](../runs/2027-01-02_rm53_summary.tsv) | [**PASS**](#when-do-two-ions-stay-together) for finite capture. Keep the single-cell qualification. |
| Jan 2 | QB | ChatGPT | [Regression checks](../runs/2027-01-02_qb.md) | Nine PF changes detected. Magnetic divergence stayed zero under v0.2 even in the weak-field run. |
| Jan 2 | QC / RM-54 | ChatGPT | [PR 151 patch](../handoff/patches/QC_2027-01-02c/0001-Land-QC-law-32-VALENCE_SCREEN-experimental-RM-54-reg.patch) | [**FAIL**](#what-did-law-32-fix) on saddle coverage. Law 32 remains experimental. |
| Jan 2 | QD | ChatGPT | [Roadmap v1.9.59](#changes-since-v1958) and [white paper v1.0.73](WHITEPAPER.md#changes-in-v1073) | Recorded RM-49b to RM-52 and PF/PG. |
| Jan 2 | QE / RM-55 | ChatGPT | [Nitrogen balance](../runs/2027-01-02_rm55_budget.tsv) | [**FAIL**](#did-law-33-leave-enough-free-nitrogen) on atomic-N recombination and both complete NO groups. |
| Jan 2 | QF / QG | Grok / Gemini | [Reviews](#what-did-qf-and-qg-review) | Flagged the ion self-force and high N–H–H barrier. [Verification scope](reviews/VERIFY_QA-QE_Claude_2027-01-02.md). |
| Jan 3 | SCH2 | Grok (draft), Claude (code and run) | Grok (implementation), Gemini (wording) | **Schwinger second device. Registered FAIL**, finished Dec 24. After freeze `b4a3ba4` and [Chris’s typed approval](../runs/2026-12-24_schwinger_v2_ibm_fez.md), one job ran on IBM Fez, excluding Kingston. With the same margins, 16 of 17 checks passed and one failed, test C at tick 6. [Audit](../runs/quantum/2026-12-24_schwinger_v2_ibm.check_output.log) and [review limits](#two-different-hardware-decisions). Both device registrations are closed. |
| Jan 3 | NOISE | ChatGPT (draft), Claude | Grok, Gemini | **Classical noise control**, finished Dec 24. After [Grok’s review](../handoff/reviews/REVIEW_NoiseControlFreeze_Grok_2026-12-24.md), [Gemini’s three edits](../handoff/reviews/REVIEW_NoiseControl_WP1.0.23_Roadmap1.9.9_Gemini_2026-12-24.md) and [freeze](../runs/2026-12-24_schwinger_noise_REGISTRATION_DRAFT.md), [all seven rows](../runs/quantum/schwinger-n4-noise-v1/run_output.log) were published. Four IBM snapshots passed 17/17. On Fez circuits with only two-qubit noise, 0.002 and 0.004 passed 17/17. The [lowest tested failure](../runs/2026-12-24_schwinger_noise_v1_RESULT.md) was 0.008 (10/17). All three passing would give NONE. Any missing or invalid row means no decision. No quantum time was used. |
| Jan 5 | EM2 | ChatGPT (TB) | [Grok SH](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a028ccf49e578be5408ff611bb75cb4978/handoff/reviews/REVIEW_PR108_Grok_SH_2026-12-25.md), Gemini SI | **Both densities passed the local prediction**, finished Dec 25. The [slab](../runs/2026-12-25_lattice_em_plasma.md) oscillated for 4,096 ticks at each density. Token totals and Gauss checks were exact. Peak fractional energy drift reached 9.35113 × 10⁻⁶ and 8.30359 × 10⁻⁶. No external registration. |
| Jan 9 | AB | ChatGPT (TC) | [Grok SH](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a028ccf49e578be5408ff611bb75cb4978/handoff/reviews/REVIEW_PR108_Grok_SH_2026-12-25.md), Gemini SI | **12/12 exact in software**, finished Dec 25. The [Aharonov–Bohm walk](../runs/2026-12-25_walk_aharonov_bohm.md) reproduced the [tick-9 predictions](../runs/2026-12-25_walk_aharonov_bohm_REGISTRATION.md) in a fixed EM snapshot. [UA-1](#fields-and-the-quantum-walk) tests a changing field separately. |

### Upcoming checks

**Evidence through `51818d7`, 2 January 2027.** [Completed work](#finished-results) includes RM-53 through RM-55. The R assignments below are plans only. The [Fez audit](#we-ab-1-can-one-qubit-show-the-switch) still needs provider evidence. [WE-AB-2](#we-ab-2-can-we-keep-track-of-position), [WE-AB-3](#we-ab-3-which-way-did-the-phase-turn) and [WE-AB-4](#we-ab-4-where-did-the-walker-go) have separate plans. None has run on hardware. The January AB entry in the earlier schedule concerns magnetic flux.

The [older gas extension](../runs/2026-12-31_rm33long_REGISTRATION.md) has its own plan.

| Target | ID | Builder | Independent reviewer | Required evidence |
| --- | --- | --- | --- | --- |
| Assigned | [RA · RM-56](https://github.com/ChapmIndustries/simulation-theory/blob/3afb233d10b025486f1dfecf0db355316fd792cc/handoff/briefs/BRIEF_RA_ChatGPT_2027-01-02d.md) | ChatGPT | Pending | Check [zero self-force](#can-an-ion-push-itself) across a cell and attraction at 1–6 cells along axes and diagonals. Require agreement within 15% of the discrete reference from two cells out. Preserve old replays and repeat the RM-53 grid on the proposed coupling. |
| Assigned | [RB · RM-57](https://github.com/ChapmIndustries/simulation-theory/blob/3afb233d10b025486f1dfecf0db355316fd792cc/handoff/briefs/BRIEF_RB_ChatGPT_2027-01-02d.md) | ChatGPT | Pending | Diagnose [law 33](#did-law-33-leave-enough-free-nitrogen) on straight and bent paths. Check third-body energy transfer, the two H-transfer rates and two recombination rates at 2,000 K. Retest NO at 16–63 per full group. |
| Assigned | [RC · software checks](https://github.com/ChapmIndustries/simulation-theory/blob/3afb233d10b025486f1dfecf0db355316fd792cc/handoff/briefs/BRIEF_RC_ChatGPT_2027-01-02d.md) | ChatGPT | Pending | Test the remaining [QF cases](#what-did-qf-and-qg-review) in fields, collision sampling, labels and barrier scoring. Preserve the original records while checking portability. |
| Assigned | [RE · RM-58](https://github.com/ChapmIndustries/simulation-theory/blob/3afb233d10b025486f1dfecf0db355316fd792cc/handoff/briefs/BRIEF_RE_ChatGPT_2027-01-02d.md) | ChatGPT | Pending | At each of at least three energies, vary the sideways offset under v0.2. Compare the limiting distance within a factor of 1.5 and the [cross-section exponent](WHITEPAPER.md#what-did-qf-and-qg-review) within 25%. Retain the self-force caveat. |
| Proposed | Collision replay | Unassigned | Unassigned | Save the integer frames and their [fingerprints](../runs/2026-12-30_yc.md#what-the-digest-covers) at launch. Fix the order of escape, bond and deadline checks. Compare the first difference in the full records. |
| On hold | WE-AB-3 | Design by ChatGPT | Pending | [Operator conditions](../runs/2026-12-30_gauge_walk_hw3.md#later-hardware-procedure-for-the-designated-operator) include a witnessed freeze, reviewed release, calibration, independently confirmed time limit and Chris’s specific approval for one attempt. |
| On hold | Fez timing probe | ChatGPT (CE) | Pending | [CE](../runs/2026-12-30_hw4_ce.md) requires independent support for one subjob, the two-second limit, meter precision and the transfer to the full workload. Confirm capacity, witness and Chris’s probe approval separately. |
| On hold | WE-AB-4 | ChatGPT (ZD) | [AA completed offline](../runs/2026-12-30_gauge_walk_hw4_AA_GO_HOLD.md) | Verify matching circuits and layout, live timing, one subjob, both budgets, reserve and physical duration. The [release and recovery procedure](../runs/2026-12-30_gauge_walk_hw4_GO_HOLD.md), witness and Chris’s separate approval still apply. |
| Proposed | Seeded gas | Unassigned | Unassigned | Repeat [RM-26c](#when-did-the-box-match-the-rate) with fresh boxes. Vary the heat bath alone in otherwise matched full boxes. Track free nitrogen, energetic collisions, bond survival and net counts. A test without free N seeds needs enough O + N₂ events. |
| Proposed | Nitrogen reactions | Unassigned | Unassigned | Compare [law 22](#why-carry-an-electronic-label) with one barrier using the same energy zero on fresh starts. Check angles against independent data. Keep both slopes, forward rates, balance and reversal together. |
| Registered, unrun | Direct equilibration | GA design | Pending | [RM-33 long run](../runs/2026-12-31_rm33long_REGISTRATION.md) starts above and below the predicted NO count. Keep its full length and screens. Storage, funding and restart checks remain open. |
| Proposed | Count exchanges | Unassigned | Unassigned | Check the [timing rule](#how-can-no-form-without-a-counted-exchange) against known reactions with and without bath contacts. Register accelerated sampling separately and verify the weights. Keep [RM-32](#why-did-the-gas-get-so-hot) as the heating control. |
| Proposed | Timing of the bath | Unassigned | Unassigned | Repeat the [timing comparison](#can-two-starts-reach-the-same-no-count) on launches selected before their outcomes are known. Vary the first refresh. Keep the continuous gas distinct from the [restricted cell](#do-cooler-cells-agree). |
| Proposed | Ion contacts | Unassigned | Unassigned | Separate [field timing](#can-ions-set-the-pace-of-a-wave) from capture. Compare charged and neutral approaches from outside the attractive well under a predeclared survival rule. Track support recoil and both energy measures. |
| Proposed | Isolated NO | Unassigned | Unassigned | Check [RM-28](#how-did-the-no-rates-change-with-temperature) on fresh starts with fixed rules for reactant and product vibrations. Report both raw and filtered rates. |
| Proposed | CO + OH | Unassigned | Unassigned | Seek matched [thermal lifetimes](#how-long-should-hoco-last) with the same capture, return and exit rules. This thermal question is separate from the [prepared-group comparison](#why-does-the-hoco-reference-matter). |
| Proposed | H + HO₂ | Unassigned | Unassigned | Check [spin-specific exit energies](#why-are-there-too-few-oh-pairs) and off-axis geometries against independent calculations before predicting the product split on fresh encounters. |
| Proposed | Review coverage | Unassigned | Unassigned | Repeat the [FF selection](#what-did-ff-and-fg-review) with the compiled air-box and nitrogen checks available. Record which checks actually run. |
| Proposed | Reaction rates | Unassigned | Unassigned | Diagnose [lost splits after contact](#did-more-contacts-make-enough-oh) on matched starts. Compare nearly head-on H₂ + OH encounters within energy bands. Keep the rare H + O₂ exchange separate from capture. |
| Proposed | HO₂ persistence | Unassigned | Unassigned | Report errors across seeds, vary the initial geometry and count eligible buffered losses before comparing escape fractions. Distinguish newly formed groups from surviving ones. |
| Proposed | Argon | Unassigned | Unassigned | Check the pressure correction for argon at 1,500 K. Size the study to distinguish rare stabilization from no observed events. [UW](reviews/REVIEW_RM20-22_Zeldovich_UW_Gemini_2026-12-30.md) explains why the first sample leaves this open. |
| Dec 24 | QUIZ | ChatGPT, Claude (source edit) | Grok | **Overdue.** Before Grok signs, Claude replaces question 26’s “Jan 3b” citation with [NOISE](../runs/2026-12-24_schwinger_noise_v1_RESULT.md) in the data and embedded copy. In *2026-12-24_quiz.md*, document [source checks](#quiz-and-visits) for all 30 answers, coverage of teaching tabs 1–8 and an unskipped browser check of all 120 original choices. The [combined browser check](../runs/2026-12-27_explorer_fd.md#local-verification-and-limits) covered all 192 choices, including the 72 added in lessons 10–15. |
| Dec 28 | CG-RULE | Claude (logs), Chris (appoint) | Grok, subject to eligibility | In *2026-12-22_degree_four_RULING.md* record a signed [retry and total CPU ruling](#gas-and-lessons) on both launches. Keep the calculation separate. |
| Dec 29 | READ | Chris | Claude | In *2026-12-29_rehearsal.md*, show two operators on Chris’s PC retrieving the same completed, explicitly non-private IBM job. Use distinct identities in one account, one read-only. [Live retrieval and offline replay](#retrieval) must both exit 0 and agree on standardised results, measurement order and counts. |
| Dec 30 | REPLAY | Chris | Claude | In *2026-12-30_replay.md*, publish two independent 256 × 256 runs on the PC and in the cloud from the [fixed inputs](#replay-instructions). Match every numbered state root at heights 1 through 1,000. Stop comparison at the first difference. |
| Dec 31 | SCH2-REVIEW | Chris (recruit and publish) | Outside scientist with no SCH2 role | In *2026-12-31_schwinger_v2_retrospective.md* publish a dated, signed [retrospective assessment](#two-different-hardware-decisions) of the frozen protocol. Both device results stay closed. |
| Jan 2 | SETTLE | Claude | Gemini | The [draft caught 34 of 36 planted faults](../handoff/briefs/BRIEF_SettlementCourt_Round7_Grok_2026-12-15.md). Two survived. In *2027-01-02_settlement.md*, one command must pass [five payment cases and catch all 36 planted faults](#payments). Gemini signs a confirmation that no credits disappeared or doubled. |
| Jan 4 | VISITS | Chris | Gemini | After QUIZ passes, recruit at least five newcomers. In *2027-01-04_visits.md*, show each opened the [demo](../README.md), made one [light-cone prediction](#quiz-and-visits) and answered the original 30 questions unaided in under 15 minutes. Any score counts. Record times, first answers and hesitations. |
| Jan 6 | GPU | Chris | Claude | In *2027-01-06_gpu.md*, find when checking locally costs more than updating the full grid on the [RTX 5070](ROADMAP_EVIDENCE.md#phase-2). Match the ordinary processor on 1,000 roots and every queried cell. Publish [every paired time](#timing) and the first crossover interval or report no crossing in range. Either qualifies. |
| Jan 8 | CUBE | Grok | Claude | In *2027-01-08_cube.md*, publish the design, working code and [five paired timings per delay](#timing) at widths 32 and 64 across five delays each. Use five different starting worlds per delay. Every local query must match the full cube in all 50 pairs. |
| Jan 10 | REVIEW | Claude | Grok | In *2027-01-10_review.md*, require READ to pass and Grok to sign the [hardware checklist](#review). Reject edits and late plans, preserve safeguards across restarts, verify draw signatures and publication times and retrieve evidence independently. |
| Jan 12 | NET | Chris (two hosts), Claude (logs) | Gemini and a second outside non-author | After REPLAY, SETTLE and independent review, freeze PoSNet-v1 and run once. Publish both machine logs in *2027-01-12_network.md*. Require every [network check](#network), including counts, cost and the 44-tick rule (catching a persistent single-cell cheater in at least 59,400 of 60,000 trials within 44 ticks). |
| Jan 14 | PLAN | Claude | Chris | In *2027-01-14_schedule.md*, require REVIEW to pass and publish two independent time proofs for the same plan. Verify both before the first [NIST Randomness Beacon 2.0](../src/simtheory/quantum/qblock_beacon.py) draw. Both must show earlier publication. Estimated device time must be at most 60 seconds. Discard a late plan. |
| Jan 17 | BLOCK | Chris | Gemini | Record READ, REVIEW and PLAN passes and Chris’s separate typed approval in *2027-01-17_attempt.md* before submission. Require a complete first sample, [independent reproduction and both accuracy checks](#one-hardware-block), a public attempt log and automated ledger acceptance. Never retry automatically. |
| Jan 19 | REPRO | Chris (recruit by Jan 12), Claude (pack), outside volunteer (run) | Gemini | In *2027-01-19_external_repro.md*, publish the [clean-machine transcript](#replay-instructions). Match both fixture roots, the block hash and Kingston’s registered FAIL without help. Gemini checks the transcript independently. If nobody is recruited by Jan 19, record NOT RUN and rebook with the same inputs. |

### Gas and lessons

**From pairs to groups.** The three-particle models at densities 1/4 and 1/8 and the four-particle model at 1/8 met their numerical limits. The CG-v1 margin was narrow. Error plus uncertainty came to 0.000207 against 0.000220 allowed. At 3/8, the [blind test](../runs/2026-12-23_three_eighths_REGISTRATION.md#prior-information) confirmed the four-particle prediction at 16 ticks and the three-particle prediction at 64 ticks.

**CC-v1 timing correction.** The [registration header](../runs/2026-12-20_excess_viscosity_REGISTRATION.md) says about 02:30 ET on Dec 21. The [freeze commit](https://github.com/ChapmIndustries/simulation-theory/commit/3445dbe1679af80586122239cdc6ffc236222f19) records 02:06:16 ET (07:06:16 UTC). The [run note](../runs/2026-12-21_excess_viscosity.md#execution) puts execution at about 02:06–02:25 ET and reports a prior push. Use the Git time for the commit. The approximate header time does not match the Git commit timestamp. Git records the commit time locally. It does not record when the file was uploaded to GitHub, and no independent receipt here proves the exact minute it became public. Keep the original record.

**CG-v1 launch ruling (CG-RULE, Dec 28).** A tool stopped the first launch at the 90-minute limit. It wrote no output and exposed no partial result. The team relaunched unchanged code at the same commit, `7efd6d6`, and that process finished. The [result](../runs/2026-12-22_degree_four_RESULT.md) labels the 10.1-standard-error comparison post hoc. The [plan](../runs/2026-12-22_degree_four_REGISTRATION.md) forbids retries and caps CPU time at 27,760 seconds. Claude will publish user and system CPU totals including workers for both launches, or identify missing logs. Wall time alone cannot settle the cap.

Chris will ask Grok, who reviewed the plan without edits, to sign only if Grok confirms no authorship of the protocol or code and no role in either launch. Otherwise Chris will name an eligible outside reviewer. The reviewer must sign and date *2026-12-22_degree_four_RULING.md* in `runs/`, rule separately on the no-retry clause and combined CPU cap, and cite the evidence. Record **COMPLIANT** if both hold, **NON-COMPLIANT** if either was breached, or **UNRESOLVED DUE TO MISSING LOGS** if neither a pass nor a breach can be established. A signed unresolved finding completes the report but leaves compliance open. Keep the numerical CONFIRM separate.

**CH-v1 blind prediction.** E16 and E64 measure extra shear memory accumulated through 16 and 64 ticks. A prior [113-update comparison](../tests/test_fhp_closure.py) checked that two implementations agreed. It disclosed neither target, and the [plan](../runs/2026-12-23_three_eighths_REGISTRATION.md#prior-information) excluded its seed “CE-v1/9000”. Failed validity checks give INCONCLUSIVE. Otherwise add the interval half-width to the absolute mean error to confirm at or below the margin. Subtract it to refute strictly above the margin. Overlap gives INCONCLUSIVE. The margins are 0.000100 and 0.000290 respectively. Grok reproduced the joint decision from the [summary](../runs/2026-12-23_three_eighths_RESULT_summary.json). The summary alone cannot check all 9,000 individual records.

**VE. Which signal stays stronger at cell 24?** Open [8. Light & plasma](../viewer/explorer.html) offline. First launch the pulse. After 128 ticks the vacuum peak has moved 64 cells. Then choose **2. Two sources**. Predict the stronger signal at cell 24 before pressing **Start sources**. With the same plasma in both runs, the slower source repeats every 32 ticks and the faster one every 16. At tick 320 the detector shows **1.40%** and **100.01%** of the respective source amplitudes. This finite measurement compares electric fields. A value just above 100% gives no evidence of energy gain.

The [local plan](../runs/2026-12-25_explorer_lesson8_REGISTRATION.md) and [run](../runs/2026-12-25_explorer_lesson8.md) cover four trajectories, including both pulses. Python and JavaScript agreed at all 900 snapshots, counting four starts. The lab passed its offline browser check. A [separate browser test](../runs/2026-12-25_explorer_lesson8.md#local-execution-record) exercised all 120 quiz choices. The [teacher guide](TEACHER_GUIDE_Explorer_v0.1.md) gives a nine-minute option. The [quiz review](#quiz-and-visits) still has to check the sources and lesson coverage.

#### XC. Does the browser follow the same rule?

The four lesson examples could overlook a mistake that appears only on an uneven grid. The [new check](../runs/2026-12-25_viewer_em.md) starts JavaScript from 72 examples each of drift, free plasma and plasma with an external drive. For five ticks it feeds its own output into the next step. Python supplies the answers for comparison. The two programs agreed on **120,384 stored grid integers** and **1,296 fingerprints**, including the starts. Of those integers, 686 were outside JavaScript’s normal safe integer range.

The [automated checks](../.github/workflows/tests.yml) first verify that Python still produces the saved examples. Then [Node runs the viewer code](../tests/lattice_em.test.js). All 15 tests passed locally. Each of 16 deliberate changes made its designated test fail. A browser check still matters for buttons, labels and what the learner sees.

#### YE-1. Which detector wins?

Open [lesson 9, Walker feedback](../viewer/explorer.html), guess east or north and reveal the result. At tick 3 the [east and north shares](../runs/2026-12-26_explorer_lesson9.md#what-changed-the-odds) change from **9/50 and 1/50** to **1/50 and 9/50** when the walker supplies current. The remaining 40/50 stays elsewhere. These are calculated probabilities.

In **Radiation front**, choose **Turn −**. [Five north readings](../runs/2026-12-26_explorer_lesson9.md#which-front-is-shown), **256, 64, 16, 4, 1**, come from rows 23–27 on ticks 12–16, well after the negative packet turns on the step from tick 3 to 4. The other turn reverses the signs. Let both go straight and the fields stay zero. [WA-1](../runs/2026-12-25_walk_backreaction.md#field-away-from-the-packet) gave the same five numbers on ticks 2–6 for a single eastbound packet. Each step reads a different probe.

[Python and JavaScript](../runs/2026-12-26_explorer_lesson9.md#reproduction-and-provenance) agreed at all 73 snapshots, including eight starts. The comparison covers the lesson’s fields and walkers. Python alone checks the signed accounts and the browser does not compute the joint fingerprint. The [offline checks](../runs/2026-12-26_explorer_lesson9.md#browser-and-regression-evidence) exercised all 120 quiz choices. How much newcomers learn remains open.

#### ZE-1. Where does the kick go?

A moving body can reach a packet that a fixed one misses. In [10. Recoil](../viewer/explorer.html), pause at tick 2. Predict where the tag will land when it turns the first packet. [Reveal the turn](../runs/2026-12-26_explorer_lesson10.md#try-it-offline), then advance one tick. The tag moves from cell 4 to cell 5 on tick 3. It turns the second packet on tick 4 and reaches cell 6. **Freeze the body** shows a separate v0.3 run at the same tick. The body stays in cell 4 and misses that packet. The lesson uses a smaller example than [YA-1](../runs/2026-12-26_recoiling_walker.md).

[Python and JavaScript](../runs/2026-12-26_explorer_lesson10.md#evidence-and-scope) agreed on all 40 frames from seven histories, including the joint fingerprints. The [browser check](../runs/2026-12-26_explorer_lesson10.md#reproduction) covered 28 distinct frames and all 132 choices on the 33-question quiz at that release. These are software checks. We have yet to measure how much someone learns.

#### AE-1. Which way is the charge moving at zero field?

In [11. Walk plasma](../viewer/explorer.html), choose **1/64** and **Both on**. Compare ticks 27 and 28. The field changes sign while more charge still moves east than west. Select **First crossing** again after changing density. With either connection switched off the field stays flat. Look at the velocity to tell the two cases apart. [Lesson 10](../runs/2026-12-26_explorer_lesson10.md) uses CoupledBlock v0.4 for recoil. [Lesson 11](../runs/2026-12-26_explorer_lesson11.md) uses the uniform RationalPhaseWalk v0.1.

**Reproduction PASS.** [Python and JavaScript](../runs/2026-12-26_explorer_lesson11.md#what-was-compared) agreed over nine histories, 9,225 frames including starts and 2,313 plotted pairs. The [browser](../runs/2026-12-26_explorer_lesson11.md#browser-checks) exercised all 144 choices on what was then tab 12. The [teacher guide](TEACHER_GUIDE_Explorer_v0.1.md) covers the new questions.

**AE-1 predictions FAIL.** [Two misses](../runs/2026-12-26_explorer_lesson11.md#two-misses-retained) show why the observation time matters. At 1/64, two gaps between downward crossings in 256 ticks averaged 113.354553 ticks. Eight gaps over 1,024 averaged 113.342318. Those fall on opposite sides of 113.35. At 9/64 the speed at tick 9 was 72.87% of the maximum over ticks 0–64. The plan required 80% at that tick. Nearby peaks cannot replace it.

#### BE-1. Does one ripple repeat faster than a flat field?

Choose **12. Walk waves** in [Explorer](../viewer/explorer.html). Pick one ripple. Predict which pattern will finish a cycle first. Reveal it and press **+1** twice. At tick 2 the [display](../runs/2026-12-26_explorer_lesson12.md#try-it) shows a gain of 0.02144 at site 8 and a loss of 0.02144 at site 24. Each display unit represents 1/16,384 of a model charge. Try the flat start. The field changes, yet the amount of charge at each site stays fixed.

**[BE-1 PASS](../runs/2026-12-26_explorer_lesson12.md#reproduction-and-scope).** Select **Compare all four periods**. The flat field took 37.50 ticks, one ripple 37.80, two 35.93 and three 28.96. These use the original XB-4 peak timings. [Python and JavaScript](../runs/2026-12-26_explorer_lesson12.md#where-the-integers-came-from) agreed on 17,536 field samples, 17,536 density samples, 17,408 current samples and all four period fractions. The [browser check](../runs/2026-12-26_explorer_lesson12.md#local-checks) covered 35,072 plotted points. A separate test caught all 31 deliberate edits. These checks tell us whether the lesson reproduces the calculation. Learning outcomes remain open.

#### CE-2. How much of the beat reaches the far side?

Choose **13. Light cutoff** in the [offline explorer](../viewer/explorer.html). Set the period to 80 ticks. Predict whether the beat fades or travels. Look at the dashed line at stripes 6 and 12. Even a strong wave passes through zero, so a single snapshot can mislead. The dashed line shows the size of the oscillation. At stripe 12 it retained **82%** of its stripe-6 size in the thinner plasma and **54%** in the denser one. Switch to 18 ticks and follow a crest. Two sources now favour one direction.

**[CE-2 PASS](../runs/2026-12-26_explorer_lesson13.md#verification).** JavaScript reproduced 12,384 raw field readings from four XB-5 histories. It rebuilt the fitted beat from coefficients supplied by Python. Tests caught 32/32 deliberate changes. The quiz adds [questions 40–42](../viewer/quiz_walk_light.json). The [classroom task](../runs/2026-12-26_explorer_lesson13.md#try-it) still needs a trial with learners.

#### Two predictions to try offline

Open the [Explorer](../viewer/explorer.html) from a downloaded copy. The [lesson record](../runs/2026-12-27_explorer_fd.md) gives the measurements and checks.

1. **14. Turning light.** Will two mirrored wave patterns keep time together? At tick 64 compare the hands with either connection off. Turn on **Walk plasma**. The southeast pattern now cycles 2.04% faster than the northeast one. The clocks measure repetition at a place. A pulse’s travel speed is a separate question.
2. **15. Crossed fields.** Predict which way the gold squares move at E = +1, B = +16. They move south even when the dot briefly heads north. Flip E. The drift reverses and the turning direction stays the same. Reset, then flip B. Both directions reverse with the matching change in the launch.

**FD reproduction PASS.** The checks covered 390 plotted points in lesson 14 and 1,815 readings across 15 settings in lesson 15. Seven settings came from XB-8 on the 16 × 16 grid. The other eight are labelled **Exploration**. At that revision the [quiz](#quiz-and-visits) moved to tab 16. It is now on tab 17. Testing every choice checks the page. Whether a newcomer can make either prediction unaided remains open.

### Atoms and molecules

**Yes, the atoms can change partners.** Hydrogen pairs (H₂) form and break. Oxygen can join one hydrogen to make OH, two to make water (H₂O), or another oxygen and a hydrogen to make a chain called HO₂. The program [counts bonds](../runs/2026-12-29_rm7_REGISTRATION.md) using distance and bond strength. It counts water only when one oxygen and two hydrogens form their own group with exactly two O–H bonds. Sharing the same formula with a real molecule does not tell us how quickly the group formed or how long it will survive.

**Try it.** Open [16. Molecules](../viewer/explorer.html) and select **Water**. Pause when an O–H bond appears. Does that oxygen already have two hydrogen neighbours? The [recorded examples](../tests/fixtures/molecules_lab.json) show separate mixtures. The mixed-box test below uses a different starting gas.

#### What agrees with experiment?

| Observable | Comparison | What we can conclude |
| --- | --- | --- |
| Vibrations of a prepared water molecule | [RM-6](../runs/2026-12-29_reactive_md_rm6.md) gave a harmonic stretch splitting of 111.295 cm⁻¹ against 111 cm⁻¹. | The calculation reproduces the water calibration. The model used the geometry, force constants and well depth as inputs. |
| Rates in isolated collisions at 1,500 K | In [RM-19](../runs/2026-12-30_rm19.md#registered-decision), TRANSFER gave 2.387 times the evaluated rate for H₂ + OH → H₂O + H and 1.961 times for O + H₂ → OH + H. [RM-20](#can-an-oh-group-make-water) gave 1.6355 times for OH + HO₂ → H₂O + O₂ under law 12. | All three estimates are high but within the study tolerances. The mechanism remains open. |
| Rare reactions and competing products | [H + O₂ → OH + O](../runs/2026-12-30_rm19_rates.tsv) gave one event in 6,000 starts under TRANSFER, or 0.230 times the reference rate. [H + HO₂](#did-spin-weighting-help) made too few OH pairs relative to H₂ + O₂. | The rare exchange estimate misses the point target and remains imprecise. The product split fails even with more time. |
| Stable HO₂ and water yield | [Argon](#can-an-oh-group-make-water) left the pressure trend open. [RM-9](../runs/2026-12-29_rm9.md) ended with 46 water molecules in the box started from reactants and 78 in the box started from products. | We have no validated pressure law or equilibrium water yield. The box comparison tests convergence from different starting mixtures. |
| Nitrogen and nitric oxide | [RM-23](#how-often-does-nitric-oxide-form) reproduced the fitted bond lengths and vibrations. The two NO production rates were 1.42 and 33.9 times the references at 2,500 K. | One rate failed. The isolated molecules tell us little about which approaches lead to an exchange. |
| Nitrogen with electronic weights and entrance barriers | [RM-24 failed and RM-24b passed](#what-brought-both-rates-into-range) at 2,500 K. | The second test uses published data for the approach of three atoms. Its success covers isolated encounters. |
| NO at three temperatures | [RM-28](#how-did-the-no-rates-change-with-temperature) passed all six raw rates and both slopes. | Requiring a minimum vibration energy drops two O + N₂ rates below the band. |
| NO in reverse | [RM-30](#why-does-detailed-balance-matter) passed both N + NO points and failed both O + NO points. | A forward entrance test alone cannot establish equilibrium. |
| Reversible nitrogen barrier | [RM-31](#can-one-barrier-work-both-ways) passed all six forward rates and four balance points. | The N + O₂ slope differs by 47%. [GC](#can-another-program-follow-law-21) reproduced the arithmetic. [RM-33](#how-can-no-form-without-a-counted-exchange) leaves gas equilibrium open. |
| Singlet capture | [RM-25](#did-more-contacts-make-enough-oh) gave 66 retained OH pairs in 3,300 starts. [RM-29](#did-waiting-longer-produce-more-oh) found no late pairs. | [FC](#why-are-there-too-few-oh-pairs) found that the model favours a competing exit. The cause of the shortfall is open. |
| Two electronic surfaces | [RM-34](#why-carry-an-electronic-label) reduced the N + O₂ slope error to 14.60% while preserving balance. | Both the barriers and the energy reference changed. Isolated encounters leave overlapping collisions open. |
| Hot air | [RM-26](#why-did-zero-and-one-both-fail) had too little exposure. [RM-26b](#how-much-no-stayed-in-the-gas) retained 11 NO against 33.36 predicted. [RM-26c](#when-did-the-box-match-the-rate) passed in a different seeded mixture. | [RM-32](#why-did-the-gas-get-so-hot) followed two boxes past peak production. Both heated up and neither qualified for an equilibrium comparison. |
| Gas with a heat bath | [RM-33](#how-can-no-form-without-a-counted-exchange) held pooled species temperatures within 1.22% of target. | No exchanges qualified. The NO count was still changing too fast at 2,500 K. |
| Carbon | At 1,500 K the ratio to Joshi–Wang changed from [16.53](#how-often-did-carbon-dioxide-form) to [2.62](#what-did-law-19-fix) to [1.363](#what-did-law-20-change) under laws 18, 19 and 20. | At the longer deadline, [law 20 gave 1.921×](#where-did-the-352-hoco-groups-go) at 1,500 K. The endpoint slope passed and the 1,000 K lifetime failed. |
| Fresh carbon sample | [RM-27e](#how-long-should-hoco-last) passed the rate tests with 5.13% slope error. | Two indirect comparisons disagree about the fraction making H + CO₂ at 2,000 K. |
| NO from two starts | [RM-35](#can-two-starts-reach-the-same-no-count) passed both exchange checks in a hot cell. | The target is a model calculation. The number of free atoms cannot change. |
| Competing reactions | [RM-36](#where-did-the-extra-carbon-dioxide-come-from) compared the mixed gas with rates from separate tests. | An internal check failed. The reference has only one route to CO₂. |
| Charged atoms | [RM-37](#can-ions-set-the-pace-of-a-wave) reproduced both predicted periods. | This checks a scaled field model. A chemical yield needs a separate test. |
| Cooler NO cells | [RM-38](#do-cooler-cells-agree) passed at 3,000 and 3,500 K. | [JB](#what-changed-at-2500-k) traced most of the 3,500 K excess to the rate fit. The new 2,500 K test failed. |
| Competing routes to CO₂ | [RM-36b](#did-the-barrier-fix-the-mixture) put all seven CO₂ counts in range. | OH and NO still missed. [Four new starts](#did-the-rates-predict-the-mixture) left CO₂ high even after the isolated reactions passed. [KA](#which-routes-did-the-forecast-miss) found repeated entries and missing NO routes. |
| Revised mixture | [RM-36e](#why-did-the-mixture-still-fail) put persistent CO₂ in range under law 25. | Late NO fell below the allowed range on both panels. [RM-36f](#where-did-the-free-nitrogen-go) traced the largest gap to N + OH. Changing the loss route [still left two groups short](#did-slower-no-loss-restore-the-count). |
| Pair capture | [RM-39](#could-the-ions-escape) recorded energy leaving the region and a trapped pair. | Both drift checks failed. [RM-39b](#did-light-carry-the-energy-away) passed with smaller steps. [RM-40](#how-often-did-the-pair-stay-together) passed on three grids. [RM-42](#when-could-an-echo-return) passed before the first expected echo. [RM-45](#why-did-three-runs-stop) later stopped three runs early. [RM-45b](#how-much-of-the-wave-came-back) completed all three, but the pulse failed. [RM-45c](#what-changed-at-the-resistive-boundary) passed with a resistive boundary. Long-term survival remains open. |
| Prepared HOCO | [RM-27f](#how-fast-does-prepared-hoco-break-apart) measured exits at three energies. | All three rates were low. [RM-27g](#did-hoco-break-apart-fast-enough) resolved two product splits but missed all three decay rates again. [RM-27h](#why-does-the-hoco-reference-matter) passed the ZPE-stripped classical RRKM comparison only. |
| Valence | [Methane and ammonia](#how-many-hydrogens-can-one-atom-hold) formed on the PR 151 branch. | The chamber used enriched gas and fitted bond energies. Its yields are unscored. [KE](#what-did-the-extra-hydrogen-do) found shallow attraction outside the counted bonds. |
| Transfer to other chemistry | [Methane abstraction](#who-can-take-hydrogen-from-methane) and [binding energies](#how-well-do-the-binding-energies-transfer) both failed. | [RM-46](#can-the-barriers-explain-the-rate-errors) explained only the OH error. [RM-44](#can-we-predict-the-energy-of-eight-new-molecules) passed a different static test. [RM-47](#what-did-fitting-the-methane-barriers-change) failed on kinetics. |
| Approach to CO | [RM-48](#what-did-the-co-entry-repair-change) restored the trans-HOCO well and removed the C and N barriers in the sampled scans. | Law 31 still overestimates H entry. Angular selectivity and rates remain open. |
| Outside contact | [PF](#why-keep-law-31-out-of-mixtures) found intact H₂ in a false well next to HOCO. | Exclude law 31 from mixed boxes. |
| New barriers | [RM-51](#how-high-is-the-barrier-for-ammonia) found a connected ammonia barrier 26.47 kcal/mol too high. | Keep path and saddle errors separate. |
| Free nitrogen | [RM-52](#what-removed-the-free-nitrogen) found three slow rates. | Check stabilization by other partners. |
| 3D ion pair | [RM-50](#why-did-the-pair-escape-in-three-dimensions) passed the radiation checks. | The primary pair escaped. A temporary contact cannot establish a stable molecule. |
| 3D capture window | [RM-53](#when-do-two-ions-stay-together) separated nine captures from nineteen escapes. | Recheck after the [self-force repair](#can-an-ion-push-itself). |
| Ammonia and acid bonds | [RM-54](#what-did-law-32-fix) improved static energies. | Three requested saddle connections remain missing. A 3D approach still binds H₂ too strongly. |
| Nitrogen in a mixture | [RM-55](#did-law-33-leave-enough-free-nitrogen) left more nitrogen free. | Both complete groups missed the NO target. |

The [white paper](WHITEPAPER.md#what-agrees-with-experiment) explains why a count of passing rate checks can change when the reference changes.

#### How often does nitric oxide form?

**[AB / RM-23 · locally registered FAIL](../runs/2026-12-30_rm23.md).** Picture an oxygen atom striking a nitrogen molecule, N₂. If it takes one nitrogen atom away, the result is nitric oxide (NO) and a free nitrogen atom. A nitrogen atom can also take an oxygen from O₂. Both reactions occur in hot gas. The simulation lets local forces move the atoms. It counts a product only if the same NO pair persists for at least 200 femtoseconds as the third atom separates.

**What matched?** [ZELDOVICH, law 15](drafts/PROPOSAL_NITROGEN_ZELDOVICH.md) (`0x434D000E`) uses the measured bond lengths and vibration frequencies of N₂ and NO to set the forces. It reproduced those inputs. The energy needed to separate the atoms from the bottom of each energy well was [0.030% high for N₂ and 0.161% high for NO](../runs/2026-12-30_rm23_statics.tsv) against values derived from separate measurements. The model and the comparison use the same correction for the energy of the lowest vibration.

| [Test](../runs/2026-12-30_rm23_gate.tsv) | Required | Observed | Decision |
| --- | --- | --- | --- |
| O + N₂ → NO + N at 2,500 K | ⅓ to 3 times the evaluated rate | 1.42 times | PASS |
| N + O₂ → NO + O at 2,500 K | ⅓ to 3 times the evaluated rate | **33.9 times** | **FAIL** |
| How the first rate changes with temperature | Activation energy within 15% | 5.51% high | PASS |

**Where did the excess come from?** For N + O₂, [11,617 of 30,000 launches](../runs/2026-12-30_rm23_fates.tsv) ended with NO. At most 1,027 could have done so within the allowed range. Only 23 of 11,640 encounters that briefly made NO lost it again. Even many glancing encounters ended in exchange. [The other rate](WHITEPAPER.md#why-did-one-nitric-oxide-rate-fail) relies on a smaller effective sample because the reaction is rare.

The model describes how tightly two atoms bind. It gives a much rougher account of the forces as a third atom approaches. It also lacks the different ways electrons can arrange themselves during a collision and the minimum vibration energy that a real molecule retains. We cannot tell which omission matters most. [Claude reproduced all four tables](reviews/VERIFY_AA-AD_ZC_Claude_2026-12-30.md) from 120,000 launches. Keep the law experimental. [BA](#what-brought-both-rates-into-range) separated electronic weights from the effect of an entrance barrier.

#### What brought both rates into range?

Two collisions can start with the same atomic positions and speeds but different arrangements of electrons. Only some arrangements allow an exchange. [RM-24](../runs/2026-12-30_rm24.md) changed how much each collision counted and kept the original forces. [Gemini UY](reviews/REVIEW_RM-23_UY_Gemini_2026-12-30.md) independently predicted the two ratios from RM-23. The table divides each model rate by its evaluated value at 2,500 K. Both must lie between ⅓ and 3.

| Treatment | O + N₂ → NO + N | N + O₂ → NO + O | Decision |
| --- | ---: | ---: | --- |
| UY estimate for electronic weights alone | ≈0.50× | ≈5.7× | Expected a miss |
| [RM-24 measured](../runs/2026-12-30_rm24_gate.tsv) | 0.495× | 5.65× | **FAIL** |
| [RM-24b measured](../runs/2026-12-30_rm24b_gate.tsv) | 0.495× | 1.971× | **PASS** |

**What changed for N + O₂?** A glancing approach can carry plenty of energy along the side of the molecule and too little towards it. [Law 16, `ZELDOVICH_ENTRY`](../runs/2026-12-30_rm24.md#how-law-16-differs) (`0x434D000F`) uses published entrance saddles, the barrier heights and geometries for two electronic arrangements. It estimates whether the inward motion can clear each barrier. Admitted encounters use the original forces. O + N₂ kept its earlier weight.

The published three-atom inputs take law 16 beyond a diatomic-only model. No rate was fitted. Both tests reused the same launches. Even in the passing result, [35.12% of the weighted O + N₂ reaction rate](../runs/2026-12-30_rm24.md#products-below-harmonic-zpe) came from NO products below the estimated minimum vibration energy. The [white paper](WHITEPAPER.md#which-approaches-can-make-nitric-oxide) explains why the rate test leaves the product energies open.

#### How did the NO rates change with temperature?

**[DA / RM-28 · raw PASS](../runs/2026-12-31_rm28.md).** This is the first overall pass for temperature dependence beyond hydrogen and oxygen chemistry. RM-23 had already passed a single activation-energy check. Here both Zeldovich reactions had to pass at all three temperatures and follow the measured trend. The table divides each raw rate by the Baulch evaluation.

| [Reaction](../runs/2026-12-31_rm28_rates.tsv) | 2,000 K | 2,500 K | 3,000 K | [Slope error](../runs/2026-12-31_rm28_slopes.tsv) |
| --- | ---: | ---: | ---: | ---: |
| O + N₂ → NO + N | 0.405× | 0.495× | 0.566× | 5.24% |
| N + O₂ → NO + O | 1.851× | 1.971× | 2.042× | 10.66% |

[All eight checks passed](../runs/2026-12-31_rm28_gate.tsv). Each rate had to fall between ⅓ and 3 times its reference. Each slope of ln k against 1/T had to agree within 25%. Law 16 consistently underestimated the first rate and overestimated the second. The [local plan](../runs/2026-12-31_rm28_REGISTRATION.md) set a new test for known RM-24b results. Each temperature used the same starting encounters.

**Which molecules count?** Discard NO below its estimated minimum vibrational energy and the first row falls to **0.236×, 0.321× and 0.393×**. The first two miss. This [diagnostic](WHITEPAPER.md#how-did-the-no-rates-change-with-temperature) leaves the raw decision intact. Both reactions make NO. [RM-30](#why-does-detailed-balance-matter) tested the reverse directions separately.

#### Why does detailed balance matter?

Imagine a sealed box already holding the right mixture for its temperature. Atoms still change partners. On average, each reaction must undo as much as it does. Otherwise the mixture will drift away from the right proportions. This is **detailed balance**. A box can make NO at the right speed at first and still end up with too much if it destroys NO too slowly.

**[EE / RM-30 · FAIL, 2 of 4 passed](../runs/2026-12-31_rm30.md).** Divide each forward rate constant by its reverse and compare that ratio with the equilibrium constant from the model. Perfect agreement gives 1. The [plan](../runs/2026-12-31_rm30_REGISTRATION.md) required **0.5 to 2** at both temperatures for both reactions.

| Reverse reaction | [Ratio relative to equilibrium](../runs/2026-12-31_rm30_rates.tsv) at 2,500 K | 3,000 K | Decision |
| --- | ---: | ---: | --- |
| N + NO → N₂ + O | 0.856 | 0.885 | Both pass |
| O + NO → O₂ + N | 14.67 | 11.39 | Both fail |

Law 16 decides which incoming collisions may react in the **forward direction only**. RM-30 tried the same barrier energy seen from the other side. At 2,500 K that choice kept 11.63% of the forward flow but just 0.746% of the reverse flow for the second reaction. [Opening both directions](../runs/2026-12-31_rm30_controls.tsv) brought the ratio close to 1 but made the forward reaction much too fast. The [RM-28 forward result](#how-did-the-no-rates-change-with-temperature) stands. We withhold equilibrium claims for law 16.

#### Can one barrier work both ways?

**[FB / RM-31 · PASS](../runs/2026-12-31_rm31.md).** Imagine watching a collision backwards. At a given arrangement of the atoms, they should face the same energy barrier whichever way the film runs. [Law 21, `ZELDOVICH_SADDLE`](../src/simtheory/contracts/reactive_md/zeldovich_saddle.py) (`0x434D0014`), adds a barrier to the forces from law 15. It depends on the distances along N–O–O. Every launch runs. This is the first nitrogen chemistry law here to pass the model’s detailed-balance test for both reactions.

| Forward reaction | [Forward rate / Baulch](../runs/2026-12-31_rm31_rates.tsv) at 2,000 / 2,500 / 3,000 K | [Balance relative to the model](../runs/2026-12-31_rm31_balance.tsv) at 2,500 / 3,000 K |
| --- | --- | --- |
| O + N₂ → NO + N | 0.537 / 0.586 / 0.632 | 1.015 / 0.997 |
| N + O₂ → NO + O | 0.969 / 1.267 / 1.496 | 1.121 / 1.121 |

All **six** forward rates fell within a factor of three of the reference. All **four** balance ratios fell between 0.5 and 2, with 1 indicating exact agreement. In a [separate reversal check](../runs/2026-12-31_rm31_mirror.tsv), **64 of 64** paths returned to their starting states bit for bit. Exact return checks the mechanics. The ratios estimate how often different collisions react.

**The remaining problem is temperature.** For N + O₂ the fitted slope is **47% steeper** than Baulch’s. This would miss the 25% limit used in [RM-28](#how-did-the-no-rates-change-with-temperature). The [RM-31 plan](../runs/2026-12-31_rm31_REGISTRATION.md) scored rate magnitudes and balance, leaving the slope as a diagnostic. [RM-34](#why-carry-an-electronic-label) scored all three together.

#### Why carry an electronic label?

**[GB / RM-34 · PASS](../runs/2026-12-31_rm34.md).** A nitrogen atom can approach O₂ in two electronic states that allow the atoms to exchange partners. The **doublet** has a lower barrier than the **quartet**. [Law 22, `ZELDOVICH_SURFACES`](../src/simtheory/contracts/reactive_md/zeldovich_surfaces.py), picks a state once. The label stays with the same three atoms as they rearrange and when the motion reverses. A third state, the sextet, allows scattering only.

The lower barrier matters most at the colder end. The doublet supplied [75% of the N + O₂ rate at 2,000 K and 62% at 3,000 K](../runs/2026-12-31_rm34_sheets.tsv). That extra contribution at low temperature helps explain the flatter trend.

| Forward reaction | [Rate / Baulch](../runs/2026-12-31_rm34_rates.tsv) at 2,000 / 2,500 / 3,000 K | [Slope error](../runs/2026-12-31_rm34_slopes.tsv) | [Balance relative to the model](../runs/2026-12-31_rm34_balance.tsv) at 2,500 / 3,000 K |
| --- | --- | ---: | --- |
| O + N₂ → NO + N | 0.576 / 0.631 / 0.681 | 2.60% | 1.117 / 1.096 |
| N + O₂ → NO + O | 1.822 / 1.981 / 2.085 | 14.60% | 0.919 / 0.929 |

All **12/12** [kinetic checks](../runs/2026-12-31_rm34_REGISTRATION.md) passed. Each forward rate was within a factor of three, each slope within 25% and each balance ratio between 0.5 and 2. Separately, [64/64 paths](../runs/2026-12-31_rm34_mirror.tsv) returned exactly, labels included.

**What remains open?** At 3,000 K the N + O₂ rate rose from 1.496 to 2.085 times the reference. The temperature trend improved while the absolute rate moved further away. The [energy reference](WHITEPAPER.md#why-carry-an-electronic-label) also changed. [A comparison using the same energy zero](#upcoming-checks) could separate the two effects. This law covers one encounter at a time.

#### Can another program follow law 21?

**[GC · clean-room PASS](../runs/2026-12-31_gc_clean_room.md).** A second author worked from the [written rule](contracts/CONTRACT_ZeldovichSaddle_v0.1.md) and clarifications. The [independent program](../impl/zeldovich_saddle_ref.py) reproduced 320 local cases and 64 published RM-31 round trips with [zero differences across 65,856 blocks](../runs/2026-12-31_gc_clean_room_summary.tsv). The two programs shared the starting sampler. Each calculated every subsequent step and receipt independently. Tests detected **20/20** deliberate changes. This checks how faithfully the code implements law 21. Its 47% slope error stands.

#### Can another program follow law 22?

**[HB · clean-room PASS](../runs/2026-12-31_hb_clean_room.md).** A separate author worked from the [frozen contract](contracts/CONTRACT_ZeldovichSurfaces_v0.1.md). The [reference program](../impl/zeldovich_surfaces_ref.py) and production code shared the launch sampler. They independently computed the steps for **1,088 labelled local cases** and **64 RM-34 round trips**. They agreed on [66,624 blocks](../runs/2026-12-31_hb_clean_room_summary.tsv) and all 599,616 receipt energy entries. The tests caught **24 of 24** deliberate changes to law 22. Agreement shows that the second program can follow the rule. The high N + O₂ rate still needs a physical explanation.

**Two earlier questions closed.** [HB checked GF’s law 21 edits](../runs/2026-12-31_hb_clean_room.md#gf-review-of-law-21). At the lower boundary the barrier and its slope both vanish. At the midpoint both formulas give exactly one half and the same slope. Changing the branch at either tie leaves the integer outputs unchanged. [HF’s wider cutoff](#what-did-hf-and-hg-review) is a separate question.

#### What did CF and CG find?

[Grok CF](reviews/REVIEW_BA-BE_Collection_CF_Grok_2026-12-30.md) tested BA–BE before the CB and CE changes. The selected suite recorded 145 passes and 28 skips. Six edits survived that selection (M1, M4, M6, M7, M8 and M11). They changed the lower bound of an interpolation, the trajectory duration, a distance threshold, the capture radius, the timing limit and which random draws select singlets. The [six CF cases](WHITEPAPER.md#what-did-cf-and-cg-find) are separate from the five UX edits that [CB checked](../runs/2026-12-30_cb.md#grok-ux-mutations).

[Gemini CG](reviews/REVIEW_RM24-25_CG_Gemini_2026-12-30.md) called RM-24b a **conditional pass**. The entrance barriers came from published data and were fixed before the new rate was seen. Only 2,500 K counted. Classical vibrations can fall below the minimum energy allowed in a quantum model. At that temperature, NO below the harmonic zero-point energy accounted for **35.12%** of the weighted O + N₂ rate and **4.76%** for N + O₂. Counting those products may inflate the rates. This possible zero-point energy leakage remains a concern. The [original test](../runs/2026-12-30_rm24.md#products-below-harmonic-zpe) kept every product.

#### What did DF and DG review?

[Grok DF](reviews/REVIEW_CA-CE_Collection_DF_Grok_2026-12-31.md) reviewed CA–CE. With the compiled libraries absent, 253 tests passed and 27 skipped. Five of 14 deliberate edits went undetected. In [Claude’s later check](reviews/VERIFY_DA-DD_Claude_2026-12-31.md), DB’s tests caught the carbon coefficient change M2 and the compiled tests caught M8. **M1, M4 and M11** still passed. They change boundary comparisons in heat acceptance, nitrogen drift and the carbon radius. The [new CF tests](../tests/test_cf_survivors.py) cover a different set of six edits.

[Gemini DG](reviews/REVIEW_RM26-27_DG_Gemini_2026-12-31.md) asked whether law 18 lets hydrogen leave too easily and suggested pooling boxes before the reactants run low. [DB](#what-did-law-19-fix) used published energies for its new barriers. [DD](#how-much-no-stayed-in-the-gas) used its own count rule. DG’s suggested thresholds and recalled values do not set either decision.

#### What did EF and EG review?

[Grok EF](reviews/REVIEW_EF_Grok_2026-12-31.md) and [Gemini EG](reviews/REVIEW_EG_Gemini_2026-12-31.md) rated the [preceding collection](#project-scorecard). EF flagged the edge of the law 19 correction. Five deliberate edits **M1, M4, M5, M9 and M12** escaped the selected tests without compiled libraries. M4 and M5 concern [`hoco_saddle.py`](../src/simtheory/contracts/reactive_md/hoco_saddle.py). These IDs differ in meaning from [DF’s three cases](#what-did-df-and-dg-review), which now have [boundary tests](WHITEPAPER.md#which-reference-is-live).

EG asked where nitrogen went in RM-26b, whether slow HOCO exits distorted the cold rate and whether another check of the H + HO₂ reaction paths could explain its product split. The [white paper](WHITEPAPER.md#what-did-ef-and-eg-review) distinguishes EG’s reference estimates from the data used for scoring.

#### What did FF and FG review?

[FF](reviews/REVIEW_FF_Grok_2026-12-31.md) and [FG](reviews/REVIEW_FG_Gemini_2026-12-31.md) scored **EA–EE**. The [scorecard](#project-scorecard) lists each rating. The [side-by-side comparison](WHITEPAPER.md#what-did-ff-and-fg-review) uses the lower score where two exist. These reviews give no score for law 21.

Grok’s selected tests detected **13 of 13** deliberate changes. With the carbon extension, 315 tests passed and 19 skipped. The compiled air box was unavailable. Gemini flagged the mismatch in [RM-30](#why-does-detailed-balance-matter) and the unfinished [RM-27c](#what-did-law-20-change) paths. The low count in the 2,500 K [RM-26c](#when-did-the-box-match-the-rate) sample merits a repeat even though it passed.

**What about the five earlier misses?** [FC](../runs/2026-12-31_fc.md) repeated the EF changes one by one. All five escaped the old selection even with compiled code. New tests detected each with and without it. At all four edges of the [law 19 correction](drafts/LAW19_WINDOW_CONTINUITY.md), the added energy and push vanish continuously. The nearby integer checks also found zero added energy and push. Law 19 stays unchanged.

#### What did GF and GG review?

[Grok GF](reviews/REVIEW_FA-FE_Collection_GF_Grok_2026-12-31.md) and [Gemini GG](reviews/REVIEW_RM31_RM27d_RM32_GG_Gemini_2026-12-31.md) assessed **FA–FE**. See [individual ratings](#project-scorecard) and the [paired scores](WHITEPAPER.md#what-did-gf-and-gg-review). Neither review grades GA–GE.

**Software.** Without compiled extensions, GF recorded 136 passes and 56 skips. Two changes to [law 21](../src/simtheory/contracts/reactive_md/zeldovich_saddle.py) escaped detection. Edit 2 includes the lower N–O boundary at equality. Edit 10 switches which half of the taper handles its midpoint. [GC](#can-another-program-follow-law-21) tested a different set of changes. [HB later showed why neither edit changes an output](#can-another-program-follow-law-22).

**Physics.** GG compared law 21’s single 0.55 eV barrier with values attributed to Sayós and colleagues, 0.557 eV for the quartet and 0.299 eV for the doublet. [Law 22](#why-carry-an-electronic-label) uses two heights from a separate source. GG also flagged the [overheated gas](#why-did-the-gas-get-so-hot) and suggested a 2–3 ps limit for cold HOCO. That suggestion leaves the [1 ps decision](#where-did-the-352-hoco-groups-go) unchanged.

#### What did HF and HG review?

[Grok HF](reviews/REVIEW_GA-GE_Collection_HF_Grok_2026-12-31.md) and [Gemini HG](reviews/REVIEW_RM34_RM33_RM27e_HG_Gemini_2026-12-31.md) reviewed **GA–GE**. See the [scorecard](#project-scorecard) and [full breakdown](WHITEPAPER.md#what-did-hf-and-hg-review). Their ratings do not grade HA–HE.

**Which edit did the new tests catch?** Two law 22 changes that passed Grok’s tests failed on rerun. Moving the [law 21 cutoff](../src/simtheory/contracts/reactive_md/zeldovich_saddle.py#L30) from `2 * Q` to `3 * Q` survived 122 selected tests. [IE caught it](../runs/2026-12-31_rm27f.md#hf-review-and-historical-replay) in the shared function and in a law 23 frame with two oxygen atoms 2.25 Å apart. Law 21 and 22 graphs omit the affected edges. HF also requested a check for residual heating.

**What would count as evidence?** HG accepts the carried label as an approximation averaged over electronic states. Turning a labelled path around does not show that real collisions switch states correctly. For HOCO, compare rates at fixed energy and angular momentum, written *k(E,J)*, and the fraction of each product as pressure changes. That keeps [RM-27e](#how-long-should-hoco-last) open where a comparable lifetime is missing.

#### What did IF and IG review?

[Grok IF](reviews/REVIEW_IF_Grok_ReviewCollection_2026-12-31f.md) tested the **HA–HE** software. The selected tests missed one change that would reject 3,000 K in [the mixed rule](https://github.com/ChapmIndustries/simulation-theory/blob/0a7734f6d54ee410efebf9ba95252d33e87d07e8/src/simtheory/contracts/reactive_md/mixed.py#L37). This is separate from the cutoff change IE caught.

[Gemini IG](reviews/REVIEW_IG_Gemini_RM35-37_2026-12-31f.md) asked what the earlier tests could establish. The hot cell excludes breakup. The gas forecast gives CO₂ only one route. A brief bond says little about capture. [The white paper](WHITEPAPER.md#what-did-if-and-ig-review) connects each concern to a follow-up. The [ratings](#project-scorecard) cover the earlier work.

#### What did JF find?

[Grok reviewed IA–IE](reviews/REVIEW_JF_Grok_ReviewCollection_2027-01-01a.md) at `0a7734f`. The tests caught 11 of 12 deliberate edits. Changing `BAND` to `BAND/2` in [the capture driver](https://github.com/ChapmIndustries/simulation-theory/blob/0a7734f6d54ee410efebf9ba95252d33e87d07e8/experiments/rm39_capture.py#L341) left the result unchanged at 92 passes and 49 skips. [KC](../runs/2027-01-01_rm40.md#reproduction-and-checks) tested both signs of the **0.1 eV** per-step limit. Four ways of halving the limit each triggered two test failures. The altered program used **0.05 eV**. The separate scientific test at the turn and endpoint uses a much tighter limit of **0.0875 meV**.

[JA](../tests/test_screened_oxidation.py#L136) now exercises 3,000 K. [JB](#what-changed-at-2500-k) investigated the rate ratio and [JC](#did-light-carry-the-energy-away) reduced the integration error on a new path. Those results leave the [original review scores](#project-scorecard) and the earlier failures intact.

#### What did KF and KG review?

[Grok KF](reviews/REVIEW_KF_Grok_ReviewCollection_2027-01-01b.md) tested JA–JE at `54eac60`. The selected suite passed 141 tests and skipped 57. It missed an oxidation cutoff widened by one integer unit, a change to the energy limit within a small step and a change in the energy limit in the capture program from 1/10 to 1/11 eV. KC subsequently tested a **halved** limit. [LC](#when-could-an-echo-return) found one gap to fix, one edit the tests already caught and one with no change in observable output.

[Gemini KG](reviews/REVIEW_KG_Gemini_2027-01-01b.md) questioned the mixture counts, the cooler NO cell, the two-grid comparison and the HOCO shortfall. [The study scores](#project-scorecard) apply to those earlier experiments. [KC](#how-often-did-the-pair-stay-together) added the third spacing. [KB](#why-does-the-hoco-reference-matter) varied how the reference counts vibrations and sets energy thresholds. The [white paper](WHITEPAPER.md#what-did-kf-and-kg-review) separates these findings from the reviewers’ suggestions.

#### What did LF and LG review?

[Grok LF](reviews/REVIEW_KA-KC_Collection_LF_Grok_2027-01-01.md) tested KA–KC at `2f767ae`. Eleven of 16 deliberate changes broke a test. The five that escaped concerned a search window, three choices in the HOCO calculation and a threshold for identifying independent directions on the carbon surface. [The detailed list](WHITEPAPER.md#what-did-lf-and-lg-review) belongs to this revision. It is separate from KF’s three earlier findings.

[Gemini LG](reviews/REVIEW_RM36d_RM27h_RM40_LG_Gemini_2027-01-01.md) asked what a replay, a change of reference and a flat grid can establish. The [mixture](#which-routes-did-the-forecast-miss), [HOCO](#why-does-the-hoco-reference-matter) and [capture](#how-often-did-the-pair-stay-together) sections now state those limits. The [scores](#project-scorecard) apply to KA–KC only.

#### What did MF and MG review?

[Grok MF](reviews/REVIEW_LA-LE_Collection_MF_Grok_2027-01-01.md) tested the earlier collection at `b6c2c1d`. All 94 selected tests passed on the original software. They caught 11 of 13 deliberate edits. Halving the [integration width cap](https://github.com/ChapmIndustries/simulation-theory/blob/b6c2c1d1e981c4331a8be31c08900f1e3fe8b06c/src/simtheory/mixed_reference.py#L250) from 32 to 16 and changing [the absorbing width](https://github.com/ChapmIndustries/simulation-theory/blob/b6c2c1d1e981c4331a8be31c08900f1e3fe8b06c/experiments/rm39_capture.py#L1073) from 128 to 127 each went undetected by all 94 tests. These are two new gaps. [MC](../runs/2027-01-01_rm45.md#lf-mutation-audit) caught all five older LF edits.

MF’s **P1** concern affects reuse of the forecast. [The CO efficiency and air partner counts](https://github.com/ChapmIndustries/simulation-theory/blob/b6c2c1d1e981c4331a8be31c08900f1e3fe8b06c/src/simtheory/mixed_reference.py#L113-L129) assume the initial 18 Å mixture. Keep that baseline reproducible when comparing a forecast that updates the counts. Also document why the eight draws split four and four.

[Gemini MG](reviews/REVIEW_RM36e-43_MG_Gemini_2027-01-01.md) used pasted material. All quoted external numbers were recalled and unverified. MG asked how the rule handles single and triple bonds, whether binding fits constrain reaction barriers, where NO was lost and what happens after waves return. The [review table](WHITEPAPER.md#what-did-mf-and-mg-review) connects each concern to the later evidence. The [scores](#project-scorecard) apply to the earlier studies only.

#### What did NF and NG review?

[Grok NF](reviews/REVIEW_NF_Grok_2027-01-01e.md) reproduced the RM-44 table and the four RM-46 tables. The [HOCO and CO findings](#why-restrict-the-rule-to-static-energies) limit the use of the binding result. Nine of 21 deliberate changes escaped the four selected test suites. [NB’s 24 edits](WHITEPAPER.md#what-did-nf-and-ng-review) were a different set. The oxygen decision in RM-46 still rests on one event.

[Gemini NG](reviews/REVIEW_NG_Gemini_2027-01-01e.md) questioned the reference energies, the methane barriers, the interpretation of the planar echo and the small NO counts. Its external numbers were recalled and unverified. [The white paper](WHITEPAPER.md#what-did-nf-and-ng-review) keeps the outside reviews separate from the project scorecard. No scores change here.

#### What did OF and OG review?

[Grok OF](reviews/REVIEW_OF_Grok_2027-01-02a.md) changed the programs in 22 ways. The selected tests caught 14. Later tests caught one more, E4, which weakened the capture check. The [PC patch](../handoff/patches/PC_2027-01-02b/0001-Land-PC-RM-51-held-out-barrier-panel-on-laws-28-29-3.patch) and [PE tests](../tests/test_of_witnesses.py) subsequently caught the other seven through their effects on the calculations.

[Gemini OG](reviews/REVIEW_OG_Gemini_2027-01-02a.md) recommended testing transition states outside the methane fit, calibrating competing routes for nitrogen and checking reflected waves at other angles. The [new boundary result](#what-changed-at-the-resistive-boundary) covers one oblique launch. [The white paper](WHITEPAPER.md#what-did-of-and-og-review) records OG’s assessments of the earlier work. The project scores are unchanged.

#### What did PF and PG review?

[Grok PF](reviews/REVIEW_PF_Grok_2027-01-02b.md) rated the original 3D field 8.5/10, the RM-45c boundary and OA port 7.5 each, and law 31 5.0. [The outside-contact failure](#why-keep-law-31-out-of-mixtures) blocks mixed runs. The selected tests also missed a deliberate change that drew launch distances uniformly, giving the centre too much weight. Check that the mean squared fraction of the launch radius is near one half for uniform coverage of the disk.

[Gemini PG](reviews/REVIEW_PG_Gemini_2027-01-02b.md) gave RM-49, RM-45c and law 31 scores of 7.3, 6.8 and 6.2 respectively. PG relied on recalled values. [The review record](WHITEPAPER.md#what-did-pf-and-pg-review) separates questions about v0.1 from the later flux fix. Project ratings stay unchanged.

#### What did QF and QG review?

[Grok QF](reviews/REVIEW_QF_Grok_2027-01-02c.md) and [Gemini QG](reviews/REVIEW_QG_Gemini_2027-01-02c.md) reviewed the earlier RM-49b to RM-52 work. Their overall scores out of ten apply to those experiments. The project ratings stay unchanged.

| Earlier study | QF | QG | What matters for the next test |
| --- | ---: | ---: | --- |
| RM-49b, 3D field | 9.0 | 9.3 | Check drift under driven charge and waves travelling at an angle. |
| RM-50, 3D ions | 7.0 | 8.2 | [Self-force](#can-an-ion-push-itself) limits general use. [RM-53](#when-do-two-ions-stay-together) tests its own 3D criterion. |
| RM-51, barriers | 8.0 | 7.0 | Check the products reached on both sides of each saddle and report reaction energies. |
| RM-52, nitrogen | 8.0 | 6.7 | Resolve the [high reverse barrier](#did-law-33-leave-enough-free-nitrogen), missing products and tests of collision labels. |

[QB](../runs/2027-01-02_qb.md) caught nine earlier **PF** changes to fields, walls and nitrogen code. The [QC patch](../handoff/patches/QC_2027-01-02c/0001-Land-QC-law-32-VALENCE_SCREEN-experimental-RM-54-reg.patch) covers PF’s three law 31 cases. [QF’s list](WHITEPAPER.md#what-did-qf-and-qg-review) is separate, even where names repeat.

#### Why did zero and one both fail?

**[CA / RM-26 · FAIL](../runs/2026-12-30_rm26.md).** Each periodic cube measured 64 Å on a side and contained 790 N₂, 210 O₂ and 240 free oxygen atoms. Each encounter drew a single electronic state. Over 81.444 femtoseconds (fs), both ways of counting found zero NO and zero free nitrogen atoms.

| Temperature | [Expected NO per box from RM-24b](../runs/2026-12-30_rm26_rates.tsv) | Observed NO | Initial rate implied by one NO, relative to the model |
| ---: | ---: | ---: | ---: |
| 2,500 K | 1.87 × 10⁻⁶ | 0 | 535,272× |
| 3,000 K | 2.76 × 10⁻⁵ | 0 | 36,220× |

Zero falls below half the model rate. A single molecule already exceeds twice that rate. **No integer outcome could pass.** The comparison cannot tell us whether the isolated rates carry over to a gas.

**Could the box form NO at all?** In a [separate control](../runs/2026-12-30_rm26.md#tests-and-reproduction), a known reactive collision crossed the periodic boundary with the heat bath off. The admitted encounter produced one NO and one N. The rejected one produced neither. Neither control contributed to the gas counts.

#### How much NO stayed in the gas?

**[DD / RM-26b · FAIL LOW](../runs/2026-12-31_rm26b.md).** Each of eight compressed boxes at 3,000 K started with free N atoms making up **40%** of the gas particles. That let N attack O₂ immediately. Almost all of the **33.36** predicted NO molecules came from this second reaction. The first reaction, O + N₂, remains too rare to measure here.

After 651.55 fs, **11** NO molecules remained by the [planned count](../runs/2026-12-31_rm26b_REGISTRATION.md). Passing required **17–66**. The [measured ratio](../runs/2026-12-31_rm26b_rates.tsv) was **0.330×** the initial RM-24b forecast. Its conditional two-sigma Poisson interval, 0.162–0.596, crosses 0.5. The point failed even though the interval includes part of the passing range.

**Where did the encounters go?** Of 765 N + O₂ approaches, 32 cleared the entrance rule and 19 reached contact. Eight final NO pairs matched an admission by atom identity. Three others also counted. A final pair need not have survived the 200 fs required in isolation. The count measures net retention in this unusual mixture. The [record](../runs/2026-12-31_rm26b.md#interpretation) cannot tell us whether the heat bath interrupted reactions.

#### When did the box match the rate?

**[EB / RM-26c · PASS](../runs/2026-12-31_rm26c.md).** Each compressed box started with 384 free N atoms and 512 O₂ molecules. It contained no NO or N₂. We drew thermal velocities once and let the gas evolve without further resets. For the first time in this series the **early net rate** in a many-body box came within a factor of two of the isolated N + O₂ → NO + O prediction at both temperatures.

| Starting target | Boxes | Predicted NO | Net NO after 325.78 fs | [Rate / model](../runs/2026-12-31_rm26c_rates.tsv) | Rate / Baulch |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3,000 K | 8 | 44.48 | 51 | 1.147× | 2.342× |
| 2,500 K | 12 | 43.51 | 29 | 0.666× | 1.314× |

Both points also passed the separate factor-of-three comparison with Baulch. The [uncertainty ranges](WHITEPAPER.md#when-did-the-box-match-the-rate) extend outside one limit in each row. The test covers this seeded mixture over a short time. The rate in unseeded air remains open.

**What changed?** In [28 matched encounters](../runs/2026-12-31_rm26c.md#matched-thermostat-experiment) from RM-26b, with other particles removed, the original heat bath left **2** NO after 81.44 fs. Resetting speed alone left **11** and free flight left **20**. Repeated resets can disrupt these encounters. The full boxes also differed in composition and duration, so the original FAIL LOW stands.

#### Why did the gas get so hot?

**[FE / RM-32 · INCONCLUSIVE for equilibrium](../runs/2026-12-31_rm32.md).** One seeded **law 16** box at each temperature continued after the early measurement. The gas could keep the energy released as bonds formed. With no further cooling, the starting temperature stopped describing the mixture.

| Start | Peak NO count | [Mean NO in the final quarter](../runs/2026-12-31_rm32_scores.tsv) | [Expected NO if held at the start temperature](../runs/2026-12-31_rm32_equilibrium.tsv) | Late nitrogen / oxygen temperatures |
| --- | ---: | ---: | ---: | --- |
| 2,500 K | 97 | 79.71 | 17.94 | 8,529 / 8,126 K |
| 3,000 K | 93 | 76.27 | 35.89 | 8,968 / 8,828 K |

Both NO counts fell back from a peak. Free nitrogen was still changing too quickly, and both gases were too hot for the fixed-temperature comparison. All four raw predictions for reaction ratios missed. The [plan](../runs/2026-12-31_rm32_REGISTRATION.md) rules out an equilibrium verdict under those conditions. Keep these runs as a **heating control**. The early [RM-26c result](#when-did-the-box-match-the-rate) stands. [RM-33](#how-can-no-form-without-a-counted-exchange) tested law 21 in a different box.

#### How can NO form without a counted exchange?

**[GA / RM-33 · INCONCLUSIVE for equilibrium](../runs/2026-12-31_rm33.md).** The eight boxes began with free nitrogen and oxygen atoms as well as N₂ and O₂. A local heat bath exchanged energy with the atoms. We followed the same **31.27 picoseconds** in each box and averaged the last quarter over four boxes at each temperature.

| Target | Largest pooled species temperature error | [Mean NO per box](../runs/2026-12-31_rm33_scores.tsv) | [Model prediction](../runs/2026-12-31_rm33_equilibrium.tsv) | Forward / reverse events |
| --- | ---: | ---: | ---: | ---: |
| 2,500 K | 1.21% | 1.247 | 2.323 | 0 / 0 |
| 3,000 K | 0.93% | 3.035 | 4.630 | 0 / 0 |

Both mean NO counts were within a factor of two of the model predictions. To count N + O₂ ⇌ NO + O, we had to see the **same oxygen atom** change partners within 20.36 femtoseconds, with no other nearby bond changes involving the three atoms during the required quiet intervals. Finding a free-standing NO molecule tells us who is bonded now. It cannot tell us how they got together.

The [plan](../runs/2026-12-31_rm33_REGISTRATION.md) required at least 20 such events from at least two boxes at each temperature. **Two zeros cannot establish balance.** At 2,500 K the late NO count also changed by 31.97%, above the 20% limit. Free N remained more than 100,000 times the prediction at both temperatures.

#### How long would a direct test take?

[Gemini GG](reviews/REVIEW_RM31_RM27d_RM32_GG_Gemini_2026-12-31.md) put chemical relaxation in real air on the order of milliseconds at 2,500 K and tens to hundreds of microseconds at 3,000 K. Our boxes ran for picoseconds. Even a microsecond is a million picoseconds. These estimates give context. The actual [run sizing](../runs/2026-12-31_rm33long_REGISTRATION.md) uses the model’s rare pairs of reactants and RM-31 rates.

The **unrun** plan starts eight boxes with zero NO and eight with 12 NO at each temperature, without free atoms. It calls for **10¹² bins per box at 2,500 K** and **2 × 10⁹ at 3,000 K**, compared with 96 bins analysed here. At the [measured cost](../runs/2026-12-31_rm33.md#longer-run-requirement), the full design would take roughly **6.9 million CPU-years**. First check the timing rule against known exchanges with and without bath contacts. A faster sampling method would need its own plan.

#### Can two starts reach the same NO count?

**[HA / RM-35 · PASS for the local law 22 cell](../runs/2026-12-31_rm35.md).** The [forecast](../runs/2026-12-31_rm35_plan.tsv) tried temperatures from 2,500 to 6,000 K. **4,500 K** was the first temperature expected to give enough exchanges within the computing budget. Only that temperature went into production. Each cell kept 32 nitrogen and nine oxygen atoms arranged as 20 pairs and one free atom. The free atom could trade places with a partner in a pair. The bath refreshed motion **between** encounters.

Eight cells began with no NO. Another eight began with eight NO molecules each. The [last-quarter means](../runs/2026-12-31_rm35_scores.tsv) were **2.256 and 2.579**. Pooled together they gave **2.417** against **2.706** in the full model. The largest error in the entering species temperatures was **0.24%**.

| Exchange | Forward | Reverse |
| --- | ---: | ---: |
| O + N₂ ⇄ NO + N | 53 | 50 |
| N + O₂ ⇄ NO + O | 80 | 77 |

Those **260 late exchanges** let us compare directions. The fixed supply of pairs limits the difference between forward and reverse counts. The test found compatible averages and leaves microscopic balance uncertain. As [HG warned](reviews/REVIEW_RM34_RM33_RM27e_HG_Gemini_2026-12-31.md), heating the cell changes the chemistry. This design also excludes breakup and association. The [2,500–3,000 K continuous gas question](#how-long-would-a-direct-test-take) stays open.

**When does the bath intervene?** A [supplementary replay](../runs/2026-12-31_rm35_contacts.tsv) applied RM-33’s refresh interval during six successful flights. **None of the six** had the original products at the endpoint. Each first refresh came before the original atoms made contact. A kick could redirect an approaching atom. These selected flights cannot tell us how often a bath breaks up an existing product or turns a miss into a hit.

#### Do cooler cells agree?

**[IA / RM-38 · PASS at both temperatures](../runs/2026-12-31_rm38.md).** Keep 20 pairs and one free atom. Start half the cells with no nitric oxide and the rest with eight NO molecules. The free atom can exchange partners. A heat bath resets the motion between encounters. We averaged the number of NO molecules over the final quarter of each history.

| Temperature | From 0 NO | From 8 NO | Pooled mean | Model target | Distinct late exchanges |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3,000 K | 0.7262 | 0.9785 | **0.8524** | 0.9661 | 194 |
| 3,500 K | 1.2981 | 1.3183 | **1.3082** | 1.5455 | 202 |

The means from the [two starts](../runs/2026-12-31_rm38_scores.tsv) agreed within a factor of 1.5. Both pooled counts fell within a factor of two of the ideal model. Both temperatures cleared the 150-exchange minimum and passed the balance and bath checks. The shared 4,500 K control also passed. The experiment cannot tell us how a continuous gas with a changing number of free atoms settles.

**Why investigate a pass?** A [master equation](WHITEPAPER.md#what-did-the-early-rates-predict) uses the early reaction rates to predict how often the cell should contain each possible number of NO molecules. It gave **1.765 NO at 3,500 K**. Its equilibrium constant for N₂ + O₂ ⇌ 2 NO was **56.5% above** the JANAF thermodynamic tables. That percentage compares constants. The original test scored the count against the model in the table. [JB](#what-changed-at-2500-k) separated the rate estimate from the test of the cell.

#### What changed at 2,500 K?

**[JB / RM-38b · FAIL](../runs/2027-01-01_rm38b.md).** The cell spent 91% of the late observation time with no NO. Starting with zero or eight NO gave compatible averages and there were 222 distinct late exchanges. The [pooled mean](../runs/2027-01-01_rm38b_scores.tsv) was **0.177 NO per cell**. It fell below half the continuous model’s **0.484** as anticipated. The master equation’s **0.271** was 1.536 times the observation, just above the allowed 1.5. That second miss was unexpected. The fresh 4,500 K control passed.

**The older discrepancy at 3,500 K.** Most of the excess came from the fitted forward-to-reverse ratio for O + N₂ ⇌ NO + N (case 6). With a [fixed number of opportunities in each direction](../runs/2027-01-01_rm38b_comparison.tsv), the net equilibrium constant was **0.970 times JANAF**, down from 1.565. This check measured rates separately. It found no defect requiring a change to law 22. The original cell verdicts stand.

#### How often did carbon dioxide form?

**[CC / RM-27 · FAIL HIGH](../runs/2026-12-30_rm27.md).** Experimental law 18, [`CARBON`](../src/simtheory/contracts/reactive_md/carbon.py) (`0x434D0011`), binds two oxygen atoms on opposite sides of carbon. The [linear geometry and binding energy](../runs/2026-12-30_rm27.md#what-was-calibrated) were calibration targets. The calculated frequency of the bending vibration was about 18% above the comparison value.

At 1,500 K, **400 of 24,000** CO + OH encounters produced retained CO₂ + H. The rate reached **16.53×** the Joshi–Wang low-pressure value. The upper limit was **3×**. In the 658 paths that showed [HOCO bonds](../runs/2026-12-30_rm27.md#hoco-residence), the first such interval lasted a median **26.7 fs**. Even the 338 products with a first interval under 50 fs contributed 13.97 times the reference rate. Long-lived intermediates alone cannot explain the excess.

#### What did law 19 fix?

**[DB / RM-27b · FAIL](../runs/2026-12-31_rm27b.md).** Law 18 offered an easy route for hydrogen to leave HOCO. [Law 19, `HOCO_SADDLE`](../src/simtheory/contracts/reactive_md/hoco_saddle.py) (`0x434D0012`) changes the forces near two arrangements, one as OH approaches CO and one as H leaves. Only static molecular data set these corrections. At 1,500 K, among encounters that reached HOCO, the fraction yielding retained CO₂ fell from **60.79% to 11.01%**.

| Temperature | [Raw rate / Joshi–Wang](../runs/2026-12-31_rm27b_gate.tsv) | [Still in HOCO at 1.2 ps](../runs/2026-12-31_rm27b_outcomes.tsv) among paths that formed it |
| --- | ---: | ---: |
| 1,000 K | 1.55× | 320 / 1,766 (18.12%) |
| 1,500 K | 2.62× | 106 / 1,154 (9.19%) |
| 2,000 K | 2.92× | 33 / 766 (4.31%) |

All three raw rates and all three rates filtered by total product vibration passed the factor-of-three test. The raw slope missed by **91.3%** from 1,000 to 1,500 K and **21.7%** from 1,500 to 2,000 K against a 25% limit. The plan required **under 2%** still in HOCO at each temperature. All three missed. Law 19 remains experimental. [Following the same paths for longer](#upcoming-checks) could show how often the remaining groups return to CO + OH or release H.

#### What did law 20 change?

**[EA / RM-27c · FAIL](../runs/2026-12-31_rm27c.md).** When CO meets OH, the four atoms can stay together as HOCO before separating. Law 19 let the O–C–O backbone straighten until two expected shapes became indistinguishable. Experimental law 20, [`HOCO_PATH`](../src/simtheory/contracts/reactive_md/hoco_path.py) (`0x434D0013`), restores two bent shapes and a barrier to twisting between them. The entrance and exit heights stayed fixed. The [collection](https://github.com/ChapmIndustries/simulation-theory/commit/5d05fd0e60a4b13bc29466ef2ddae3d65ec04fec) reports that moving law 20 into its own module reproduced the raw file byte for byte. No rate entered the fit.

| Temperature | [CO₂ retained / launches](../runs/2026-12-31_rm27c_outcomes.tsv) | Raw rate / Joshi–Wang | Median first time together as HOCO |
| --- | ---: | ---: | ---: |
| 1,000 K | 14 / 24,000 | 0.867× | Unresolved |
| 1,500 K | 22 / 16,000 | 1.363× | 540.22 fs |
| 2,000 K | 29 / 12,000 | 1.661× | 177.63 fs |

All three rates fall within a factor of three. The [joint test](../runs/2026-12-31_rm27c_gate.tsv) still failed. The slope from 1,000 to 2,000 K missed by **60.6%**, beyond the **50%** limit. This interval differs from the two shorter ones in RM-27b.

The [separate lifetime requirement](../runs/2026-12-31_rm27c_REGISTRATION.md) also failed. At 1,000 K, **223 of 410** first HOCO episodes were still running when tracking stopped. We know only how long they had lasted so far. Even the shortest possible sample median, **1,120.77 fs**, exceeds the 1,000 fs ceiling. The [continuation](#where-did-the-352-hoco-groups-go) kept the same forces and followed those groups to separation.

#### Where did the 352 HOCO groups go?

**[FA / RM-27d · FAIL on lifetime alone](../runs/2026-12-31_rm27d.md).** At 1.2 picoseconds (ps), 352 groups of atoms were still together as HOCO. Following the same paths longer produced **23 more H + CO₂** and **329 returns to CO + OH**. The [last 57](../runs/2026-12-31_rm27d_branches.tsv) still together after 20 ps all returned. The study left 31 timeouts outside HOCO unchanged.

| Temperature | Added CO₂ | [All retained CO₂ / original starts](../runs/2026-12-31_rm27d_outcomes.tsv) | Rate / Joshi–Wang | Median first time together |
| --- | ---: | ---: | ---: | ---: |
| 1,000 K | 7 | 21 / 24,000 | 1.301× | **1,478.08 fs** |
| 1,500 K | 9 | 31 / 16,000 | 1.921× | 540.22 fs |
| 2,000 K | 7 | 36 / 12,000 | 2.062× | 177.63 fs |

Seven extra products raised the cold count by half, from 14 to 21. At the hot end the same gain took 29 to 36. That flattened the trend. All three rates passed, and the [1,000–2,000 K slope error](../runs/2026-12-31_rm27d_gate.tsv) fell from **60.6% to 42.95%**, inside the 50% limit.

All 912 first episodes now have measured durations. At 1,000 K the median exceeds the **1,000 fs** ceiling. [Gemini FG](reviews/REVIEW_FG_Gemini_2026-12-31.md) considers more than one picosecond plausible in a classical model. That is an unverified estimate. Before choosing a future test, compare the ceiling with a published statistical calculation of the lifetime using [RRKM theory](WHITEPAPER.md#what-did-the-extra-time-reveal) for a comparable sample and definition of lifetime. The [original decision](#what-did-law-20-change) stands and law 20 remains experimental.

#### How long should HOCO last?

**[GE / RM-27e · INCONCLUSIVE against published results](../runs/2026-12-31_rm27e.md).** In 52,000 new CO + OH collisions, [all three CO₂ rates](../runs/2026-12-31_rm27e_outcomes.tsv) were high but inside the allowed factor of three. The slope error was **5.13%**, inside the 50% limit. At 1,000 K the [median first spell together](../runs/2026-12-31_rm27e_branches.tsv) was **1,405.15 fs**. The clock starts when the HOCO bonds first appear and stops at their first break, even if the atoms rejoin.

The [reference search](drafts/HOCO_LIFETIME_REFERENCES.md) could verify neither this thermal median nor the fraction of comparable groups that make H + CO₂ at any of the three temperatures. At 2,000 K, **32 of 254** groups made that product. This passes against a statistical calculation and fails against a fraction inferred from two rates. The [white paper](WHITEPAPER.md#can-a-good-rate-hide-a-wrong-product-fraction) shows how the total rate can still pass. Law 20 remains experimental and **RM-27d remains FAIL**.

#### How fast does prepared HOCO break apart?

**[IE / RM-27f · FAIL](../runs/2026-12-31_rm27f.md).** Begin with an excited HOCO group already assembled. Time how long it takes to separate. At three increasing energies, law 20 gave only **7.6%, 9.5% and 11.6%** of the rates calculated with the Blitz et al. (2025) MESMER model. The minimum acceptable rate was one third of the reference.

**Which products formed?** By 8 picoseconds (ps), 472 groups had returned to OH + CO and 41 had formed H + CO₂. The **447 unresolved** cases out of 960 could change the conclusion at every energy. [All three product comparisons](../runs/2026-12-31_rm27f_gate.tsv) are **INCONCLUSIVE**. A [prepared group](WHITEPAPER.md#what-if-we-start-inside-the-hoco-well) answers a different question from an incoming CO + OH collision. The earlier RM-27d and RM-27e decisions stand.

#### Did HOCO break apart fast enough?

**[JE / RM-27g · FAIL](../runs/2027-01-01_rm27g.md).** Law 26 makes it easier for the four atoms to separate. The measured breakup rates were 2.4 to 2.9 times those of law 20, comparing a 16 ps window with the earlier 8 ps window. They still reached only **21.9%, 23.8% and 27.7%** of the MESMER model rates. Each needed at least one third.

**Which products formed?** The [split between OH + CO and H + CO₂](../runs/2027-01-01_rm27g_gate.tsv) passed at the two higher energies. At the lowest, 166 of 320 outcomes remained unknown, so the result was **INCONCLUSIVE**. In separate incoming collisions the [temperature trend](../runs/2027-01-01_rm27g_thermal_gate.tsv) missed by 52.3% against a 50% limit.

#### Why does the HOCO reference matter?

**[KB / RM-27h · PASS for classical total decay](../runs/2027-01-01_rm27h.md).** Prepare the short-lived group HOCO at a known energy and measure how quickly it breaks into either pair of products. In the simulation a vibration can take any share of the energy. In the quantum comparison it has steps and a minimum energy even at absolute zero.

The **ZPE-stripped classical RRKM comparison** counts the ways energy can be shared as the group breaks apart. It treats vibrations and rotations continuously, omits tunnelling and removes differences in zero-point energy (ZPE). Those choices change which states contribute to the predicted rate. Over 16 ps, **960 new starts per energy** gave total rates **2.812, 1.158 and 0.769 times** that reference. All three point estimates met the factor-of-three rule. [The lowest-energy interval](WHITEPAPER.md#why-does-the-choice-of-reference-matter) extended to 3.077.

**The quantum comparison and the earlier temperature trend still fail.** The ratio falls from above one to below one as energy increases. We cannot tell from this comparison how much of the error comes from the forces. Laws 20 and 26 stay unchanged.

#### Where did the extra carbon dioxide come from?

**[HC / RM-36 · FAIL, 8 of 12 checks passed](../runs/2026-12-31_rm36.md).** At 2,000 K the [mixed rule](contracts/CONTRACT_MixedChemistry_v0.1.md) put hydrogen, oxygen, carbon monoxide and nitrogen in one box, with OH and free N and O to start reactions. Water, CO₂ and NO all formed. We compared the counts with a [forecast using our own isolated rates](../runs/2026-12-31_rm36_rates.tsv).

**Why is a mixture harder?** In an isolated collision we choose the two partners. In a mixture, carbon monoxide and hydrogen compete for oxygen. An oxygen atom tied up in CO₂ is unavailable to make water until it breaks free. Predicting the final counts means tracking who meets first and how long each bond lasts.

| Time in trillionths of a second | CO₂ counted | CO₂ predicted | Allowed count |
| ---: | ---: | ---: | ---: |
| 2.6062 | **6** | 0.309 | 0–2 |
| 5.2124 | **11** | 0.541 | 0–2 |
| 7.8186 | **17** | 0.725 | 0–3 |

Water finished at **7 against 16.1** (allowed 9–32). OH and NO passed all three checks, though zero NO would also have passed. [Atom totals, momentum and the full energy account](../runs/2026-12-31_rm36.md#physical-and-numerical-checks) balanced exactly. The replay reproduced the same counts. The discrepancy survives even when the two runs agree on every count.

**Follow the oxygen.** The forecast makes CO₂ only through CO + OH. Using the observed supply of those partners after the run gave **0.436 expected events**. Even holding both at their largest possible counts gave a mean of only **3.189**. The next test followed the atoms themselves.

#### Did the barrier fix the mixture?

**[IB / RM-36b · FAIL, 16 of 20 checks passed](../runs/2026-12-31_rm36b.md).** Track the first time each of the original 17 final carbon and oxygen trios appeared together. [Eight](../runs/2026-12-31_rm36b_original.tsv) first formed through CO + O, five through CO + O₂ and four in more complicated or unresolved encounters. Counting each trio once avoids counting the same atoms every time a bond flickers.

[Isolated collisions](../runs/2026-12-31_rm36b_qct.tsv) exposed two routes where law 23 makes too much CO₂, from CO with O₂ or with HO₂. Both bring in two linked oxygen atoms. [Law 24](contracts/CONTRACT_MixedChemistry_v0.1.md#optional-law-24-for-rm-36b) adds a barrier to that approach. It peaks at 2.068 eV when the incoming oxygen is 2.25 Å from the carbon. Neither route gave a separated product in the new sample. A rare reaction could easily go unseen.

**One fresh comparison at 2,000 K.** From the same new start, law 23 gave **12 CO₂** and law 24 gave **1** after 7.819 ps. The forecast was **0.725**. [All seven CO₂ and all three water counts passed](../runs/2026-12-31_rm36b_gates.tsv). OH was low three times and NO high once. No CO₂ trio in the screened run stayed together for a full 200 femtoseconds (fs) under observation. Only 4.21 fs remained after the final trio reappeared. [JA](#did-the-rates-predict-the-mixture) extended the comparison to four new starts.

#### Did the rates predict the mixture?

**[JA / RM-36c · FAIL](../runs/2027-01-01_rm36c.md).** Three isolated reactions met the factor-of-three limit at 2,000 K. Would the same rates predict counts when all the atoms compete for partners? Start four boxes twice each, once under law 24 and once under law 25. Sum the four counts at the same instant under each rule.

| Time (ps) | Molecule | Allowed total | Law 24 | Law 25 |
| ---: | --- | ---: | ---: | ---: |
| 2.606 | CO₂ | 0–4 | **12** | **7** |
| 2.606 | NO | 1–9 | 8 | **11** |
| 5.212 | CO₂ | 0–6 | **15** | 4 |
| 7.819 | CO₂ | 0–7 | **14** | **8** |

Bold counts fell outside the [allowed ranges](../runs/2027-01-01_rm36c_gates.tsv). The other eight checks passed under both laws, including all six for OH and water. Both scored **9/12**. Law 25 brought one CO₂ count into range and lost one NO check. Each law 25 run replayed exactly.

The final change from 14 to 8 hides one box where the count rose from one to two. Seven of the eight final groups had a [history involving HOCO](../runs/2027-01-01_rm36c_identities.tsv). That clue alone cannot tell us how many reactions took place. The same three atoms can split and rejoin.

#### Which routes did the forecast miss?

**[KA / RM-36d · diagnosis](../runs/2027-01-01_rm36d.md).** All four law 25 boxes replayed exactly. At 2.606 ps the forecast expected about **4.747** nitric oxide molecules from N + O₂. That route accounted for only **one** of the 11 present. Six came from N + OH and four had histories with separate nitrogen and oxygen atoms. The forecast omitted those histories. The records cannot tell us what carried away energy in each encounter.

**The same three atoms can count many times.** The four boxes recorded 4,533 entries into the CO₂ count from just 14 distinct groups. At every first approach the incoming oxygen was within 1.30 Å of hydrogen. Four of eight final groups had been continuously present for less than 8 femtoseconds. In [isolated collisions](WHITEPAPER.md#what-counts-as-a-product) at 2,000 K, the rates for CO + OH, N + O₂ and N + OH were **0.876, 1.823 and 1.162 times** their literature values. All met the factor-of-three limit. Law 25 stays experimental. RM-36c remains a **FAIL** with 9 of 12 checks passed.

**RM-36d verdict — no single-channel attribution bug isolated in the four-draw replay.** Missing routes in a forecast do not rule out errors in the simulated reaction rates.

#### Why did the mixture still fail?

**[LA / RM-36e · FAIL](../runs/2027-01-01_rm36e.md).** The new forecast tracks 17 reaction terms. We counted CO₂ only while the same carbon and two oxygen atoms had stayed together uninterrupted for more than 200 femtoseconds. The forces stayed fixed. Each law 25 panel needed all 12 checks to pass.

| Four boxes per panel | Checks passed | Persistent CO₂ at the three counts | Nitric oxide at the same times |
| --- | ---: | --- | --- |
| Law 24 replay, comparison only | 7/12 | 7, 8, 4 | 8, 10, 10 |
| Law 25 replay | 10/12 | 1, 2, 4 | 11, 14, 14 |
| Law 25 held out | 11/12 | 2, 2, 3 | 13, 15, 14 |

All six persistent CO₂ checks passed on law 25. At 7.819 ps the [forecast](../runs/2027-01-01_rm36e_gates.tsv) gave **31.747751 NO** per four boxes. The lower limit was **15.873875**, so a count of 14 missed by two whole molecules in each panel. Replay also fell one short at 5.212 ps. Only the held-out boxes tested the revised forecast on fresh starts. Keep law 25 experimental.

#### Where did the free nitrogen go?

**[MB / RM-36f · FAIL on isolated rates](../runs/2027-01-01_rm36f.md).** Two different histories gave the same final count. In the first four boxes, 17 NO episodes began and 3 ended. In the other four, 24 began and 10 ended. Both left **14 NO**. These are the [RM-36e boxes](#why-did-the-mixture-still-fail) again.

The largest missing source was **N + OH → NO + H**. The [counts](../runs/2027-01-01_rm36f_routes.tsv) were 8 and 9 against 24.0 expected in each panel. Nitrogen quickly entered N₂ and NH. Only 2 and 9 free N atoms remained against 16.73 expected. The counts alone cannot separate too few encounters from a low probability of reaction.

In [isolated collisions](../runs/2027-01-01_rm36f_qct.tsv) at 2,000 K, N + NO removed NO at **3.705 times** the central Baulch rate, outside the allowed factor of three. Yet the two panels together gave only **six distinct N₂ + O outcomes** from this route against 15.52 expected. The O + NO point estimate also missed, at 3.123 times its reference on only three events. H + NO passed at 0.585. A fast isolated reaction can be rare in a box where free N runs out. [The white paper](WHITEPAPER.md#where-did-the-free-nitrogen-go) separates the two measurements.

#### Did slower NO loss restore the count?

**[NC · RM-36g FAIL](../runs/2027-01-01_rm36g.md).** At 2,000 K, isolated N + OH formed NO at **1.062×** the Baulch reference under law 25. Experimental law 30 slowed N + NO → N₂ + O. Its isolated loss rate passed at **0.784×** the reference. Each group of four boxes needed **16–63 NO**. The two replay groups ended at **11** and **16** and the fresh group at **14**. Only the second passed.

Across the eight repeated boxes, N + NO destroyed five fewer NO molecules, but N + OH formed five fewer. All routes together left 27 NO, down from 28. Free nitrogen went into N₂ and NH. The [population records](WHITEPAPER.md#did-slower-no-loss-restore-the-count) show why the next test must time these bonds. The same two nitrogen atoms can separate and return many times.

**[OA · engineering PASS](../runs/2027-01-02_oa.md).** After the move to [mixed_no_core](../src/simtheory/mixed_no_core.py) and [mixed_box_core](../src/simtheory/mixed_box_core.py), all [43 tables from RM-36d through RM-36g](../runs/2027-01-02_oa_comparison.tsv) matched byte for byte. Reproducing the counts leaves the failed prediction intact.

#### What removed the free nitrogen?

**[PE · RM-52 FAIL](../runs/2027-01-02_rm52.md).** Across the [twelve law 30 boxes](../runs/2027-01-02_rm52_panels.tsv), the number of free nitrogen atoms fell from **192 to 20**. Count nitrogen atoms in the other groups and the difference balances.

| Final change across 12 boxes | Nitrogen atoms gained |
| --- | ---: |
| 45 additional N₂ molecules | 90 |
| NH | 40 |
| NO | 41 |
| Other groups | 1 |
| **Total** | **172** |

Did isolated reactions remove nitrogen too quickly? [Six tests at 2,000 K](../runs/2027-01-02_rm52_rates.tsv) found no rate above three times its reference. In fact N + N + N formed N₂ at only **0.016×** the reference rate. No trial produced NH + H from N + H₂ or the reverse. Both directions were too slow. NH + O, NH + OH and N + OH passed.

The census measures the net number bound at the end. An atom can change partners many times. [RM-55](#did-law-33-leave-enough-free-nitrogen) revisited the barriers and the role of the third particle.

#### Did law 33 leave enough free nitrogen?

**[QE · RM-55 FAIL](../runs/2027-01-02_rm55.md).** More nitrogen remained free, yet both complete groups still fell short of the nitric oxide target. The [N–H–H barrier](WHITEPAPER.md#why-was-hydrogen-transfer-so-rare) helps explain why the earlier exchange test was difficult. For H + NH → N + H₂, [Grok QF](reviews/REVIEW_QF_Grok_2027-01-02c.md) found 1.73 eV, about 40 kcal/mol, on law 30. [Gemini QG](reviews/REVIEW_QG_Gemini_2027-01-02c.md) reported about 4.4 kcal/mol for a published calculation. [The source comparison](WHITEPAPER.md#why-was-hydrogen-transfer-so-rare) distinguishes that estimate from the 2.323 kcal/mol electronic reference used in RM-55. The new model lowers that barrier, but the [rates](../runs/2027-01-02_rm55_rates.tsv) still need testing.

| At 2,000 K under law 33 | What happened | Decision |
| --- | --- | --- |
| N + H₂ → NH + H and the reverse | 1 in 7,680 forward, 10 in 3,584 reverse | **INCOMPLETE** in both directions |
| N + N + N → N₂ + N | 49 in 16,384, **0.015×** the reference rate | **FAIL** even giving every unresolved trial credit. N₂ and argon as third bodies remain unresolved. |
| [Final NO per four boxes](../runs/2027-01-02_rm55_panels.tsv) | **11** and **15**, each needing **16–63** | Both **FAIL**. The last group had 14 across only three boxes and is **INCOMPLETE**. |

Of 176 free N atoms across [11 completed boxes](../runs/2027-01-02_rm55_budget.tsv), 32 remained free. The net fall of **144** balances exactly with 64 more atoms in N₂, 37 in NH, 40 in NO and 3 in other groups. Law 30 lost **158** on the same eleven starts. The free-N problem remains open because the totals cannot tell us which collisions or cooling steps kept the atoms bound. Keep law 33 experimental and trace the energy taken up by each partner.

#### Why did the kicks disagree?

**[BE · exact equivalence FAIL](../runs/2026-12-30_be.md).** A kick is the change in momentum assigned by the force calculation. An independent implementation of the written law 15 agreed on potential energy for every shared arrangement. It disagreed on **550 of 8,192** random kick vectors by at most two integer units per component. **33 of 120** paths diverged. All 120 finished with the same reaction outcomes in both programs. The RM-23 rate verdict stands.

**[CB · exact replay PASS](../runs/2026-12-30_cb.md).** The [erratum](drafts/PROPOSAL_NITROGEN_ZELDOVICH.md#erratum-2026-12-30) specifies which inactive neighbours count, when to double a rounded response and where to round the radial force. The [amended reference](../impl/zeldovich_ref.py) matched production on **8,365 arrangements** and **1,594,279 frames across 120 paths**, including the 33 earlier discrepancies. CB used knowledge of production. The [blind BE failure](../runs/2026-12-30_be.md#minimal-witnesses) stands, and the production rule is unchanged.

#### Which reference is live?

**[EC · one Zeldovich reference](../runs/2026-12-31_ec_REGISTRATION_ADDENDUM.md).** The corrected law 15 implementation now occupies [`impl/zeldovich_ref.py`](../impl/zeldovich_ref.py) unchanged. Use the [snapshot at 8ca7460](ARCHIVE.md#pre-erratum-zeldovich-reference-pr-144) for the blind BE code and original CB replay. BE remains FAIL and the corrected CB replay remains PASS. Consolidating the files adds no independent evidence about reaction rates.

#### How much water forms in the box?

Each of the three runs in the first table started with 128 H₂ and 64 O₂. A majority of the 128 oxygen atoms in water takes **65 water molecules**.

| Run | Mean water count over ticks 8,193–16,384 | Water at tick 16,384 | What the test found |
| --- | ---: | ---: | --- |
| [RM-H₂O, closed](../runs/2026-12-28_rm_h2o.md#count-comparison) | 7.492 | 5 | Free H led as predicted. Three other counts missed. **FAIL** |
| [RM-5, bath A](../runs/2026-12-29_rm5.md#registered-decisions) | 17.187 | 20 | 13 individual water molecules stayed together throughout the late window. **FAIL** |
| [RM-5, bath B](../runs/2026-12-29_rm5.md#why-the-water-count-stayed-low) | 19.838 | 22 | 15 individual water molecules stayed together. **FAIL** |

**Why does water form and then break up?** Follow [oxygen atom 262](../runs/2026-12-28_rm_h2o.md#watching-one-molecule-form). It held one hydrogen at tick 724 and picked up a second at 725. That made water by the model’s counting rule. By the sample at 805 it held just one again.

Forming a bond can release energy into motion. In this hot, closed box there is no cold wall to carry heat away. A later collision can put enough energy back into a bond to break it. The count can also change when atoms briefly cross a bond threshold. This explains how water can appear and disappear. It leaves open why the forecast missed three counts.

**Why did free hydrogen lead?** [Gemini UE](reviews/REVIEW_RMH2O_RM3_XB15_UE_Gemini_2026-12-29.md) estimated that the closed gas ended near **13,000 K**. At that temperature abundant free atoms are expected in a box that cannot lose heat. Their dominance gives no reason by itself to infer a defect in the model. The measured O₂ average of 24.243 exceeded 21.026, and O and OH fell short. Oxygen pairs may need longer than 1.3 picoseconds to break up. That explanation and the review’s equilibrium estimates remain unverified.

**Did cooling work?** [RM-5](../runs/2026-12-29_rm5.md#what-the-comparison-measures) reached its temperature band. Both runs shared the same hot start through tick 4,096. Their subsequent bath collisions differed. Water finished ahead of free H and OH in each run, but H₂ remained the most abundant molecule. A majority required more than 64 waters both on average and at the end. Neither run reached that count even once in the late window.

#### What limits the water count?

[RM-7](../runs/2026-12-29_rm7.md) cooled the gas in stages. Both boxes reached the temperature band and the H₂ count levelled off. The [forecast](../runs/2026-12-29_rm7_forecast.json) now included HO₂ and hydrogen peroxide (H₂O₂) and still predicted almost 128 waters. Neither run reached 65 even once. [RM-9](../runs/2026-12-29_rm9.md) extended the first history and added a second box that started with 128 waters. Both followed the same bath schedule.

| Start | Total time | Waters at start of 1,500 K hold | Late mean | Waters at end | H₂ at end |
| --- | ---: | ---: | ---: | ---: | ---: |
| RM-7 A · H₂ and O₂ | 4.56 ps | 37 | 38.36 | 39 | 77 |
| RM-7 B · H₂ and O₂ | 4.56 ps | 31 | 31.00 | 31 | 80 |
| RM-9 R · continuation of A | 52.12 ps | 37 | 46.00 | 46 | 77 |
| RM-9 P · water | 52.12 ps | 72 | 77.67 | 78 | 36 |

A picosecond (ps) is a trillionth of a second. The late averages cover the last 16,384 ticks in RM-7 and 65,536 in RM-9. The longer hold lasted 49.84 ps. The gap fell from 35 waters to 32, still four times the allowed eight. The P box **lost** 50 waters overall. Its majority tells us about the starting mixture. The R box never reached a majority.

**Count the hydrogen.** The same 77 H₂ pairs appeared in all 154 saved views during the R hold. They accounted for 154 of 256 hydrogen atoms. Even if all 102 others went into water, they could make only **51 waters**. Reaching 65 would require at least 14 fewer H₂ pairs overall. [Only eight original pairs](../runs/2026-12-29_rm9.md#what-the-boxes-contained) were present at the end. The views cannot show whether a pair briefly separated and rejoined between snapshots.

[Gemini UG](reviews/REVIEW_RM5_RM6_RM4_XB16_UG_Gemini_2026-12-29.md) asked whether RM-5 had allowed too little time for reactions. The longer hold in RM-9 still left the two boxes far apart. We then changed the cooling schedule and looked more closely at encounters in the earlier run.

#### Can the hydrogen find a partner?

**[RM-12 failed](../runs/2026-12-29_rm12.md#rm-12-decision).** Start one box with H₂ and O₂ and the other with water. Give both the same sequence of cooling targets, from 3,000 to 2,500 to 2,000 to 1,500 K. Repeat with three choices of which atoms the bath hits and how it kicks them. Each choice uses the same two starting preparations. After 10.75 ps the counts were **34 versus 79**, **27 versus 70** and **30 versus 77**. All three gaps exceeded eight waters, both at the end and on average over the last 1.30 ps.

For the first pair, 82 H₂ molecules used 164 of the 256 hydrogen atoms. That left enough hydrogen for at most **46 waters**. To come within eight of 79, the box needed 71 waters. Even with perfect use of the remaining atoms, at least **25 fewer H₂ molecules** would have to remain.

**They do meet.** A separate [tick-by-tick replay of RM-9](../runs/2026-12-29_rm12.md#did-rs-persistent-hydrogen-simply-lack-neighbors) followed all 77 pairs. Each met OH at least twice. Of 1,151 complete approaches, only three brought a hydrogen within 1.60 Å of the oxygen. None formed a new O–H bond by the counting rule. In 109 brief interruptions of the H₂ count, the same partners always came back together.

**Can OH take a hydrogen from H₂?** To make H₂O and leave a single H, one bond has to loosen as another forms. With the older v0.6 rule, the [energy along a chosen path](../runs/2026-12-29_rm12.md#what-a-direct-hydrogen-transfer-costs) rose by about **1.07 electron volts (eV)** above the starting molecules. A published electronic calculation gives about **0.24 eV**. The model even puts the products higher in energy where the reference puts them lower. Other routes may be easier. The [next comparison](#did-the-matched-barrier-make-water) changed the forces and kept the cooling schedule fixed.

#### Did changing the bonds help?

[RM-10](../runs/2026-12-29_reactive_md_rm10.md) tested v0.7 against v0.6 over much shorter runs with periodic velocity resets. The new rule matched the fitted properties of six isolated molecules. In the ignited box the late mean stayed at **6.828125 waters** and HO₂ rose from **12.875 to 14**. Both changes missed their targets. In fresh gas neither rule produced water or HO₂ at any sampled time.

A [later scan](../runs/2026-12-29_reactive_md_rm10.md#unregistered-checks-and-limitations) found a second low point in energy when the two oxygens in HO₂ or H₂O₂ were about 1.79 Å apart. The forces still depend on the separation there, but the counter stops calling the oxygens bonded beyond 1.60 Å. We do not know how often the gas reached those configurations.

**RM-11 failed.** The v0.8 refit removed the extra low points on the paths tested. It matched six energies for pulling isolated molecules apart and passed three checks on other reactions. It used the same hot start as RM-10. All three versions ended with seven water molecules. The prediction concerned the **last 64 samples**, so the last frame alone would hide a miss.

| Average after ignition | v0.6 | v0.7 | v0.8 | Required of v0.8 |
| --- | ---: | ---: | ---: | --- |
| Water | 6.828125 | 6.828125 | 6.75 | At least 6.828125 |
| HO₂ | 12.875 | 14 | 15.75 | Below 3 |

Fifteen groups with the same three atom identities each appeared in at least 90 consecutive samples. They explain at least 73.3% of late HO₂ observations. Could they split and rejoin between samples? [RM-14](#did-the-fragments-get-away) followed the partners at each small step under v0.7.

##### RM-11 source

VA brought TA’s [v0.8 ATCT rule](contracts/CONTRACT_ReactiveMD_v0.8.md) into the shared atom code. The [RM-11 plan](../runs/2026-12-29_reactive_md_rm11_REGISTRATION.md) defines the original targets. The [RM-13 replay](../runs/2026-12-29_rm13.md#isolated-molecules-and-historical-replay) reproduced the isolated scans and [all 22 final fields apart from timing](../runs/2026-12-29_rm13.md#digests). The [source record](WHITEPAPER.md#rm-11-source) distinguishes the original report from the replay.

#### Did the matched barrier make water?

**[RM-13 failed](../runs/2026-12-29_rm13.md).** Imagine moving one hydrogen from H₂ to OH while holding the approach angles fixed. The highest point in energy above the starting molecules is the barrier on that path. The old v0.6 rule put it too high. The v0.8 refit brought it down to zero. The new [v0.9 TRANSFER rule](contracts/CONTRACT_ReactiveMD_v0.9.md) raised it to **0.244182 eV**, close to the target of **0.244 eV**. The peak still occurred at the wrong bond lengths.

We then let the atoms move freely between cooling steps. We used the same 384 starting atoms and the same sequence of velocity draws. The prediction required all three changes below.

| In the same hot starting mixture | v0.8 ATCT | v0.9 TRANSFER | Predicted direction |
| --- | ---: | ---: | --- |
| Average water count over the last 64 samples | 6.75 | 7.390625 | Higher, passed |
| Average HO₂ count over the same samples | 15.75 | 15.765625 | Lower, failed |
| Distinct H₂ pairs counted as consumed during the run | 3 | 1 | Higher, failed |

**Which hydrogen made it into water?** [Tracing the atoms](../runs/2026-12-29_rm13.md) gave a more useful answer than the averages. None of the 59 starting H₂ pairs supplied a hydrogen to any water molecule in the late samples. Only [two oxygen atoms](../runs/2026-12-29_rm13.md#which-molecules-changed) explained all 41 extra water sightings across those samples. Both runs ended with seven waters. The change in the average gives no evidence that the intended reaction sped up.

#### Did the fragments get away?

**[RM-14 failed](../runs/2026-12-29_rm14.md).** A new tracker watched the same atoms at every fine step without changing the forces. This separate test used v0.7, one starting arrangement and three paired sets of random draws. Changing how often the bath reset velocities affected both temperature and the time each H–O–O group stayed together.

With the most frequent resets, the average time together rose by **79%** compared with the least frequent resets, counting at most 2,048 steps per spell. But the late count rose by only **0.50** against a required increase of at least one. The middle schedule gave the highest count.

The counter most often recorded HO₂ splitting into H and O₂. In **138 of 150** such cases, it stayed within 1.60 Å of at least one original oxygen throughout the observed gap. [Only 12](../runs/2026-12-29_rm14.md#4-the-graph-often-changes-before-fragments-separate) got farther than 2.5 Å from both. A change in the bond count can happen while the same atoms are still close enough to meet again.

#### How often do collisions make water?

**[WA / RM-15 passed its local comparison](../runs/2026-12-29_rm15.md#the-1500-k-decision).** A rate constant tells us how fast a reaction proceeds at a given temperature once we know how much of each reactant is present. To measure it, we sent two partners towards each other at many speeds, angles and offsets, without cooling them during the encounter. We counted separated products only if they stayed apart with the right bonds for at least 200 femtoseconds, a fifth of a picosecond.

In [RM-13](#did-the-matched-barrier-make-water), we raised the energy barrier for moving a hydrogen from H₂ to OH. That gave us a puzzle. Why raise the barrier when the gas already struggled to make water? The older rule made this particular reaction far too fast. Here is what happened when we [repeated the same collisions](../runs/2026-12-29_rm15_pairs.tsv) with the revised forces.

| At 1,500 K | Older rule (ATCT) | Revised rule (TRANSFER) |
| --- | ---: | ---: |
| H₂ + OH → H₂O + H, products in 2,800 attempts | 283 | 29 |
| Rate relative to the reference | 28.10 times | 2.88 times |
| O + H₂ → OH + H, products in 5,000 attempts | 257 | 23 |
| Rate relative to the reference | 17.79 times | 1.59 times |

We tried [three force laws at three temperatures](../runs/2026-12-29_rm15_rates.tsv). The [plan](../runs/2026-12-29_rm15_REGISTRATION.md) required at least five of seven TRANSFER estimates between one third and three times the reference at 1,500 K. **Six qualified**, against four for ATCT and three for ADAPTIVE under the same comparison. Of all seven comparisons, four were direct reactions with references in range. Two used formulas beyond their stated range. The seventh timed a temporary HO₂ group. A third body could carry away energy and let HO₂ survive much longer.

**Why count competing products?** When H met HO₂, we counted **23** pairs of OH groups and **30** cases of H₂ plus O₂. Both sets of [reference rates](../runs/2026-12-29_rm15.md#benchmarks-and-uncertainty) favour two OH groups instead. Each OH can take a hydrogen from H₂ to make water. Sending too few collisions that way could limit water formation even if the rate for OH itself is close. [RM-19](#what-did-the-longer-replay-find) followed slow encounters. [RM-21](#did-spin-weighting-help) then tested the split at two deadlines.

**How much confidence should we put in six matches?** We wanted both ends of each 95% uncertainty range to lie within 30% of the estimate. Only the temporary HO₂ count met that [precision goal](../runs/2026-12-29_rm15.md#precision) for TRANSFER. Across all laws, six of 21 estimates did. A second sample narrowed some ranges. It leaves the original decision intact. The [white paper](WHITEPAPER.md#how-close-were-the-collision-rates) gives the seven comparisons and what they can tell us about a gas.

#### Which collisions reach the bond?

**[WB / RM-16 · FAIL](../runs/2026-12-29_rm16.md#what-was-registered).** In one hot box, none of 13 fresh approaches between H₂ and OH reached the 1.68 Å interaction range while both molecules still met the strict bond rules. The team reused those starting shapes, drew new velocities and ran [64 pairs without further bath resets](../runs/2026-12-29_rm16_trials.tsv). Thirteen pairs reached that range under both rules.

After 8,192 fine steps, ATCT had made six lasting waters and TRANSFER none. That met the direction test. The plan also required **one to ten recrossings per rule**. Each scored zero. A recrossing requires the original molecules to return after a new bond forms. Lasting water takes priority, so the one ATCT encounter that returned and later made water counted as water. These selected encounters cannot give a gas reaction rate.

#### Did moving the peaks help?

**[XA / RM-17 · FAIL](../runs/2026-12-30_rm17.md#primary-results-at-1500-k).** A saddle is the high point along a reaction path where moving sideways costs energy. TRANSFER_SADDLE passed both [geometry checks](../runs/2026-12-30_rm17.md#geometry-results). At 1,500 K it needed six of seven estimates within a factor of three of the frozen references and four with 95% intervals within 30% of their estimates. It got **five and four**. On the same starts TRANSFER got **five and six**.

- H + O₂ yielded OH + O just once in 6,000 attempts on each rule. The earlier RM-15 sample had one success in 3,000. Doubling the denominator moved the estimate below one third of the reference.
- H + HO₂ yielded two OH groups on 71 of 3,300 starts with TRANSFER and 62 with TRANSFER_SADDLE. The first 1,150 starts alone suggested an increase from 23 to 29. The larger [paired comparison](../runs/2026-12-30_rm17_pairs.tsv) supplies no reason to adopt the new rule.

#### Does the bath still matter?

**[XB / RM-18 · PASS](../runs/2026-12-30_rm18.md#registered-results).** The bath periodically replaces atomic velocities. Under the PEROXIDE rule, the team adjusted its settings to keep the measured temperature histories close. They timed each new uninterrupted stretch with the same H and two O atoms in the same roles, counting at most 2,048 fine steps per stretch.

| Steps between resets | Mean gas temperature | Mean observed duration in steps |
| ---: | ---: | ---: |
| 256 | 2,783.08 K | 1,598.53 |
| 1,024 | 2,792.52 K | 931.99 |
| 4,096 | 2,786.05 K | 754.42 |

The shortest interval beat the longest by a factor of **2.11888** against a required 1.10. All three paired seeds agreed on the direction. All temperature checks passed. [The nine scored runs](../runs/2026-12-30_rm18_cells.tsv) shared one starting arrangement. Hydrogen and oxygen still shared energy differently. We can say the bath schedule matters here. We cannot infer an isolated breakup rate.

#### What if hydrogen and oxygen share the same temperature?

**[ZE / RM-22](../runs/2026-12-30_rm22.md) tested three questions.** The bath refreshed speeds frequently and replaced whole velocities less often. P is the number of fine steps between full replacements. The three schedules shared one starting arrangement and three paired seeds. This changes the bath and the thermal history from RM-18.

- **Temperature PASS.** The mean hydrogen and oxygen temperatures stayed close to the 1,500 K target. The worst ratio of larger to smaller means, including comparisons with the target, was 1.00397243 over the whole run and 1.00107474 late. Both are within **1.004** against a limit of 1.03.
- **Buffered HO₂ FAIL.** A bond counter that tolerates brief excursions gave [late averages](../runs/2026-12-30_rm22_cells.tsv) of **11.036** groups per box at P = 256 and **12.090** at P = 4,096. The short-period bath averaged **1.054 fewer** groups per box. We had predicted more. Two seeds gave a negative difference and one a positive difference.
- **Escape UNRESOLVED.** The strict counter recorded 22 splits into H and O₂. None survived the buffered rule. With no eligible losses, the escape fraction is undefined.

[Claude checked the legacy bath draws](reviews/VERIFY_ZA-ZE_Claude_2026-12-30.md). The full RM-22 campaign awaits a separate replay. Test more starting arrangements before inferring a general effect of the schedule. [UW](reviews/REVIEW_RM20-22_Zeldovich_UW_Gemini_2026-12-30.md) asks for uncertainty across the three seeds. Repeated observations of one box share the same history.

#### Which rates can we compare?

The [sourced kinetics table](WHITEPAPER.md#which-reference-goes-with-each-reaction) gives all 11 values at 1,500 K, units and printed pages. [XB’s source audit](research/XB_Kinetics_Reference_2026-12-30.md#frozen-evaluation-table) lists the formulas and uncertainty factors. The [reference code](../src/simtheory/kinetics_reference.py) keeps the original seven comparisons fixed and flags [extrapolations](../runs/2026-12-30_rm18_references.tsv).

| Rows | What the reference describes | Use at 1,500 K |
| --- | --- | --- |
| 1–3, 6 | [Baulch et al.](https://doi.org/10.1063/1.1748524), two reacting partners | In range. Row 6 uses only the high-temperature fit. |
| 4–5 | The two competing H + HO₂ outcomes | Both Baulch fits end at 1,000 K. [RM-19](../runs/2026-12-30_rm19.md#reference-choices) used an in-range alternative. |
| 7 | H + O₂ association at the high-pressure limit | The simulated 200 fs stay is a **capture diagnostic**. |
| 8–10 | Low-pressure recombination with argon | Row 9 uses [Tsang and Hampson](https://doi.org/10.1063/1.555759). All three need an argon density to give an effective two-body coefficient. |
| 11 | H₂O₂ breakup at the high-pressure limit | A rate per second for one molecule. |

[Gemini UQ](reviews/REVIEW_UQ_Gemini_RM15-HeH_2026-12-30.md) flagged the product clock and the missing physics. In the isolated RM-15 collisions, no third body carries away energy. A 200 femtosecond (fs) stay can count a temporary capture. That leaves the finite-pressure formation rate open.

#### Which way does the bond break?

**[YA / RM-19 · locally registered FAIL](../runs/2026-12-30_rm19.md#registered-decision).** COUPLED (law 11, `0x434D000B`) lets strain in the O–H bonds help stretch the O–O bond. At 1,500 K both COUPLED and TRANSFER met the two rate requirements. Each matched six of seven estimates within a factor of three and cleared the minimum rate for producing two OH groups. Using [in-range references](../runs/2026-12-30_rm19.md#reference-choices) for the competing reactions raised the match count for both laws.

The decisive test compares events on the same 3,300 starts. A **split** yields two OH groups and counts once. In an **abstraction**, the incoming hydrogen takes the other hydrogen, leaving H₂ and O₂. [COUPLED gave 78 splits and 71 abstractions](../runs/2026-12-30_rm19_gate.tsv). It needed at least **142 splits** with that many abstractions. TRANSFER gave 71 of each. Keep TRANSFER as the control.

#### What did the longer replay find?

[The team extended the replay for TRANSFER alone](../runs/2026-12-30_rm19.md#what-happens-after-the-short-deadline). Products could start separating as late as **2 ps** after contact, up from 300 fs. The products still had to stay apart for 200 fs. The observer also tracked water and free oxygen atoms.

Of the 245 starts that reached the original deadline unresolved, 47 went on to split. That raised the total to **118 splits against 71 abstractions**. There were also **165 H₂O + O outcomes**. One water molecule finished its required wait after 2 ps, so a strict stop at that time would confirm 164. Some [water outcomes](../runs/2026-12-30_rm19_residence.tsv) could qualify within the short window. [RM-21](#did-spin-weighting-help) used fresh starts for its two-law comparison. This replay leaves the RM-19 decision unchanged.

#### Can an OH group make water?

**[YB → ZA / RM-20 · point PASS](../runs/2026-12-30_rm20.md).** An incoming OH brings an extra oxygen. For OH + HO₂ → H₂O + O₂ at 1,500 K, the [integrated rules](../runs/2026-12-30_rm20.md#integration-on-the-rm-19-base) retained the following products.

| Rule | Retained / launched | Rate divided by the evaluated rate |
| --- | ---: | ---: |
| TRANSFER, law 9 | 73/1,450 | 1.9257 |
| Well only, law 13, analysis only | 67/1,450 | 1.7674 |
| HO2OH_SADDLE, law 12 (`0x434D000C`) | 62/1,450 | 1.6355 |

The [original plan](../runs/2026-12-30_rm20_REGISTRATION.md) used earlier identifiers. Law 11 remains COUPLED. The plan scored the full correction on its rate and agreement with TRANSFER on all unaffected channels. Those channels matched exactly. TRANSFER already fell within a factor of two. The correction reduced the overestimate, but its [95% Wilson interval](../runs/2026-12-30_rm20_channel6.tsv) of 1.2813–2.0822 extends above 2. The search did not establish a saddle below the energy of the incoming reactants.

**[Argon](../runs/2026-12-30_rm20.md#argon-at-1500-k) · UNRESOLVED.** In a separate H + O₂ experiment, **0/1,024** starts at each of three argon densities yielded an isolated, bound HO₂ after a qualifying collision with Ar. All three reference rates fit the uncertainty intervals. The sample cannot resolve a pressure trend. [UW](reviews/REVIEW_RM20-22_Zeldovich_UW_Gemini_2026-12-30.md) points out that rare stabilization could easily escape a sample this small.

#### Did spin weighting help?

**[ZB / RM-21 · locally registered FAIL](../runs/2026-12-30_rm21.md).** At first contact the [program](../runs/2026-12-30_rm21_REGISTRATION.md) chooses a singlet or triplet label that changes the classical forces. The test compared 3,300 fresh H + HO₂ starts at 1,500 K. For each law the separation could begin up to 2 ps after contact and had to last another 200 fs. A split makes two OH groups. An abstraction leaves H₂ and O₂.

| [Law](../runs/2026-12-30_rm21_gate.tsv) | Splits | Abstractions | Split rate / reference | Splits per abstraction |
| --- | ---: | ---: | ---: | ---: |
| TRANSFER, control | 122 | 64 | 0.640 | 1.906 |
| SPIN_WEIGHTED, law 14 (`0x434D000D`) | 25 | 52 | **0.131** | **0.481** |

The in-range Tsang–Hampson evaluation gives **3.888** splits per abstraction. The new model came close on [abstraction alone](../runs/2026-12-30_rm21_rates.tsv) at 1.060 times the reference. It missed both the split rate and the product ratio. [Claude reproduced the raw rows and all six scored tables byte for byte](reviews/VERIFY_ZA-ZE_Claude_2026-12-30.md). This negative result tests how the classical forces implement spin selection. It leaves the underlying spin multiplicities open to a different treatment. Keep TRANSFER as the control. Its own product ratio also falls short.

**Why try a longer reach?** [Gemini UW](reviews/REVIEW_RM20-22_Zeldovich_UW_Gemini_2026-12-30.md) suggested that the short-range forces already miss some pairs that would be drawn together. Giving just one in four encounters the singlet label may then reduce the chances of making two OH groups a second time. [BB](#did-more-contacts-make-enough-oh) tested that idea with the spin probabilities fixed. The labels approximate electron spin. The program never follows individual electrons.

#### Did more contacts make enough OH?

**[RM-25 · FAIL on both criteria](../runs/2026-12-30_rm25.md).** [Law 17, `SINGLET_CAPTURE`](drafts/PROPOSAL_SINGLET_CAPTURE.md) (`0x434D0010`) adds attraction at longer range for singlets. On the same 3,300 H + HO₂ starts at 1,500 K, with a 2 ps limit for separation to begin, the number of encounters that left two OH groups rose **from 25 to 66**. Only 12 of the 41 extra splits came from newly contacting pairs. The other 29 were the net gain among pairs that already met.

The [split rate](../runs/2026-12-30_rm25_rates.tsv) reached **0.156×** the specified Baulch extrapolation, below ⅓. There were 58 H₂ + O₂ outcomes, so the ratio of splits to that competing route was **1.138**, below **1.944**. The [in-range comparison](WHITEPAPER.md#what-changed-after-first-contact) clears the rate threshold narrowly. The product ratio still fails. Keep law 17 experimental.

#### Did waiting longer produce more OH?

**[DC / RM-29 · low branching confirmed](../runs/2026-12-31_rm29.md).** At 1,500 K, the [diagnostic](../runs/2026-12-31_rm29_REGISTRATION.md) predicted that the ratio of two-OH events to H₂ + O₂ events would stay below 1.94. Extending the separation deadline from 2 to 20 picoseconds left that ratio unchanged on 1,100 matched starts. Law 14 gave **7/18** and law 17 gave **22/21** at both deadlines.

One of those starts and three extra cases accounted for all four unfinished encounters in RM-25. All four became H₂O + O. Keeping the other 3,296 outcomes gives **66/58 = 1.138**, below the **1.944–7.776** target. Late splits cannot explain this miss.

The [known limitation](drafts/H_HO2_CLASSICAL_LIMIT.md) applies to branching in these isolated, fixed-spin classical laws at this temperature. The model cannot change electronic surfaces or represent quantized vibration. There is no third body to carry away energy. We still do not know how much each omission or the shape of the forces contributes.

#### Why are there too few OH pairs?

**[FC · the cause is open](../runs/2026-12-31_fc.md).** The same atoms can leave as two OH groups or as water and an oxygen atom. On one electronic state, the model places the water exit **15.94 kcal/mol below** the two-OH exit. In the [published comparison](drafts/H_HO2_CLASSICAL_LIMIT.md) it lies **26.7 kcal/mol above**. The two energy conventions differ, but the model also loses the distinction between electronic states of the products.

That reversal could divert collisions toward water. Comparing energies alone cannot tell us how many. The measured shortage limits these particular laws at 1,500 K. It establishes **no general limit on classical dynamics**.

#### Can we check the forces step by step?

**[AC · zero differences](../runs/2026-12-30_ac.md).** A second program calculated the extra force that each new rule adds to TRANSFER. It agreed on all **6,144 comparisons** at **4,096 arrangements** of atoms. The count is larger because both spin labels were tested on the same 2,048 arrangements.

The programs also agreed through **3,832,967 updates** on [96 selected paths](../runs/2026-12-30_ac.tsv), 64 for RM-20 and 32 for RM-21. [Claude reproduced the table](reviews/VERIFY_AA-AD_ZC_Claude_2026-12-30.md). Both programs used the same underlying TRANSFER forces. The sample deliberately includes reactions, so it cannot measure their frequency. [Separate tests](../runs/2026-12-30_ac.md#three-ut-mutations) caught the changes that escaped Grok’s UT review.

#### Classical-only gap

The [collision model](../runs/2026-12-29_rm15.md#method-and-limits) gives vibrating bonds no quantum minimum energy, called zero-point energy (ZPE). It also omits tunnelling, which lets hydrogen cross a barrier even when it lacks the energy to go over it. At 1,500 K both omissions can affect how often hydrogen transfers. Treat a rate match as a check on this classical model. [The comparisons](WHITEPAPER.md#classical-only-gap) cannot isolate the size or even the direction of the error from these omissions.

#### Can another team start the same collision?

**[XD · clean-room QCT replay FAIL](../runs/2026-12-30_xd.md).** The original program reproduced its own collision table. An independent implementation starting from the written rules obtained different offsets and energies on all 450 planned rows and six extra examples. RM-15 supplied no integer starting states or start digests to compare. The published clocks recover all 46,470 outcome labels. That checks the labels alone.

**[YC · matched starts](../runs/2026-12-30_yc.md#outcome-comparison).** The team regenerated the integer frames and published [start digests](../runs/2026-12-30_yc_digests.b64) for all 46,470 primary keys. These fingerprints were made after the original run. For RM-15, the [launcher](../experiments/reactive_md_rm15.py) now adds a fingerprint with `--start-digest` or exports frames and fingerprints without advancing time with `--starts-only`.

Given the same starts, the two programs matched **456/456** terminal statuses and full product masks. Only **37/456** complete rows matched. They can stop at different times, record a possible bond at different stages and handle shared work differently. The [comparison](../runs/2026-12-30_yc_detail.tsv) used the same public force calculations. XD’s original launch failure stands.

#### How much work can we skip?

[RM-8](../runs/2026-12-29_reactive_md_rm8.md) lets an isolated atom coast while atoms that might interact take eight short steps. Both energy checks passed. In a 384-atom mixture this saved **12.81%** of the scheduled atom steps. The [timings](../runs/2026-12-29_reactive_md_rm8.md#registered-timing-comparison) include other changes. On 256 paired blocks Python v0.4 took 49.10 s, native adaptive v0.6 took 12.46 s, and the native code forced to take eight steps took 17.97 s. The first comparison gives **3.94×**. The second gives **1.44×** and was timed later. Repeat both native modes in alternating order on the same processor before attributing a gain to scheduling alone.

[SC](../runs/2026-12-29_sc_clean_room.md) independently matched two RM-7 histories through tick 4,096 and 64 active bath transitions each. It also matched every state and receipt across 262,144 RM-8 blocks for three hydrogen cases and one water molecule. The large mixture and native timings were outside this check.

#### What did the reorganization preserve?

[TD](../runs/2026-12-29_td.md) put the bath rules in one [heat_bath.py](../src/simtheory/contracts/heat_bath.py), their estimates in [bath_forecast.py](../src/simtheory/bath_forecast.py) and the atom rules in one [reactive_md package](../src/simtheory/contracts/reactive_md/__init__.py). The [archive](ARCHIVE.md#chemistry-laws-on-29-december-2026) points to 14 retired files at `ada99f7`. To repeat a published measurement, use the version that produced it.

The comparison covered all four RM-4 cases and selected parts of RM-5, RM-7, RM-8 and RM-9. The records matched. Two new checks caught the changes that [UH](reviews/REVIEW_UH_RA-RD_Grok_2026-12-29.md) had found. One affects the forecast. The other changes how finely the program divides space when looking for neighbours. A matching replay checks the software. It leaves the chemistry questions open.

**[VD followed up Grok UJ](WHITEPAPER.md#which-errors-do-the-new-tests-catch).** Five test files now check small changes to atom totals, oxygen energies, the independent calculation, unit conversions and the starting states of RM-9. The starting states can be checked even without the fast compiled code. Adding zero should leave the result unchanged. [Grok UL](WHITEPAPER.md#what-did-ul-and-um-find) raised separate questions about the forecast and block rules.

#### Can a qubit check a bond?

[QuantumH2 v0.1](../runs/2026-12-29_quantum_h2.md) makes the first direct comparison between the project’s quantum and chemistry calculations. Hold two hydrogen nuclei still and vary their separation. A one-qubit calculation in software found the lowest energy at **0.73487 Å**, close to ReactiveMD’s **0.74144 Å**. Pulling the pair apart from that minimum takes **5.555 eV** in the small electronic model against **4.7446 eV** in ReactiveMD. The small set of electron orbitals gives a larger energy error for the separated atoms than for the molecule. The [offline check](WHITEPAPER.md#how-deep-is-the-hydrogen-well) passed. The [hardware draft](QuantumH2_Hardware_DRAFT.md) remains unrun.

**[QuantumH2 v0.2 passed offline](../runs/2026-12-29_quantum_h2_v02.md).** Two qubits now share one entangling operation. At twelve separations the common energy levels matched the one-qubit calculation. All 512 simulated jobs passed on a selected pair in a 2025 noise model. The [extra qubit](WHITEPAPER.md#what-does-a-second-qubit-test) makes it possible to check correlations and detect unwanted states. The same small set of orbitals still limits accuracy. No hardware ran.

**[QuantumHeH v0.1 failed offline](../runs/2026-12-29_quantum_heh.md).** Replace one hydrogen nucleus with helium and keep two electrons. The resulting ion, HeH⁺, needs both qubits in this calculation. The software agreed with a second calculation using the same small set of orbitals, but it put the nuclei about **18% too far apart**. All 512 simulated jobs showed the expected correlations. None measured the energy precisely enough. [Hardware is on hold](WHITEPAPER.md#what-limited-the-helium-hydride-test) and no job ran. Keep this as a software benchmark.

**[QuantumHeH v0.2 failed offline](../runs/2026-12-29_quantum_heh_wc.md#registered-results).** We repeated parts of the circuit to see how the measured energy shifted as noise increased, then estimated the value at zero noise. More jobs came close to the right answer at both distances, **99 of 512**, up from 40. Even the smallest estimated uncertainty exceeded the new limit at each distance. **Zero jobs qualified. Hardware HOLD, UNRUN.** A [new design](WHITEPAPER.md#did-reducing-the-bias-help) needs to show that one job can measure both energies precisely enough within the time budget.

#### What the earlier atom tests established

**[ReactiveMD v0.1 in PR 129](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/docs/contracts/CONTRACT_ReactiveMD_v0.1.md)** gives each hydrogen or oxygen atom an element, an integer position and an integer momentum. A nearby partner can weaken another bond. The [force calculation](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/docs/contracts/CONTRACT_ReactiveMD_v0.1.md?plain=1#L122-L128) reaches at most 6 Å, so cells at least that wide need only their neighbours. The reference scans all pairs and masks distant ones. Equal and opposite kicks conserve momentum. Reversing a tick restores the old integers. That range covers the force calculation. [Moving atoms between cells](../runs/2026-12-28_reactive_md_cleanroom.md#errata-and-proposed-wording) needs its own displacement rule. The [energy check](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L30-L51) asks a different question.

| Hydrogen test | Decision | Evidence |
| --- | --- | --- |
| [RM-1](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L30-L51) | **FAIL** | G1 PASS for element counts and momentum at every tick. G3 PASS for agreement between starts, 28.77 and 28.68 molecules on average. G2 FAIL because sampled energy spanned 0.526 eV in one run, above 0.500. G4 FAIL because molecule counts were 11–14% below 32.72, beyond 10%. Temperature passed. G5 FAIL because 6.6% of samples contained a larger group against 1% allowed. |
| [RM-1b](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L53-L65) | **FAIL** | G1 PASS again. H1 FAIL because the shortfall rose from 12.2% at 30 Å to 13.8% at 38 Å before falling to 7.9% at 48 Å. H2 FAIL because 7.9% exceeds 5%. H3 FAIL because one 38 Å temperature missed by 3.6% against 3%. |

**How to read the record.** The [opening summary](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L12-L26) names two failed gates. The [detailed decision](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L39-L51) records a third. [Amendment 1](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md?plain=1#L54-L66) relaxed G5 after launch and before the author reports reading output. Even that limit failed. Brief exchanges can count two bonds at once. The count alone cannot establish a stable three-atom molecule.

**What formed?** The [unregistered demonstration](../runs/2026-12-28_reactive_md_hydrogen.md#water-demonstration-not-registered) started with loose H and O. The hot box held mainly other species. After cooling, the reported counts reached **19–20 H₂O groups out of 32 possible**. The old law favours a straight molecule. [OB found](../runs/2026-12-28_reactive_md_cleanroom.md#errata-and-proposed-wording) that the displayed positions were a step ahead of the bond graph. Treat the counts as historical observations. [PC](../runs/2026-12-28_rm_h2o.md) began with H₂ and O₂ molecules under v0.2 and used no cooling. The two counts cannot measure the effect of cooling alone.

**What did the new law get right?** In [ReactiveMD v0.2](contracts/CONTRACT_ReactiveMD_v0.2.md), an angle term favours bent water. [RM-2 found a local minimum at 104.5°](../runs/2026-12-28_reactive_md_rm2.md#what-water-measures). The bend and both stretches passed. The angle and bend stiffness used calibration data. The experiment tested a prepared molecule and measured no formation yield.

| [RM-2 gates](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions) | Decision | What the check establishes |
| --- | --- | --- |
| [G1 and G2](../runs/2026-12-28_reactive_md_rm2.md#what-water-measures) | **PASS** | The largest error among the classical vibration modes was 1.489%, within 3%. |
| [G3](../runs/2026-12-28_reactive_md_rm2.md#energy-failure-and-prospective-replay) | **FAIL** | Water passed. Hot hydrogen’s energy span reached 5.18451 eV against 0.10 eV. The mean shifted by 1.46162 eV against 0.010 eV. |
| [G4](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions) | **PASS** | Species and total momentum stayed exact. Undoing the first 256 steps recovered the initial state. The bounds on individual energy changes held, even across the large jump. |
| [G5](../runs/2026-12-28_reactive_md_rm2.md#hydrogen-at-fixed-total-energy) | **PASS** | Equilibrium sampling in a 256 Å box gave 3.546% fewer dimers than ideal. This passed the 5% limit with a measurable shortfall. |

**Two different problems.** The [later collision replay](../runs/2026-12-28_reactive_md_rm2.md#energy-failure-and-prospective-replay) traced the hot trajectory’s entire span to one close approach. Shorter steps reduced the error there. The [equilibrium experiment](../runs/2026-12-28_reactive_md_rm2.md#signed-energy-budget) reproduced the shortage of pairs without taking any time steps. In the 30 Å box, shell neighbours still affected other bonds. Removing only their direct attraction (1.10 ≤ r < 1.70 Å) raised the average from 28.5489 to 32.5281, near the [ideal 32.71693](../runs/2026-12-28_reactive_md_rm2.md#hydrogen-at-fixed-total-energy). [PB](../runs/2026-12-28_reactive_md_rm3.md#does-shell-consistent-counting-close-the-deficit) kept that energy in its prediction for fresh data.

**[Independent ReactiveMD v0.1 comparison FAIL](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results).** The printed Morse widths changed 39,303 of 62,268 table entries. States and roots differed at 24,559 of 24,929 paired observations, including reversals. The programs agreed on the bonds and counts under the same observer. Deriving the widths removed every observed discrepancy after the freeze. The [errata](../runs/2026-12-28_reactive_md_cleanroom.md#errata-and-proposed-wording) also cover precision, ties, overflow, tick boundaries, the observation time and the energy audit. See [the white paper](WHITEPAPER.md#atoms-and-molecules) for why exact reversal can coexist with each failure.

#### What changed in the new atom tests?

**PA · [v0.1.1 guards PASS](contracts/CONTRACT_ReactiveMD_v0.1.1.md).** The erratum answers the 13 issues from OB. It specifies the force parameters to full precision and checks distances before squaring. An overflow once made two distant atoms appear to collide. The calculation now excludes that pair. An unsafe update leaves the input unchanged. The [repeat comparison](../tests/test_reactive_md_guards.py) used the same 97 starts, including water, with the widths fixed in a private copy. OB’s original failure stands. The legal impulse rule keeps its identifier. Record the revision and audit inputs as well as the state fingerprint.

**PB · [RM-3 PASS in research](../runs/2026-12-28_reactive_md_rm3.md#equal-time-trajectories).** Each test covered the same elapsed time. Four steps per original tick still left all three hot hydrogen runs above the 0.10 eV span limit. With eight substeps, all three passed. The largest span was 0.077465 eV. The largest absolute mean shift was 0.008401 eV against 0.010 eV. Water passed at one, two and four steps per tick. The [separate research rule](contracts/CONTRACT_ReactiveMD_v0.3.md) gives no general guarantee or authority to accept these runs as blocks.

In a [second test](../runs/2026-12-28_reactive_md_rm3.md#does-shell-consistent-counting-close-the-deficit), the prediction kept the attraction between atoms just outside the bond distance. Predicted and sampled pair counts agreed to within 0.50% in all four boxes. This comparison used equilibrium samples. It cannot tell us how fast a moving gas settles. **RM-1, RM-1b and RM-2 remain FAIL.**

**PC · [fast calculation PASS](../runs/2026-12-28_rm_h2o.md#engineering-evidence).** The fast and reference programs matched all 4,160 state fingerprints and force evaluations, including the starting states. They also agreed on 96 crowded cases. The measured speedups of 4.04× to 37.16× apply to short tests of separated pairs.

**PC · [RM-H₂O local registration FAIL](../runs/2026-12-28_rm_h2o.md#count-comparison).** In one 384-atom run, the [full count](../runs/2026-12-28_rm_h2o.md#watching-one-molecule-form) first reached its peak of 14 water molecules at tick 10,704. At tick 16,384 there were **138 free H, 33 OH and 5 H₂O**. Free H won as predicted. The test also required eight averages over ticks 8,193–16,384 to fall inside their bands. Water averaged 7.492 and passed. Free O and OH fell short and O₂ ran high. The last frame decides the winner. The averages decide how well the forecast describes the mixture. See [the full comparison](WHITEPAPER.md#which-mixture-counts-missed).

#### What did the December 29 atom tests settle?

**QA · [RM-4 PASS](../runs/2026-12-29_reactive_md_rm4.md#fixed-gates-and-results).** Under the proposed [v0.4 rule](contracts/CONTRACT_ReactiveMD_v0.4.md), a checker must accept all eight substeps together or reject the block. It checked 2,097,152 substeps across four runs. The largest hot hydrogen energy span was 0.077465 eV against 0.10 allowed. The largest absolute shift in the mean was 0.008401 eV against 0.010. The water shift had the opposite sign to the estimate. Its magnitude met the limit, which was what the test scored. The fast and reference paths matched on 384 shorter block comparisons from 36 starts. Both use the same integrator. Eight steps cost work even far from a close collision.

**QB · [RM-5 FAIL](../runs/2026-12-29_rm5.md#registered-decisions).** With a target of 1,800 K, late temperatures averaged 1,824.03 K and 1,798.85 K. The count forecast was 127.981 waters with a tolerance of four. Only free oxygen met its band among the eight counts in either run. The [local bath](contracts/CONTRACT_HeatBath_v0.1.md) balanced gas energy, heat and a separate numerical correction exactly. Gas and bath momentum also balanced. The correction peaked at 0.190166 eV in magnitude against 0.96 allowed. Both the mixture and majority tests failed despite those checks.

**Where was the oxygen?** At the end of A, 42 oxygen atoms were in 21 O₂ molecules. Another 42 were in 18 HO₂ and three H₂O₂ groups. The [forecast](../runs/2026-12-29_rm5_forecast.json) omitted both kinds of group. Even placing all 42 of those atoms in water would raise the count from 20 to only 62. The gas still held 83 H₂ molecules. See [both inventories](WHITEPAPER.md#where-was-the-oxygen-after-cooling). The formulas describe bonds counted by the program. Their chemical accuracy needs separate tests.

**QC · [RM-6 PASS](../runs/2026-12-29_reactive_md_rm6.md#frozen-outcomes).** The [v0.5 draft](contracts/CONTRACT_ReactiveMD_v0.5_DRAFT.md) couples the two O–H stretches. Their separation rose from 54.084 to 111.295 cm⁻¹ against a harmonic reference of 111. Separating the molecule into three atoms from its lowest fitted energy took 10.0872 eV, up from 9.2420. The largest mode error was 0.030961%. All 6,076 isolated pair comparisons matched. These checks test a calibration. They leave the reacting mixture, the hot hydrogen failure in RM-2 and the original RM-H₂O and RM-5 decisions unchanged.

### Fields and the quantum walk

[PR 108](https://github.com/ChapmIndustries/simulation-theory/tree/93e00cb7e85c28c54c7e22994297c171cf6225e2) tested independent replay, an oscillating plasma and a walker in a fixed field. [PR 109 at `e9f3389`](https://github.com/ChapmIndustries/simulation-theory/tree/e9f3389335d52cd0e3cafaf5909933750868ab3e) added a moving field, light in plasma, local replay and a ledger for EM. [PR 110](https://github.com/ChapmIndustries/simulation-theory/tree/58210bbbba24b0642fa096569dd662855e5d57fe) tests magnetic rotation, local answers for the walker and a second implementation of the earlier rules. [PR 111](https://github.com/ChapmIndustries/simulation-theory/tree/dfe5e537db9f6ac7384b47ecdf3ab6af032477c1) adds a walk that changes the field, a separate plasma with moving ions and a local circuit rehearsal. [PR 112](../runs/2026-12-25_closed_system.md) recorded the push from a turn and [PR 113](../runs/2026-12-26_recoiling_walker.md) tested what happens when the object moves. PR 114 tested [finer phases](../runs/2026-12-26_walk_plasma3.md) and [local replay on earlier chains](../runs/2026-12-26_coupled_local_replay.md). PR 115 introduced [standing waves](../runs/2026-12-26_walk_plasma4.md), PR 116 added [transverse light](../runs/2026-12-26_walk_light5.md) and PR 117 tested [direction](../runs/2026-12-26_walk_light6.md). The [white paper v1.0.38](WHITEPAPER.md#contract-3-lattice-electromagnetism) works through the calculations. Each stage reads neighbours. Stored states use integers. Measured frequencies, fits and timings never drive an update. [DB and EA](#db-which-mirrors-preserve-the-beat) follow up the wave measurements. The [magnetic experiments](#xb-7-can-the-walker-turn-back) introduce separate local rules.

#### Can ions set the pace of a wave?

**[HE / RM-37 · combined test 4 PASS](../runs/2026-12-31_rm37_chem_em.md).** Moving atoms carry fixed charges across a 4 × 4 grid. Their motion changes the electric field, which pushes back on the atoms. Replacing the negative hydrogen ion with a heavier oxygen ion lengthened the period from **570.903 to 783.093 ticks**. Each period was within **0.00051%** of the prediction for the [scaled model](contracts/PROPOSAL_ChemistryEM_v0.1.md).

Both 4,096-step tests preserved charge, local continuity, Gauss’s law and total momentum including the grid support exactly. Energy drift stayed within the stated limits. Tests caught **16/16** deliberate changes. The two gases were too dilute to bond.

**Did the field make a molecule?** In a separate [approach test](WHITEPAPER.md#combined-test-4-how-do-charged-atoms-move-a-field), the O–H pair crossed the bond threshold twice in each direction. The field delayed the second interval by one tick. Total time counted as bonded was unchanged. A lasting new product remains unproven.

#### Could the ions escape?

**[IC / ChemistryEM v0.1 replay · PASS](../runs/2026-12-31_rm39.md#independent-implementation).** A second program written from the [contract](contracts/CONTRACT_ChemistryEM_v0.1.md) matched the first in every one of **9,600** steps. Two programs can agree exactly on a calculation that loses track of some energy.

**[IC / RM-39 · FAIL, 9 of 10 groups passed](../runs/2026-12-31_rm39.md).** Send H⁺ and H⁻ towards each other on a two-dimensional grid. An initial electric field tends to pull them apart. The pair turned back inside the escape barrier at **tick 294** (forecast 260) and stayed inside through tick 720. Both the static-field control and a hotter pair escaped.

By the first trapped turn, **1.415 meV** had crossed a square around the pair. A meV is a thousandth of an electron volt. The total energy drift was **+0.208 meV** at that turn and **−0.231 meV** at the end. Both magnitudes exceeded **0.0875 meV**. [Nearly all the error](WHITEPAPER.md#how-much-energy-did-the-pair-lose) came from how the program applied the chemical force over each tick. [JC](#did-light-carry-the-energy-away) repeated the experiment with smaller steps.

#### Did light carry the energy away?

**[JC / RM-39b · PASS](../runs/2027-01-01_rm39b.md).** With `SUBCYCLE32` the chemical force acts in 32 smaller steps per original tick. On the original grid, peak drift for the low-energy pair fell from 9.002 to **0.0046 meV**. On a finer grid it reached **0.0047 meV**. Both stayed below the 0.0875 meV limit used at the two checkpoints.

| Grid | First trapped turn | End of observation | Energy crossing the square by the first turn |
| --- | ---: | ---: | ---: |
| Original | Tick 293 | Tick 720 | 1.413 meV |
| Half the spacing and tick length | Tick 592 | Tick 1,440 | 1.453 meV |

The fine grid takes two ticks in the time the other takes one. The turns came at **293 and 296** on the same clock. The [pair’s energy loss and net outward pulse](WHITEPAPER.md#how-close-was-the-energy-balance) agreed within the limit at both turns and both endpoints. A hotter pair and a pair with the field held static escaped on each grid.

Without the initial separating field the same incoming momentum carried the pair back out to its starting distance at tick **159**. A slower pair stayed inside that distance. The model keeps fixed charges on two ions, so the test establishes only finite trapping in this plane. The unchanged independent program matched **9,600** default steps. A test adapter matched **24** additional steps. Both comparisons had zero differences.

#### How often did the pair stay together?

**[KC / RM-40 · PASS](../runs/2027-01-01_rm40.md).** Start two oppositely charged hydrogen ions with 0.350 meV more energy than they need to escape. A wave carries energy out through a square around them. Halving the grid spacing also halves the length of a tick. Convert the clocks before comparing when the ions first turn back inside the barrier.

| Spacing | Tick on that grid | Time in original ticks | Net pulse energy out by that turn |
| --- | ---: | ---: | ---: |
| dx | 293 | 293 | 1.413 meV |
| dx/2 | 592 | 296 | 1.453 meV |
| dx/4 | 1,193 | 298.25 | 1.472 meV |

The changes in both time and pulse energy shrank. The pair stayed inside through 720 original ticks on all three grids. The hotter pair and the pair with a static field escaped each time. Both [energy checks](WHITEPAPER.md#does-capture-survive-a-third-grid) passed at the first trapped turn and at the end. The full field calculation includes the energy still inside the square.

**A separate test varied speed.** Of 48 seeded head-on launches on the original grid, **32 met the capture rule (66.7%)**. Three more stayed inside but missed the required energy margin. The other 13 returned to the starting distance. The 95% Wilson interval of **52.5–78.3%** includes the predicted **61.75%**. The 48 launches sampled energies from 0 to 2 meV above the escape threshold. The estimate applies to this choice of speeds, initial field and observation time. The two ions kept their charges. We have no estimate here for glancing encounters or permanent binding.

#### When could an echo return?

**[LC / RM-42 · PASS through tick 720](../runs/2027-01-01_rm42.md).** With the grid spacing fixed, LC tried 16, 32 and 64 motion steps per field tick in boxes 768, 1,152 and 1,536 cells wide. In [all nine absorbing cases and one periodic control](../runs/2027-01-01_rm42_cases.tsv), the pair first turned back inside the barrier at **tick 293**. The outgoing pulse energy by then varied by **0.00043%**. Peak energy drift including absorbed energy was about **0.0176 meV**, below the **0.0875 meV** cap. Average power was **0.274% below** the 2D prediction based on the recorded current.

The smallest box first absorbed energy at its edge at tick 453. At half a cell per tick, a trip to its absorbing layer and back takes about 1,016 ticks. RM-42 ended before that return. [RM-45](#why-did-three-runs-stop) continued the 32-substep cases. RM-40 and RM-42 measure classical 2D capture. They provide no evidence of 3D atomic stability.

[LC’s software checks](../runs/2027-01-01_rm42.md#kf-mutation-audit) now catch the tighter limit on motion within one step. The tests already caught the altered energy band. Moving the oxidation cutoff by one unit made no observable difference after integer rounding.

#### Why did three runs stop?

**[MC / RM-45 · Primary FAIL](../runs/2027-01-01_rm45.md).** The primary test required all three original absorbers and the periodic control to finish. The pair can move along one axis. All seven runs with the same launch bias gave the first trapped turn at **tick 293**. In boxes 768, 1,152 and 1,536 cells wide the old check later found **−1 integer unit** on one field column. The [ion-level check](#how-much-of-the-wave-came-back) gives zero at those steps. The program rejected steps **1,496, 2,589 and 3,786** respectively. No accepted step showed escape. The original one-axis runs end at those stops.

The [three centred absorbers](../runs/2027-01-01_rm45_cases.tsv) passed through ticks 2,256, 3,024 and 3,792. The 768-cell periodic control passed through 2,256. The [late separation difference](../runs/2027-01-01_rm45_contrast.tsv) between the two completed 768-cell cases peaked at **0.01688 Å** at tick 2,223, enough to pass the contrast test. Changing the edges changed the orbit. That contrast alone cannot measure reflection. [RM-45b](#how-much-of-the-wave-came-back) isolates an echo in a separate test. Permanent capture remains open.

#### How much of the wave came back?

**[NE · RM-45b](../runs/2027-01-01_rm45b.md). Dynamics PASS. Net return PASS. Isolated pulse FAIL.** With the original offset absorbers, the experiment now carries the sideways impulse in the ions’ momenta and records the balancing reaction on the support. At each old stop the kick on the ions rounded to zero. The first actual sideways kicks came later. The production rule and [RM-45 failure](../runs/2027-01-01_rm45.md) stand.

[All three boxes](../runs/2027-01-01_rm45b_cases.tsv) captured at **tick 293**, completed **4,000 ticks** and kept peak closed energy drift below **0.007920 meV**. The moving pair kept radiating. Outward flow could hide a returning wave. In a [separate normal-incidence pulse test](../runs/2027-01-01_rm45b.md#two-different-return-measurements), the peak echo in the measuring window reached **6.133–6.137%** of launch energy. Every width missed the strict **below 5%** prediction. The [resistive surface](#what-changed-at-the-resistive-boundary) has its own test.

#### What changed at the resistive boundary?

**[OE · RM-45c PASS](../runs/2027-01-02_rm45c.md).** The [capture experiment](../experiments/rm39_capture.py) now offers a `resistive` boundary on the same planar `SUBCYCLE32` rule. The [normal pulse](../runs/2027-01-02_rm45c_waves.tsv) left a peak echo of **0.1742–0.1754%** of launch energy in the central window, below 2%. At **45°**, returned energy flux divided by incident flux was **2.021%**, below 5%. These two measurements use different detectors and denominators.

[Widths 768, 1,152 and 1,536](../runs/2027-01-02_rm45c_cases.tsv) all gave the first trapped turn at **tick 293**, with no escape through 4,000. Peak closed energy drift was **0.007319 meV** against a limit of 0.010. The balance includes heat and [work exchanged with the bias](WHITEPAPER.md#what-changed-at-the-resistive-boundary). The earlier RM-45 and RM-45b failures stand.

#### How will the ledger handle light in three dimensions?

**[OC · RM-49 PASS](../runs/2027-01-02_rm49.md).** [LatticeEM3D v0.1](contracts/CONTRACT_LatticeEM3D_v0.1.md), `0x454D0008`, is the first true 3D law on the core ledger. Electric fields live on edges and magnetic fluxes on faces of a periodic grid of cubes. Charges can cross between layers. Both signs keep their own totals. At every node, the difference between outward electric flux and net charge stays exactly as it began.

| Check | What happened |
| --- | --- |
| Recover the flat law | On 256 starts repeated across layers with Ez, Bx and By zero, every component matched the planar result bit for bit over five ticks. The headers differ. |
| Verify a charged history | All 1,000 blocks replayed. A false magnetic field passed the charge identities but failed replay. [EMCone3D](../src/simtheory/em_cone.py) can reproduce a local answer using a radius of two cells per tick. |
| Predict wave speed | Across eight directions the long-wave speed approached ½ cell per tick. The largest relative error including extrapolation was about 1.11 × 10⁻¹⁰. |
| Measure a dipole’s field | On one ray the two fitted exponents were **−0.998 and −1.003** in 3D, compared with **−0.500 and −0.503** in 2D. These are amplitude exponents. |
| Bound the energy change | Over 100,000 vacuum ticks the largest fractional change in staggered energy was **2.04 × 10⁻⁷**. Electric divergence stayed zero. Energy conservation remains approximate. |

**The magnetic limit.** Magnetic flux entering a cube should leave it. In [v0.1](contracts/CONTRACT_LatticeEM3D_v0.1.md#exact-identities-and-verification), rounding the six faces separately can leave a surplus of one unit even from zero magnetic field.

#### Which field should a new run use?

**Use [LatticeEM3D v0.2](contracts/CONTRACT_LatticeEM3D_v0.1.md) (`0x454D0009`) for new 3D field runs.** Each edge of a cube belongs to two faces of that cube. Round the electric contribution on the edge once and use the same integer with opposite signs on those faces. When we add the six changes, every edge cancels. The net outward magnetic flux, called **div B**, stays exactly what it was in each cell. Start at zero and it stays zero. Start with a defect and the defect stays too.

**[PB · RM-49b PASS](../runs/2027-01-02_rm49b.md).** The initial state and 100,000 later states all had zero magnetic and electric divergence in vacuum. The largest relative wave error including the long-wave estimate was 7.63 × 10⁻¹¹. Field amplitude fell nearly as 1/r along the tested ray. Energy still varied by up to 3.51 × 10⁻⁷ of the starting value. Very small fields can even stop changing.

Select v0.2 explicitly. The [implementation](../src/simtheory/contracts/lattice_em_3d.py) still defaults to v0.1 (`0x454D0008`). Keep the original rule for each existing history. The [independent program](../impl/lattice_em_3d_ref.py) matched 2,048 one-step **v0.1** cases. A separate **v0.2** charged history preserved all 60 starting flux defects through 1,000 steps. [Why replay still matters](WHITEPAPER.md#which-field-should-a-new-run-use).

**[QB · weak-field check](../runs/2027-01-02_qb.md).** With a starting potential bounded by 1,024 units, the largest local magnetic imbalance under v0.1 rose from 24 at tick 100 to 203 at tick 5,000. It was zero everywhere under v0.2. Both boxes had zero *total* imbalance. Peak energy drift reached 0.173% and 0.425% respectively on this one start. Check every cell and the whole time history.

#### Why did the pair escape in three dimensions?

**[PA · RM-50 FAIL on capture](../runs/2027-01-02_rm50.md).** Think of a ball rolling into a hollow. It can climb out the other side unless it loses enough energy. The H⁺ and H⁻ ions started **0.350 meV** above the energy needed to get out. A meV is one thousandth of an electron volt.

| Field around the head-on pair | Energy carried outward by the first decision | What the pair did |
| --- | ---: | --- |
| [Plane, RM-42](../runs/2027-01-01_rm42.md) | 1.413 meV | Turned back at tick 293, 1.074 meV below the barrier |
| [Volume, RM-50](../runs/2027-01-02_rm50_summary.tsv) | 0.0796 meV | Crossed outward at tick 299, 0.270 meV above the barrier |

In the volume the wave spreads over a sphere instead of a ring. That helps explain why a distant detector sees a weaker signal. The whole detector measures how much energy went out. For this head-on launch the pair’s remaining energy explains why it did not turn back. In this 3D model the radiation estimate and measured loss both came to about 0.08 meV. The pair kept enough energy to leave. In a separate test an externally driven charge radiated 96% of the power predicted by the 3D Larmor formula.

At just **0.040 meV** excess, the pair turned back at tick 354 and stayed inside through tick 720. Its depth of 0.040 meV fell short of the 0.175 meV margin required of the main pair. The control was unscored. The ions kept their assigned charges. [The comparison](WHITEPAPER.md#why-did-the-pair-escape-in-three-dimensions) leaves lasting capture and neutral H₂ formation open. The next study varied both energy and direction.

#### When do two ions stay together?

**[QA · RM-53 PASS](../runs/2027-01-02_rm53.md).** In a captured pair the ions approached, formed an H–H bond as defined by the model, moved apart and came close again. For a **capture**, their first outward turn had to occur inside the escape boundary. From the first close pass through tick 720 they could never reach that boundary, and a second close pass was required. An outward crossing after entry counted as escape. The [new plan](../runs/2027-01-02_rm53_REGISTRATION.md) asked where the outcome changed with energy. RM-50’s failed depth test at 0.350 meV still stands.

| Direction of approach | Sideways miss without forces | Predicted boundary | Last capture → first escape |
| --- | ---: | ---: | ---: |
| X, head-on | 0 Å | 0.07489 meV | **0.060 → 0.085 meV** |
| Tilt toward Y or Z | 1/64 Å | 0.07762 meV | **0.060 → 0.085 meV** |
| Tilt toward both Y and Z | 1/32 Å | 0.08943 meV | **0.085 → 0.115 meV** |

The [28 launches](../runs/2027-01-02_rm53_summary.tsv) on a 128³ grid gave 9 captures and 19 escapes. Every endpoint was within a factor of 1.294 of its forecast, comfortably inside the limit of two. All four 192³ checks agreed. At 0.350 meV the [plane](../runs/2027-01-02_rm53_planar.json) still captured and the volume still let the ions escape. Magnetic divergence stayed exactly zero in 3D. The [energy and turning points](WHITEPAPER.md#when-do-two-ions-stay-together) show why the path matters.

#### Can an ion push itself?

**Self-force remains open pending a verified repair in RA.** [Grok QF](reviews/REVIEW_QF_Grok_2027-01-02c.md) found that an off-centre ion can feel a spurious push from its own field. The rule reads only links in the ion’s home cell. The reported push reached about three times the expected attraction at two cells. An opposite-charge pair 1.25 cells apart even repelled. Exact magnetic balance does not check the force.

Keep the [single-cell result](#when-do-two-ions-stay-together) tied to its geometry. Require zero self-force across positions within a cell, attractive forces across cells, and a fresh capture grid before relying on the revised rule. [Next checks](#upcoming-checks) separate this repair from measuring how far off-centre a launch can be.

#### Which models run in three dimensions?

| Model | Status and next check |
| --- | --- |
| [3D electromagnetic field](../src/simtheory/contracts/lattice_em_3d.py) | [v0.2 recommended](#which-field-should-a-new-run-use) for new runs. Select it at the start. Test weak signals and other directions. |
| [Gas](../src/simtheory/contracts/lattice_gas.py), [earlier EM](contracts/CONTRACT_LatticeEM_v0.1.md), plasma and [field-coupled walks](../src/simtheory/contracts/coupled_block.py) | These gas and field grids remain planar. Some tests use a line or a ring. The 3D field result does not extend these models automatically. |
| [ReactiveMD](../src/simtheory/contracts/reactive_md/__init__.py) and [ChemistryEM](../src/simtheory/contracts/chemistry_em.py) | Standalone atoms have three spatial coordinates. The older coupled ion laws `0x454D0006` and `0x454D0007` are planar. |
| [ChemistryEM3D v0.1](contracts/CONTRACT_ChemistryEM3D_v0.1.md) · `0x454D000A` | A volume with the **v0.1** field and a head-on ion test within one plane. Preserve this ruleset for [RM-50 replay](#why-did-the-pair-escape-in-three-dimensions). |
| [ChemistryEM3D v0.2](contracts/CONTRACT_ChemistryEM3D_v0.1.md#v02--shared-edge-faraday-law-and-unrestricted-flight) · `0x454D000B` | The **v0.2** field with full three-axis ion motion. [RM-53 passed](#when-do-two-ions-stay-together) within one cell. [Self-force remains open](#can-an-ion-push-itself). |
| Fluid and gravity | The two [3D fluid proposals](WHITEPAPER.md#what-remains-open-in-three-dimensions) and a weak-field gravity model remain open. |

#### EM-CHECK. Can another program replay the rule?

The [independent TA comparison](../tests/test_lattice_em_differential.py) used 20 seeded worlds for 100 ticks apiece. The direct calculation (scalar) and the array calculation (NumPy) each agreed with the independent program on every grid and root for the same trajectories. The 2,000 comparisons per engine exclude the 20 starting roots, which also matched. The [review of the earlier code](../handoff/reviews/REVIEW_LatticeEM_IndependentImpl_ChatGPT_2026-12-25.md) also found two wrong NumPy results that conserved both token totals and every Gauss residual. In one case a difference of electric field values overflowed before rounding. In the other, negating the smallest signed 64-bit value prevented two moves.

The [current engine](../src/simtheory/contracts/lattice_em.py) validates grids, uses exact arithmetic near the limits, rejects out-of-range grid results and widens energy products. Both examples now agree. The [boundary test](../tests/test_lattice_em_differential.py) now shows that the project engine and the [independent implementation](../impl/lattice_em_ref2.py) both reject a v0.1 step **from** tick 2⁶³ − 1. That last tick itself is valid. Always replay from a trusted parent. Distinct charged states can lead to the same child.

**Two further reviews of v0.1.** [Grok SF](../handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md) reports that tests caught all six deliberately introduced errors in rounding, step order, current sign, tie order, periodic indexing and field sign. [Gemini SG](../handoff/reviews/RESEARCH_LatticeEM_PriorWork_Gemini_2026-12-25.md) connects the field rule to earlier grid methods and discusses how to add inertia. [Claude checked the reversal claim](../handoff/reviews/NOTE_Gemini_SG_spotcheck_2026-12-25.md). In vacuum, undoing the electric update recovers exactly the field used for rounding. The same rounded term then undoes the magnetic update. The [vacuum test](../tests/test_lattice_em.py) recovered the starting root after 300 ticks forward and 300 back. Energy can still drift.

#### EM2. How fast do electrons swing back?

In the [v0.1 capacitor](../runs/2026-12-25_lattice_em_first.md), the separation shrank and stopped. Audit A4 recovers current from two consecutive states and counts its work as heat. Heat has no stored grid or entry in the root. In [v0.2](contracts/CONTRACT_LatticeEM_v0.2.md) the ions stay fixed and integer momentum lives on the links of an electron fluid. The slab also replaces the capacitor’s empty gap with a conducting medium. The comparison alone cannot isolate the effect of inertia.

| Ions per occupied site | Predicted radians per tick | Measured radians per tick | Downward crossings | Peak fractional drift in field plus motion energy |
| ---: | ---: | ---: | ---: | ---: |
| 2²⁸ | 0.250655662336131 | 0.250655645872822 | 163 | 9.35113 × 10⁻⁶ |
| 2²⁶ | 0.125081523592983 | 0.125081509142516 | 81 | 8.30359 × 10⁻⁶ |

The [local pre-run plan and results](../runs/2026-12-25_lattice_em_plasma.md) give limits of 0.000020 absolute relative frequency error, 0.001 peak fractional energy drift and at least 75 downward crossings. Both runs passed with no curtailed transfers. At each of 4,097 states per density both engines agreed, counts stayed nonnegative, both totals and the ion grid stayed fixed, and the Gauss residual stayed zero everywhere. The plan was hashed locally before execution. There was no external registration or independent timestamp.

#### AB. Can the walker detect flux inside a loop?

The [walk](contracts/CONTRACT_QuantumWalk_v0.2.md) uses links prepared from one static EM v0.1 snapshot per flux setting. Both paths and both detectors touched only zero electric and magnetic fields. At tick 9 the primary input gave probabilities of **8/12, 10/12, 4/12 and 2/12** at the same detector for zero through three enclosed quarter-turns, respectively. The [run](../runs/2026-12-25_walk_aharonov_bohm.md) matched both weights and the denominator for all four fluxes and all three inputs. Total probability stayed one. Changing local phase conventions consistently left every probability unchanged.

The [predicted weights](../runs/2026-12-25_walk_aharonov_bohm_REGISTRATION.md) and the prediction file’s hash were posted in the task conversation before execution, without an independent timestamp or advance Git commit. The EM clock stayed at zero and the walker supplied no current. This one-way test used software only. The [IBM circuit plan](../runs/2026-12-25_walk_aharonov_bohm_IBM_PLAN.md) led to the [local rehearsal below](#we-ab-1-can-one-qubit-show-the-switch).

**Reviews of PR 108.** [Grok SH](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a028ccf49e578be5408ff611bb75cb4978/handoff/reviews/REVIEW_PR108_Grok_SH_2026-12-25.md) repeated EM2 and AB, found that the tests caught all 12 planted faults and gave **WHOLE 9/10**. Gemini SI checked the two frequencies and all 12 static detector pairs by hand, rating physics **9/10** and honesty **9.5/10**. The [VD brief](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a028ccf49e578be5408ff611bb75cb4978/handoff/briefs/BRIEF_VD_Docs_ChatGPT_2026-12-25.md) records both ratings. These reviews concern EM2 and AB. The four results below come from PR 109.

#### UA-1. Does the time of a hop matter?

In [combined test 2](contracts/CONTRACT_CoupledBlock_v0.1.md), advance the plasma, update the phases on the links and then let the walker hop. Two paths meet at tick 2. At tick 3, input X with charge +1 gives these [east and north detector weights](../runs/2026-12-25_coupled_block.md#why-timing-matters) out of four.

| Links read at each hop | East | North |
| --- | ---: | ---: |
| Just updated | 2 | 2 |
| Kept at their starting values | 0 | 4 |
| One tick late | 4 | 0 |

These counts give exact probabilities in software. In UA-1 only the field acts on the walker. WA-1 tests the reverse effect too. Each joint fingerprint covers both states. Replay still needs the ordered instructions for the hops and phase changes.

#### UB. How far does light reach?

[LatticeEM v0.3](contracts/CONTRACT_LatticeEM_v0.3.md) uses the same plasma rule and lets a single column drive the field. We drove one column on each ring with the same 16-tick cycle. Quadrupling the density raised the cutoff above the drive frequency. The response at the drive frequency faded with distance. The **evanescent length** is the distance over which the field amplitude falls to about 37% of its value. The [local registration](../runs/2026-12-25_light_in_plasma_REGISTRATION.md) predicted **1.62452625 cells**. The [fit to columns 1 through 8](../runs/2026-12-25_light_in_plasma.md#what-changed-at-the-cutoff) gave **1.62452628 cells**. The lower density supported a standing wave. Two densities bracket the change without locating the cutoff experimentally.

#### UC. When does replaying fewer cells cost more?

The [lazy light cone](../src/simtheory/em_cone.py) follows possible causes backwards from the requested cells. For one cell at tick 4 on a 128 × 128 grid, it read 145 starting cells and updated 85, 41, 13 and 1 cells in order. That is **140 updates versus 65,536** for the full box. Drift and the undriven v0.2 plasma gave the same answers as full replay.

On a 16 × 16 grid whose opposite edges meet (a torus), [the original median times](../runs/2026-12-25_em_cone.md#selected-cold-queries) favoured the cone at tick 4 and the full box at tick 8 for both laws. At tick 8 the cone needed every starting cell. Planning and tracking the work cost time despite the saving in updates. Those samples bracket a crossover on that host. Its location can vary with machine load. A local answer assumes a valid history.

#### UE. Which changes can a checker catch?

[Ruleset 2 now belongs to LatticeEM v0.1](SPEC_CORE_LEDGER.md#9-open-points). Plasma keeps `0x454D0002`. The dated decision in §9 supersedes the old gas reservation in §11. The [ledger](../src/simtheory/em_ledger.py) preserves the existing EM roots. From separately trusted starting fingerprints, `verify_tool --verify --em` returned `ok 1000` for each undriven law. The [commands](../runs/2026-12-25_em_ledger.md#reproduce) check the starting header and its successors. A valid shorter chain can also pass, so check the reported height.

An altered magnetic value can leave both charge checks intact. Full replay caught it even after the altered state received a new fingerprint. The [Proof of Simulation check](../src/simtheory/em_pos.py) picks a small square of cells (a tile) after the worker commits to its result and recomputes that square. It can miss an error elsewhere. Both snapshots must still be read in full to check their fingerprints and charge balances. The two-machine trial remains open.

[Grok’s review of PR 109](../handoff/reviews/REVIEW_PR109_Grok_SJ_2026-12-25.md) reports rerunning UA-1, UB, UC and UE and detecting all 20 deliberately introduced faults. That review predates the coupled chains.

#### YC-1. Can the ledger catch a balanced edit?

Move one unit from one work account to another. The total stays right. Replaying [the coupled rule](../runs/2026-12-26_coupled_ledger.md#protocol-and-trust) still catches the wrong entries, even if the sender recalculates the fingerprint. Check the starting fingerprint independently, then verify the intended length and final commitment. An intact shorter history can pass on its own.

The [four histories](../runs/2026-12-26_coupled_ledger.md#predictions-and-measurements) contain 2,206 steps plus four starting headers. The single packet ran **1,000 steps with its source off**. With the source on it ran **six**. Its electric field reached −1, which cannot be divided by four exactly, so the rule refused step seven without changing the parent. A **separate sheet of charge** sustained current for 1,000 steps. A seeded plasma with two walking charges ran for 200. These checks cover fixed straight moves in v0.2 and v0.3. The recoiling body uses a separate rule.

[A spot check](../runs/2026-12-26_coupled_ledger.md#what-one-spot-check-costs) chooses one step after the worker commits to the history. It reads one complete parent state and computes the whole next grid. If only the final header is trusted, checking step h out of N also takes N − h + 2 headers. Given available data, a trusted final header and fresh independent randomness, one uniform draw catches d fixed bad steps with probability d/N. For a single bad step in 1,000 this is just one chance in 1,000. [ZC-1](#zc-1-can-we-check-just-a-few-cells) instead samples cells within each step.

#### ZC-1. Can we check just a few cells?

Yes, if the question concerns those cells. [Local replay](../runs/2026-12-26_coupled_local_replay.md#a-renderer-with-two-nearest-neighbour-stages) matched every requested value on the four YC-1 chains. Each cell checks its immediate neighbours before deciding what it can send. The recipient then collects the transfers. For a complete cell after d ticks, include all starting cells within 2d horizontal or vertical steps, wrapping at the edges. This covers the straight walks in CoupledBlock v0.2 and v0.3. Recoil and XB-3 use different rules.

**Share overlapping work.** Count one unit for reading a starting cell or calculating a later cell. On [15 × 15 grids](../runs/2026-12-26_coupled_local_replay.md#work-at-the-crossover), four separate requests took 1,124 units at depth four, just below the full grid’s 1,125. At depth five they took 1,864 against 1,350. Asking for the four together cost only 564 at depth five. All 30 depth cases fell on the predicted side of the comparison. Checking both endpoint fingerprints still reads both complete snapshots. These counts leave elapsed time open.

**How often did a spot check miss?** The [audit](../runs/2026-12-26_coupled_local_replay.md#sampled-verification) accepted all 2,206 honest transitions. In [13,312 tamper trials](../runs/2026-12-26_coupled_local_replay.md#fixed-error-trials), all 13 detection rates met their locally registered bounds. After global checks, sampling 15 distinct cells out of 225 should find one fixed wrong cell with probability 1/15. The checker caught the altered magnetic value **62 times in 1,024 trials**, inside the allowed 43–97. The other **962** checks missed it. This assumes a correct parent state and errors fixed before the random draw. Full acceptance still needs full replay.

#### VA. Can a field turn electrons without speeding them up?

Start with momentum (20, 0). The [magnetized rule](contracts/CONTRACT_LatticeEM_v0.4.md) gives (12, 16) in the worked example. The squared length of the momentum vector stays at 400. Both a reversed turn and no turn at all would pass that check. The [signed test](../runs/2026-12-25_magnetized_plasma.md#failing-first-checks) rejected both changes.

The [local prediction](../runs/2026-12-25_magnetized_plasma_REGISTRATION.md) distinguished three experiments. With both current components cancelled externally, reversing the guide field reversed the turn. With only the transverse current cancelled, the oscillation kept the same frequency under reversal. With both electric field components free to respond, [two circular modes appeared](../runs/2026-12-25_magnetized_plasma.md#protocol-and-result) where the constrained case had one oscillation.

The [audit](../runs/2026-12-25_magnetized_plasma.md) found exactly zero magnetic work at every pair of links. The largest fractional change in the energy measure in the uniform cases was 3.377 × 10⁻⁷, below 5 × 10⁻⁵. In a [control with no magnetic field](../runs/2026-12-25_magnetized_plasma.md#protocol-and-result), a donor ran short and the measure fell by 1/16. The balance equation accounted for that loss. Fixed ions and the external circuits limit what we can say about total momentum.

**WC.** A [separate program](../impl/lattice_em_magnetized_ref.py) reproduced all eight grids, headers and state fingerprints at [9,757 checkpoints](../runs/2026-12-25_magnetized_differential.md). It agreed on every term in the energy balance over 8,205 steps. This checks the recorded states and energy accounting. The original frequency estimates still come from VA.

#### VB-1. When can the walker skip part of the grid?

Ask for all fields, links and walk amplitudes on a 4 × 4 patch four ticks after a checked snapshot. The [coupled cone](../runs/2026-12-25_coupled_cone.md) traces the paths back through the instructions. It needs the old electric field along those paths, already inside the field’s eight-step reach. Across 96 random histories all 16,176 comparisons with the full grid agreed. A wrong value outside the cone can escape detection. The calculation assumes an accepted history.

| Side of periodic square | Starting EM cells read / available | EM updates made / full grid |
| ---: | ---: | ---: |
| 12 | 144 / 144 | 304 / 576 |
| 13 | 164 / 169 | 316 / 676 |
| 32 | 256 / 1,024 | 344 / 4,096 |

**Side 13 is the first grid size where the cone skips any starting EM cells.** The [work counts](../runs/2026-12-25_coupled_cone.md#cost-model-and-timing-protocol) show fewer updates from side 5. The [original local plan](../runs/2026-12-25_coupled_cone_REGISTRATION.md) expected the full grid to run faster at side 4 for a dense walk. Instead the cone won at all 22 measured sizes. Only the full-grid calculation checks the whole state.

After seeing that result, the authors [recorded a local supplement](../runs/2026-12-25_coupled_cone_sparse_REGISTRATION.md) before timing a sparse walk. With a time-dependent phase grid, the first switch from full grid to cone was 12 → 13. With zero temporal input it was 11 → 12. Both switched back at the next size, then favoured the cone again. These [timings](../runs/2026-12-25_coupled_cone.md) describe one host. Neither plan has an external timestamp.

A [separate full-grid plasma check](../runs/2026-12-25_coupled_cone.md#plasma-work-from-two-committed-states) reconstructed rounding, limits on transfers and external work from consecutive states. Including the accumulated corrections gave an exactly constant balance. The raw energy could change. The walk supplied no current.

#### VC. Can someone else reproduce the joint history?

The author wrote the [clean-room implementation](../impl/coupled_block_ref.py) from the contracts and [earlier records](../runs/2026-12-25_coupled_differential.md#independence-and-scope) before loading the project modules. Its [predictions](../runs/2026-12-25_coupled_differential.md#predictions-frozen-before-execution) were hashed locally. Two [initial disagreements](../runs/2026-12-25_coupled_differential.md#discrepancy-log-and-proposed-wording) led to corrections in the reference program. Each output direction selects its input channel. The plasma clock accepts tick 2⁶³, which the drift rule rejects. The project code and targets stayed fixed.

The [final comparison](../runs/2026-12-25_coupled_differential.md#coverage) matched all 1,024 random cases, 120 joint snapshots from UA-1 and 13,324 plasma snapshots from UB. Within a phase convention the fingerprints matched exactly. Across conventions the amplitudes and links changed together as predicted. This checks the earlier trajectories. Fitting the waves again and independently implementing v0.4 were outside its scope.

#### What happened to the three reported survivors?

A **mutant** is a deliberate change to the code. It survives if the tests still pass. [Grok SL’s review of PR 110 and Claude’s recheck](../handoff/reviews/REVIEW_PR110_Grok_SL_2026-12-25.md) differ on which changes escaped detection. Grok reported that the tests caught 16 of 19 edits. Claude tried to recreate the other three and the module tests caught each one.

| Reported survivor | What caught Claude’s reconstruction |
| --- | --- |
| M4, leave a momentum fraction unreduced | The electron turn test rejected the stored form. |
| C2, shift a bound on the four allowed phases | One test caught a rule allowing 4. Another caught a rule excluding 0. |
| C4, count one extra starting cell | The input check requires exactly 145. |

[Grok SO](../handoff/reviews/REVIEW_PR111_Grok_SO_2026-12-25.md) later supplied the three exact changes. The current tests caught all three, resolving the disagreement for this code. The earlier report still records 16 of 19. The [dedicated viewer tests](#xc-does-the-browser-follow-the-same-rule) address a separate review request.

#### WA-1. Can the walker change its own odds?

Imagine two paths out and back. A crossing changes the electric field on the very link the walker will use on its return. The changed field shifts the phase of one returning wave by half a turn. This is **backreaction**. The [two-way rule](contracts/CONTRACT_CoupledBlock_v0.2.md) uses the previous electric field to guide this hop. The current from the hop can affect the next one.

In the [5 × 5 test](../runs/2026-12-25_walk_backreaction.md), switch off just the current supplied by the walker. At tick 3 the east and north detectors get 9 and 1 units out of 50. Switch it on and they get **1 and 9**. The other 40 stay elsewhere. The swap held in vacuum and full-density plasma, for both charge signs and both ways of labelling phase. On a separate 15 × 15 grid, a packet moved east. A magnetic probe moving north read **256, 64, 16, 4, 1** at ticks 2–6, all zeros with the source off. One row ahead, the magnetic probe still read zero. This traces a moving front. It gives no decay rate at a fixed point.

[Gemini’s research note](../handoff/research/RESEARCH_Backreaction_WalkMaxwell_Gemini_2026-12-25.md) explains how using the same signed crossings in both updates keeps the charge and field in step. A current around a loop can leave every cell’s charge unchanged. Check the links too. The [run](../runs/2026-12-25_walk_backreaction.md#audit-and-replay) found zero local charge error and zero joint Gauss error. The work calculation balanced on all 88 blocks, even when field energy rose. The [tests caught all 11 deliberate code changes](../runs/2026-12-25_walk_backreaction.md#independent-tests-and-mutations). The field is classical. An opposite charge stays where the walker began, and the program prescribes the route. WA-1 stops there. [XA-1](#xa-1-what-travels-away-from-a-turn) adds a second moving charge and records the exchanges.

#### XE-1. Can another program reproduce the feedback?

One program counts charge as it leaves each cell. The other counts it as it arrives. The [second program](../impl/backreaction_ref.py) was written from four contracts and fixed before its author read the project code or tests. In the [comparison](../runs/2026-12-25_backreaction_ref.md), 2,400 seeded histories and all 20 WA-1 histories gave **zero differences**. They covered 4,888 steps and 7,308 snapshots including starts. All three fingerprints per snapshot matched, as did the flows and work. This checks CoupledBlock v0.2 on those inputs. Both authors could still interpret an incorrect rule the same way.

#### XA-1. What travels away from a turn?

Send a positive packet and a negative packet east together. Their currents cancel on every link. With both sources on, the field stays zero. Now turn just one packet west. The [v0.3 rule](contracts/CONTRACT_CoupledBlock_v0.3.md) lets both packets move. Two electric links change on tick 4. One tick later a magnetic detector just north of the path reads **−4,194,304** if the positive packet turned and **+4,194,304** if the negative packet turned.

Move one row farther north. The first reading arrives one tick later at a quarter of the size. Repeat over 12 rows. At every first arrival the field carried energy north across a line that neither packet crossed. This is what [the experiment](../runs/2026-12-25_closed_system.md) calls radiation. The packets kept separating. The experiment includes the field of that separation and cannot isolate radiation due to acceleration alone.

**How fast?** A detector 5½ cells off the track first read a nonzero value on tick **10**. A second measure, the radius calculated from the changing magnetic pattern across the grid, reached that distance on tick **15**. The first signal advanced one row per tick. The radius advanced half a cell per tick. [The white paper](WHITEPAPER.md#where-did-the-energy-go-when-one-packet-turned) explains why both answers passed.

**What closed?** On tick 4, when the packets split, each packet’s signed work account fell by half the field’s gain. The support took the impulse from the turn. The checks balanced energy at every cell and both components of total momentum on every step. Work balances can go negative. The support stays fixed and its account cannot change the next hop. That is the [v0.3 baseline](../runs/2026-12-25_closed_system.md#energy-and-recoil).

#### YA-1. What changes when the support moves?

In the [v0.4 test](../runs/2026-12-26_recoiling_walker.md#registered-results), a neutral body called the **tag** turns a packet and takes its push. The same push keeps the heavy tag within its cell for 16 ticks. The light tag reaches the next cell on tick 4, meets the other packet and turns it on tick 5. The electric fields first differ on tick 5, the magnetic fields on tick 6.

Watch [the detector at (17,16)](../runs/2026-12-26_recoiling_walker.md#what-the-detectors-saw) when the positive packet turns first. Both signals start on tick 6. The heavy case gives **−5,242,880** and the light one **−1,048,576**. The first arrivals at the next ten rows still come one tick apart. Changing the second packet’s path changes the strength.

The tag spends its last internal energy on tick 5 in the light case and keeps coasting. Other neutral bodies, called [grains](../runs/2026-12-26_recoiling_walker.md#where-the-momentum-went), take the remaining impulse where the field exchanges momentum. The energy tally and both components of total momentum stayed fixed. The [rule](contracts/CONTRACT_CoupledBlock_v0.4.md) still specifies which packet turns and excludes mixing. The comparison below checks that another program makes the same choices.

#### ZB-1. Did a second program find the same recoil?

Both programs agreed at every step. The [independent model](../runs/2026-12-26_recoiling_walker_cleanroom.md#independence-and-evidence) was written from the v0.4 rule and the YA-1 plan before the author read the original program. A separate comparison then checked the inherited fingerprint formats. Across [six YA-1 cases and 256 seeded starts](../runs/2026-12-26_recoiling_walker_cleanroom.md#what-ran), **849 transitions** gave **1,111 snapshots** including the starts. Decoded states, accounts and joint fingerprints showed **0 differences and 0 rejections**. [Claude repeated the comparison](../runs/2026-12-26_recoiling_walker_cleanroom.md#claude-acceptance-rerun-2026-12-26-4-am-et). The examples span one to 16 ticks. [Choices to clarify](../runs/2026-12-26_recoiling_walker_cleanroom.md#contract-clarifications-for-the-next-draft) include what happens when two grains share a cell.

#### How a walk makes its own electric field oscillate

Imagine pushing a row of mobile charges a little way past a fixed row of opposite charges. The separation creates an electric field. The charges turn back, cross the balance point and keep going. A plasma can swing like this. A **walk** models the moving charge by letting paths split, meet and reinforce or cancel each other. How could we tell whether the field actually drives the swing?

The [standard cold plasma model](https://ocw.mit.edu/courses/22-611j-introduction-to-plasma-physics-i-fall-2003/75c75c5df51f8fba1b2a903fde937ddc_chap5.pdf) gives a simple clue. Four times as many electrons per unit volume give twice the frequency when the positive charges stay fixed. But a walk can produce a rhythm on its own. We need a second clue. If the motion depends on feedback, breaking either connection between the walk and field should stop the field swinging back.

##### XB-1. Why did the plasma test fail?

**Locally registered FAIL.** In [the earlier slab](#em2-how-fast-do-electrons-swing-back), the field pulled electrons back towards balance. Would charge carried by the walker alone do the same? The [test](../runs/2026-12-25_walk_plasma.md) used a fixed opposite background and no ordinary plasma. At three densities in the ratio 1:4:9, an initial field representing a displacement stayed constant. A small initial current gave a sharp four-tick rhythm.

Switch off the walker’s influence on the field, or switch off the field’s influence on the walker. The same pattern of crossings, measured as a fraction of the walk weight, survived either change. With both directions on, nine times the density gave nine times the field swing. The frequency ratio was 1:1:1. The [decision rule](../runs/2026-12-25_walk_plasma_REGISTRATION.md#locked-decisions) required the motion to depend on feedback and the frequencies to rise roughly as 1:2:3. Neither starting condition passed.

The exact integer calculation predicted this failure, and every trace replayed. Those are separate checks. Quarter-turn phase steps and the charge scale kept this setup outside the low-density range where the square-root prediction applies. XB-1 could not test that limit. [XB-2](../runs/2026-12-26_walk_plasma2.md) asked whether changing the starting pattern could remove these obstacles.

##### XB-2. Does more empty space help?

A low average can hide a strong local interaction. In [one wide box](../runs/2026-12-26_walk_plasma2.md#what-the-checks-found) the charge per sign averaged **1/64** per site. The point where two paths met still held **8** units. Adding empty columns lowers the average without weakening that encounter.

The [proof](../runs/2026-12-26_walk_plasma2.md#what-is-ruled-out) rests on two facts. The first time the walk’s own field changes a channel weight, the mixer needs two occupied inputs and at least two charge units per input, all of one sign. The proposed smooth, uniform motion requires at most 8/π units per site, less than three. Also, even in an uneven box the smallest nonzero field-induced change between path phases is a quarter turn. These rules exclude the proposed weak, smooth response. They allow large switches.

**Two separate verdicts.** [The original check failed](../runs/2026-12-26_walk_plasma2.md#what-the-checks-found). Only 3,072 of 15,360 comparisons cost at most two units, against 6,144 predicted. The [supplement](../runs/2026-12-26_walk_plasma2_SUPPLEMENT_REGISTRATION.md) came after that miss and passed its checks on all four channels. It overlaps the first test. The argument stands independently of both counts. XB-3 tested the proposed change separately.

##### XB-3. Can a dilute walk restore its own field?

The field swung back and forth only when it could change the walk and the walk could change it back. [RationalPhaseWalk v0.1](contracts/CONTRACT_RationalPhaseWalk_v0.1.md) represents smaller charges and finer phase rotations as ratios of integers. A phase controls how paths reinforce or cancel one another. The test used a uniform 4 × 4 grid. The field changed the walk’s phase on the first hop. On the next hop a current appeared and weakened the field.

| Mobile charge per cell | [Predicted slow period](../runs/2026-12-26_walk_plasma3_REGISTRATION.md#prediction-independent-of-the-measured-record) in ticks | [Base measurement](../runs/2026-12-26_walk_plasma3.md#measured-periods) in ticks | Position |
| --- | ---: | ---: | --- |
| 1/64 | 113.335–113.336 | 113.342318 | Above |
| 4/64 | 56.514–56.515 | 56.510670 | Below |
| 9/64 | 37.502–37.503 | 37.499560 | Below |

**PASS under the local registration.** The narrow brackets describe a smooth approximation. [The test](../runs/2026-12-26_walk_plasma3_REGISTRATION.md#decisions-fixed-before-execution) allowed a difference of up to **1% from each end**. Doubling the phase resolution or halving the initial field gave the same pattern. All nine periods lay just outside the brackets, within **0.0095% of both ends**. The complete field and velocity records also passed. [Both ways of breaking the loop](../runs/2026-12-26_walk_plasma3.md#why-the-controls-matter) left the field constant in all 18 controls.

**Cost and scope.** [Every history](../runs/2026-12-26_walk_plasma3.md#error-and-cost-accounting) ran for 1,024 ticks. The shared denominator grew by 62 bits per tick at the original resolution and 64 at double resolution. Its 8,193-byte budget allows 1,057 and 1,024 ticks respectively. These are storage ceilings. A link angle can go out of range sooner. [No guard fired](../runs/2026-12-26_walk_plasma3.md#error-and-cost-accounting) in XB-3. Three densities leave the limiting square-root law open.

##### XB-4. What happens when neighbouring cells feel different forces?

[XB-3](../runs/2026-12-26_walk_plasma3.md) made every cell swing together. Now lay diagonal stripes of stronger and weaker field across a square. Keep the average mobile charge at 9/64 per cell and make the stripes narrower. Do they always swing faster?

**[XB-4 PASS](../runs/2026-12-26_walk_plasma4.md#prediction-and-measurement).** One broad pattern took a little *longer* than the uniform case. The next two took less time. The field and charge flow oscillated along the direction in which the pattern varied. These are longitudinal standing waves, often called Langmuir waves in a plasma. We timed them in place.

| Repeats across 32 positions | Predicted slow period in ticks | Measured ticks | Inside the narrow bracket? |
| ---: | ---: | ---: | --- |
| 0 (uniform) | 37.502–37.503 | 37.49998 | No |
| 1 | 37.800–37.801 | 37.79996 | No |
| 2 | 35.932–35.933 | 35.93189 | No |
| 3 | 28.960–28.961 | 28.96094 | Yes |

[The local plan](../runs/2026-12-26_walk_plasma4_REGISTRATION.md#gates-fixed-for-all-histories) required that order and agreement within **0.4% of each end** of each bracket. All four passed. The field and current also had to match at the right places and times. The largest relative root-mean-square error bound was 0.10023% against a 5% limit. All eight disconnected controls held the field constant.

On the 32 × 32 periodic grid, the net field leaving a cell had to match its charge even where neighbours disagreed. That check and local charge conservation held exactly through 136 ticks.

The [new uniform measurement](../runs/2026-12-26_walk_plasma4.md#compatibility-cost-and-reproduction) used a different initial pulse, phase encoding and timing filter from XB-3. The spatial check answers [Gemini’s P0](../handoff/reviews/REVIEW_SV_XB3_Gemini_2026-12-26.md) at one density. With only two or three complete gaps between measured peaks per case, the result says little about long runs. It gives no speed for a travelling pulse.

**Why is the first striped period longer?** [Gemini SX](../handoff/reviews/REVIEW_SX_XB4_Gemini_2026-12-26.md) checked all four predictions. The field acts halfway between cells. As the pattern gets finer, that arrangement weakens the restoring effect. The first change is proportional to k², where k measures how quickly the pattern varies across the grid. The free walk’s *squared* frequency starts at order k⁴. The weakening wins at one repeat. The walk term wins at two and three. This explains P₁ > P₀ > P₂ > P₃ in this test.

**What belongs to this model?** The cold approximation above gives a single longitudinal frequency for all wavelengths. [Arnault and Debbasch](https://arxiv.org/abs/1508.00038) already coupled a walk current to a discrete electromagnetic field. Our contribution is the specific integer rule in [RationalPhaseWalk v0.2](contracts/CONTRACT_RationalPhaseWalk_v0.2.md), the proof of the earlier rule’s limits and the prediction of one longer period followed by two shorter ones. The [white paper](WHITEPAPER.md#checking-the-standing-waves) gives the calculation and its limits.

##### Which part of the wave reverses?

**[BC timing test P1 PASS](../runs/2026-12-26_spectral_xb34.md#what-the-timing-test-found).** The mixing step adds a fast ripple to the slow swing. Fitting both together put the slow period inside its narrow range in all 13 connected records, up from 1 of 13 with the original timing methods. The fit also recovered all 13 fast rhythms. The 26 disconnected fields stayed constant. This was a new analysis of known signals. The original 1% and 0.4% tests stand.

**[BC sign test P2 FAIL](../runs/2026-12-26_spectral_xb34.md#what-reversed-when-the-pulse-changed-sign).** Start a second run with the opposite pulse. At each link, do the field and the flow per unit of initial charge both reverse sign exactly? The field and velocity both reversed in **33/39** pairs. The six misses all began at tick 3 on x edge 0 in the nonuniform patterns (m = 1, 2, 3).

| Connection in those three patterns | Same-edge field | Same-edge velocity |
| --- | ---: | ---: |
| Both on | 0/3 | 0/3 |
| Feedback off | 3/3 | 0/3 |
| Phase off | 3/3 | 3/3 |

All 30 uniform pairs passed. Weighting the whole wave by its starting shape gave **39/39** reversals. Comparing each link with its mirror partner also gave **39/39**. Neither comparison rescues the failed requirement. [BC gives a three-step example](../runs/2026-12-26_spectral_xb34.md#why-the-edge-and-wave-answers-differ).

**[CE-1 PASS](../runs/2026-12-26_sign_symmetry.md).** Picture a crest centred on a site. One east-pointing link starts there and the other ends there. Mirror the drawing and the links trade places. For these ripples, a shift of half a wavelength reverses the pulse. Any odd number of half wavelengths does the same. The reversed run gives the opposite reading at the partner link. A uniform field hides the distinction. In a striped field the first same-link difference appears on hop three.

The [calculation](WHITEPAPER.md#checking-the-mirror-links) matched all 768 link comparisons on the third hop exactly. The replay covered 12 XB-4 pairs through tick 136. An asymmetric start needs a reflected input too. **BC strict remains FAIL** because it required exact reversal without changing the link.


##### XB-5. Will light travel or fade?

**[XB-5 PASS](../runs/2026-12-26_walk_light5.md).** This time the field shakes charge *across* the direction the wave travels. [RationalPhaseWalk v0.3](contracts/CONTRACT_RationalPhaseWalk_v0.3.md) puts the walk and the electric and magnetic fields on the same grid. The [earlier light test](../runs/2026-12-25_light_in_plasma.md) used an electron fluid. Here the walk itself carries the current.

The **cutoff** separates two responses on the branch tested. Below it the field oscillates near the source but fades with distance. The decay length is the distance over which a single decaying component falls to about 37% of its starting amplitude. Above cutoff the peaks move across the grid. The test used the same [two drive frequencies](../runs/2026-12-26_walk_light5.md#driving-the-medium-from-rest) at both densities.

| Charge per cell | Predicted decay length in cells | Fitted length in cells | Higher-frequency response |
| ---: | ---: | ---: | --- |
| 4/64 (s = 2) | 6.4213 | 6.4214 | Forward phase advance |
| 9/64 (s = 3) | 3.4599 | 3.4602 | Forward phase advance |

The low drive was π/40 radians per tick. Both length errors were under 0.007% against a 2% limit. At π/9 both wave numbers passed their 2% test. The backward amplitude was under a quarter of the forward amplitude in each case. [Gemini’s separate estimate](../handoff/reviews/REVIEW_SX_XB4_Gemini_2026-12-26.md) of about 3.46 cells used half the denser plasma’s cutoff frequency. That is close to π/40 but distinct from it.

[Six standing waves](../runs/2026-12-26_walk_light5.md#standing-waves) passed the 0.5% frequency test. The largest discrepancy was under 0.0047%. Disabling either connection recovered the vacuum fields. Charge continuity, Gauss’s law and field energy plus signed work by the walk and source balanced exactly over [1,952 ticks](../runs/2026-12-26_walk_light5.md#audit-and-replay).

**Limits.** The [analysis](../runs/2026-12-26_walk_light5.md#what-the-fit-can-establish) used predicted free oscillations to separate the driven beat from motion left over after switch-on. This measured phase progression along one diagonal. The [calculation](WHITEPAPER.md#checking-transverse-light) explains the length scale. XB-6 used a separate packet to measure speed.

##### XB-6. What changes when we turn the wave?

**[PASS](../runs/2026-12-26_walk_light6.md).** Aim two equal-wavelength patterns two steps east and one step north or south. At 4/64 charge per cell, the southeast pattern completed more cycles in the same time. Disconnect either the field’s effect on the walk or the walk’s effect on the field and the difference disappears. The rule mixes east with north and west with south. Reflecting the wave changes its direction relative to those pairs.

| What we compared | Prediction | Measurement | Test |
| --- | ---: | ---: | --- |
| Southeast minus northeast frequency, radians per tick | 0.009516729 | 0.009424671 | 0.967% error, 5% allowed |
| Diagonal packet speed, cells per tick | 0.4689 | 0.4682 | 0.137% error, 3% allowed |
| Smooth correction per unit pulse after doubling, relative to the original | 4× | 4.00000× at each density | 3.8× to 4.2× |

The [24 standing-wave histories](../runs/2026-12-26_walk_light6.md#frequencies-of-the-connected-waves) included waves along an axis. All 24 frequencies fell within 0.5% of the theoretical frequency and within 0.05% of the estimate expected from a recording of that length. In the three [packet histories](../runs/2026-12-26_walk_light6.md#following-a-wave-packet) we tracked the centre of the squared electric field. That centre moved more slowly with the walk connected. This leaves the speed of the first signal and the flow of energy unmeasured.

The fourfold change applies to the [smooth calculation](../runs/2026-12-26_walk_light6.md#separating-the-amplitude-effects) after dividing each trace by its starting size. The total difference between the stepped walk and the linear prediction fell at both densities. The [white paper](WHITEPAPER.md#checking-the-turned-waves) separates these effects and explains why a few selected waves cannot establish stability everywhere.

##### DB. Which mirrors preserve the beat?

**[DB PASS](../runs/2026-12-26_walk_light_chiral.md).** Picture arrows pointing east and north as partners. Reflect them across the rising diagonal and they exchange places, still partners. Reflect them across the horizontal axis and the partners would be east and south. The rule still pairs east with north. That mismatch changes how a wave drives the current that acts back on it.

The [calculation](WHITEPAPER.md#the-mirror-calculation) predicted the ties and the direction of the differences in 160 histories at densities 1/64 and 4/64, with and without the phase response. For two pairs even the faster direction switched with density. A half turn and both diagonal reflections remain symmetries. Two checks remain open. Measure packet speeds for the northeast and southeast tilts and test a rule with all eight square symmetries.

##### EA. Which waves grow?

**[EA PASS](../runs/2026-12-27_walk_instability.md).** Three small electric waves along a grid axis grew at the predicted rates. The tilted control stayed below its growth limit. Breaking either direction of the loop between the field and the moving charge removed the measured growth. Each growing run stopped before the next link angle would reach 0.0035 radian. Whether growth levels off remains open.

A separate calculation asks which patterns could grow in a smooth approximation. Rounding can turn a repeated neutral solution into two apparently different ones. The [recheck](WHITEPAPER.md#checking-growth-on-the-grid) found **9.40%, 17.73% and 25.64%** unstable on a 256 × 256 grid of wave patterns at densities **1/64, 4/64 and 9/64**. The original estimate that most patterns grow was too high. Only four patterns had the integer test. The earlier XB-5 and XB-6 verdicts apply to their selected waves.

##### XB-7. Can the walker turn back?

**[Original test FAIL](../runs/2026-12-26_walk_landau7.md).** The local mixing rule, called a coin, keeps the east–north pair separate from the west–south pair. For an east–north start the sum of the two coordinates increases by one on every step, even across a wrapping edge. The [spectral test](../runs/2026-12-26_walk_landau7_REGISTRATION.md#local-spectra) gave the expected beat. In a [separate launch](../runs/2026-12-26_walk_landau7_REGISTRATION.md#packet-tests) the centre was **22.63 cells** away after 32 ticks at 1/16 of a flux quantum per square. The return limit was 0.1 cell.

**Turning orbit PASS.** A second rule mixes all four directions and reverses the direction label on arrival. At fluxes 1/16 and 1/32, a specially prepared packet circled in **19.74 and 27.63 ticks**. These fixed-field tests extend the allowed states and phases beyond the v0.3 wave rule. The [separate feedback pilot](../runs/2026-12-26_walk_landau7_feedback_REGISTRATION.md) used the original pairing for six ticks. The electric field changed on the first hop. With the induced phase enabled, site probabilities first differed from the control on tick three. [XB-9](#xb-9-who-pays-for-the-wave) later tested feedback with the four-way turn.

A separate prediction about the coefficients failed. The formula for the allowed frequencies needed more than ordinary integer coefficients at **all seven** fluxes. A [separate correction](../runs/2026-12-26_walk_landau7_coefficients_REGISTRATION.md) frozen before the numerical calculation passed all seven. The [independent program](../runs/2026-12-26_walk_magnetic_ref_ERRATA.md) checked 3,864 steps with zero disagreements. Agreement on the steps leaves the failed predictions in place.

##### XB-8. Which way does the circle drift?

**[XB-8 PASS](../runs/2026-12-27_walk_crossed8.md).** With the electric field pointing east and the magnetic field pointing out of the grid, the turning packet circled while its centre drifted south. Doubling the electric drive on the same grid changed the southward speed from **0.06115 to 0.12136 cells per tick**. Reversing either field sent it north. The magnetic reversal also used the opposite circular preparation.

The [plan](../runs/2026-12-27_walk_crossed8_REGISTRATION.md) averages the motion to separate the drift from the circling. All five crossed cases and four controls passed. The largest full-window sideways error was **2.91%** against a 10% limit. The [measurement](WHITEPAPER.md#measuring-the-drift) depends on that averaging rule. XB-8b varied the packet width. Feedback under crossed fields remains open.

**[FB clean-room PASS](../runs/2026-12-27_FB_cleanroom_ERRATA.md).** A second program built from the written rules advanced the same nine cases using two ways to label the fields. Across 18 launches and 2,352 transitions, **zero** of 576,454,656 integer coefficients differed. All 24 deliberately altered rules caused visible differences. This checks the steps that produced the tracks. The drift estimate still uses the original averaging method.

[Gemini TI](../handoff/reviews/REVIEW_XB8_EA_Gemini_TI_2026-12-27.md) points out that only two sizes share the ratio 1/8 and the packet and averaging window change too. XB-8b tried both changes.

##### XB-8b. How fast does the drift error fall?

**[XB-8b registered FAIL](../runs/2026-12-27_walk_crossed8b.md).** The target was one cell south every eight ticks. Both fields halved between runs in each series. The [local plan](../runs/2026-12-27_walk_crossed8b_REGISTRATION.md) required the error to shrink at each doubling. Both fitted exponents had to lie in [1, 2], with 1.5 predicted. A larger exponent means faster decline.

| Matched measurements | First error | Last error | Fitted exponent | Rate test |
| --- | ---: | ---: | ---: | --- |
| Box grows from 4 × 4 to 32 × 32 | 73.50% | 2.14% | 1.925902 | PASS |
| Box stays at 32 × 32 | 112.16% | 2.14% | 2.078374 | FAIL, above 2 |

In the fixed box the strongest field sent the centre north. Eight of eleven matched cases missed the bound on how well two effects cancel. Seven also missed the total error bound. At a common window of 28 ticks the error grew on the final step in both series. These measurements give no single rate we can rely on at finer scales.

**Electric control PASS.** With the magnet off, the test used an asymmetric plane wave. The current showed a 256-tick period for either sign of the drive. The whole state need not repeat. [The white paper](WHITEPAPER.md#how-fast-did-the-drift-error-fall) separates box, launch and timing effects.

**[Why XB-8b missed](../runs/2026-12-27_XB8b_DIAGNOSIS.md).** The two effects failed to cancel in the stronger fields. At the weakest setting the main error came from where the measurement ended. That endpoint accounted for 1.505 of 2.145 percentage points. In the growing boxes the three successive estimates of the rate were 0.69, 3.96 and 0.44. A single fitted number hides that variation.

##### XB-8c. Can we predict a reversal?

**[XB-8c PASS for these windows](../runs/2026-12-27_walk_crossed8c.md).** Keep the fields fixed and double the box width from four to eight cells. The centre went from travelling south to travelling north. A calculation using the slowly varying parts of the wave predicted the reversal before the full walk ran.

The [local plan](../runs/2026-12-27_walk_crossed8c_REGISTRATION.md) tested the signed drift error and two contributions to it in nine windows drawn from six launches. All 27 predictions missed by less than 0.005 of the target speed. The largest miss was 0.003302. All seven comparisons passed. Some readings share a trajectory. The result leaves the [rate at weaker fields](WHITEPAPER.md#measuring-the-drift) open.

[Gemini TO](reviews/REVIEW_XB9c_XB8c_Gemini_TO_2026-12-27.md) confirmed the forecasts used no fitted parameters. A small absolute error can still matter. At width and magnetic setting 16 over 24 ticks, the predicted deviation was 0.010296 against 0.006994 measured. That is about 47% high. Report relative errors alongside the absolute test in future work.

##### XB-9. Who pays for the wave?

**[XB-9 FAIL, 0/2, local registration](../runs/2026-12-27_walk_radiate9.md).** Take the turning packet from XB-7. Its current creates a field on a 96 × 96 grid. In the control the packet feels just the imposed magnet. With feedback it also feels its own field. Four probes saw an outward signal in both versions. With feedback, the pattern of charge changed and altered the field again.

The [plan](../runs/2026-12-27_walk_radiate9_REGISTRATION.md) required the packet’s signed measure K to fall relative to the control after 124 steps. It **rose** by 0.05456182 at flux 1/16 and 0.00880876 at 1/32. Energy in the field grew too. The support account, which records exchanges with the fixed apparatus, fell by 4.52563804 and 4.25746435. The [three accounts balance exactly](WHITEPAPER.md#who-supplied-the-energy). The calculation leaves open how an isolated particle would pay for its own radiation.

Both feedback runs also missed the orbit test. At 1/16 the east and west signals moved in opposition less strongly than predicted. Their correlation was −0.4848 and had to be below −0.5. At 1/32 both signals crossed the detection threshold early. Only the 1/16 control passed all the radiation checks. [XB-9c](#xb-9c-what-crossed-the-two-squares) measured a full boundary with feedback switched off.

**Why the prediction failed.** [Gemini TK](../handoff/reviews/REVIEW_TK_XB9_Gemini_2026-12-27.md) identified a P0 in the physics of the registration. **The damping prediction was ill-posed.** The field does work on a current. A change in link phase can change K. The rule never requires those amounts to agree. The support account records the difference. Its balance can fall below zero. The fixed balancing charge shapes the field but carries no current and does no direct work.

##### XB-9b. Can the same wave accompany opposite changes in K?

**[XB-9b PASS for energy attribution](../runs/2026-12-27_XB9_DIAGNOSIS.md).** Reverse the sign of the starting amplitudes on alternate squares. Leave the starting links unchanged and let each packet drive its own field. At both fluxes, the two packets gave identical currents, fields and orbits at all 125 recorded times. The change in K reversed exactly. The [registered controls](../runs/2026-12-27_walk_radiate9b_REGISTRATION.md) passed and the checks caught 14 of 14 planted faults. The original XB-9 FAIL stands. Neither sign establishes mechanical damping.

**What happened next?** [XB-12](#xb-12-can-the-walker-pay-for-the-wave) assigned the walker a nonnegative mechanical account and separated the support’s work. Neither unsupported start could fund the first step. [XB-13](../runs/2026-12-28_massive_walker.md#how-the-forecast-was-made) added a finite store of energy to a bound packet.

##### XB-9c. What crossed the two squares?

**[XB-9c registered FAIL](../runs/2026-12-27_walk_radiate9c.md).** The source followed one prescribed orbit. Its own field could not change that path. At charges 2, 3 and 4, every side of both squares showed net outward flow. Doubling the charge quadrupled the flow, as expected from a linear field response. All three settings reuse the same motion.

The [plan](../runs/2026-12-27_walk_radiate9c_REGISTRATION.md) specified 79 steps and squares extending 22 and 30 cells from the centre. The outer count was 1.394% higher, within the 3.7975% allowance. The change in stored energy passed too. The projected work between the squares reached **1.15064 times** the allowed magnitude. That miss at each charge decides the result.

**[IB’s diagnosis](../runs/2026-12-27_XB9C_DIAGNOSIS.md).** The ledger moves charge locally. The observer separates the current into parts using the whole grid. At charge 4, subtracting the longitudinal part (`J_L`) contributed 98.78% of the signed work. Contributions that cancel over the whole grid need not cancel between the two boundaries. Removing the first or last tick or both still leaves the work over budget. The [calculation](WHITEPAPER.md#why-did-the-work-limit-fail) explains the 15.06% excess over the work limit. It cannot establish energy loss by the moving packet.

##### XB-9d. What happened after the current stopped?

**[XB-9d INVALID](../runs/2026-12-27_walk_radiate9d.md).** After 39 steps the current stopped everywhere. The test followed the remaining pulse across squares of radii 52 and 68. A control spread the same current evenly over time. It retained 30.33% of the turning source’s energy in the selected frequency band, above the 10% ceiling. This prediction had already missed before the receiver stopped.

The control used the last step’s reach from the first tick. Its field reached the two-cell strip required to stay exactly zero. The [one allowed attempt](../runs/2026-12-27_walk_radiate9d_REGISTRATION.md) ended there. Keep the partial readings as diagnostics only. There is no measured delay, eligible power-law fit or replacement attempt.

**Design check.** [Gemini TQ](reviews/REVIEW_PR124_Gemini_TQ_2026-12-28.md) found that the averaged control could already reach 47 cells on tick one. With 255 more steps and a two-cell guard, the half-width had to exceed 304. It was 272. Switching a signal on and off abruptly also spreads its power over frequencies. Check the control’s spectrum and reach independently before a new attempt.

##### XB-9e. Why did more energy leave?

**[XB-9e registered FAIL](../runs/2026-12-27_walk_radiate9e.md), local freeze.** Picture two fences around a source. Between them there is no current to do work. If some of the field energy already between the fences moves out, more energy can leave through the outer fence than enters through the inner one. That is exactly what happened.

JA drove charge around a prescribed 20-site ring and subtracted a fixed electric field at each link. During steps 161–240 the outer square at radius 38 passed **6.426% more** than the square at 22. The [limit](../runs/2026-12-27_walk_radiate9e_REGISTRATION.md) was 2.5%. The field lost precisely the difference. The flow at 38 also fell 6.233% between the two halves of the test, above 4% allowed, and three outer probes missed the predicted waveform.

All 36 side totals pointed outwards. The stationary control gave zero flow. All 960 steps stayed clear of the boundary. [Claude reran the test](https://github.com/ChapmIndustries/simulation-theory/blob/dea7bcf36c66acb94cf5f7c7feb15e74907b630e/handoff/briefs/BRIEF_KE_Docs_ChatGPT_2026-12-28a.md). The new source and measurement changed together. This shows energy transport at finite distances. It leaves [XB-9c](#xb-9c-what-crossed-the-two-squares) and [XB-9d](#xb-9d-what-happened-after-the-current-stopped) as scored and cannot tell us how much energy the original walker loses.

##### XB-9f. How far did the pulse travel?

**[XB-9f PASS](../runs/2026-12-28_walk_radiate9f.md), local freeze.** KB replayed the current from every link crossing over 79 steps of the original one-way walker. It turned the current on and off smoothly and let the field travel on its own. No signal could feed back into the walk. Starting with the first transition meant the space between the squares was empty when counting began.

Across transitions 1–768 all 36 side totals pointed out. The squares had radii 144, 176 and 208 cells. The last passed **99.999481%** of the first square’s net outward energy. The rest was still between them. The centre of the magnetic energy signal took **132.05–132.10 ticks** to travel the extra 64 cells, against 133.25 predicted. This is a delay between energy centroids. It leaves the time of first arrival open.

A control kept the same accumulated current on every link but held its spatial pattern fixed. It produced about **0.109%** as much magnetic power near the chosen frequency at the probes and about **9.25%** as much total outward energy. Those are different measurements. Exact scaling with charge squared follows from using one orbit with a linear receiver.

This is **finite-distance transport only**. Mechanical damping, radiation reaction, a uniquely cyclotron origin and steady power at arbitrarily large distances remain unproved. XB-9c and XB-9e remain FAIL. XB-9d remains INVALID.

##### XB-9g. Where does the power go?

**[Lattice Larmor law PASS](../runs/2026-12-28_walk_radiate9g.md), local freeze.** LD drove a single horizontal link and replayed a walker’s current separately. It filtered the [same 79 steps](../runs/2026-12-28_walk_radiate9g.md#what-the-two-sources-mean) at six frequencies. For each frequency, the detectors counted [512 ticks after allowing for travel time](../runs/2026-12-28_walk_radiate9g.md#matched-observation-ticks). The grid prediction covered total power and how it split across the sides and corners of each square.

At a radius of [208 cells](../runs/2026-12-28_walk_radiate9g.md#spectrum-at-the-outer-square), the [point source](../runs/2026-12-28_walk_radiate9g.md#measured-angular-fractions-at-r208-percent) sent **17.12%** of its power through the east and west sides together at 0.88357 radians per tick. At 1.17810 it sent **70.51%** that way. The source stayed put. The [324 power checks, 72 field checks and 36 comparisons between squares](../runs/2026-12-28_walk_radiate9g.md) all passed. The drive supplied the energy. [XB-12](#xb-12-can-the-walker-pay-for-the-wave) tests whether a source can pay for the wave itself.

##### XB-12. Can the walker pay for the wave?

[MD](../runs/2026-12-28_walk_reaction.md) scored three questions separately under a [local plan](../runs/2026-12-28_walk_reaction_REGISTRATION.md#decisions). The steering apparatus can pay for a wave even while the walker gains energy. Switch off that supply and every increase in field energy needs an equal debit elsewhere.

| Question | Result | Decisive check |
| --- | --- | --- |
| Did the original walker slow down? | **[Damping FAIL, 0/2](../runs/2026-12-28_walk_reaction.md#first-hop-and-recurrence-results)** | At fluxes 1/16 and 1/32, both first moves would raise field energy while leaving mechanical energy unchanged. Both were refused. Loss and drift are undefined. |
| Could another energy formula rescue that walk? | **[Obstruction PASS, 2/2](../runs/2026-12-28_walk_reaction.md#first-hop-and-recurrence-results)** | In separate two-step loops the normalized walker and sampled links returned to their starting values, but the field kept energy. An account determined by those returning variables and fixed inputs cannot pay. |
| What if the source carries a velocity? | **[Dipole prediction FAIL, 1/2](../runs/2026-12-28_walk_reaction.md#recoil-with-a-different-local-force-law)** | Both sources lost energy. Both drift errors met the 30% limit. Loss-rate errors were 17.96% and 44.31% against 20% allowed. The weaker guide missed. |

The [supported control](../runs/2026-12-28_walk_reaction.md#the-supported-control) matched the earlier XB-9 accounts at all 125 times in each run. Mechanical energy rose in both. The [new dipole rule](contracts/CONTRACT_WalkReaction.md#d-recoil-with-a-dynamical-velocity) shows one way a source can transfer its own energy to the field.

##### NB. Did the original recoil calculation repeat?

**[Independent XB-12 replay PASS](../runs/2026-12-28_nb_recoil.md#terminal-receipts).** The reference matched 14 of 14 terminal hash pairs and all 23,368 field comparisons across 1,030 paired snapshots. Those include starts, refused steps and short branches. [Exact rescaling](../runs/2026-12-28_nb_recoil.md#how-the-comparisons-work) put the dipole integers on a common denominator. [NB used the original native launch](../runs/2026-12-28_nb_recoil.md#scope-of-independence) and checked evolution independently. It did not independently derive the forecasts or fit the orbit.

[Both original refusals and the D15 miss repeated](../runs/2026-12-28_nb_recoil.md#verdict). Loss exceeded the prediction by 44.31% against a 20% limit. Keep [XB-12 damping FAIL, obstruction PASS and dipole prediction FAIL](../runs/2026-12-28_walk_reaction.md). The [eight proposed clarifications](../runs/2026-12-28_nb_recoil.md#ambiguities-and-proposed-wording) cover such matters as neutral momentum, refused steps and how to encode equal fractions.

##### XB-13. Can a bound walker pay?

**[Funding PASS 2/2. Forecast PASS 2/2.](../runs/2026-12-28_massive_walker.md#registered-comparisons)** The [new rule](../runs/2026-12-28_massive_walker.md#how-the-forecast-was-made) lets electric work debit or replenish a finite internal account. The guide does no work. A fixed mount takes momentum. Each packet completed 240 ticks. At guide settings 11 and 14 the errors in weighted loss were 0.05356% and 0.09370% against 15%. Errors in the change of angular frequency were 2.18564% and 0.47401% against 25%. Both packets slowed.

[All six controls](../runs/2026-12-28_massive_walker.md#controls-and-accounting) matched the unloaded motion. [Net energy beyond radius 16](../runs/2026-12-28_massive_walker.md#where-the-energy-went) reached 3.365% and 1.701% of launch energy. The two detector squares count overlapping transport. The forecast concerns a weighted rate over 240 ticks. Dividing the endpoint loss by 240 gives different rates.

##### XB-14. What crossed the boundary?

**[Registered FAIL](../runs/2026-12-28_near_far.md).** The confined walker lost energy to the field at both charges, with zero work from the support. The walker selects a new turn rate only when its energy deficit crosses a threshold. The larger charge first changed its turn rate on step 12. The smaller charge reached 0.1064453 in units of its charge squared, short of the 0.125 threshold. It never changed turn in 216 ticks. That misses a required condition for transport.

[Across six squares](../runs/2026-12-28_near_far.md#signed-outgoing-energy), the signed energy crossing the boundary was within 0.78% of prediction in the registered travel-time windows, which give less weight to the ends. Both [interior energy tests](../runs/2026-12-28_near_far.md#which-energy-is-stored) passed. At the end, 46.09% and 48.05% of the net debits remained inside radius 24, including waves in transit. These observations leave the large-distance limit open.

##### XB-15. What if the centre can move?

**[Local registration PASS](../runs/2026-12-28_free_recoil.md#decisions).** In [MassiveWalker v0.2](contracts/CONTRACT_MassiveWalker_v0.2.md), the source can recoil and its internal energy pays for both the field and the motion. By step 3 the shift of the centre had changed how charge moved on the grid at both settings. With finer turn choices, the larger charge first changed turn at step 3 and the smaller at step 5. The short pulse matched exactly. The two linked measures of motion over 216 ticks came within 1.30% of prediction against 10% allowed. No support took momentum or supplied work.

**Where the momentum went.** At [tick 216](../runs/2026-12-28_free_recoil.md#live-state-at-216), the balance still needed field momentum inside and outside the square of radius eight. A [final current](../runs/2026-12-28_free_recoil.md#release-at-217-then-coast-through-221) cost energy and changed the recoil. After that stroke the centre’s momentum was equal and opposite to the free wave’s momentum. The earlier XB-14 failure stands.

##### XB-16. Where did the momentum go?

**[QD · Groups 1, 3 and 4 PASS. Group 2 FAIL under the strict reading.](../runs/2026-12-29_xb16_momentum_ledger.md#what-the-calculation-tests)** Draw a square around the source. Count the centre’s momentum and all the field momentum inside. Their change equals the net push through the four sides. This held exactly for all **5,352 box steps** across radii 4, 6, 8 and 10 at both charge settings. All eight XB-15 transcripts matched. The pulse, release and live checks passed. A wave can still be inside the square after release.

**What failed?** The [first impulse](../runs/2026-12-29_xb16_momentum_ledger.md#first-crossing-and-a-missed-prediction) arrived at tick R + 2 and met the size limit in all 24 charged cases. The scorer also asked whether it exactly matched the reference pulse. Sixteen differed. A [later calculation](../runs/2026-12-29_xb16_momentum_ledger.md#follow-up-derivation-outside-the-registration) showed how the moving third stroke can affect one of the two faces used to calculate stress.

##### XB-17. When does the third stroke matter?

**[RD · XB-17 PASS](../runs/2026-12-29_xb17_first_impulse.md).** At a square of half-width R the first impulse arrived at tick R + 2. At that instant the third stroke had already reached the nearer of the two faces in the magnetic pressure calculation. Including it predicted both signed components exactly in **48/48** charged cases, six histories at each radius from 4 through 11. Both neutral histories stayed at zero through tick 13. The even radii repeat published comparisons and the odd ones sample the same waves. The [old miss](#xb-16-where-did-the-momentum-go) stands. New launches and very large distances remain open.

##### XB-10. What gets through the slab?

**[XB-10 PASS](../runs/2026-12-27_walk_slab.md), local freeze.** In [WalkSlab v0.1](contracts/CONTRACT_WalkSlab_v0.1.md), a guided classical charge moves only when it can pay for the step. Its motion drives a field that also acts on the plasma. This is the first test with all three on the same cells. The main path runs in front of the layer. A separate small check puts both currents on one link.

| Ticks per cycle | Power reflected by seven columns | Power transmitted |
| ---: | ---: | ---: |
| 20 | 99.991% | 0.009% |
| 16 | 99.936% | 0.064% |
| 10 | 30.970% | 69.030% |
| 8 | 12.311% | 87.689% |

These percentages measure power at the driving frequency alone. The two slower rhythms lie below the cutoff for a travelling wave in bulk plasma. The faster two lie above it. In a separate run with less energy available, the returning field changed 81 of 320 move decisions compared with empty space. The [energy balance](../runs/2026-12-27_walk_slab.md#source-controls-and-energy) closed on all 11,520 transitions across 19 runs. [Claude reproduced the output byte for byte](https://github.com/ChapmIndustries/simulation-theory/blob/dea7bcf36c66acb94cf5f7c7feb15e74907b630e/handoff/briefs/BRIEF_KE_Docs_ChatGPT_2026-12-28a.md).

The proposed rule `0x5250000A` has no heat account and cannot answer the magnetic-orbit question. Adding it to the ledger would require separate work.

##### KD. Could a second program follow the guided walk?

**[KD PASS](../runs/2026-12-28_walk_slab_cleanroom.md).** The author froze a [second program](../impl/walk_slab_ref.py) from the WalkSlab text before reading the original code. The 19 XB-10 runs and 372 seeded runs gave **zero differing integers** in 46,803 transitions and 47,194 states including the starts. The checks included every energy account, 16,254,651 column comparisons and the final fingerprints. This finite sample supplies no general error rate.

Four [input checks](../runs/2026-12-28_walk_slab_cleanroom.md#contract-errata-proposed-for-input-validation) excluded in advance disagreed before tick zero. The proposal requires at least five columns. Neither the track nor an occupied slab may wrap around the edge. An empty slab may start one column past the end. The update rule stays unchanged. KD covers the guided walk. [LB](#lb-which-starts-count) checked GroverSlab.

##### XB-10b. Where did the heat come from?

**[XB-10b PASS](../runs/2026-12-28_grover_slab.md), local freeze.** KA used the frozen XB-9 Grover rule with the same starting wave on every row. Several modes together supplied four frequencies. Under [GroverSlab v0.1](contracts/CONTRACT_GroverSlab_v0.1.md), proposed rule `0x5250000B`, the cold slab reflected **99.77% and 98.22%** of the low tones and transmitted **91.79% and 90.60%** of the high tones at width five.

The collision rule converts part of the particles’ motion into heat. At 0.754034 radians per tick the absorbed fractions were **0.742%, 1.478% and 2.931%** for rates 1/1,024, 1/512 and 1/256. Absorption rose with rate at all four frequencies. All **8 cold and 12 heating** comparisons passed. The frequency measurements have finite precision. The integer energy balance closed exactly on **7 × 512 = 3,584** transitions.

The returning fields differed, yet no link switched in any illuminated case. The walks were identical. **The support supplied the energy.** The test establishes neither a return force nor orbital damping. Microscopic thermalization and the spectrum of one localized orbit remain open.

##### LB. Which starts count?

**[GroverSlab clean-room PASS](../runs/2026-12-28_grover_slab_cleanroom.md).** A separate program built from the written rules matched [seven jobs and 3,591 snapshots](../runs/2026-12-28_grover_slab_cleanroom.md#evidence-and-coverage). There were **zero differences in 362,026,665 state integers**, including the heat account. [Every final fingerprint matched](../runs/2026-12-28_grover_slab_cleanroom.md#final-sha-256-results). The comparison did not repeat the optical fits.

A [separate probe](../runs/2026-12-28_grover_slab_cleanroom.md#contract-erratum-lb-1--where-to-enforce-the-x-guards) placed an extra amplitude in a guard column at x = −16. The reference refused the launch. The original program accepted it. **LB proposes clarifying [line 33](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/docs/contracts/CONTRACT_GroverSlab_v0.1.md?plain=1#L33).** The [XB-10b experiment](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/runs/2026-12-28_grover_slab_REGISTRATION.md?plain=1#L77-L82) must reject any change from the baseline for matter, fields, current, heat or potential in the outermost two columns at either end. Check at the start and after every tick. An ordinary periodic simulation may allow such starts. Specify whether the setup routine must also reject them.

##### XB-11. Why did the echo fail?

**[Registered FAIL under the local plan](../runs/2026-12-28_walker_magnetized_plasma.md).** LA placed the walker in [magnetized cold plasma](contracts/CONTRACT_WalkerMagnetizedPlasma_v0.1.md). The [exact accounts](../runs/2026-12-28_walker_magnetized_plasma.md#e--exact-accounts-and-actual-overlap) balanced across 2,592 steps. The magnetic turn did zero local work. The [driven response](../runs/2026-12-28_walker_magnetized_plasma.md#s--driven-spectrum) and [controls](../runs/2026-12-28_walker_magnetized_plasma.md#c--controls) passed.

The [reflection test](../runs/2026-12-28_walker_magnetized_plasma.md#o--oblique-harmonic-scattering-passed-transient-echo-failed) asked for both steady tones and a short echo. All four tone comparisons passed. The two echo errors were **0.00917 and 0.01101**, against **0.00001** allowed. That alone decided the result.

A [later audit](../runs/2026-12-28_walker_magnetized_plasma.md#post-hoc-numerical-investigation--outside-the-score) kept the observations fixed. Changing how the program solved the measurement equations brought both errors below **4.3 × 10⁻¹⁴**. That finding concerns this installation. It cannot replace the first score. [MA](#xb-11b-can-we-predict-a-fresh-echo) used new launches.

##### XB-11b. Can we predict a fresh echo?

**[PASS under a new local plan](../runs/2026-12-28_stable_echo.md).** MA shifted two launches and tested each at two guide strengths. Given the measured current, the model predicted the returning waveform for each tilt. The worst of [eight 48-sample comparisons](../runs/2026-12-28_stable_echo.md#t--eight-finite-source-echoes) had an error of **3.978 × 10⁻¹⁴** in relative norm, well inside **10⁻⁵**. Opposite tilts use the same data. The [numerical checks](../runs/2026-12-28_stable_echo.md#n--numerical-acceptance) required each solution to satisfy its equations. All 6,400 passed.

The [angle sweep](../runs/2026-12-28_stable_echo.md#corrections-at-each-signed-angle) also passed all 64 signed cases. At one frequency and guide setting, reversing the tilt changed reflected power by **0.700931** as a fraction of incident power. The continuum comparison gave equal powers. The [exact accounts](../runs/2026-12-28_stable_echo.md#e--exact-dynamics) include work by the support. [XB-11](../runs/2026-12-28_walker_magnetized_plasma.md) remains **FAIL**.

##### MB. Can we reproduce the walk?

**[Independent replay PASS](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md#result).** A second implementation of the original XB-11 rule matched all **361,668,214 state integers** across ten jobs. The two diagonal launches changed link powers 69 and 35 times. Agreement includes those feedback steps and all ten final fingerprints. The comparison did not repeat the optical analysis.

[Twenty edge probes](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md#edges-controls-and-limits) also agreed. A periodic step can run through a boundary that disqualifies an experiment. The [proposed clarifications](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md#proposed-clarifications-to-contract_walkermagnetizedplasma_v01md) distinguish those cases and specify how to store the state. They remain proposals.

##### HD. Can we replay the turning packet?

**[Ledger replay PASS](../runs/2026-12-27_radiate_ledger.md).** With feedback on, [rule `0x52500008`](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md) records the walker and field together using exact integers. With 16 or 32 possible phase steps per turn on a 96 × 96 grid, the starting fingerprint and all 32 later fingerprints matched a direct run. The first departure from the imposed links occurred at ticks 11 and 16 respectively. The exact energy accounts also matched.

The [ledger](../src/simtheory/ledger.py) and [verification tool](../src/simtheory/verify_tool.py) both recognise this rule. The verifier needs a trusted start. Check the intended length and final header separately to reject a shorter valid record. This is [full replay](WHITEPAPER.md#how-do-we-check-a-radiating-walk) for fixed settings. It gives no new damping verdict.

##### IC. Which total goes in the block?

**[Clean-room FAIL](../runs/2026-12-27_radiate_ledger_cleanroom.md).** The independent program matched all 203 starting states. At height 1 every chain first differed in coefficient zero of the total account. Across all 4,096 later steps, state roots, block hashes and headers differed. Both validators rejected all eight planted faults.

The old text named `total` without defining it. The frozen program used field plus scaled walker energy, as in the worksheet. The [contract erratum](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md#bytes) specifies `total = field + D*k + support`. The code and historical roots are unchanged. Adding only the independently computed support when writing the [diagnostic chain](../runs/2026-12-27_radiate_ledger_cleanroom_DIAGNOSTIC.md) left **zero differences at 4,299 heights** including the starts. Keep the original FAIL. The [new independent comparison](#jb-can-a-second-program-reproduce-the-ledger) starts from the correction.

**[TN test follow-up](reviews/REVIEW_PR123_Grok_TN_2026-12-27.md).** Grok’s tests caught seven of ten deliberate edits. Claude found the token-length test already caught one of the other three. The remaining two edits raised the coefficient limit from 4,096 to 8,192 bytes and relaxed the reserved mass check. Both now fail [`test_reserved_fields_and_component_bound`](../tests/test_radiate_ledger.py#L278-L297).

##### JB. Can a second program reproduce the ledger?

**[JB clean-room PASS](../runs/2026-12-27_radiate_ledger_cleanroom2.md).** A [second implementation](../impl/radiate_ledger_ref2.py) used the corrected sum from the start. Its author froze the program before consulting the comparison fixtures. Three fixed starts and 200 seeded starts gave **203 initial records + 4,096 updates = 4,299 heights**. Launch bytes, state roots, headers and block hashes showed zero differences. Both validators rejected eight planned faults and one extra change. No chain went beyond 32 steps.

The [tightened wording](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md#bytes) keeps the old worksheet’s partial sum separate from the recorded total. It also spells out byte order, invalid signs, minimal integer lengths and the order of the four directions. JB knew the sum before the test. The later clarifications leave the original ledger and [IC’s failure](#ic-which-total-goes-in-the-block) intact.

**Related work suggested by TK**

- [Hadi Z. Olyaei (2025), arXiv:2509.19010](https://arxiv.org/abs/2509.19010) proposes a classical recoil rule from one tick to the next. It gives no law for K in this walk.
- [Xiaoguang Chen (2022), arXiv:2203.06346](https://arxiv.org/abs/2203.06346) computes the field emitted by a three-level walk. That calculation leaves recoil here untested.

##### Can another program replay walk light?

**[CB PASS](../runs/2026-12-26_walk_light_cleanroom.md).** The author froze [walk_light_ref.py](../impl/walk_light_ref.py) from the v0.3 text and XB-5 plan before reading production code. The programs agreed on every compared field and all 3,766 fingerprints, including the 278 starting states. The 3,488 transitions cover 1,440 standing-wave steps, 512 driven steps and 1,536 steps on 256 seeded grids.

A saved state can pass an energy check even when the rules could never produce it. With feedback off, the local import check accepted a transfer of one unit from the generator’s work account to the walk’s. The total still balanced. Replaying the first step exposed the error. The [v0.3 errata proposal](contracts/ERRATA_RationalPhaseWalk_v0.3.md) explains the distinction and clarifies currents, layouts, timing and encoding. The published rule stays unchanged.

#### WB. What if the positive charges can move?

In the original v0.2 plasma the positive ions stayed fixed. Give them momentum and both signs move back towards balance. At 16 times the electron mass, [ion recoil](../runs/2026-12-25_two_species.md) raised the frequency from 0.355421201 to 0.366481963 radians per tick. At 64 times the mass it rose only to 0.358217009. The [white paper](WHITEPAPER.md#what-changes-when-ions-can-move) shows why a fourfold change of mass gives a fourfold change in the correction to the grid formula.

With electron pressure, a neutral squeeze excited a slow wave and a fast oscillation at each of four wavelengths. The matching pressure-off control stayed still for 64 ticks. The worst frequency error was 2.85 × 10⁻⁹ radians per tick against a limit of 2 × 10⁻⁶. A second solver used the same starting data. The two programs agreed on a single digest covering 7,267 state fingerprints, including ten starts.

[LatticeEM v0.5](contracts/CONTRACT_LatticeEM_v0.5.md) extends the original v0.2 plasma separately from magnetic rotation and the walker. The [ledger specification](SPEC_CORE_LEDGER.md#9-open-points) reserves `0x454D0005` for this draft box. The EM chain still accepts only drift and undriven v0.2 plasma. The [WB tests](../runs/2026-12-25_two_species.md#mutation-evidence) caught all ten deliberate code changes.

#### WE-AB-1. Can one qubit show the switch?

A [single qubit](../runs/2026-12-26_gauge_walk_hw_REGISTRATION.md#prediction-and-circuit-freeze) represents two paths. At zero phase the ideal plus detector fires on every shot, at a half-turn on none and with one arm open on half. The [25 December draft](../runs/2026-12-25_walk_gauge_hardware_REGISTRATION_DRAFT.md) and its [Fez rehearsal](../runs/2026-12-25_walk_gauge_hardware_REHEARSAL.md) remain historical records.

**[CC rehearsal PASS](../runs/2026-12-26_gauge_walk_hw_REHEARSAL.md).** Each simulated device ran three scored circuits and two readout checks with 8,192 shots each. Fake Fez and fake Kingston passed all three. **Fake Torino failed both flux cases** and passed the one-arm control. The rehearsal correctly predicted those outcomes. Torino was a stress test. The [packet](WHITEPAPER.md#can-one-qubit-reproduce-the-detector-switch) tests a compiled phase change, which can be a virtual turn on the processor.

**[IBM Fez science PASS](../runs/2026-12-27_WE-AB-1_ibm_fez.md) · origin UNVERIFIED.** The first detector fired 8,093 times at zero phase and 368 times after a half turn, out of 8,192 trials each. With one arm it fired 4,415 times. All three counts passed their limits. [Gemini TG](../handoff/reviews/RESEARCH_TG_WEAB1_Placement_Gemini_2026-12-27.md) identifies a familiar one-qubit interference experiment with zero two-qubit gates. Its value here is tracing the rule to the recorded counts. It makes no claim of new physics or quantum advantage.

**[ED second reading PASS](../runs/2026-12-27_WE-AB-1_second_reading.md) · hardware sign-off HOLD.** Two identical raw shot files describe one reported job. A separately written program reproduced the scores. Usage was pending at submission. The run note reports a provisional zero and then 13 seconds against an estimate of 16.336 seconds and a 20-second setting. [ED’s report](../runs/2026-12-27_ED_WEAB1_comparison.md) asks for independent provider inputs, ordered shots, history and charges. The record describes Claude typing under [standing permission](../handoff/briefs/BRIEF_DC_Docs_v1.9.22_ChatGPT_2026-12-26f.md). It does not establish the separate typed approval and witness record required by the [runbook](RUNBOOK_GaugeWalkHardware.md). Document any deviation. Keep Schwinger and the hardware block separate.

#### WE-AB-2. Can we keep track of position?

**[WE-AB-2 hardware registration frozen](../runs/2026-12-27_WE-AB-2_REGISTRATION.md) · [FE local PASS](../runs/2026-12-27_FE_second_builder.md).** Four qubits store position, one stores direction and one can mark the path. Two builders agreed on what each circuit should do. A half turn inside the loop switches the exit. Moving the turn outside restores the original exit. Marking the path removes the preference. The two halfway checks also passed. All 42 rounded forecasts agreed across three simulated devices.

**Why circuit text matters.** A barrier tells the compiler where a group of operations ends. One builder added a barrier before reading the all-ones control. That changed six of 54 exported texts. The [paired simulation](../runs/2026-12-27_FE_second_builder.md#observations) gave the same 221,184 shots in order. A physical device may schedule gates differently. The [addendum](../runs/2026-12-27_WE-AB-2_ADDENDUM_barrier.md) requires no barrier on either readout control. Each of the seven walks keeps the full barrier after its last layer and goes straight to measurement.

**[Grok TH · live NO-GO at review](../handoff/reviews/REVIEW_PR120_WEAB2_Grok_TH_2026-12-27.md).** The [draft](../runs/2026-12-27_WE-AB-2_REGISTRATION_DRAFT.md) had no live runner. The reviewer used Python 3.10.21, so the 3.12 requirement stopped the rehearsal. FE cleared the local comparison on the specified software.

**Frozen and awaiting its single run.** [GA](https://github.com/ChapmIndustries/simulation-theory/commit/a48842d4884b28f959de0e5466ff699016798fa5) added a live mode, an offline verifier and an [operator guide](../runs/2026-12-27_WE-AB-2_RUNBOOK.md). The freeze includes the barrier rule. Claude reported two byte-identical local rehearsals on three device models, zero paired shot differences in the FE comparison and 99 passing tests. Hardware time used in those checks was zero.

The plan calls for one `ibm_fez` job with 9 circuits of 8,192 shots each. The starting estimate is 27.8048 seconds under a 40-second ceiling. The [decision](../runs/2026-12-27_WE-AB-2_REGISTRATION.md#one-decision-per-snapshot) counts every shot. A valid miss is FAIL. Incomplete or inconsistent evidence is INVALID. The freeze gives no authority to launch or retry. It requires a reviewed release, witnessed hashes, fresh calibration and budget checks, and separate approval for that one attempt.

**Read again or submit again?** A timeout while checking a pending job can be followed by a later read of that same job. [Grok TL](reviews/REVIEW_PR122_Grok_TL_2026-12-27.md) found that removing the early check for a prior submission attempt escaped the old tests. Creating the journal already blocked a second send. The strengthened [offline test](../tests/test_weab2_live.py) now requires an early `prior intent` refusal in three cases, before credentials are read. This test change leaves the release code at `f43f628`. **WE-AB-2 still awaits its single IBM Fez run.**

**IA added three offline checks.** The [tests](../tests/test_weab2_live.py#L460-L487) check the submission format `WE-AB-2/hardware/1`, the seed 2026 supplied to the simulator and recorded in its output, and all 14 forecast counts for simulated Fez. The hardware plan and permission requirements are unchanged.

#### WE-AB-3. Which way did the phase turn?

**[XC · frozen, offline PASS](../runs/2026-12-30_gauge_walk_hw3.md).** A half-turn looks the same in either direction. A quarter-turn lets us tell the directions apart. This one-qubit test uses two paths in a fixed field. The ideal and noisy simulations each passed with 12 circuits and 3,072 shots per circuit. In the noisy rehearsal, opposite turns sent **3,018** and **31** shots to the same detector.

**[YC · clean-room hw3 PASS offline](../runs/2026-12-30_yc.md#every-xc-field).** An independent calculation reproduced both seeded simulations. After converting the records to the same format, all 389 scalar fields matched. Repeating the same draws adds no new trials. [Gemini US](reviews/REVIEW_RM16-18_hw3_US_Gemini_2026-12-30.md) describes the circuit as a single-qubit interference demonstration. It has no position register. [WE-AB-4](#we-ab-4-where-did-the-walker-go) adds one.

**Hardware HOLD, UNRUN.** The [plan](../runs/2026-12-30_gauge_walk_hw3_REGISTRATION.md) is separate from the WE-AB-1 evidence audit and WE-AB-2 position test. The conditional 18.7456-second estimate cannot guarantee a bill below 20 seconds. [Review and approval](#upcoming-checks) remain open.

#### WE-AB-4. Where did the walker go?

**[ZD · offline PASS](../runs/2026-12-30_gauge_walk_hw4.md).** Two qubits track position on a four-site ring and a third controls which way the walker moves. At step four, zero flux favoured site 2 with coin 0. At step six, π flux favoured a return to site 0 with coin 0. Across the Fez and Kingston noise models the smallest lower bound on the probability difference was **0.653494**, above **0.45**. These two flux settings cannot distinguish opposite orientations.

[Claude’s first replay](reviews/VERIFY_ZA-ZE_Claude_2026-12-30.md) reproduced the scores. Only the recorded Python version differed. [AA’s independent calculation](../runs/2026-12-30_gauge_walk_hw4_AA_GO_HOLD.md) then matched all 96 ideal probabilities, all 110,592 simulated outcomes in order and all 132 decision margins. Both simulated devices passed. Replaying recorded trials adds no measurements.

**Numerical GO for one Fez candidate. Hardware HOLD.** Of 20 seconds, five must remain in reserve. The [14.9024-second estimate](../runs/2026-12-30_gauge_walk_hw4_AA_GO_HOLD.md#independent-cost-estimate) clears that requirement by 0.0976 seconds. With four seconds of overhead instead of two, the estimate becomes 16.9024 seconds and misses the reserve. Live timing and a single subjob remain unconfirmed. The [release checks](../runs/2026-12-30_gauge_walk_hw4_GO_HOLD.md), witness and Chris’s explicit approval still apply. Kingston served only as a comparison in software. AA used zero quantum processor seconds.

**[BC · read-only preflight](../scripts/hw4_preflight.py).** The [offline check](https://drive.google.com/file/d/1XR_AKCaGzjXUtf8YRlUgtHRUdjtFsPWw/view?usp=drivesdk) matched the frozen circuits and layout on FakeFez. Adding up the operations gave 11.602260992 seconds. The shortcut gave 14.9024 seconds against the 15-second screen. Both are estimates. The [tests](../tests/test_hw4_preflight.py) check for changes in layout or circuit instructions. The tool cannot submit a job. An independent check of overhead, physical usage and both budgets is still required.

**[CE · calibration probe and WE-AB-4 HOLD](../runs/2026-12-30_hw4_ce.md).** Even one shot on each of the 12 circuits gives a nominal **2.0042 seconds** against a **2-second** probe limit. A small job cannot establish how the full job will be split or billed. CE used no IBM service and consumed zero QPU seconds.

The [capacity review](../runs/2026-12-30_hw4_ce.md#january-capacity) describes an Open Plan allowance of up to 10 resource units in a rolling 28-day window. January 1 carries no guaranteed refill. The operator needs a current balance for the specific instance, including pending charges and commitments, before each separate decision.

#### What still needs evidence?

- **Replay records.** The [earlier roadmap](https://github.com/ChapmIndustries/simulation-theory/blob/93e00cb7e85c28c54c7e22994297c171cf6225e2/docs/ROADMAP.md#fields-and-the-quantum-walk) asked for every tick’s root. A digest of many roots cannot show the first mismatch. Keep the full sequences and any external instructions needed to replay them. The [two EM chains](../runs/2026-12-25_em_ledger.md) cover drift and undriven v0.2 plasma only. [YC-1](../runs/2026-12-26_coupled_ledger.md#protocol-and-trust) fixes the two-way instructions in the rule itself.
- **Next checks.** Compare packet speeds on both tilts, quantify growth beyond the small-turn regime and test whether an extended turning packet can pay for its field without confinement. [XB-15](../runs/2026-12-28_free_recoil.md) solved the energy balance for a moving centre with an internal orbit. The [square-symmetry proposal](../handoff/reviews/REVIEW_TC_D4Coin_Grok_2026-12-26_REJECTED.md) was rejected. A working control remains open.
- **Independent evidence.** [WC](../runs/2026-12-25_magnetized_differential.md) covers the magnetic turns. [XE-1](../runs/2026-12-25_backreaction_ref.md) covers the two-way walk in v0.2. The v0.3 [independent calculation](../tests/test_closed_system_oracle.py) checks selected histories. The [v0.4 checks](../runs/2026-12-26_recoiling_walker.md#engineering-checks) include a separate calculation for the tested histories. [ZB-1](../runs/2026-12-26_recoiling_walker_cleanroom.md) adds a second program for 262 recoil histories. A general proof that the implementations agree on all inputs remains open. See the [experiment index](WHITEPAPER.md#experiment-index) for the programs behind the checks.

#### Reproducing the December 27 checks

For the earlier checks below, use commit [`f86e8c2`](https://github.com/ChapmIndustries/simulation-theory/tree/f86e8c2043e01327e27598da114368f10250e0ab) (`f86e8c2043e01327e27598da114368f10250e0ab`) and the [white paper instructions](WHITEPAPER.md#replaying-the-new-walk-tests) for the software versions, command order and fresh local directories. Each hash covers the entire standard output, including the final line feed. Keep standard error separate. The XB-9 program can finish successfully and print **FAIL**.

| Check | Command from the repository root | Bytes | SHA-256 of stdout |
| --- | --- | ---: | --- |
| [XB-9 FAIL](../runs/2026-12-27_walk_radiate9.md#xb-9-stdout) | `python -u experiments/walk_radiate9.py` | 4,888 | `e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b` |
| [XB-9 mutations](../runs/2026-12-27_walk_radiate9.md#xb-9-mutants-stdout) | `python experiments/walk_radiate9_mutants.py` | 1,463 | `47de5f31347394edae6b62fe553a93e2d4abbfa133148797607bc6b130cab556` |
| [FB comparison](../runs/2026-12-27_FB_cleanroom_ERRATA.md) | `python -u -m experiments.walk_crossed_differential` | 2,461 | `df23e2e4b737bcd8762ee42de6d9699ab81fc184175a4311a5db91cbde09ebcc` |
| FB mutations | `python -u -m experiments.walk_crossed_ref_mutants` | 4,173 | `8395eae9d92d7733181ca8aded2856316f55e19725e22d278b6ec803e10d640e` |
| [FE exact builder](../runs/2026-12-27_FE_second_builder.md) | `python impl/weab2_second_builder.py` | 792 | `bc885a82706d43d6baf2342565d2d40c3078e9b5527011931e38bb34f788fb89` |
| FE production run | `python experiments/walk_gauge_hardware2.py --dry-run work/first` | 3,225 | `a141a1ebdf069abc631840a26c451429168817a02895902f5f2c7f5226b6dcdc` |
| FE layouts | `python experiments/weab2_layout_check.py` | 823 | `a16c45c8ee4d21105c134a5fec0a97f154b7932ee96a52865f3463a4fe1bc009` |
| FE final comparison | `python experiments/weab2_compare.py work/first work/second work/fe` | 5,909 | `5a0a9fe64e5a9b80bc922d3e3a633b009f8ef6bb7100fe68f8e1d7ec0877cb91` |

The [XB-9 note](../runs/2026-12-27_walk_radiate9.md) prints the main and mutation outputs. For FB and FE the run notes point to the original console records in *FB-handoff_ChatGPT_2026-12-27b.txt* and *FE-handoff_ChatGPT_2026-12-27b.txt*. The FE note’s three packet hashes cover saved JSON files. The table uses the console records.

For [XB-8b](../runs/2026-12-27_walk_crossed8b.md) and [XB-9b](../runs/2026-12-27_XB9_DIAGNOSIS.md#reproduction-and-integrity), use [`4ea780e`](https://github.com/ChapmIndustries/simulation-theory/tree/4ea780eb4521ae047cc98f67e29d63a30f29d300) and the [earlier replay table](WHITEPAPER.md#checking-the-december-27-follow-ups). XB-8b printed FAIL in 9,251 bytes. GC reproduced the original 4,888-byte XB-9 FAIL. Its separate 429,847-byte worksheet records the work at each tick.

For the [next four replay commands](WHITEPAPER.md#checking-the-drift-radiation-and-ledger-results) use [`0d8b736`](https://github.com/ChapmIndustries/simulation-theory/tree/0d8b73636689591cdb4a0afcdff2a8f570508d6d). Compare the recorded output and its final decision. XB-9c exits normally and prints FAIL. The [ledger check](../experiments/radiate_ledger_check.py) prints a full sequence of 33 roots at each phase order.

For [`dcdc5b8`](https://github.com/ChapmIndustries/simulation-theory/tree/dcdc5b89a18b5e38effe625de4e72bef66aa5851), see the [earlier comparison instructions](WHITEPAPER.md#checking-the-december-27-ledger-comparisons). IC exits 1 on the frozen reading even when its diagnostic agrees. Compare ID’s ten complete files against the [record hashes](../runs/2026-12-27_replica_runner.md#transcript-identities). Preserve the stopped XB-9d run.

For [`f8d3072`](https://github.com/ChapmIndustries/simulation-theory/tree/f8d30727eb78858c7890cf6c59139f738e202e5b), the [midnight replay guide](WHITEPAPER.md#checking-the-midnight-collection) distinguishes the XB-9e verdict, the JB comparison, JC’s two deterministic detection records and the XB-10 output. Timings vary by run.

For [`d80a725`](https://github.com/ChapmIndustries/simulation-theory/tree/d80a725f70b677b88fd145154842c205e461af36), the [4 AM guide](WHITEPAPER.md#checking-the-4-am-collection) identifies the XB-9f checkpoint, KC’s earlier comparison code and KD’s combined digest. It also distinguishes two integrated files from the versions used for measurement.

#### Replaying the 8 AM collection

Use [`142ec5e`](https://github.com/ChapmIndustries/simulation-theory/tree/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b) and the [commands and plan hashes](WHITEPAPER.md#checking-the-8-am-collection). Keep the original XB-11 measuring code. Compare LB by job name. Check LC detection separately from the machine-dependent cost run. For LD, save and hash the power forecast before measuring either source.

[Claude’s verification](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L3-L19) matched all 37 delivered file hashes and passed 112 tests. LA exited 1 with the same 84 output lines. LB matched all seven digests and the separate guard disagreement after stale bytecode was cleared. LC matched every detection field except timing. Claude did not repeat the cost sweep. LD reproduced all four file hashes and missed no checks.

#### Replaying the noon collection

Use [`852717b`](https://github.com/ChapmIndustries/simulation-theory/tree/852717b4d4b0bf05739ad3aeabf5baddc81f8b31) and the [four plans, commands and comparison rules](WHITEPAPER.md#checking-the-noon-collection). [Claude](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md?plain=1#L8-L13) reproduced MA’s decisions with differences in the last digits, all ten MB terminal hashes and all six MD transcript hashes. For MC, Claude repeated the fixed-fraction owner counts. The missing-pair and cost tables come from the [original run](../runs/2026-12-28_data_availability.md). The rerun leaves every verdict in place.

#### Replaying the afternoon collection

Use the [four plan hashes, reference hash and reproduction steps](WHITEPAPER.md#checking-the-december-28-afternoon-results) at [35308bc](https://github.com/ChapmIndustries/simulation-theory/tree/35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a). For hydrogen use the [PR 129 instructions](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md#reproduce) at [2864ae4](https://github.com/ChapmIndustries/simulation-theory/tree/2864ae48a46026c9decdc298adcf6996fdba89e1). Keep their results separate.

#### Replaying the evening collection

At [3ebfda1](https://github.com/ChapmIndustries/simulation-theory/tree/3ebfda1ffbbb368444404d12f92e9cf671355626) follow the [plan hashes and reproduction notes](WHITEPAPER.md#checking-the-december-28-evening-results). In particular, keep [the original width comparison](../runs/2026-12-28_reactive_md_cleanroom.md#reproduction-and-complete-difference-record) separate from its diagnostic. A passing regression suite can reproduce a failed prediction.

#### Replaying PA through PD

Use [5c8f0ea](https://github.com/ChapmIndustries/simulation-theory/tree/5c8f0ea85220430b4f74cada02fbdcf71232685d) and [the digests and run instructions](WHITEPAPER.md#checking-the-pa-to-pd-results). Keep PA’s repeat apart from the original OB test. For PB compare like durations and the same definition of energy. For PC check the design and the numerical forecast before replay. For PD distinguish the driven endpoint from the wave after release. The [UB note](reviews/REVIEW_OA-OD_UB_Grok_2026-12-28.md) verifies two test repairs. [Claude’s replays](reviews/VERIFY_PA-PD_Claude_2026-12-29.md) cover RM-3, RM-H₂O and XB-15 plus the guard tests.

#### Replaying QA through QD

Start with [d17d673](https://github.com/ChapmIndustries/simulation-theory/tree/d17d6736d990cbc0e51366a867e35a068f46c80a) and [the five file hashes](WHITEPAPER.md#checking-the-qa-to-qd-results). Compare the exact roots and sums for RM-4, both bath keys for RM-5 and all grids for RM-6. Use a scratch copy for generated files. The [XB-16 scorer](../runs/2026-12-29_xb16_momentum_ledger.md#reproduction-and-audit-limits) returns 1 on the missed prediction. Inspect each group separately.

#### Replaying the two December 29 follow-ups

Use the [collected sources](https://github.com/ChapmIndustries/simulation-theory/tree/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db) and [hash table](WHITEPAPER.md#checking-the-december-29-follow-ups). The earlier [verification](reviews/VERIFY_RA-RD_Claude_2026-12-29.md) covers RA, RB and RD. Compare both water inventories in RM-7. For RM-8 distinguish the physical state from the schedule and receipt. For XB-17 compare signed vectors, including the rows that differ from the original pulse. In [RM-9](../runs/2026-12-29_rm9.md#records-checks-and-reproduction) preserve the two starts, the common bath key and the continuation of A. Compare the fitted wells and the changes in counts separately in [RM-10](../runs/2026-12-29_reactive_md_rm10.md). [SC](../runs/2026-12-29_sc_clean_room.md) lists six original output hashes. The [QuantumH2 reproduction](../runs/2026-12-29_quantum_h2.md#reproduction) uses offline calculations only.

For the [next collection](WHITEPAPER.md#checking-the-chemistry-follow-ups), compare each RM-12 key separately, distinguish the earlier RM-9 contacts from the new runs and use the two-qubit offline option for TC. [TD’s replay guide](../runs/2026-12-29_td.md#reproduction) gives the comparison lengths.

For [VA–VD](WHITEPAPER.md#checking-the-chemistry-follow-ups), verify the plan hashes, then check the [RM-11 replay](#rm-11-source) before comparing the two RM-13 laws. For [RM-14](../runs/2026-12-29_rm14.md#7-verification-and-reading-the-files), compare the first 8,192 fine steps of every run. Check the [HeH⁺ forecast](../runs/2026-12-29_quantum_heh.md#forecast-and-device-decision) offline. The [VD plan](../runs/2026-12-29_vd_REGISTRATION.md) lists the changes to test.

For [WA](../runs/2026-12-29_rm15.md#reproduction-and-audit-trail), compare all 46,470 primary rows by force law, encounter type, temperature and launch index. Score the 25,980 additional rows separately. For [WC](../runs/2026-12-29_quantum_heh_wc.md#reproduction), replay the ordered measurements, counts and scores from the packaged noise model offline. [Claude’s collection check](reviews/VERIFY_WA-WE_Claude_2026-12-30.md) reports the WA reruns and WC software tests separately.

### Recording changes and checking independent work

#### Shared code for XB-4 and XB-5

[DE](../runs/2026-12-26_xb4_helper_move_REGISTRATION.md) moved the wave launch, reference and timing routines into [walk_plasma_xb4.py](../src/simtheory/walk_plasma_xb4.py). XB-4 and the spectral check now call the same code. [EB](../runs/2026-12-27_xb5_helper_move_REGISTRATION.md) moved XB-5 preparation, schedules, arithmetic and fitting into [walk_light_xb5.py](../src/simtheory/walk_light_xb5.py). The comparison and lesson generator use that module too.

Check the runner **and** the shared module using the [BB](../runs/2026-12-26_bb_pin_addendum.md) and [CB](../runs/2026-12-27_cb_pin_addendum.md) source addenda. BB’s printed source list changed. The comparison results agree. CB prints its historical list and checks both current files separately. Neither move changes the failed BC sign test or creates new physical evidence.

#### Shared code for XB-6 and EA

**[GB PASS](../runs/2026-12-27_xb6_helper_move_REGISTRATION.md).** XB-6 and EA now import [the same routines](../src/simtheory/walk_light_xb6.py). The [integration check](https://github.com/ChapmIndustries/simulation-theory/commit/1345dedb2ae11b5f4c531da20860ebdbfa7c5613) matched the original output byte for byte for XB-6, EA and both mutation suites. The checks still caught all 34 deliberate changes to XB-6 and all 21 to EA.

**Why the EA hashes differed.** GB reproduced TH’s Python 3.10 result with NumPy 2.2.6 on Python 3.10 and 3.12. On Python 3.12, switching to NumPy 2.3.5 restored the archived hash. Rounding in a matrix product affected eight control lines, including a printed negative zero. [The field hashes and growth decisions](WHITEPAPER.md#why-did-the-ea-hash-change) agreed.

#### Shared code for XB-9 and XB-9b

[IA](../runs/2026-12-27_ia_xb9b_weab2_REGISTRATION.md) moved the [original calculation](../src/simtheory/walk_radiate9.py), [energy comparison](../src/simtheory/walk_radiate9b.py), [replay](../src/simtheory/walk_radiate9b_replay.py), [controls](../src/simtheory/walk_radiate9b_controls.py) and [audit](../src/simtheory/walk_radiate9b_audit.py) into the package. The same command names remain available. [Regression tests](../tests/test_walk_radiate9b.py) check the imports, saved data and control output. These are software checks against known results. XB-9 remains FAIL and XB-9b remains PASS for the sign comparison.

#### Running with less memory

**[HA engineering PASS](../runs/2026-12-27_lowmem_landau7_move.md).** Run one command at a time with `ST_WORKERS=1`. The [five supported programs](EXPERIMENT_WORKERS.md) keep the work in the calling process. All cases and checks still run in their original reporting order. The largest single case must fit in memory. Leave the variable unset for the original defaults.

For XB-9, sampled peak memory across the process and its children fell from 1,405.98 to 507.71 MiB. That was one shared Linux host with about 9.8 GiB. It does not guarantee success on TJ’s roughly 2 GiB machine. The [shared XB-7 routines](../src/simtheory/walk_landau7.py) also supply XB-9’s packet and angles. All 42 planned outputs matched before and after the move. Five serial checks and two extra two-worker checks matched too.

**One EA comparison is still open.** [TL](reviews/REVIEW_PR122_Grok_TL_2026-12-27.md) reported a 6,847-byte output with hash prefix `677bfcd9` on the pinned software. HA and Claude obtained `5479b3c8`. Obtain TL’s arguments and differing lines before assigning a cause. GB explained TH’s earlier result on different software. [TN’s attempt](reviews/REVIEW_PR123_Grok_TN_2026-12-27.md) with Python 3.10.21 and NumPy 2.2.6 timed out before producing a complete stream. The environment explanation is still a hypothesis.

#### What did the second program reproduce?

[AB](../runs/2026-12-26_rational_phase_walk_cleanroom.md#evidence-and-scope) rebuilt the **uniform v0.1** walk from the rule and the XB-3 plan. It compared 27 complete histories and 270 seeded choices of when to stop. Across 64,783 transitions it found **0 integer or fingerprint differences**. The 65,080 paired states include starts and repeated early steps. There were 27,954 distinct combinations of settings and tick. This checks the calculation, without adding an independent period estimate.

[Two deliberately unreachable inputs](../runs/2026-12-26_rational_phase_walk_cleanroom.md#ambiguity-list) exposed different checks on the accumulated phase and denominator when a connection was disabled. The [proposed errata](contracts/ERRATA_RationalPhaseWalk_v0.1-v0.2.md) describe checks for imported controls. Both contracts remain unchanged.

**[BB PASS](../runs/2026-12-26_walk_waves_cleanroom.md#independence-and-execution-order).** The second **spatial v0.2** program was written from the contract and XB-4 plan before its author opened the production implementation. It compared 12 wave and control histories, 27 compatibility runs, two magnetic and gauge cases and 256 seeded starts. All 3,528 steps agreed. Including the starts gives **3,825 paired states and fingerprints, zero differences**. This compares reachable histories in the test set. The [eight interpretation issues](../runs/2026-12-26_walk_waves_cleanroom.md#ambiguity-list) matter for other inputs.

#### Can a sample certify the walk?

**No.** [AC-1](../runs/2026-12-26_rphase_ledger.md) replayed 1,000 steps of XB-3 at 1/64. A second calculation matched 1,001 state fingerprints including the start and the fingerprints of all 16,000 published cell entries. The chain stores one compact state fingerprint per step. An expanded grid makes additional claims about the 16 cells.

Imagine one wrong cell in one published grid. First draw 16 of the 1,000 steps. At each, draw four of the 16 cells. For uniform draws after the publisher has fixed the claims, with the choices still unpredictable, the chance of catching that error is **(16/1,000) × (4/16) = 1/250**. A wrong compact transition is caught whenever its step is drawn, with chance **16/1,000**. The [three measured trials](../runs/2026-12-26_rphase_ledger.md#registered-trials) used shorter, eight-step histories and different odds.

For acceptance, [replay every step](../runs/2026-12-26_rphase_ledger.md#reproduce) from a trusted start using `--verify --rphase` and compare the length and final block fingerprint with the expected values. [Check the published cells separately](../runs/2026-12-26_rphase_ledger.md#why-a-cell-has-a-second-commitment). With earlier states already available, [sampling saved processor time but needed more bytes](../runs/2026-12-26_rphase_ledger.md#bytes-and-work).

**What if both sides number cells incorrectly?** [Grok SW](../handoff/reviews/REVIEW_SW_PR115_Grok_2026-12-26.md) added one to the cell index before recording it. The previous tests missed the error because the independent comparison ran outside pytest. The [new test](../tests/test_rphase_audit.py#L235-L253) compares production rows to the [published bytes](../runs/2026-12-26_rphase_ledger/rows.hex) and checks a known height and index against a separately packed record. The deliberate error now fails that test. The record layout stays the same.

#### What did the sparse timing tests measure?

For both sparse speed tests, the new median had to fall. Sort the 12 paired differences in total time (new minus scan). The **paired median interval** runs from the third to the tenth smallest difference, counting from one. Its upper endpoint had to be below zero. Every state, change list and root had to match, and hiding a change had to break the root in both worlds.

Compare [the timings](ROADMAP_EVIDENCE.md#root-comparisons) on a common basis. INDEX took 166.8 versus 160.4 ms and MARK took 152.3 versus 151.3 ms per 16 ticks. The intervals were +4.5 to +6.9 ms and +1.6 to +11.2 ms. INDEX’s 3.6% is the shortfall of the median of paired scan/index ratios from one. MARK’s 0.7% is the increase from dividing separate time medians. Both lost time.

### Speed and trust

Stack flat grids like pages to make a cube. Causes can now spread through layers too. Does checking one cell lose its advantage sooner? Compare GPU and CUBE using the same [timing rule](#timing). For either task, check the answers against the full grid before interpreting a speed difference.

### Two computers

**[ID loopback PASS](../runs/2026-12-27_replica_runner.md).** Two processes on one computer built the same start separately. For the radiating walk and the electromagnetic drift rule, each checked 32 steps on grids of side 16, 32 and 64. The receiver recalculated every step and compared it with the state reconstructed from the message. All **192 of 192** agreed.

At side 16 each rule faced a damaged update and an out-of-order block in separate sessions. All four times the receiver kept the block-1 root, rejected the proposal and then accepted blocks 2 and 3 in order. A fresh process replayed all ten records. [Claude reproduced](https://github.com/ChapmIndustries/simulation-theory/blob/7ea25eb3ddbe2b55e381cae0cd65df75cce0b394/handoff/briefs/BRIEF_JE_Docs_ChatGPT_2026-12-27f.md) all ten [whole-file hashes](../runs/2026-12-27_replica_runner.md#transcript-identities).

The earlier [TCP control](../runs/2026-12-25_pos_tcp_DESIGN.md#loopback-observation-and-limits) sampled gas regions. ID repeated the full calculation with shared code. Both tests used one host. The [two-machine trial](#network), settlement and the cost of remote spot checks remain open.

REPLAY and SETTLE must pass before NET. In the proposed trial two physical machines exchange signed messages using the replacement settlement code. Assign work in proportion to deposits and charge 3,200 credits per missed fingerprint deadline. Catch every mandatory fault. A random audit can miss a bad cell, so [its tests](#network) score counts across many trials.

For 1, 376 and 4,357 wrong cells per 40,000, count catches separately. Check the duplicate count too. With 10% independent duplication and no cooperation between cheats, the proposed 44-tick gate requires at least 59,400 catches in exactly 60,000 repeated single-cell trials (99%).

Each checked gas cell needs six neighbours. Checking 64 costs 384 tie-bit calculations. A worker covers a 200 × 200 patch plus 802 distinct bordering cells, giving 40,802 calculations. An independent duplicate reads that border too. Report the [charge and the actual work](#network) separately, along with elapsed time and traffic. See the [local measurements](../runs/2026-12-13_pos_audit_region.md).

#### JC. What does a spot check buy?

**[Detection PASS, registered cost FAIL](../runs/2026-12-27_em_spot.md), local freeze.** On one computer a second process chose cells after the first had committed to its answer. It recomputed those cells from their neighbours. In 6,000 deliberately wrong proposals, the 12 counts of errors caught all fell within their individual 99% prediction bands. On a 64 × 64 grid, checking 16 cells caught just **2 of 500** attempts with one wrong cell. With one cell in 16 wrong, it caught **310 of 500**.

The verifier beat full replay in **30 of 32** comparisons. The plan required all 32. On a 32 × 32 grid, checking 13 and 14 cells took 16.934 and 30.539 ms per step against 16.162 ms for full replay. A [later comparison without sockets](../runs/2026-12-27_em_spot.md#separate-matched-timing-control) passed its own CPU test. It cannot change the first result.

[JC01](WHITEPAPER.md#what-can-a-sample-of-field-cells-tell-us) checks one electromagnetic step given a correct previous state. Its separate tree of fingerprints leaves unsampled outputs unchecked. Full replay remains the standard for acceptance. [KC](#kc-when-was-sampling-ten-times-as-fast) extended the range. Neither experiment replaces the planned [two-machine gas trial](#network).

#### KC. When was sampling ten times as fast?

**[Registered FAIL](../runs/2026-12-28_spot_crossover.md), local freeze.** The forecast covered four grid sizes and four sample sizes. It required every median ratio of sampled to full elapsed time to lie between half and twice its forecast. **11 of 16** did. All four ratios on side 64 and the four-draw ratio on side 128 were below half. The other gates passed.

| Side in cells | Gain over full replay at 16 draws | Chance to catch one fixed wrong cell |
| ---: | ---: | ---: |
| 32 | 9.18× | 1.5625% |
| 64 | 81.54× | 0.390625% |
| 128 | 133.86× | 0.09765625% |
| 256 | 271.85× | 0.0244140625% |

**64** was the first tested side to reach tenfold speed at 16 draws. Each gain inverts the median of 32 paired time ratios on one host. The probability in the last column is 16 divided by the number of cells. A missed error can propagate. Repeating JC’s detection records added no fresh observations.

These are verifier times excluding setup, sockets, producer work and diagnostics. The producer still does work proportional to grid area. On side 256 the 16-draw proposal and proof averaged **35,769 forward bytes**, against about **12,785** for full replay. No equivalent gain in throughput or remote performance follows.

A sample checks only opened outputs given a valid parent. It cannot establish global conservation, availability, protection against retries, consensus or equivalence to the flat ledger digest. [LC](#lc-what-keeps-a-bad-step-out) tested a challenge window with full replay at the end.

#### LC. What keeps a bad step out?

**[Sampled challenge PASS](../runs/2026-12-28_sampled_challenge.md), local freeze.** A successful sample can put a proposal in a queue. A checker with a full copy can prove that a cell is wrong. A [valid challenge](contracts/CONTRACT_SampledChallenge_v0.1.md) drops that proposal and every pending step built on it. When the window closes, only a match to the locally recomputed step can enter the official history.

On a [256 × 256 grid](../runs/2026-12-28_sampled_challenge.md#a-escaping-challenge-and-reaching-finality), a sample of 16 cells missed a lone error in all 512 trials. A reliable checker caught every one on the third tick. Without a checker, full replay rejected every one. Across [12,288 paired outcomes](../runs/2026-12-28_sampled_challenge.md#a-escaping-challenge-and-reaching-finality), **zero invalid steps became canonical**. The test reused six faulty transitions and simulated message delivery.

The [processor-time forecasts](../runs/2026-12-28_sampled_challenge.md#b-cpu-producer-work-and-bandwidth) passed for provisional decisions. At 16 draws a node doing both jobs spent more CPU time than ordinary full verification on each tested grid. [Withheld data](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/docs/contracts/CONTRACT_SampledChallenge_v0.1.md?plain=1#L49-L53) can prevent a challenge. A node unable to reconstruct the state must stop at its last verified step. [Public availability](https://github.com/ChapmIndustries/simulation-theory/blob/df7f80e661592b1eb8e798a5d50daef9bdefaff4/handoff/briefs/BRIEF_MC_DataAvailability_ChatGPT_2026-12-28c.md) remains open.

#### MC. What if the data are missing?

**[DataAvailability v0.1 registered FAIL](../runs/2026-12-28_data_availability.md).** Under the [local plan](../runs/2026-12-28_data_availability_REGISTRATION.md), the checker tested access to the producer’s claim. Verifying a step from the rules can tell us what the next state should be. To show where a producer’s claimed state differs, a watcher also needs access to that claim. In the [optional local protocol](contracts/CONTRACT_DataAvailability_v0.1.md#why-retain-a-copy), a custodian verifies and keeps a complete copy before a step can enter the queue. [Full replay](../runs/2026-12-28_data_availability.md#implementation-and-evidence) still decides whether it can become final.

- **[Wrong values](../runs/2026-12-28_data_availability.md#a-fixed-fraction-owner-detection).** With 16 draws on a 1,024 × 1,024 grid, a single bad cell has a 1 in 65,536 chance of being drawn. With 1/256 of the cells wrong, the forecast was 6.07%. The check caught 135 of 2,048 cases. All 15 count limits passed.
- **[Missing data](../runs/2026-12-28_data_availability.md#b-missing-logical-chunks).** Hide both copies of 1/64 of the chunks on that grid. Eight draws missed the loss 1,810 times out of 2,048. All six count tests passed. A complete fetch caught every fixed loss pattern.
- **[Cost](../runs/2026-12-28_data_availability.md#registered-process-cpu-in-ms).** Eight of nine CPU checks passed. At side 1,024 the producer missed the publication limit by **9.46%**. A [full copy](../runs/2026-12-28_data_availability.md#exact-extra-bytes-per-block) required **40 MiB** of bulk traffic and **5.499 seconds** of median verifier CPU before replay.

#### NC-A. Can the producer make the same copies faster?

**[Paired timing PASS](../runs/2026-12-28_publication.md#whole-calls-and-gates).** Direct construction packs each row once and still stores two full copies. At side 1,024 it [avoided 125,829,152 bytes of intermediate writes](../runs/2026-12-28_publication.md#where-the-time-went). The median direct/old CPU ratio across nine pairs was 0.79949 against 0.95 allowed. Six pairs improved. The [payload, tree and 120-byte offer matched](../runs/2026-12-28_publication.md#correctness-and-reproduction). The [MC timing FAIL](../runs/2026-12-28_data_availability.md#registered-process-cpu-in-ms) stands.

#### NC-B. Who checks a proposed step?

**[Local incentive model PASS](../runs/2026-12-28_watcher_incentives.md).** With an attack chance of 1/16 before sampling, both watchers expected to gain from checking. At [1/4,096](../runs/2026-12-28_watcher_incentives.md#why-the-seats-entered) even a watcher without a rival would lose on average. This rare-attack case is a calculation. The trial simulated the first case.

[Of 294,912 simulated attacks](../runs/2026-12-28_watcher_incentives.md#outcomes-on-attacked-proposals), the sample caught 91,500. Watchers caught 203,234 more. The last 178 reached modelled replay. The 99.9% floor applied to predicted probabilities. Two observed rates fell below it while all 36 count checks passed. [Actual proof and replay tests](../runs/2026-12-28_watcher_incentives.md#what-was-actually-verified) covered side 64 separately. A shared outage could silence both watchers. Require the verified copy and full replay before acceptance. [The coded square](../runs/2026-12-28_availability_square.md) tested local recovery. Public access and agreement between machines remain open.

#### OD. Can a square protect the record?

**[DataAvailability v0.3 local PASS](../runs/2026-12-28_availability_square.md).** The two-dimensional code adds recovery information along both rows and columns. This makes the smallest unrecoverable loss occupy more of the data. [For a grid of side 1,024](../runs/2026-12-28_availability_square.md#equal-sample-counts), eight draws detected the square’s missing rectangle in 3,674 of 4,096 trials. With both copies of one chunk hidden in the older scheme, the same number of draws detected the loss in 3 of 4,096 trials. Each scheme faced its own minimum loss. Neither the number of bytes requested nor the amount hidden was held fixed.

[At that size](../runs/2026-12-28_availability_square.md#process-cpu-and-proof-size), the optional square added 35.765 seconds of median publication CPU and 240 MiB of coded payload for 40 MiB of input. The [reconstruction checks](../runs/2026-12-28_availability_square.md#reconstruction-and-controls) recovered the exact snapshot when one corner of the missing rectangle returned. A wrong step could still pass the data check. Keep a verified local copy and replay the step. Remote service remains untested and [MC’s original cost failure](../runs/2026-12-28_data_availability.md) stands.

### One hardware block

BLOCK needs its own registration and Chris’s typed approval. The first attempt must return 4,096 measurements. An independent operator using separate credentials must obtain the original response. Reproduce the bytes, all 16 counts and the ledger result under the [hardware rules](#hardware).

At least 80% of measurements must preserve **zero net charge** (positive and negative charges balance exactly). Among those, total distribution error and average particle-count error must each be at most 0.20. Wait for a delayed draw using saved evidence. A permanent gap or conflict quarantines the registration. The [Schwinger jobs](#two-different-hardware-decisions) confer no approval for BLOCK.

## What failed, in one place

- **Gas memory.** We asked how long a push leaves a trace in the gas. The box-size prediction missed. A [difference between collision-choice methods](../runs/2026-12-12_fhp_tie_source.md) disappeared on repetition. Fresh data left Q2 undecided.
- **Recording changes.** To save time, we tried updating only the parts of the fingerprint tree that changed. Rebuilding was faster on a dense grid. Neither method for finding changes beat scanning on the sparse grid.
- **Paying for independent work.** A worker copied two others and escaped detection. Five payment bugs forced us to withdraw the code. Later tests still missed two planted faults. The replacement remains isolated.
- **Fields and replay.** The [2D vacuum pulse](../runs/2026-12-25_lattice_em_first.md) drifted most at low amplitude. The v0.1 capacitor stopped short of reversal. We can reconstruct the work as heat. The [plasma result](../runs/2026-12-25_lattice_em_plasma.md) bounds drift for two releases only. [TA](#fields-and-the-quantum-walk) found two arithmetic errors invisible to charge checks and a disagreement over the last legal tick. The full-step checks now agree.
- **Local EM checks.** A one-cell border missed an influence two cells away under drift and undriven v0.2 plasma. The [renderer](../runs/2026-12-25_em_cone.md) allows two. A [tile check](../runs/2026-12-25_em_ledger.md#what-a-region-check-proves) missed the altered magnetic field whenever it sampled a different tile.
- **Coupled timing.** The [dense walk](../runs/2026-12-25_coupled_cone.md) ran faster locally even on the smallest grid, against the prediction. The subsequent sparse runs changed which method won more than once.
- **Interference on hardware.** IBM Kingston missed the interference limit at tick 2 for reasons still unknown. The software walks and local circuit rehearsal leave that miss unchanged.
- **Simulated gauge walk.** [Fake Torino](../runs/2026-12-26_gauge_walk_hw_REHEARSAL.md#results) missed both flux targets. Its expected failure counts as a science FAIL in the local simulation. It says nothing about a live job.
- **Walk charge.** [XB-1 failed its locally registered plasma test](#xb-1-why-did-the-plasma-test-fail). The initial field stayed constant in the displacement test. The four-tick current pattern survived both controls and had the same frequency at all three densities. [XB-2](../runs/2026-12-26_walk_plasma2.md#what-the-checks-found) missed a predicted count. Its later supplement passed. The [proof](../runs/2026-12-26_walk_plasma2.md#what-is-ruled-out) rules out the smooth limit in CoupledBlock v0.2 and v0.3. [XB-3 passed under a different rule](../runs/2026-12-26_walk_plasma3.md). Its three tested densities leave the limiting law open. The [standing-wave pass](../runs/2026-12-26_walk_plasma4.md) is specific to the tested patterns.
- **[BC sign reversal FAIL](#which-part-of-the-wave-reverses).** Six nonuniform pairs missed the same-edge test. Three failed on field and velocity and three on velocity alone. The timing, projection and mirror comparisons passed. [CE-1](../runs/2026-12-26_sign_symmetry.md) shows why same-link reversal was too strong. The failure stands.
- **[XB-7 FAIL](#xb-7-can-the-walker-turn-back).** The original pairing failed flatness and orbit closure. All seven ordinary-integer coefficient tests failed. The turning result and corrected coefficient test answer separate questions.
- **[XB-8b registered FAIL](#xb-8b-how-fast-does-the-drift-error-fall).** The fixed-box exponent was too high. Eight matched rows failed a bound.
- **[XB-9 FAIL](#xb-9-who-pays-for-the-wave).** Outward flow and local feedback were visible. Both orbits missed their limits, both radiation checks with feedback failed and both energy changes had the wrong sign for damping. The signed measure cannot decide mechanical damping. [XB-9b](#xb-9b-can-the-same-wave-accompany-opposite-changes-in-k) passed a different prediction.
- **[XB-9c registered FAIL](#xb-9c-what-crossed-the-two-squares).** The total flow difference passed. The separate work limit failed for all three charges. The [ledger check](#hd-can-we-replay-the-turning-packet) concerns replay of XB-9 with feedback.
- **[XB-9d INVALID](#xb-9d-what-happened-after-the-current-stopped).** The control retained too much energy in the chosen band and later violated the zero-field boundary rule. The single attempt is closed.
- **[XB-9e registered FAIL](#xb-9e-why-did-more-energy-leave).** Energy already between the squares supplied the 6.426% excess. Two flow comparisons, the outer trend and three waveform readings missed at each charge.
- **[XB-11 registered FAIL](../runs/2026-12-28_walker_magnetized_plasma.md).** Both short echoes missed. The [diagnostic solver change](../runs/2026-12-28_walker_magnetized_plasma.md#post-hoc-numerical-investigation--outside-the-score) used the same observations. The original score stands.
- **[XB-12 damping FAIL and dipole prediction FAIL](../runs/2026-12-28_walk_reaction.md).** Neither unsupported walk could start. The [two-step obstruction](../runs/2026-12-28_walk_reaction.md#first-hop-and-recurrence-results) passed separately. A different source exceeded the predicted loss rate by 44.31% at the weaker setting.
- **[RM-1 FAIL](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L30-L51).** Energy span, predicted molecule count and the amended larger-cluster limit all missed. [RM-1b FAIL](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L53-L65) on the dilution trend, final deficit and one temperature.
- **[RM-2 FAIL](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions).** The hot hydrogen energy span and shift both exceeded their limits. [Shell attraction](../runs/2026-12-28_reactive_md_rm2.md#signed-energy-budget) explains most of the dense count gap in a separate equilibrium comparison.
- **[Independent chemistry FAIL](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results).** Using printed widths produced different momenta and histories even when counts agreed. The derived-width diagnostic preserves the original verdict.
- **[RM-H₂O FAIL](../runs/2026-12-28_rm_h2o.md#frozen-verdict).** The kernel, final winner, conservation checks and energy limits passed. Three late averages missed their bands. Oxygen molecules averaged 24.243 against an upper bound of 21.026.
- **[RM-5 FAIL](../runs/2026-12-29_rm5.md#registered-decisions).** The two late means were 17.187 and 19.838 waters against 127.981 ± 4. Neither mean nor endpoint exceeded 64. Exact energy and momentum accounts and the temperature test passed.
- **[RM-7 FAIL](../runs/2026-12-29_rm7.md#decisions).** Both keys passed the temperature and H₂ plateau checks. Both failed the composition and majority checks.
- **[RM-9 FAIL](../runs/2026-12-29_rm9.md#decisions).** The final gap was 32 waters against eight allowed. R also missed the stricter endpoint requirement of more than 65 waters.
- **[RM-10 FAIL](../runs/2026-12-29_reactive_md_rm10.md).** Calibration and box admission passed. The ignited late means changed by zero waters and +1.125 HO₂. The later discovery of extra wells leaves their role in the trajectories unresolved.
- **[RM-11 FAIL](#did-changing-the-bonds-help)**. The late means missed both limits despite the improved isolated fits.
- **[RM-12 FAIL](../runs/2026-12-29_rm12.md#rm-12-decision).** The forecast correctly anticipated a gap. The test required actual agreement within eight waters. All three pairs missed both limits.
- **[RM-13 FAIL](#did-the-matched-barrier-make-water).** All seven path heights passed. Two of three predictions for the gas failed.
- **[RM-14 FAIL](#did-the-fragments-get-away).** Frequent velocity resets extended the time together but missed the predicted count and ordering.
- **[RM-15 precision shortfall](../runs/2026-12-29_rm15.md#precision).** The point comparison passed. Fifteen of 21 intervals missed the precision target. H + O₂ → OH + O under TRANSFER yielded one event in 3,000 attempts at 1,500 K.
- **[RM-16 FAIL](#which-collisions-reach-the-bond).** Zero scored recrossings on each rule against one to ten required.
- **[RM-17 FAIL](#did-moving-the-peaks-help).** Five point matches against six required. Both geometry checks and the precision minimum passed.
- **[RM-19 FAIL](#which-way-does-the-bond-break).** COUPLED missed the split-to-abstraction ratio. The longer TRANSFER replay was descriptive.
- **[RM-21 FAIL](#did-spin-weighting-help).** The split rate and product ratio missed. The other channels matched the control.
- **[RM-22 occupancy FAIL](#what-if-hydrogen-and-oxygen-share-the-same-temperature).** The short period did not produce the expected excess of buffered HO₂. Escape remains unresolved.
- **[RM-23 FAIL](#how-often-does-nitric-oxide-form).** N + O₂ formed NO at 33.9 times the evaluated rate at 2,500 K. The O + N₂ rate and its activation energy passed.
- **[RM-24 FAIL](#what-brought-both-rates-into-range).** Electronic weights alone left N + O₂ outside the allowed band. RM-24b passed a separate test with entrance barriers.
- **[RM-25 FAIL](#did-more-contacts-make-enough-oh).** More contacts and more splits still left the rate and branching below their thresholds. [RM-29](#did-waiting-longer-produce-more-oh) confirmed the branching shortfall at 20 ps.
- **[RM-26 FAIL](#why-did-zero-and-one-both-fail).** No whole count could pass. [RM-26b FAIL LOW](#how-much-no-stayed-in-the-gas) on a separate seeded sample with enough exposure. Eleven NO remained against 33.36 predicted.
- **[RM-30 FAIL](#why-does-detailed-balance-matter).** Two of four passed. O + NO was too slow in reverse at both temperatures. [RM-26c PASS](#when-did-the-box-match-the-rate) concerns early production only.
- **[RM-31 caveat](#can-one-barrier-work-both-ways).** Law 21 passed the registered test. The N + O₂ slope error was 47% in a separate diagnostic.
- **[RM-32 INCONCLUSIVE](#why-did-the-gas-get-so-hot).** Both law 16 boxes failed the temperature and stability requirements. All four raw comparisons missed.
- **[RM-33 INCONCLUSIVE](#how-can-no-form-without-a-counted-exchange).** No exchange qualified at either temperature. The colder gas also missed the NO stability limit.
- **[RM-34 caveat](#why-carry-an-electronic-label).** The slope now passes. The N + O₂ rate reaches 2.085 times the reference at 3,000 K.
- **[RM-35 limit](#can-two-starts-reach-the-same-no-count).** The hot exchange cell passed. With bath updates during flight, zero of six selected replays kept the original product assignment.
- **[RM-36 FAIL](#where-did-the-extra-carbon-dioxide-come-from).** Three high CO₂ counts and one low water count. All four misses stand after replay.
- **[RM-37 limit](#can-ions-set-the-pace-of-a-wave).** The cold periods passed. In the separate seeded bond example the instantaneous energy account moved by as much as 1.599 eV. The contact example establishes no stable capture.
- **[RM-38 limit](#do-cooler-cells-agree).** The early rates give a larger NO count at 3,500 K than either start produced.
- **[RM-36b FAIL](#did-the-barrier-fix-the-mixture).** The CO₂ improvement leaves three low OH counts and a high NO count.
- **[RM-39 FAIL](#could-the-ions-escape).** Exact replay leaves both drift misses in place.
- **[RM-27f FAIL](#how-fast-does-prepared-hoco-break-apart).** The rates miss even though the product fractions are inconclusive.
- **[RM-36c FAIL](#did-the-rates-predict-the-mixture).** The isolated checks passed but the pooled counts missed under both rules.
- **[RM-38b FAIL](#what-changed-at-2500-k).** The 2,500 K cell missed both forecasts. The separate 3,500 K rate check leaves those misses in place.
- **[RM-27g FAIL](#did-hoco-break-apart-fast-enough).** Two product splits passed. All decay rates and the thermal slope missed.
- **[JF test gap](#what-did-jf-find).** The tests missed a change that halved the per-step energy limit. [KC caught that change](#what-did-jf-find). [KF](#what-did-kf-and-kg-review) reported three other changes on an earlier snapshot.
- **[RM-36d diagnosis](#which-routes-did-the-forecast-miss).** The forecast omitted histories and the count included brief CO₂ groups. RM-36c still failed.
- **[Prepared HOCO](#why-does-the-hoco-reference-matter).** RM-27h passed the ZPE-stripped classical RRKM comparison. The quantum and thermal failures remain.
- **[KE exact reproduction FAIL](#what-did-the-extra-hydrogen-do).** The original wording left three rounding choices unresolved. The extra atom can feel weak attraction even with no extra counted bond.
- **[RM-36e FAIL](#why-did-the-mixture-still-fail).** The revised forecast overpredicted final NO on both law 25 panels.
- **[RM-41 FAIL](#who-can-take-hydrogen-from-methane).** All three methane abstraction rates missed at 1,500 K.
- **[RM-43 FAIL](#how-well-do-the-binding-energies-transfer).** Acetylene was 30.9% low. Hydrazine and methanol failed the identity check.
- **[LF test gaps](#what-did-lf-and-lg-review).** Five of 16 deliberate edits escaped detection.
- **[RM-36f FAIL](#where-did-the-free-nitrogen-go).** N + NO was too fast in isolation. O + NO missed on three events with wide uncertainty.
- **[RM-45 primary FAIL](#why-did-three-runs-stop).** All three original absorbing boxes stopped early. The centred controls have separate scores.
- **[RM-46 FAIL](#can-the-barriers-explain-the-rate-errors).** The prediction for atomic O missed by a factor of 3.48. H remains untested.
- **[MF test gaps](#what-did-mf-and-mg-review).** Two changes escaped detection. MC closed the five earlier LF gaps.
- **[NF · P1](#why-restrict-the-rule-to-static-energies).** Excessive HOCO binding and artificial CO approach barriers rule out reacting mixtures with the affected rule.
- **[RM-47 FAIL](#what-did-fitting-the-methane-barriers-change).** Fitted methane peaks did not establish rates and temperature trends.
- **[RM-36g FAIL](#did-slower-no-loss-restore-the-count).** The first replay and the fresh group finished below 16 NO.
- **[RM-45b isolated pulse FAIL](#how-much-of-the-wave-came-back).** Every width exceeded 5% despite the passing net-flow check.
- **[3D magnetic flux](#which-field-should-a-new-run-use).** v0.1 can create an imbalance. v0.2 preserves any existing imbalance. Check the initial field and the energy drift separately.
- **[RM-50 capture FAIL](#why-did-the-pair-escape-in-three-dimensions).** The primary pair crossed the barrier outward. A slower control cannot replace it.
- **[Law 31 P1](#why-keep-law-31-out-of-mixtures).** False attraction and overbound acids block mixed runs.
- **[RM-51 barrier FAIL](#how-high-is-the-barrier-for-ammonia).** A single error broke both limits. Preserve the missing connections in the record.
- **[RM-52 rate FAIL](#what-removed-the-free-nitrogen).** Three isolated reactions were too slow despite rapid loss of free N in boxes.
- **[Ion self-force](#can-an-ion-push-itself).** The 3D capture pass does not establish the correct sign of the force between ions in different cells.
- **[RM-54 FAIL](#what-did-law-32-fix).** Better ammonia and acid energies left missing saddle connections and an unwanted low-energy arrangement.
- **[RM-55 FAIL](#did-law-33-leave-enough-free-nitrogen).** One complete isolated stream was too slow. Both complete groups produced too little NO. The third group and seven isolated streams remain incomplete.
- **[PF test coverage](#what-did-pf-and-pg-review).** Check launch geometry and the named field, boundary and chemistry cases. The earlier OF cases now have tests.
- **[IF test gap](#what-did-if-and-ig-review).** Removing 3,000 K survived the mixed-rule checks. IE detected [HF’s separate cutoff edit](#what-did-hf-and-hg-review).
- **[RM-27 FAIL HIGH](#how-often-did-carbon-dioxide-form).** Law 18 gave 16.53× the CO₂ rate at 1,500 K. [RM-27b FAIL](#what-did-law-19-fix) under law 19 on one slope and all three HOCO residence checks.
- **[RM-27c FAIL](#what-did-law-20-change).** Law 20 passed all three individual rates. The endpoint slope missed and the cold HOCO median was unresolved.
- **[RM-27d FAIL](#where-did-the-352-hoco-groups-go).** With all 352 HOCO groups resolved, only the 1,000 K median failed.
- **[RM-27e INCONCLUSIVE](#how-long-should-hoco-last).** The directly comparable published targets could not be verified. The two indirect checks disagree.
- **[BE FAIL](#why-did-the-kicks-disagree).** The written arithmetic did not determine all integer kicks uniquely. CB passed after the erratum on the same inputs.
- **[XD FAIL](#can-another-team-start-the-same-collision).** The written rules did not reproduce the draws. YC later supplied matching starts and recovered the outcomes.
- **[QuantumHeH v0.1 offline FAIL](../runs/2026-12-29_quantum_heh.md).** Zero of 512 simulated jobs met the precision test. Hardware remains on hold.
- **[QuantumHeH v0.2 offline FAIL](../runs/2026-12-29_quantum_heh_wc.md).** The revised measurement still missed the precision limit at both distances in all 512 jobs. No hardware trial.
- **[SC input disagreement](reviews/ERRATA_SC_HeatBath2_ReactiveMD06_2026-12-29.md).** Some entry points accepted an empty gas while the independent implementation rejected it. The six nonempty comparisons passed.
- **[XB-14 FAIL](../runs/2026-12-28_near_far.md).** At the smaller charge the walker paid the field but never changed its turn. The [echo test repair](../runs/2026-12-28_near_far.md#independent-checks-and-limitations) addresses a separate review finding.
- **[XB-16 group 2 FAIL](../runs/2026-12-29_xb16_momentum_ledger.md#first-crossing-and-a-missed-prediction)** under the strict reading. Timing and magnitude passed. Sixteen of 24 exact first impulses differed from the reference. All momentum balances closed.
- **[DataAvailability v0.1 registered FAIL](../runs/2026-12-28_data_availability.md#registered-process-cpu-in-ms).** Publication at side 1,024 took 711.5108 ms median CPU against a ceiling of 650 ms. The 21 detection rows passed.
- **[JC registered cost FAIL](#jc-what-does-a-spot-check-buy).** Two of 32 sampled verifier times exceeded full replay. Detection passed its separate test.
- **[KC registered FAIL](#kc-when-was-sampling-ten-times-as-fast).** Five verifier time ratios fell below half their forecasts. The tenfold threshold at 16 draws passed separately.
- **[KD input disagreements](#kd-could-a-second-program-follow-the-guided-walk).** Four decisions about admissible settings differed before the first update. They were outside the scored comparison.
- **[LB guard disagreement](../runs/2026-12-28_grover_slab_cleanroom.md#contract-erratum-lb-1--where-to-enforce-the-x-guards).** The implementations disagreed about admitting a launch at the edge. This probe was outside the scored trajectories.
- **[IC FAIL](#ic-which-total-goes-in-the-block).** An undefined total led to 4,096 unequal successors. The separate diagnostic explains every difference. The historical roots stand.
- **[Instability estimate](#ea-which-waves-grow).** Counting tiny numerical departures from a neutral wave overstated growth. The corrected count still includes waves that grow. Their predicted growth rate tends to zero at long wavelengths.
- **[Fez evidence](#we-ab-1-can-one-qubit-show-the-switch).** The saved counts pass. They cannot establish the job’s origin, prove the absence of another attempt or certify the approvals.
- **[WE-AB-2 draft NO-GO](#we-ab-2-can-we-keep-track-of-position).** The draft allowed two versions of one readout control. The frozen registration specifies one. The live test awaits its single run.
- **Lesson 11.** The graph and the long-run buttons correctly give different rounded periods at 1/64. At 9/64 the chosen speed sample missed the threshold. [AE-1 remains FAIL](../runs/2026-12-26_explorer_lesson11.md#two-misses-retained) even though both programs agree.
- **Choosing outcomes.** In simulation, a dishonest supplier could steer the next state by forcing outcomes, retrying until it liked a result, backdating a promise or picking a favourable randomness schedule. Fixed schedules blocked the tested steering methods in simulation. Choosing a schedule after seeing the draw can still steer the outcome, and the hardware trial must independently establish when the schedule became public. An early automated search underestimated the possible bias by a factor of ten. A supplier could still hide bad runs and publish only good ones.
- **Schwinger model on hardware.** On [IBM Kingston](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) (2026-12-23), 16 of 17 checks passed. The density error at tick 4 was 0.0401 against 0.0371 allowed. Every field and distance check passed. On [IBM Fez](../runs/2026-12-24_schwinger_v2_ibm_fez.md) (2026-12-24), 16 of 17 checks passed. The tick-6 distance was 0.0963 against 0.0797 allowed. Both verdicts are FAIL and both registrations are closed.
- **Checking hardware evidence.** Two reviews found faults that blocked approval. Checks now reject edited counts. Even if two operators download identical records, they cannot tell whether someone replaced the entire record or hid other jobs. Hardware clearance remains open.

## Changes since v1.9.58

Roadmap v1.9.59 and [white paper v1.0.73](WHITEPAPER.md#changes-in-v1073) recommended [shared-edge rounding](#which-field-should-a-new-run-use) and recorded the [RM-50 escape](#why-did-the-pair-escape-in-three-dimensions), [RM-51 barrier failure](#how-high-is-the-barrier-for-ammonia), [RM-52 nitrogen census](#what-removed-the-free-nitrogen) and [PF and PG reviews](#what-did-pf-and-pg-review).

## Changes since v1.9.57

Roadmap v1.9.58 and [white paper v1.0.72](WHITEPAPER.md#changes-in-v1072) recorded the [first 3D field](#how-will-the-ledger-handle-light-in-three-dimensions), the [planar resistive boundary](#what-changed-at-the-resistive-boundary), the [static CO entry repair](#what-did-the-co-entry-repair-change) and the [law 30 port](#did-slower-no-loss-restore-the-count). The [OF and OG reviews](#what-did-of-and-og-review) identified the need for new barrier tests.

## Changes since v1.9.56

[Roadmap v1.9.57](https://github.com/ChapmIndustries/simulation-theory/blob/5a95801e33124103fb9cb8bb987243056cc7623f/docs/ROADMAP.md) and [white paper v1.0.71](WHITEPAPER.md#changes-in-v1071) restricted [law 28](#why-restrict-the-rule-to-static-energies) to static energies, recorded [RM-47](#what-did-fitting-the-methane-barriers-change), [RM-36g](#did-slower-no-loss-restore-the-count) and [RM-45b](#how-much-of-the-wave-came-back), and proposed the first 3D field test. [This edition](#changes-since-last-version) reports its result.

## Changes since v1.9.55

ND’s [Roadmap v1.9.56](https://github.com/ChapmIndustries/simulation-theory/blob/3870a0bd73f476bd6ca9c1f85c25b81e32265f14/docs/ROADMAP.md) and [white paper v1.0.70](WHITEPAPER.md#changes-in-v1070) recorded [RM-44’s static pass](#can-we-predict-the-energy-of-eight-new-molecules), [RM-36f’s isolated loss failure](#where-did-the-free-nitrogen-go), the [RM-45 completion failure](#why-did-three-runs-stop), the [RM-46 rate explanation failure](#can-the-barriers-explain-the-rate-errors) and the [MF and MG reviews](#what-did-mf-and-mg-review). The [new restriction](#why-restrict-the-rule-to-static-energies) preserves the original panel result.

## Changes since v1.9.54

MD’s [Roadmap v1.9.55](https://github.com/ChapmIndustries/simulation-theory/blob/80168999593e0d7bd382f6ab97765fea651fa8fe/docs/ROADMAP.md) and [white paper v1.0.69](WHITEPAPER.md#changes-in-v1069) recorded [RM-36e FAIL](#why-did-the-mixture-still-fail), [RM-41 FAIL](#who-can-take-hydrogen-from-methane), [RM-42 PASS through tick 720](#when-could-an-echo-return), [RM-43 FAIL](#how-well-do-the-binding-energies-transfer) and the [LF and LG reviews](#what-did-lf-and-lg-review). Those verdicts stand.

## Changes since v1.9.53

LD’s [Roadmap v1.9.54](https://github.com/ChapmIndustries/simulation-theory/blob/b6c2c1d1e981c4331a8be31c08900f1e3fe8b06c/docs/ROADMAP.md) and [white paper v1.0.68](WHITEPAPER.md#changes-in-v1068) traced the mixed-gas counts, compared prepared HOCO rates, reported capture in 32 of 48 head-on launches and retained the failure to reproduce law 27 from the original text. They recorded KF’s three missed edits and KG’s questions about the physics.

## Changes since v1.9.52

KD’s Roadmap v1.9.53 and [white paper v1.0.67](WHITEPAPER.md#changes-in-v1067) recorded capture on two grids, methane and ammonia in enriched gas, the failed mixture and cooler nitric oxide forecasts, the slow breakup of HOCO and JF’s missed test case.

## Changes since v1.9.51

JD’s Roadmap v1.9.52 and [white paper v1.0.66](WHITEPAPER.md#changes-in-v1066) recorded the RM-38 passes, the RM-36b mixture failure, the independent ChemistryEM replay pass, the RM-39 drift failure, the RM-27f decay failure and inconclusive product splits, and the IF and IG reviews. [JA–JE](#finished-results) follow those decisions.

## Changes since v1.9.50

[Roadmap v1.9.51](https://github.com/ChapmIndustries/simulation-theory/blob/0a7734f6d54ee410efebf9ba95252d33e87d07e8/docs/ROADMAP.md) and [white paper v1.0.65](WHITEPAPER.md#changes-in-v1065) recorded the hot-cell RM-35 pass, independent law 22 replay, the failed RM-36 mixture, the two passing RM-37 oscillations and the HF and HG reviews.


## Changes since v1.9.49

[Roadmap v1.9.50](https://github.com/ChapmIndustries/simulation-theory/blob/0f5706e345814574d52908c474a83f7cb6426ad9/docs/ROADMAP.md) and [white paper v1.0.64](WHITEPAPER.md#changes-in-v1064) recorded RM-33’s inconclusive equilibrium result and unrun extension, RM-34’s isolated rate and reversal pass, GC’s independent law 21 replay, RM-27e’s unresolved literature comparison and the GF and GG reviews.


## Changes since v1.9.48

[Roadmap v1.9.49](https://github.com/ChapmIndustries/simulation-theory/blob/ee0b5fa95f5b8e8b7d1e8f92cdcea9592817777c/docs/ROADMAP.md) and [white paper v1.0.63](WHITEPAPER.md#changes-in-v1063) recorded the RM-31 balance pass and slope warning, the RM-32 heating control, the failed RM-27d median, FC’s branching and software checks and the FF and FG reviews.

## Changes since v1.9.47

[Roadmap v1.9.48](https://github.com/ChapmIndustries/simulation-theory/blob/0ab0d45339e46bd02bf667bee81b1cb6ed9f0f5c/docs/ROADMAP.md) and [white paper v1.0.62](WHITEPAPER.md#changes-in-v1062) recorded the early RM-26c pass, the RM-30 reverse failure, the RM-27c slope and lifetime misses, the consolidated law 15 reference and the EF and EG reviews.

## Changes since v1.9.46

[Roadmap v1.9.47](https://github.com/ChapmIndustries/simulation-theory/blob/5d05fd0e60a4b13bc29466ef2ddae3d65ec04fec/docs/ROADMAP.md) and [white paper v1.0.61](WHITEPAPER.md#changes-in-v1061) recorded the RM-28 forward pass, RM-26b gas shortfall, RM-27b slope and residence failures, RM-29 branching limit and DF and DG reviews.

## Changes since v1.9.45

[Roadmap v1.9.46](https://github.com/ChapmIndustries/simulation-theory/blob/3a3a03ff401ea96b0a589a39f0175fd1cf5bcf87/docs/ROADMAP.md) and [white paper v1.0.60](WHITEPAPER.md#changes-in-v1060) recorded the unresolved RM-26 gas rate, the RM-27 carbon excess, CB’s corrected replay, CE’s hardware hold and the CF and CG reviews.

## Changes since v1.9.44

[Roadmap v1.9.45](https://github.com/ChapmIndustries/simulation-theory/blob/8ca7460f88b832d4475a3c7854bc6b3858e4d163/docs/ROADMAP.md) and [white paper v1.0.59](WHITEPAPER.md#changes-in-v1059) recorded the RM-24 failure, RM-24b pass and RM-25 failure, BE’s blind replay failure, BC’s offline screen and the UX and UY reviews. The air box, law 15 replay and carbon study were plans in that edition.

## Changes since v1.9.43

[Roadmap v1.9.44](https://github.com/ChapmIndustries/simulation-theory/blob/f429d0f95e4fa380fa213f0b8a350442af391db9/docs/ROADMAP.md) and [white paper v1.0.58](WHITEPAPER.md#changes-in-v1058) recorded the RM-23 failure, the independent AA and AC checks and the UV and UW reviews. Electronic weighting, singlet capture and the read-only preflight were planned in that edition.

## Changes since v1.9.42

[Roadmap v1.9.43](https://github.com/ChapmIndustries/simulation-theory/blob/2d8db97c21977fe142944b277604b79fa93eea67/docs/ROADMAP.md) and [white paper v1.0.57](WHITEPAPER.md#changes-in-v1057) reported the RM-20 point pass, RM-21 failure, mixed RM-22 results, WE-AB-4 offline pass and Grok UT review. Nitrogen exchange and the independent checks of the walk and forces were still planned in that edition.

## Changes since v1.9.41

[Roadmap v1.9.42](https://github.com/ChapmIndustries/simulation-theory/blob/d04067ec5874ba95161eaaa8f4c809d154cbdb26/docs/ROADMAP.md) and [white paper v1.0.56](WHITEPAPER.md#changes-in-v1056) reported the RM-19 branching failure and longer TRANSFER replay, the original YB handoff, YC’s matched starts and offline phase test, YD’s tests and the UR and US reviews.

## Changes since v1.9.40

[Roadmap v1.9.41](https://github.com/ChapmIndustries/simulation-theory/blob/57b241126e53f1f7e0f75f55c16b1c4213eb9d1b/docs/ROADMAP.md) and [white paper v1.0.55](WHITEPAPER.md#changes-in-v1055) recorded the RM-16 and RM-17 failures, the RM-18 bath result, the missing XD launch information and the offline WE-AB-3 pass. They also recorded the UP and UQ reviews and YD’s new tests.

## Changes since v1.9.39

[Roadmap v1.9.40](https://github.com/ChapmIndustries/simulation-theory/blob/4fb88418eb35f95c3ad24e1b964102db3a013d3e/docs/ROADMAP.md) and [white paper v1.0.54](WHITEPAPER.md#changes-in-v1054) recorded the first isolated rate comparison, the helium hydride precision failure and the UN and UO reviews. The encounter report was still pending at that cutoff.

## Changes since v1.9.38

[Roadmap v1.9.39](https://github.com/ChapmIndustries/simulation-theory/blob/0cdfbb2adf578732ce10f5bca0122b088dcb7d5a/docs/ROADMAP.md) and [white paper v1.0.53](WHITEPAPER.md#changes-in-v1053) added the RM-11 replay, the failed RM-13 and RM-14 gas predictions, the first helium hydride test, VD and reviews UL and UM. They proposed the [collision comparison](#how-often-do-collisions-make-water) reported here.

## Changes since v1.9.37

[Roadmap v1.9.38](https://github.com/ChapmIndustries/simulation-theory/blob/aa725ef34d509fe607f9554555cfdb56356916d7/docs/ROADMAP.md) and [white paper v1.0.52](WHITEPAPER.md#changes-in-v1052) covered RM-11, RM-12, the RM-9 contact replay, QuantumH2 v0.2, TD and reviews UJ and UK. [The next edition](#changes-since-v1938) followed the hydrogen atoms through the new comparison.

## Changes since v1.9.35

[Roadmap v1.9.37](https://github.com/ChapmIndustries/simulation-theory/blob/f3c79cc3bb82a885d0c19ab7f689236678cfc7e2/docs/ROADMAP.md) and [white paper v1.0.51](WHITEPAPER.md#changes-in-v1051) covered RM-7 through RM-10, independent replay, QuantumH2 v0.1, XB-17 and reviews UF–UI. The [current changes](#changes-since-last-version) follow those results.

## Changes since v1.9.34

[Roadmap v1.9.35](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/docs/ROADMAP.md) and [white paper v1.0.49](WHITEPAPER.md#changes-in-v1049) recorded RM-4 and RM-6 passes, the RM-5 water miss, the strict XB-16 miss, reviews UD and UE and the PA–PD replay. The planned v1.9.36 and v1.0.50 editions were absent from the [base](https://github.com/ChapmIndustries/simulation-theory/tree/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db). [Roadmap v1.9.37](#changes-since-v1935) brought the results from RA–RD and SA–SD together, with [the RC evidence limit](reviews/VERIFY_RA-RD_Claude_2026-12-29.md).


## Changes since v1.9.33

[Roadmap v1.9.34](https://github.com/ChapmIndustries/simulation-theory/blob/d17d6736d990cbc0e51366a867e35a068f46c80a/docs/ROADMAP.md) and [white paper v1.0.48](WHITEPAPER.md#changes-in-v1048) recorded the PA guards, RM-3, the first water in RM-H₂O, XB-15 and reviews UB and UC. They listed QA–QD as assignments. [The next edition](#changes-since-v1934) records those results and the separate PA–PD verification.

## Changes since v1.9.32

[Roadmap v1.9.33](https://github.com/ChapmIndustries/simulation-theory/blob/5c8f0ea85220430b4f74cada02fbdcf71232685d/docs/ROADMAP.md) and [white paper v1.0.47](WHITEPAPER.md#changes-in-v1047) covered RM-2, the independent v0.1 comparison, XB-14, the coded square and the TZ and UA reviews. They listed PA–PD as assignments. [The next edition](#changes-since-v1933) moved them to the results table.

## Changes since v1.9.31

[Roadmap v1.9.32](https://github.com/ChapmIndustries/simulation-theory/blob/3ebfda1ffbbb368444404d12f92e9cf671355626/docs/ROADMAP.md) and [white paper v1.0.46](WHITEPAPER.md#changes-in-v1046) covered [XB-13](../runs/2026-12-28_massive_walker.md), [the independent recoil replay](../runs/2026-12-28_nb_recoil.md), [hydrogen and water](../runs/2026-12-28_reactive_md_hydrogen.md), [publication costs](../runs/2026-12-28_publication.md), [watcher incentives](../runs/2026-12-28_watcher_incentives.md) and the [TX and TY reviews](WHITEPAPER.md#what-did-tx-and-ty-find).

## Changes since v1.9.30

[Roadmap v1.9.31](https://github.com/ChapmIndustries/simulation-theory/blob/35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a/docs/ROADMAP.md) and [white paper v1.0.45](WHITEPAPER.md#changes-in-v1045) recorded [XB-11b PASS](../runs/2026-12-28_stable_echo.md), [the independent XB-11 replay](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md), [MC FAIL](../runs/2026-12-28_data_availability.md), [XB-12’s three decisions](../runs/2026-12-28_walk_reaction.md) and the [TV and TW reviews](WHITEPAPER.md#what-did-the-pr-127-reviewers-check).

## Changes since v1.9.29

Roadmap v1.9.30 and [white paper v1.0.44](WHITEPAPER.md#changes-in-v1044) covered the [8 AM collection](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md). [XB-11](../runs/2026-12-28_walker_magnetized_plasma.md) missed the short echoes. [LB](../runs/2026-12-28_grover_slab_cleanroom.md) replayed the heat account, [LC](../runs/2026-12-28_sampled_challenge.md) retained full verification and [XB-9g](../runs/2026-12-28_walk_radiate9g.md) predicted power from prescribed currents.

## Changes since v1.9.28

Roadmap v1.9.29 and [white paper v1.0.43](WHITEPAPER.md#changes-in-v1043) covered the [4 AM collection](https://github.com/ChapmIndustries/simulation-theory/tree/d80a725f70b677b88fd145154842c205e461af36). [XB-10b](../runs/2026-12-28_grover_slab.md) tracked energy into heat. [XB-9f](../runs/2026-12-28_walk_radiate9f.md) followed a pulse. [KC](../runs/2026-12-28_spot_crossover.md) failed its timing forecast. [KD](../runs/2026-12-28_walk_slab_cleanroom.md) reproduced the guided walk. The [PR 125 reviews](#project-scorecard) left the project ratings unchanged.

## Changes since v1.9.27

Roadmap v1.9.28 and [white paper v1.0.42](WHITEPAPER.md#changes-in-v1042) covered the midnight collection at [`f8d3072`](https://github.com/ChapmIndustries/simulation-theory/tree/f8d30727eb78858c7890cf6c59139f738e202e5b). [XB-10](#xb-10-what-gets-through-the-slab) passed with a guided charge. [XB-9e](#xb-9e-why-did-more-energy-leave) failed despite accounting for the change in stored energy. [JB](#jb-can-a-second-program-reproduce-the-ledger) matched all 4,299 records under the corrected instructions. [JC](#jc-what-does-a-spot-check-buy) passed detection and failed cost. [TP and TQ](#project-scorecard) each gave PR 124 work 8.5/10.

## Changes since v1.9.26

Roadmap v1.9.27 and [white paper v1.0.41](WHITEPAPER.md#changes-in-v1041) covered [`dcdc5b8`](https://github.com/ChapmIndustries/simulation-theory/tree/dcdc5b89a18b5e38effe625de4e72bef66aa5851). [IC](#ic-which-total-goes-in-the-block) exposed the missing support term. [ID](#two-computers) replayed 192 steps on one host. [IB](#xb-9c-what-crossed-the-two-squares) traced the failed work test and [XB-9d](#xb-9d-what-happened-after-the-current-stopped) ended INVALID. [IA](#shared-code-for-xb-9-and-xb-9b) shared the radiation calculations and added three offline position checks. [TN and TO](#project-scorecard) reviewed the earlier work.

## Changes since v1.9.25

**Energy crossed both squares. Why did the test fail?** Draw two squares around a moving charge and count the energy flowing out. The two counts agreed closely. We also predicted very little work between the squares after separating out the effect of charge buildup. At all three charge settings the work exceeded our limit by 15.06%. **[XB-9c registered FAIL](#xb-9c-what-crossed-the-two-squares).**

- **[XB-8c PASS](#xb-8c-can-we-predict-a-reversal).** We predicted the drift in nine observation windows, including a change of direction. The [XB-8b diagnosis](../runs/2026-12-27_XB8b_DIAGNOSIS.md) explains why the earlier rule for how fast errors shrink still fails.
- **[Ledger replay PASS](#hd-can-we-replay-the-turning-packet).** The checker reproduced every recorded step of two short runs. [XB-9’s damping prediction](#xb-9-who-pays-for-the-wave) remains **FAIL, 0/2**.
- **[Lower memory use](#running-with-less-memory).** One worker cut measured peak memory for XB-9 by 63.9%. All five serial outputs matched the originals.
- **[WE-AB-2](#we-ab-2-can-we-keep-track-of-position)** still awaits its single IBM Fez run. An offline test now checks that a recorded attempt blocks a second submission immediately.
- **[Reviews](#project-scorecard).** Grok TL gave PR 122 **8.5/10**. Gemini TM gave XB-8b and XB-9b **8.8/10** together. TM’s top priority is to test a power law only in the weak-field range where we expect it to hold. Project scores are unchanged.

[Roadmap v1.9.26 and white paper v1.0.40](WHITEPAPER.md#changes-in-v1040) covered [`0d8b736`](https://github.com/ChapmIndustries/simulation-theory/tree/0d8b73636689591cdb4a0afcdff2a8f570508d6d).

## Changes since v1.9.24

**Two packets followed the same path and sent out the same wave.** Our signed measure of the walker’s energy rose in one case and fell by the same amount in the other. The locally registered [XB-9b test](#xb-9b-can-the-same-wave-accompany-opposite-changes-in-k) predicted this and **passed**. It shows why [XB-9’s damping prediction](#xb-9-who-pays-for-the-wave) was ill-posed. **XB-9 remains FAIL, 0/2.**

- **[XB-8b registered FAIL](#xb-8b-how-fast-does-the-drift-error-fall).** With the planned windows, the error fell as the fields weakened. The rate depended on box size and timing.
- **[WE-AB-2 frozen](#we-ab-2-can-we-keep-track-of-position).** The six-qubit experiment awaits its single Fez run. The simulations passed.
- **[GB PASS](#shared-code-for-xb-6-and-ea).** Moving the XB-6 helpers left the output byte-identical. NumPy rounding explains the earlier EA mismatch.
- **[Reviews](#project-scorecard).** Grok TJ rated PR 121 at 8/10. Gemini TK rated XB-9 at 7/10 overall and flagged the damping criterion as P0. The project ratings stay unchanged.

[Roadmap v1.9.25 and white paper v1.0.39](WHITEPAPER.md#changes-in-v1039) covered [`4ea780e`](https://github.com/ChapmIndustries/simulation-theory/tree/4ea780eb4521ae047cc98f67e29d63a30f29d300).

## Changes since v1.9.23

**A wave travels out. Who supplies the energy?** In [XB-9](#xb-9-who-pays-for-the-wave), four probes measured energy moving away from a circling packet. We expected the packet to lose energy. Its signed energy measure rose at both settings. A separate account for the apparatus supplied the energy. **Damping FAIL, 0 of 2 cases passed.**

- **[FB PASS](#xb-8-which-way-does-the-circle-drift).** A second program followed the walker in fixed crossed fields. The programs agreed on every integer at the start and after all 2,352 steps.
- **[FE PASS in simulation](#we-ab-2-can-we-keep-track-of-position).** A second builder reproduced the six-qubit predictions. One extra instruction changed the saved circuit text. The [readout rule](../runs/2026-12-27_WE-AB-2_ADDENDUM_barrier.md) settles the wording. **Live WE-AB-2 was NO-GO at that review.**
- **[Explorer lessons 14 and 15](#two-predictions-to-try-offline).** Compare two tilted waves, then reverse a field and predict where a circling packet will go. The quiz now has 48 questions.
- **[Reviews](#project-scorecard).** Grok TH rated PR 120 at 8.5/10 overall. Gemini TI rated XB-8 at 8.5/10 and EA at 9/10. The project ratings stay unchanged.

Roadmap v1.9.24 covered [`f86e8c2`](https://github.com/ChapmIndustries/simulation-theory/tree/f86e8c2043e01327e27598da114368f10250e0ab). See the [reproduction table](#reproducing-the-december-27-checks), [previous changes](#changes-since-v1922) and [white paper v1.0.38](WHITEPAPER.md#changes-in-v1038).

## Changes since v1.9.22

Roadmap v1.9.23 brought in the previous handoff and the evidence through [`2688319`](https://github.com/ChapmIndustries/simulation-theory/tree/2688319f0f1e4514d2fa229800e6a20cd03a5aea). It recorded the [original XB-7 FAIL](#xb-7-can-the-walker-turn-back), the separate turning orbit, [XB-8 drift](#xb-8-which-way-does-the-circle-drift), [DB’s mirror test](#db-which-mirrors-preserve-the-beat), [EA’s corrected growth count](#ea-which-waves-grow) and the [shared XB-4 and XB-5 code](#shared-code-for-xb-4-and-xb-5). The [reported Fez counts](#we-ab-1-can-one-qubit-show-the-switch) passed while origin remained open. The six-qubit follow-up was a draft.

## Changes since v1.9.21

The v1.9.22 handoff was prepared on 26 December and remained outside Git. Its [XB-6 results](#xb-6-what-changes-when-we-turn-the-wave), [CB comparison](#can-another-program-replay-walk-light), [CE reflection proof](#which-part-of-the-wave-reverses), [lesson 13](#ce-2-how-much-of-the-beat-reaches-the-far-side), simulated Fez, Kingston and Torino checks and SY/SZ reviews are included here. The quiz reached 42 questions. The later Fez record supersedes the earlier scheduling note. See [what changed next](#changes-since-v1922).

## Changes since v1.9.20

[Version 1.9.21](https://github.com/ChapmIndustries/simulation-theory/blob/d8746ace1a3065a5291d0021350246760a7f8993/docs/ROADMAP.md) recorded the [XB-5 cutoff](#xb-5-will-light-travel-or-fade), [BC’s strict failure](#which-part-of-the-wave-reverses), [BB’s independent replay](../runs/2026-12-26_walk_waves_cleanroom.md), [lesson 12](../runs/2026-12-26_explorer_lesson12.md) and the SW and SX reviews. The quiz then had 39 questions.

## Changes since v1.9.19

In v1.9.20, [XB-4](../runs/2026-12-26_walk_plasma4.md) passed its standing-wave tests, [AB](../runs/2026-12-26_rational_phase_walk_cleanroom.md) reproduced the uniform walk and [AC-1](../runs/2026-12-26_rphase_ledger.md) replayed 1,000 steps. [Lesson 11](../runs/2026-12-26_explorer_lesson11.md) reproduced the traces but missed two predictions. [SU and SV](#project-scorecard) reviewed PR 114 and XB-3 respectively.


## Changes since v1.9.18

In v1.9.19, the [uniform walk](../runs/2026-12-26_walk_plasma3.md) passed its timing test. A [second program](../runs/2026-12-26_recoiling_walker_cleanroom.md) reproduced recoil, [local replay](../runs/2026-12-26_coupled_local_replay.md) matched four chains and [lesson 10](../runs/2026-12-26_explorer_lesson10.md) let readers compare moving and fixed bodies. [SS and ST](#project-scorecard) reviewed PR 113.

## Changes since v1.9.17

| Area | Change in v1.9.18 | Evidence |
| --- | --- | --- |
| Walk and field | Compared a light and a heavy body and separated the dilute-limit proof from the failed count. | [YA-1](../runs/2026-12-26_recoiling_walker.md) and [XB-2](../runs/2026-12-26_walk_plasma2.md) |
| Replay and learning | Added four coupled chains and the detector exercise in lesson 9. | [YC-1](../runs/2026-12-26_coupled_ledger.md) and [YE-1](../runs/2026-12-26_explorer_lesson9.md) |
| Review | Recorded SQ and SR on PR 112. The [integration record](https://github.com/ChapmIndustries/simulation-theory/commit/70364c984fe7b7cd6a20622f21153e961e9d5f03) explains which two edits were withheld to preserve source checks. | [Review table](#project-scorecard) |

## Changes since v1.9.16

| Area | Change from v1.9.16 to v1.9.17 | Evidence |
| --- | --- | --- |
| Coupled walk | Traced the transfers at a turn and kept the failed plasma test. | [XA-1](../runs/2026-12-25_closed_system.md) and [XB-1](../runs/2026-12-25_walk_plasma.md) |
| Replay and lessons | Added the independent comparison and automated field checks. | [XE-1](../runs/2026-12-25_backreaction_ref.md) and [XC](../runs/2026-12-25_viewer_em.md) |
| Reviews | Recorded the two reviews and three edits to the hardware draft. | [SO and SP](#project-scorecard) and [draft](../runs/2026-12-25_walk_gauge_hardware_REGISTRATION_DRAFT.md) |

## Changes since v1.9.15

| Area | Change from v1.9.15 to v1.9.16 | Evidence |
| --- | --- | --- |
| Two-way walk | Recorded the detector swap, the moving probe and the limits of the work check. | [WA-1](../runs/2026-12-25_walk_backreaction.md) |
| Plasma | Separated ion recoil from the pressure needed for the slow wave. Kept the box identifier separate from chain acceptance. | [WB](../runs/2026-12-25_two_species.md) |
| Quantum | Added the one-qubit rehearsal, raw counts and remaining approval steps. Hardware stays disabled. | [WE-AB-1](../runs/2026-12-25_walk_gauge_hardware_REHEARSAL.md) |
| Research | Distinguished the tested current rule from proposed radiation and density tests. | [Gemini SN](../handoff/research/RESEARCH_Backreaction_WalkMaxwell_Gemini_2026-12-25.md) |
| Review | Kept Grok’s PR 110 score, Claude’s unsuccessful attempt to reproduce three survivors and the outstanding tests for the JavaScript EM engine. | [Grok SL and Claude](../handoff/reviews/REVIEW_PR110_Grok_SL_2026-12-25.md) |

## Changes since v1.9.14

| Area | Change from v1.9.14 to v1.9.15 | Evidence |
| --- | --- | --- |
| Fields | Added the signed magnetic turn, the constrained and free oscillations and the energy loss when a donor runs short. | [VA](../runs/2026-12-25_magnetized_plasma.md) |
| Local replay | Separated the first input saving at side 13 from the missed timing prediction and later sparse tests. Added the plasma work audit. | [VB-1](../runs/2026-12-25_coupled_cone.md) |
| Independent check | Recorded two interpretation changes and the final exact replay of the joint walk and plasma histories. | [VC](../runs/2026-12-25_coupled_differential.md) |
| Learning | Added Light & plasma to tab 8. Kept the independent quiz review and first visits open. | [VE](../runs/2026-12-25_explorer_lesson8.md) |
| Quantum | Recorded the second review, revised interpretations and simulator audit. Schwinger v3 remains DRAFT. | [VF](../handoff/reviews/REVIEW_SchwingerV3_ChatGPT_VF_2026-12-25.md) and [revision](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) |

## Changes since v1.9.13

| Area | Change from v1.9.13 to v1.9.14 | Evidence |
| --- | --- | --- |
| Fields and walk | Added the timing control, the plasma cutoff test and their local prediction records. Kept feedback and hardware open. | [UA-1](../runs/2026-12-25_coupled_block.md) and [UB](../runs/2026-12-25_light_in_plasma.md) |
| Replay | Recorded the small-grid crossover, both verified chains, the scope of tile checks and the assignment of ruleset 2. Corrected the terminal tick status. | [UC](../runs/2026-12-25_em_cone.md), [UE](../runs/2026-12-25_em_ledger.md), [§9](SPEC_CORE_LEDGER.md#9-open-points) and [boundary tests](../tests/test_lattice_em_differential.py) |
| Assessment | Recorded SH and SI on PR 108 and separated their ratings from the new project scores. | [Grok SH](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a028ccf49e578be5408ff611bb75cb4978/handoff/reviews/REVIEW_PR108_Grok_SH_2026-12-25.md) and [VD brief](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a028ccf49e578be5408ff611bb75cb4978/handoff/briefs/BRIEF_VD_Docs_ChatGPT_2026-12-25.md) |

## Changes since v1.9.12

| Area | Change from v1.9.12 to v1.9.13 | Evidence |
| --- | --- | --- |
| Replay | Moved EM-CHECK to finished results with its original target date. Separated the successful sample, repaired arithmetic and open tick boundary. | [TA review](../handoff/reviews/REVIEW_LatticeEM_IndependentImpl_ChatGPT_2026-12-25.md) and [comparison](../tests/test_lattice_em_differential.py) |
| Energy | Traced A4 work to two states and recorded the two early EM2 results with their local prediction limits. | [Drift contract](contracts/CONTRACT_LatticeEM_v0.1.md) and [slab](../runs/2026-12-25_lattice_em_plasma.md) |
| Interference | Moved AB to finished results. Kept field evolution, feedback, joint records and hardware open. | [TC-AB-1](../runs/2026-12-25_walk_aharonov_bohm.md) |
| Reviews | Recorded the six detected faults, the correction on vacuum reversal and the first recommendation to freeze the Schwinger v3 draft. | [SF](../handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md), [SG](../handoff/reviews/RESEARCH_LatticeEM_PriorWork_Gemini_2026-12-25.md) and [spot-check](../handoff/reviews/NOTE_Gemini_SG_spotcheck_2026-12-25.md) |

## Changes since v1.9.11

| Area | Change in v1.9.12 | Evidence or proposal |
| --- | --- | --- |
| Priorities | Reduced new gas work. Added the EM baseline, independent replay, inertia test and shared-cell interference test. | [Direction](https://github.com/ChapmIndustries/simulation-theory/blob/5d4ead605b59757f9e5eed15f58d53f4ec2d726e/handoff/briefs/BRIEF_TD_Docs_v1.9.12_WP1.0.26_ChatGPT_2026-12-25.md) and [first EM measurements](../runs/2026-12-25_lattice_em_first.md) |
| First reading | Explained particle groups, density, extra friction, processors, simulated error rates, deposits, residuals, simultaneous limits, catch probabilities, the 44-tick rule and publication time. | [Newcomer review](../handoff/reviews/REVIEW_NewcomerRoadmap1.9.11_WP1.0.25_Gemini_2026-12-25.txt) |
| Responsibility | Specified the CG-RULE and SCH2-REVIEW decisions, QUIZ source edit and REPRO recruitment dates. | [Upcoming checks](#upcoming-checks) |
| Consistency | Both Schwinger attempts are closed. Distinguished 34/36 now from 36/36 required, eight teaching tabs from the quiz and a one-host control from NET. | [White paper](WHITEPAPER.md), [payment tests](../handoff/briefs/BRIEF_SettlementCourt_Round7_Grok_2026-12-15.md), [explorer](../viewer/explorer.html), [TCP control](../runs/2026-12-25_pos_tcp_DESIGN.md#loopback-observation-and-limits) |
| Maintenance | Added the blocking items above and proposed a freshness check. | [Grok review](../handoff/reviews/REVIEW_RA_Roadmap1.9.11_SC_Grok_2026-12-25.md) |

### Proposed roadmap freshness check

Claude could add a documentation check to continuous integration, the automated checks run on a proposed change. Compare the calendar with the repository at the proposed revision. Flag a finished row without a readable result, an overdue open row without an explanation or new date, or a status that conflicts with a newer result or the white paper. Report the task ID, conflicting lines and evidence path for a reviewer to resolve. For example, the local TCP report must leave NET open. An overdue QUIZ needs a visible status until its signed record exists. This is a proposal only. No automation or verdict changes in this revision.

## Changes since v1.9.10

This revision applies [QG part B](../handoff/reviews/REVIEW_EngRoadmap_QG_ChatGPT_2026-12-24.md). Calendar dates are targets. Statistical design numbers for NET are prospective. No measured result or verdict changed.

| Finding | Edit |
| --- | --- |
| B01 | Disclosed both CG-v1 launches, separated the numerical result from compliance and requested a ruling on retries and total CPU time. Marked the three-particle comparison post hoc. |
| B02 | Separated protocol authorship, implementation review and scientific sign-off for SCH2 and NET. |
| B03 | Replaced the readiness claim with quiz v0.2 status and a factual review before visits. |
| B04 | Fixed the 44-tick sample, decision and stopping rule. Calculated false failure and power. |
| B05 | Retained the v1.9.10 limit on steering claims to fixed schedules in simulation. |
| B06 | Retained the corrected Kingston count and made both devices’ single misses explicit. |
| B07 | Recorded the second registration and Fez run as closed here. Flagged the older white-paper task without editing that paper. |
| B08 | Distinguished the CC-v1 commit time, conflicting header, reported run window and unverified public push time. |
| B09 | Limited the CH-v1 blind claim to prior E16 and E64 data and identified the excluded test seed. |
| B10 | Separated the MARK speed requirement from the failed result. |
| B11 | Named the two different slowdown statistics and showed comparable time medians. |
| B12 | Specified the REPLAY revision, seed bytes, rules, world, outputs and all 1,000 heights. |
| B13 | Fixed the REPRO commands, fixtures, expected roots and verdict, assistance rule, reviewer and no-volunteer outcome. |
| B14 | Added all seven NOISE rows, NONE and no-decision handling. Limited inference to tested settings. |
| B15 | Replaced the disturbance prompt with a prediction the explorer can check. |
| B16 | Required all 120 choices, full feedback, eight lessons, a versioned source map and 30 answers per visit. |
| B17 | Specified uniform errors and checks, separate from activity-directed sampling. |
| B18 | Separated the charged cost from duplicate work including the border. |
| B19 | Separated SCH2 and BLOCK commands, approvals, budgets, samples and retry rules. |
| B20 | Distinguished a pending pulse, unknown status and persistent quarantine. |
| B21 | Linked completed results and review decisions directly, including the CC-v1 edits and mutation tests. |
| B22 | Sorted finished and upcoming work by target date. Moved SCH2 and NOISE to finished results. |
| B23 | Assigned stable IDs and gave both Jan 3 tasks the same calendar date. |
| B24 | Gave each calendar ID its own missed-check response, including REPRO. |
| B25 | Retained the past tense for the pair test and named the remaining question. |
| B26 | Retained the inclusive CD-v1 margin. |
| B27 | Identified ranks 3 and 10 as the endpoints of the paired timing interval. |
| B28 | Restored the CH-v1 joint rule and the precedence of a primary refutation. |

## Changes since v1.9.9

- Claude froze schwinger-n4-noise-v1 after Grok recommended freeze and Gemini recommended freeze with three wording edits, all applied. One run gave a first failing two-qubit error of 0.008. All saved calibrations passed, under-predicting the devices’ errors.
- Claude applied the first four edits from ChatGPT’s QG review (roadmap 8). The steering summary limits the simulation result to fixed schedules, with publication time still unproved. The Schwinger result says 16 of 17 checks passed, one failed. The pair test is in the past tense and the later margin includes equality. The other findings were carried forward to v1.9.11.

## Changes since v1.9.8

- The Schwinger retry on IBM Fez ran on 2026-12-24. The registered verdict was FAIL (16 of 17 checks passed, one failed). Claude closed v2 in code.
- Following Gemini’s newcomer read of v1.9.8 (whole 8.4), Claude clarified the Schwinger count, recorded the v2 freeze at b4a3ba4 and explained the experiment codes, the 802 bordering cells and time proofs. The draft classical control (schwinger-n4-noise-v1, now NOISE) was added.

## Changes since v1.9.7

- Gemini’s newcomer read of v1.9.7 (clarity 8, testability 9, overall 8.5) led to the CH-v1 result and Gas summary, both Kingston misses in the Quantum summary, the Schwinger miss in the failure list and a repaired Jan 12 link to the network table. The Phase 5.2 fix was already in the repository.
- The team drafted the Schwinger second-device registration (schwinger-n4-v2) and closed v1 in code.

## Changes since v1.9.6

- Following Gemini’s read of v1.9.6, Grok (brief MA) and Claude moved CE-v1, CF-v1 and CG-v1 to finished results, explained the CG-v1 margin, revised the CH-v1 rule and blind-test explanation, linked the frozen registration and added the Jan 19 outside reproduction. Claude kept the rule in words. CH-v1 ran once after freeze and confirmed. On IBM Kingston, schwinger-n4-v1 ran once and returned registered FAIL (16 of 17 checks passed, one failed).

## Changes since v1.9.5

- CG-v1 (four particles, fresh seeds) froze after Grok and Gemini reviews. One completed run after an interrupted first launch gave CONFIRM. See the [launch record](../runs/2026-12-22_degree_four_RESULT.md) and [open compliance question](#gas-and-lessons). The Dec 29 row became the blind density-3/8 test (CH-v1).

## Changes since v1.9.4

- CE-v1 and CF-v1 ran once each and both confirmed. The Dec 28 row closed and a four-particle follow-up (Dec 29) replaced it. Section 1 summary updated.

## Changes since v1.9.3

Gemini’s fresh newcomer read of v1.9.3 (clarity 8, testability 9, whole 8.5) led Claude to sort the finished rows by date, mark early work and explain the three-particle draft. Jan 4 counts quiz completion regardless of score. Jan 8 requires five different seeds. The revision defined registered, merges, shear memory and verified block on first use.

## Changes since v1.9.2

Separated results from upcoming checks, clarified how to score the planned work and explained the failed tests in context. ChatGPT, brief ED. The later-time pair test moved to finished results (CONFIRM) and the three-particle draft was added as the next science check. Claude.

## Changes since v1.9

In v1.9.2 (2026-12-21), Claude removed the unregistered shortfall remark at Grok’s request. Following Gemini’s newcomer read, Claude marked finished rows, explained terms and supplier failures, named signers and finish criteria for Jan 2, Jan 4 and Jan 10, and added the later-time pair test (CD-v1, drafted by ChatGPT).

In v1.9.1 (2026-12-21), Claude recorded the pair test result and its CONFIRM verdict.

## Changes since v1.8

Each deadline separates production from independent checking. The [evidence record](ROADMAP_EVIDENCE.md) explains the revised Q2 budget, repeat estimates, both timing losses and the proposed pair test. The scoring appendix is unchanged.

## Appendix: exact scoring rules

The original Q2 and Q4 pilots ran on 2026-12-19 Eastern time (2026-12-20 UTC). Both reports record Python 3.13.18 instead of the requested 3.12. Compare the registration commit and subsequent run commit in each report, not just the dates in their filenames.

### Gas memory

In the [Q2 results](../runs/2026-12-20_fhp_residual_stress.md), read “Validity gates” first. Compare final particle count (mass) and total motion (momentum) with their starting values. A **nonfinite** result is an infinity or an undefined number (NaN). The sum check asks whether the four pieces reconstruct the directly measured memory.

Then read the last column of “Window means”. A standard error measures statistical noise. Of the three comparisons involving the residual, the largest difference between box sizes in standard errors was +2.21. It compared slow motion first against the leftover stress (the residual) later, labelled RQ. Passing required a magnitude greater than 3, so a smaller signal could still be hidden.

After all validity checks pass, at least one of the three residual averages for width 128 minus width 64 must exceed three positive standard errors in magnitude.

**Q2 scoring.** For each width use 256 independent starts, 4,000 warm-up ticks and 250,000 measured updates per start. At every integer delay of 64–256 ticks, publish how closely the following pairs track each other, with uncertainty.

- Read the later quantity first in each label. **Q** is the stress explained by slow motion, **R** the residual and **J** the total stress. **QR** compares the residual first with slow motion later. **RQ** reverses that order. **RR** compares residual with residual.
- **QQ** compares slow motion with slow motion. **JJ** compares total stress with total stress, measured directly.

Average both stress components and divide by width squared times 0.5625. In these units, QQ + QR + RQ + RR must match JJ within 0.0000000001 everywhere, including both widths, their difference and all repeat estimates. Wrong counts, nonfinite values, failed final mass or momentum checks or a larger discrepancy mean failure. Missing data leave the run incomplete.

Average all 193 delays equally. A **standard error** estimates uncertainty by leaving out each of 16 groups of 16 starts in turn, dropping the same group number at both widths. Compare each signed difference with its own error and report every qualifying sign. A zero error cannot qualify. The sum checking out by itself tells us nothing about the cause of memory.

### Collision choices

For each separation, use alternate strips of the grid or timeline so no bit appears in two pairs in that comparison. Test for too much or too little agreement, allowing for all comparisons together. The [Q4 report](../runs/2026-12-20_tiebit_correlation_map.md) shows 0 of 64 alarms. The largest departure reached 0.63 of its limit.

The copied bits must trigger the one-tick alarm with excess +0.5 (100% agreement instead of 50%), and none of the 64 fresh comparisons may fall outside the widened 95% limits. Under independent fair choices, the [adjustment](../runs/2026-12-20_tiebit_correlation_map_REGISTRATION.md#limits-and-control) keeps the overall chance of even one false alarm across all 64 tests at most 5%.

**Q4 scoring.** First copy each even tick to the next odd tick. At the same location one tick apart, every pair must agree. A failed control or missing data makes the result inconclusive. Then use eight fresh starts on 64 × 64 grids over 64 ticks. Combine delays 0, 1, 2, 4, 8 with no displacement or displacements (0,d), (d,0), (d,−d) for distances 1, 2, 4, 8. Omit only the comparison of a bit with itself.

For each offset, count disjoint pairs within starts, without wrapping. In tick, row, column order, take the first nonzero step and keep origins in even-numbered strips of that step's width, starting at zero. For **n** pairs the excess is agreements divided by n minus 0.5. Alarm only when its absolute value exceeds `sqrt(ln(2 × 64 / 0.05) / (2 × n))`, using the natural logarithm. Equality passes. One fresh alarm fails the screen. A pass covers only this map and cannot prove independence.

### Changed cells

To pass, the implementation had to list exactly the changed cells (the **dirty set**) on all 16 ticks of each dense and sparse December 19 run, match every root, catch a deliberate omission and beat scanning on both sparse timing conditions. [Correctness passed, but speed failed](../runs/2026-12-20_dirty_set.md).

The [registration](../runs/2026-12-20_dirty_set_REGISTRATION.md) controls the run. A mask marks each changed cell. A byte diff compares the grids directly. Both timing conditions apply even if the first looks convincing.

1. Both states equal fast.step and the reported Boolean mask equals the
   byte diff at every tick (384/384 pairs, zero missing or extra cells).
2. Both incremental roots equal ledger.state_root byte for byte (768/768).
   Require all initial and warm checks too.
3. On tick zero of each world clear the first true row-major mask entry
   on a fresh tree with the correct next state. Require 2/2 wrong roots
   and 2/2 correct roots with intact masks on separate fresh trees.
4. Sum each path's 16 times per sparse replay. Require median report
   total < median scan total AND the upper endpoint of the paired interval
   < 0 ns. Sort the 12 report-minus-scan totals and take ranks 3 and 10
   (one-based, nominal 96.14% median interval for independent continuous
   repeats). Shared host noise may correlate repeats. Dense is descriptive.

Abort on first correctness or input error. Incomplete runs cannot pass.
Keep timing losses. A pass supports these trajectories and host only.
Snapshots and mask processing still scale with area. No general speed,
consensus or asymptotic claim follows. On failure keep scanning and
publish the first error or timing loss. Timing failure alone says
nothing about correctness or whether other implementations can win.

### Quiz and visits

**QUIZ.** Use the [v0.2 questions and source sections](../viewer/quiz_v0.2.json) at `5eb2f00` and the [teacher key](TEACHER_GUIDE_Explorer_v0.1.md). The old awaiting-hardware answer is obsolete. Check questions 20 and 25 against [Kingston](../runs/2026-12-23_schwinger_v1_ibm_kingston.md), the update to 20 against [Fez](../runs/2026-12-24_schwinger_v2_ibm_fez.md) and 26 against [NOISE](../runs/2026-12-24_schwinger_noise_v1_RESULT.md). Before Grok signs, Claude must replace “Jan 3b” in question 26’s `section` field with the NOISE result and update the embedded copy in [the explorer](../viewer/explorer.html). Check the teacher key against the same source and record the new revision. Keep the old one as the comparison point.

1. Publish a versioned map for every question with its number, correct letter, supporting source revision and section, lesson and reviewer decision. Check the facts behind each answer and explanation. Resolve stale citations before sign-off. Show at least one checked question for each of lessons 1–8. Start with accounts (6), tokens (5), laws (2), blocks (8), cheating (7), light cones (9), driven flow (3) and the limits recap in lesson 8 (21). Check separately whether the quiz tests the new plasma exercise. The original review covers tabs 1–8. Identify any item that checks [lesson 9](../runs/2026-12-26_explorer_lesson9.md). [Lesson 10](../runs/2026-12-26_explorer_lesson10.md#reproduction) adds [questions 31–33](../viewer/quiz_recoil.json) to the same quiz. Record those additions, [questions 34–36](../viewer/quiz_walk_plasma.json) from [lesson 11](../runs/2026-12-26_explorer_lesson11.md), [questions 37–39](../viewer/quiz_walk_waves.json) from [lesson 12](../runs/2026-12-26_explorer_lesson12.md) and [questions 40–42](../viewer/quiz_walk_light.json) from [lesson 13](../runs/2026-12-26_explorer_lesson13.md), plus [43–45 on turning light](../viewer/quiz_walk_light_turn.json) and [46–48 on crossed fields](../viewer/quiz_walk_crossed.json), separately from the original review.
2. Run [the tests](../tests/test_explorer_quiz.py) with Node, Playwright and Chromium. Require the [browser check](../viewer/check_quiz_browser.js) to exercise all 30 × 4 original choices. The [current check](../runs/2026-12-27_explorer_fd.md#local-verification-and-limits) covers 192 choices including the 72 additions. For each, compare the score, correct answer, full explanation, misconception and source text. Verify answer locking, navigation and restart to zero. Identify the original 120 choices in the saved result and include the reviewer's sign-off. A skipped browser run leaves this open.

**VISITS.** Give each newcomer the same public start page and the opening prediction exercise. Start timing when they receive the instructions. For the original target, stop when they have answered all 30 original items in [17. Quiz](../viewer/explorer.html). Track the 18 questions added by lessons 10–15 separately from the original 30. Record opening time, the prediction before opening lesson 6, first answers, help, hesitations and completion time. Count every participant, including anyone who stops. Require at least five first visits, each unaided and strictly under 15 minutes, with all 30 items answered. The score is descriptive.

### Replay instructions

**Fixed inputs for REPLAY and REPRO.** These are proposed trial instructions. Publish this manifest unchanged before starting. From a clean directory on Linux or WSL with Git and a C99 compiler, use the [public repository](https://github.com/ChapmIndustries/simulation-theory). Save the OS, tool versions, revision, commands, outputs and exit codes. Each command must succeed.

```sh
git clone https://github.com/ChapmIndustries/simulation-theory.git
cd simulation-theory
git checkout --detach 0e42e3fdd673745d56bcac906de64fb1e12424dc
git rev-parse HEAD
```

**REPLAY, Dec 30.** Build the [C ledger](../impl/c/stledger.c) independently on Chris’s PC and the cloud machine. Use ruleset 1, a periodic 256 × 256 grid, no obstacles or forcing, a zero producer and initial occupation 1/2 per channel. The seed is unsigned 42 encoded as 32 big-endian bytes, supplied as 64 hexadecimal digits. Keep genesis in `blocks` only.

```sh
cc -std=c99 -O2 -o stledger impl/c/stledger.c
./stledger "$(printf '%064x' 42)" 256 256 1 2 1000 > blocks
awk 'NR > 1 { print $1, $3 }' blocks > roots
sha256sum roots
```

Record each file digest before exchanging outputs. Publish both files from each host. Compare the two `roots` files byte for byte. Each must have exactly 1,000 ASCII lines, heights 1 through 1,000 in order. Each line is the unpadded decimal height, one space, the 64 lowercase hexadecimal digits of the state root (column 3 of `blocks`) and LF. Stop comparison at the first missing, malformed or differing row. Matching a few block hashes cannot satisfy this check.

**REPRO, Jan 19.** Chris recruits by Jan 12 and records the outcome in the REPRO report. If recruitment slips, keep looking until Jan 19. The runner must be a first-time outside volunteer with no project privileges. Claude supplies these instructions. The volunteer uses a clean machine with Python 3.12 and only this protocol, the public checkout and package downloads. No coaching, private files, local fixes, IBM credentials or hardware submission. Capture an unedited transcript, installed versions and any assistance. Gemini checks it afterwards.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev,hardware-plan]'
python -m pip freeze
python -m pytest -q tests/test_c_impl.py::test_golden_8x8
python experiments/schwinger_run.py --registration v1 --check runs/quantum/2026-12-23_schwinger_v1_ibm.jsonl
```

Require one [ledger test](../tests/test_c_impl.py) passed with zero skips. It uses a **different** [8 × 8 fixture](../tests/golden/ledger_v0_2.json) with an obstacle at (3, 3). Compare all three values exactly.

| Field | Expected hexadecimal value |
| --- | --- |
| Genesis root | `90478a994d7937df7efd5793ecbfae9986c84b37487370602ae5cff1cd084d7c` |
| Height 10 root | `96b5e21394b91df5bef05069787ccad960ada1b986584dfccf407852d0074a26` |
| Height 10 block hash | `5e845bd04402612861f7367c10464ec995b97a86abb67dfefa46e9fd02ba0284` |

The [six Kingston records](../runs/quantum/2026-12-23_schwinger_v1_ibm.jsonl) must reproduce the [archived decisions](../runs/quantum/2026-12-23_schwinger_v1_ibm.check_output.log), with only tick-4 density failing. Require exit 0 and the exact last line `audit: FAIL (6 records, 4 stored circuits each simulated again)`. Matching this registered FAIL is a successful reproduction. Publish the volunteer’s role, transcript and Gemini’s comparison. A coached or unsuccessful attempt fails REPRO. If nobody is recruited by Jan 19, record NOT RUN and rebook with the same inputs.

### Retrieval

Two independent IBM identities, one with the Reader role (read-only access), fetch the same completed job explicitly marked non-private. Live and offline checks both succeed (exit 0) with identical standardised results and counts.

**Standardised results** put the provider's data into one consistent format. Spacing may differ in the rehearsal. Reordering individual measurements fails even if the totals match.

### Payments

The [record for the isolated draft](../handoff/briefs/BRIEF_SettlementCourt_Round7_Grok_2026-12-15.md) gives 48 named tests passed and 34 of 36 deliberately planted faults detected. Two changes, `easy_reward2` and `easy_miss2`, went undetected. SETTLE requires 36 of those 36. The wider round 7 request includes additional faults and a separate review before integration.

**Five payment cases.** Recover a partly written log without losing a later payment. Never charge twice when fraud is proved after a source is suspended. Keep a timely claim alive past the deadline. Cancel all funds held for a proven fraudulent source. Leave no funds stranded when payment finishes late. The [five reproductions](../handoff/settlement_court/repro_five_findings.py.txt) show the original problems. For each of the [36 deliberate code changes](../handoff/settlement_court/test_pos_contract_mutants_grok_round6.py.txt), the named test must pass on clean code and fail with that fault inserted.

### Timing

**Crossover.** For both trials use widths 32 and 64. Test delays of one eighth, one quarter, one half, one and two widths in ticks. Use five paired runs per point with identical starting worlds and include initialisation on both sides. Publish all times. Divide cone time by box time in each pair. Report the first adjacent delays where the median ratio crosses one, or report no crossing in range. Either answer qualifies. Timing a cube alone cannot qualify a three-dimensional fluid.

### Review

**Hardware checklist.** Show that altered counts, altered records and late schedules are rejected. Restart and confirm the **durable register**, an append-only log that reveals edits, still prevents conflicting registrations and preserves suspensions. Verify **authenticated pulses** by checking the public source's signatures against trusted keys. Verify two independent proofs of publication time for the same registration. A separate auditor must retrieve the evidence using their own credentials and check it independently.

### Network

**NET is the proposed two-machine Proof of Simulation run (PoSNet-v1).** It has no two-machine result yet. Require REPLAY and SETTLE first. Before measuring, have two outside non-authors check the proposed protocol and working code against the [registration brief](../handoff/briefs/BRIEF_TwoMachineRegistration_ChatGPT_2026-12-23c.md) and [runner requirements](../handoff/briefs/BRIEF_TwoMachineRunner_v2_Grok_2026-12-23c.md). Grok cannot approve a runner Grok wrote. Record both names, scopes and decisions. Freeze the code, rules, seed scheme, resource limits and log format together, then run once. Use separate pilot inputs to check capacity before freezing.

Run the source, worker and adjudicator as separate processes across two physical computers with separate disks and operating systems. Exchange signed messages over TCP using the replacement settlement code. Log both sides, assignments proportional to deposits and the 3,200-credit charge per missed commitment. Actually plant a bad signature, corrupted payload, altered count, late schedule and a worker stop after journaling. Detect every planted fault (100%) through the normal checks and show recovery for the stop. Score these [mandatory cases](../handoff/briefs/BRIEF_TwoMachineRunner_Grok_2026-12-23b.md) separately from sampling.

#### Random checks

Use four groups of 2,000 independent regions of 40,000 cells. Three groups have the fixed error counts below. The fourth is honest (zero errors). Before each commitment, choose that many distinct positions uniformly without replacement and change each to a different value. After commitment draw 64 distinct cells uniformly without replacement from the entire region. Independently assign a full honest duplicate with probability 0.10. Use fresh, independent draws for positions, inspections and duplication, with unbiased integer sampling. The duplicate must recompute independently from the same accepted inputs. Forbid shared outputs before commitment. No collusion (workers helping each other cheat). The [activity-directed audit](../src/simtheory/pos_predict.py) can reserve half the checks for cells active before the tick. That policy needs a different model and is excluded here.

Count a wrong region once if either check finds it. For **m** wrong cells (m > 0), missing the error requires both no duplicate check (90% chance) and all 64 spot checks landing on honest cells (`C(40000−m,64) / C(40000,64)`). Here C counts the ways to pick 64 distinct cells. So the chance of a catch is `p(m) = 1 − 0.9 × C(40000−m,64) / C(40000,64)`. Count **D** across all 8,000 duplicate draws, including the honest group.

| Random check | Inclusive pass range | Probability of falling outside under the model |
| --- | --- | ---: |
| 1 wrong cell in 40,000 | 170–237 catches in 2,000 trials | 1.17342% |
| 376 wrong cells in 40,000 | 961–1,072 catches in 2,000 trials | 1.22546% |
| 4,357 wrong cells in 40,000 | 1,996–2,000 catches in 2,000 trials | 0.57199% |
| Duplicate assignments at 10% | 733–867 of 8,000 draws | 1.18778% |

These four ranges use exact two-sided binomial tests. Sum the probabilities of all counts no more likely than the observed count under the model. This **p-value** must be at least 0.0125 for each row. The last column adds the two tails outside each inclusive range. The [local trial](../runs/2026-12-13_pos_audit_region.md) supplies the comparison, without establishing performance across machines.

#### Repeated errors over 44 ticks

**Require at least 59,400 catches in exactly 60,000 independent trials.** This is a 99% operational target for the observed sample. It supplies no lower confidence bound of 99% on future performance.

Start each trial from a fresh agreed state, separate from the 8,000 draws. Introduce exactly one new error relative to the correct update of the accepted parent at every tick. Redraw the location, 64 checks and duplicate decision independently as above. Count one success at the first catch on ticks 1 through 44 inclusive. End the trial then or count one escape after tick 44. Log trial ID, first catch tick or escape, and both checks. Complete the fixed sample without early scoring, extensions or replacement trials.

The one-tick chance is `p = 1 − 0.9 × (1 − 64/40000) = 0.10144`. Independence gives `q = 1 − (1 − p)^44 = 0.990962015374512`. Let X count successful trials. For each row below X is binomial with that row’s trial count and 44-tick probability. The failure probability is the exact sum from zero through the last failing count.

| Design | True 44-tick probability | Failure event | Probability |
| --- | ---: | --- | ---: |
| Former minimum of 1,000 | 0.990962015374512 | X ≤ 989 | 29.80033% false failure |
| Proposed 60,000 | 0.990962015374512 | X ≤ 59,399 | 0.66464% false failure |
| Proposed 60,000 at a lower catch rate | 0.989 | X ≤ 59,399 | 99.08223% power to detect the shortfall |

At 98.9% true detection the false-pass probability is 0.91777%. At exactly 99%, sampling alone still gives about a 48.91% chance of falling short. The low false-failure figure applies to the specified model. Adding the five unrounded rejection probabilities bounds the chance of any random gate failing under that model by **4.824%**, even though duplicate and catch counts share draws. Budget roughly 586,137 trial ticks on average under the model (`60000 × q / p`), at most 2,640,000.

#### Cost and decision

Count tie-bit calculations where they occur. Run all 64 spot checks, even if a duplicate catches the error. The spot cost must be exactly 6 × 64 = 384 per 40,802 worker calculations, under 1%. For the 8,000 draws use the observed D in both accounts.

| Account | Fraction of worker calculations | Expected at 10% duplication |
| --- | --- | ---: |
| Charged under the proposal | `(384 × 8,000 + 40,000 × D) / (40,802 × 8,000)` | 10.74% (10.7446% to four places) |
| Independent work including 802 border cells per duplicate | `(384 × 8,000 + 40,802 × D) / (40,802 × 8,000)` | 10.9411% |

Require the exact charged fraction and compare measured work with the calculation that includes the border. Report time and bytes on the wire separately. Keep the 44-tick trials and mandatory cases outside this denominator and publish their costs too. A demonstrated mandatory, payment, cost or statistical miss means FAIL. Without a demonstrated miss, incomplete or invalid evidence means INCONCLUSIVE. Only complete evidence meeting every condition earns PASS for this trial.

### Hardware

In this model, a zero on an even site and a one on an odd site represent opposite charges. They must occur equally often to cancel. That requires exactly two ones among four bits. Only six of the 16 patterns meet that condition. Keep all counts for audit, including rejected outcomes.

**Hardware scoring.** Four quantum bits yield four ordinary bits per measurement, so there are 16 possible strings. The **16 outcome counts** include zeros. The auditor must match the original response byte for byte, reconstruct every count, verify the job, device and circuit against the schedule and reproduce the ledger result. Publish the attempt log.

At least 80% of measurements must preserve zero net charge. Among those, sum the absolute differences between observed and predicted fractions across the six allowed strings. Require at most 0.20 in total and an average particle count within 0.20 of its prediction. Count a particle for a zero at an even site or a one at an odd site, numbering from zero.

#### Two different hardware decisions

**SCH2 — closed.** The [frozen schwinger-n4-v2 protocol](../runs/2026-12-24_schwinger_n4_v2_REGISTRATION_DRAFT.md) ran on Fez. The [white paper](WHITEPAPER.md) records both closed failures in Sections 1, 4.3, 9.5 and 10 and in Appendix C. Grok drafted the text. Claude implemented it and revised device selection. [Grok reviewed the implementation](reviews/REVIEW_SchwingerV2_Freeze_Grok_2026-12-24.md) and Gemini reviewed wording, with three edits applied. The record establishes [code review](../handoff/reviews/REVIEW_PR104Final_Grok_2026-12-24.md) and a separate [target calculation](../handoff/reviews/REVIEW_SchwingerTargetsIndependent_ChatGPT_2026-12-24.md). It does not document a further non-author scientific review of the frozen protocol before execution.

**SCH2-REVIEW · Dec 31.** Chris will recruit a scientist who did not draft, implement, run, calculate targets for or review any part of SCH2. That excludes Claude, Grok, Gemini and ChatGPT. Require a name, signed independence statement, actual review date and the label **retrospective** in *2026-12-31_schwinger_v2_retrospective.md*. The reviewer must compare the frozen selection rule, margins and scoring with the implementation and Fez record, cite any discrepancies and state whether the published conclusion follows, with reasons. A signed disagreement counts as a completed review. It cannot change a verdict or establish pre-run review. Require independent scientific review before any new Schwinger hardware registration runs.

Chris [typed approval](../runs/2026-12-24_schwinger_v2_ibm_fez.md) at 08:45 ET on Dec 24. One Fez job covered 18 circuits at 16,384 measurements each. About 80 seconds was an estimate. The runner did not report actual device time. The [provider-failure rule](../src/simtheory/quantum/schwinger_v1.py) allowed at most three submissions total, with another permitted only after ERROR, CANCELLED or DONE_PARTIAL. The first complete result was final. A Windows file error interrupted the final rename after the runner saved the counts. No job was repeated. The saved counts support this [offline check](../experiments/schwinger_run.py).

```sh
python experiments/schwinger_run.py --registration v2 --check runs/quantum/2026-12-24_schwinger_v2_ibm.jsonl
```

**NOISE — classical only.** `schwinger-n4-noise-v1` scored the same 17 checks per setting. Report all seven rows even if a later setting passes. Only the three two-qubit error settings enter the primary answer. One seeded run per setting cannot locate a continuous threshold or diagnose either hardware failure.

In a [classical software simulation](../runs/2026-12-24_schwinger_noise_v1_RESULT.md) on 2026-12-24 after two outside reviews, models built from all four saved IBM error-rate snapshots passed all 17 checks. The Kingston and Fez models under-predicted the errors seen on those devices. When we simulated only random scrambling after each two-qubit gate, an average error rate of 0.004 (0.4% per gate) passed and 0.008 (0.8%) failed.

**Schwinger v3 · DRAFT.** [Grok SF](../handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md) recommended **FREEZE** and reported 14 passes and 14 skips without Qiskit. [ChatGPT VF](../handoff/reviews/REVIEW_SchwingerV3_ChatGPT_VF_2026-12-25.md) gave the second outside read, **FIX-THEN-FREEZE**. The [revision](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md#revision-2026-12-25-12-pm-et-still-draft) changed the question and the interpretation of LOW and HIGH. The 17 science checks, shot count, echo depths, cut points and acceptance rule stayed fixed.

On the revised draft (dictionary hash beginning `1809f6ae`), the local `fake_fez` rehearsal passed 17/17, the secondary reading was OPEN and the audit of 42 stored records passed. Only local simulation is allowed. A freeze with its own hash and Chris’s separate typed approval for hardware remain outstanding. Neither outside read supplies SCH2-REVIEW or clears BLOCK.

In a valid job, all 17 checks on retained science outcomes must pass. Any miss gives FAIL. Incomplete evidence is INVALID. The [same-job echoes](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md#reading-fixed-before-collection) would compare isolated qubit pairs with two simulation reference rates, 0.004 and 0.008. This comparison is descriptive. It cannot override the science verdict, diagnose a miss or establish that a noise model fits. The plan allows one submission.

**BLOCK — prospective QRG6-HW/0.2.** Use its [own runner](../experiments/qblock_hardware_run.py) and [publication rules](CONTRACT_QRG6_Hardware_v0.2.md#publication). The rehearsal command is `python experiments/qblock_hardware_run.py --dry-run`. It authorises no live job. Before submission record the registration identifier, both verified time proofs, estimated device time of at most 60 seconds and Chris’s new typed approval with time and scope in *2027-01-17_attempt.md*. Require the live bundle and independent trust module. Only a passing first attempt with 4,096 measurements can earn verification.

Under the [closure rules](CONTRACT_QRG6_Hardware_v0.2.md#closure), save *result.json* before pulse lookup. For a pending draw, wait for that exact pulse and use `--resume` on the saved evidence without another submission. Unknown status halts processing. A permanent gap or beacon conflict quarantines the registration across restarts. Publish the journal, retain the missing height in the denominator and never substitute a draw or invent a successor.

### If a check misses

Log the ID, observed evidence, responsible person and next action. For completed studies keep the published outcome. The responses below guide follow-up. The original plan governs the decision. A new test needs its own record.

| Target | ID | Response |
| --- | --- | --- |
| Dec 20 | Q2-PLAN | Hold Q2 until the inputs, windows, validity checks and decision are public. A later plan cannot register earlier data. |
| Dec 20 | Q4-PLAN | Hold Q4 until the copy control, offsets and simultaneous limits are fixed. Keep any earlier exploration separate. |
| Dec 20 | Q2-BUDGET | Reject a design with zero counts or excess projected noise. Use no main seeds. Review a new budget separately. |
| Dec 20 | Q2-FOLLOW | Publish the first invalid check. A missing row or wall cap gives INCOMPLETE and no decision. With valid data meeting neither rule, report INCONCLUSIVE and stop without pooling or extending. |
| Dec 20 | INDEX | Publish the first mismatch or failed speed, ratio or dense-cost condition. Retain all pairs and keep scanning. |
| Dec 21 | CC-CALC | Block the freeze on an unexplained difference, surviving planted fault or failing clean control. Resolve it and repeat the review. |
| Dec 21 | CC-TEXT | Hold publication until the score is unambiguous. Resolve choices left to the analyst and mark unverified literature claims. |
| Dec 21 | CC-v1 | Publish both intervals when calculable. Invalid data or timeout means INCONCLUSIVE. Retain any REFUTE. Seek a dated push receipt and leave publication timing qualified until then. |
| Dec 21 | CD-v1 | Report invalid data or timeout as INCONCLUSIVE. Keep the original two windows and publish any refutation without replacing seeds. |
| Dec 22 | Q2 | Missing data leave the run incomplete. For a validity failure publish the first mismatch and check time order and scaling. A valid run at or below the signal threshold is INCONCLUSIVE. |
| Dec 22 | CE-v1 | Report both 1/4 checkpoints. Invalid data or timeout means INCONCLUSIVE. Preserve a refutation at either checkpoint without extending the sample. |
| Dec 22 | CF-v1 | Report the 1/8 decision separately. Keep a failed gate or timeout INCONCLUSIVE. A refutation needs a new test to attribute the error to higher orders. |
| Dec 22 | CG-v1 | Preserve both launch records. Request the independent no-retry and aggregate CPU ruling. A failed validity gate means INCONCLUSIVE. Do not repeat the run or recalculate its margin. |
| Dec 23 | Q4 | Stop on a bad control. Missing data or bad control means INCONCLUSIVE. Publish all fresh alarms, fail the screen on any alarm and register fresh inputs for follow-up. |
| Dec 23 | CH-v1 | Preserve individual decisions. A failed gate means INCONCLUSIVE. With gates clear, report joint REFUTE if either primary refutes, even if the other is undecided. Never promote a secondary test. |
| Dec 24 | QUIZ | Record the question, choice, wrong explanation or missing lesson. Fix the sources, data, embedded copy and key as needed. Repeat both checks before inviting newcomers. |
| Dec 25 | EM1 | Preserve the exploratory record. Publish any discrepancy with the original inputs and the first affected tick. Leave the formal phase tests open. |
| Dec 25 | TCP | Save the first divergent strip or opening. A local pass cannot replace a missing two-host run. |
| Dec 25 | UA-1 | Preserve the first differing channel, tick, gauge and detector pair. A correct total weight alone cannot clear a timing error. |
| Dec 25 | UB | Report the density, mode or drive, first failed check and original margin. Keep the fit window fixed. |
| Dec 25 | UC | Save the first mismatched cell, delay and input region. Report a timing loss separately from equality. |
| Dec 25 | UE | Stop at the first invalid height. Preserve the trusted starting root, parent and failed check. Distinguish a missed sample from a full replay failure. |
| Dec 25 | VA | Preserve any wrong turn, failed work identity or missed frequency even when the energy magnitude agrees. |
| Dec 25 | VB-1 | Keep the first differing input or output. Report the timing miss separately from the exact comparisons. |
| Dec 25 | VC | Record each interpretation difference and keep the initial discrepancies with the final comparisons. |
| Dec 25 | VE | Preserve the first divergent tick or failed browser action and hold claims about the affected lesson. |
| Dec 25 | VF | Keep Schwinger v3 in draft if a review issue remains unresolved. No hardware approval follows from a simulation. |
| Dec 25 | WA-1 | Record the first failing link, site, detector or replay step. A rejected or missing planned case fails the test. |
| Dec 25 | WB | Keep the first failed case or audit with its original targets. Report drift even if the work identity holds. |
| Dec 25 | WE-AB-1 | A valid miss is FAIL. Incomplete or inconsistent records are INVALID. Preserve the first batch and stop for review before any hardware decision. |
| Dec 25 | WC | Keep the first disagreement in a grid, energy term or fingerprint. Separate it from the original frequency test. |
| Dec 25 | XA-1 | Preserve the first failed site, total, flux, timing or replay comparison. Keep first arrival separate from the radius measurement. |
| Dec 25 | XB-1 | Retain the plasma FAIL with the passing controls. Publish any new schedule as a separate test. |
| Dec 25 | XC | Keep the first differing frame and integer or fingerprint. Check the generator and the viewer before replacing any example. |
| Dec 25 | XE-1 | Save the input and first differing step, field, flow, work term or fingerprint. Preserve the original reference. |
| Dec 25 | SO | If the weight bound changes, repeat the [SQ check](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Grok_SQ_2026-12-26.md) before freezing the hardware plan. |
| Dec 25 | SP | Keep the draft disabled if the clean commit, external record procedure or phase explanation is missing. |
| Dec 26 | YA | Keep the first failed balance, impulse, motion or field prediction. Retain the v0.3 baseline. |
| Dec 26 | YB | Keep the [original count failure](../runs/2026-12-26_walk_plasma2.md#what-the-checks-found) separate from the supplement. A failed search alone cannot establish impossibility. |
| Dec 26 | YC | Report the first bad height or accepted alteration and keep the affected chain outside verification. |
| Dec 26 | YD | Correct the documents against the pinned evidence and repeat the path and consistency checks. |
| Dec 26 | YE | Identify the first mismatched tick or failed action. Keep the existing lesson and quiz available. |
| Dec 26 | SQ | Record any mismatch, undetected change or missing growth bound and keep the affected claim open. |
| Dec 26 | SR | Keep disputed identities and unclear examples visible until checked against the reversal and plasma records. |
| Dec 26 | ZA | Report a missed control or frequency limit as a miss. Preserve the original law and the XB-1 and XB-2 records. |
| Dec 26 | ZB | Preserve the first differing state and identify any ambiguity in the contract before comparing again. |
| Dec 26 | ZC | Publish the first wrong local answer, unexpected cost or missed detection bound. Retain full replay as the reference. |
| Dec 26 | ZD | Correct broken references or mismatched claims and repeat the documentation and file checks. |
| Dec 26 | ZE | Record the first divergent tick or browser action and keep the existing lesson and quiz intact. |
| Dec 26 | SS | Publish any mismatch or surviving edit. Count a source fingerprint failure separately from a behaviour test. |
| Dec 26 | ST | Keep disputed physics and unclear language visible. Explain the convention in the glossary and preserve the pinned contract. |
| Dec 26 | AA | Preserve the first missed prediction or control. Limit any claim to the modes actually checked. |
| Dec 26 | AB (Dec 26) | Publish the first discrepancy or unclear rule and keep both state records. |
| Dec 26 | AC | Report the first replay mismatch or detection count outside its range. Keep the original registration. |
| Dec 26 | AD | Correct inconsistent status, links or hashes and rerun the documentation checks. |
| Dec 26 | AE | Retain both prediction misses. Report any first mismatched state or browser action separately. |
| Dec 26 | SU | Keep any unmatched replay or undetected edit visible and distinguish a changed fingerprint from a failed behaviour check. |
| Dec 26 | SV | Keep the spatial result limited to one density. Retain BC’s timing pass and sign failure separately. |
| Dec 26 | BA | Publish the first missed frequency, decay length, control or balance. Preserve the longitudinal results. |
| Dec 26 | BB | Record the first different integer and root, the input and any ambiguous wording. Keep proposed errata separate. |
| Dec 26 | BC | Preserve all original verdicts. Report each missed bracket, missing fast frequency or first sign mismatch. |
| Dec 26 | BD | Correct inconsistent claims or links and repeat both document and integrity checks before integration. |
| Dec 26 | BE | Keep the first missed prediction or divergent frame and the existing lesson and quiz available. |
| Dec 26 | SW | Keep the original survivor and the result of checking it with the new test. |
| Dec 26 | SX | Keep timing brackets separate from tolerances. Label any later analysis of an existing signal. |
| Dec 26 | CA | Report the first missed mode, velocity or control with its direction. Keep XB-5 limited to the tested branch. |
| Dec 26 | CB | Save the first unequal field, tick and starting state. Keep both implementations available. |
| Dec 26 | CC | Stop on any mismatch in the circuits, budget or offline decision. Preserve the original outcome and resolve the discrepancy before submission. |
| Dec 26 | CD | Correct unsupported claims and repeat the link, file and integrity checks. |
| Dec 26 | CE | Report the first counterexample or lesson mismatch. Preserve BC’s failed prediction. |
| Dec 26 | SY | Report any unmatched output or surviving change. Distinguish behaviour checks from source hashes. |
| Dec 26 | SZ | Identify any differences in drive, formula or symmetry before interpreting the comparison. |
| Dec 26 | DA | Report any missed orbit, spectrum or gauge comparison. Separate the fixed field from any later response. |
| Dec 26 | DB | Keep the first missed tie or split with its angle, density and original prediction. |
| Dec 26 | DC | Correct unsupported claims, check file identities and repeat the documentation tests. |
| Dec 26 | DD | Keep the first mismatch between the lesson and the recorded frequencies. Preserve the earlier lessons. |
| Dec 26 | DE | Stop integration on a changed transcript or an unexplained pin. Preserve the original plan. |
| Dec 26 | TA (PR 117) | Record blocking findings before any hardware use. Retain the first discrepancy and any surviving changes. |
| Dec 26 | DF | Keep the first unequal coefficient, divisor or clock. Separate a rule ambiguity from a disagreement between programs. |
| Dec 26 | WE-AB-1 Fez | Retain the first response and reconcile only that job. Hold sign-off while independent evidence is missing. |
| Dec 27 | EA | Preserve the target, full fit interval, both controls and the first guard reached. Report map discrepancies separately. |
| Dec 27 | EB | Stop on changed experiment output or a missing source check. Retain both original declarations and the addendum. |
| Dec 27 | EC | Keep the hardware draft on hold if the circuits, controls, resources or approvals are unresolved. |
| Dec 27 | ED | Distinguish invalid records from a failed science test and from missing external evidence. |
| Dec 27 | EE | Keep every signed component, half-window and control under the original averaging rule. |
| Dec 27 | FA | Retain both failures. Report the support balance and score damping at the planned endpoint even if the sign changed earlier. |
| Dec 27 | FB | Record the first unequal integer by case, gauge, tick, location, direction and power. Keep deliberate changes separate. |
| Dec 27 | FC | Retain the previous edition and trace any disputed number to its run record. |
| Dec 27 | FD | Preserve the first wrong sample, reading or choice. Distinguish exploratory settings from the seven original cases. |
| Dec 27 | FE | Keep differences in circuit text separate from changes in probabilities and shots. Check the readout rule against the frozen text. |
| Dec 27 | TH | Retain the procedural hold and the differing EA output. Recheck on the exact software versions. |
| Dec 27 | TI | Keep convergence and saturation open until dedicated tests address them. |
| Dec 27 | GA | Stop on a missing prerequisite. Preserve the one attempt and its evidence. Never retry. |
| Dec 27 | GB | Compare the raw bytes on the pinned stack. Keep alternate builds separate. |
| Dec 27 | GC | Report the first unequal state or account. Keep the XB-9 decision separate. |
| Dec 27 | GD | Keep every failed term and both rate tests. Do not select another window. |
| Dec 27 | GE | Trace disputed figures to the cited run notes. Keep old editions in Git. |
| Dec 27 | TJ | Record partial replays as partial. Recheck full output on a suitable machine. |
| Dec 27 | TK | Retain the failed prediction. Require an energy exchange law before testing damping again. |
| Dec 27 | HA | Compare complete outputs under the same software and record peak memory separately. Keep earlier scientific decisions. |
| Dec 27 | HB | Report each flux, storage change and work term. Keep the missed work limit fixed. |
| Dec 27 | HC | Report the first missed forecast and the window. Keep the earlier XB-8b decision. |
| Dec 27 | HD | Locate the first unequal root or account from the trusted start. Reject the disputed chain. |
| Dec 27 | HE | Trace each number to the earlier evidence and preserve previous editions in Git. |
| Dec 27 | TL | Keep the early refusal test. Collect the exact EA command and output difference before explaining it. |
| Dec 27 | TM | Specify the weak-field range in advance or predict the crossover. Preserve the original FAIL. |
| Dec 27 | IA | Preserve the byte differences and the failed assertions. Keep the hardware plan frozen. |
| Dec 27 | IB | Keep XB-9c’s missed limit and XB-9d’s stop. Compute the reach of each new control in advance. |
| Dec 27 | IC | Publish the first differing coefficient and both conventions. Never replace the primary with the diagnostic. |
| Dec 27 | ID | Retain the first bad frame and the last accepted root. Keep any remote claim open. |
| Dec 27 | IE | Trace each verdict to its evidence and retain the version in Git. |
| Dec 27 | TN | Run each disputed edit against its specific test. Record incomplete replays separately. |
| Dec 27 | TO | Separate local measurements from global analysis. Retain the original absolute tolerance. |
| Dec 27 | JA | Keep the two failed pairs, outer decline and three probe misses. Report the energy between detectors. |
| Dec 27 | JB | Locate any differing byte and identify the contract version. Keep IC and its diagnostic separate. |
| Dec 27 | JC | Keep every failed cost row. Identify later controls and distinguish detection from full acceptance. |
| Dec 27 | JD | Check the first failed balance or forecast. Limit conclusions to the guided rule. |
| Dec 27 | JE | Reconcile both documents with the run notes and preserve the previous changes. |
| Dec 27 | MARK | Publish the first state, mask or root error or the complete timing loss. Keep scanning. Retain a correctness pass if only speed failed. |
| Dec 28 | CG-RULE | Identify any missing log or reviewer. Leave compliance open without a supported determination. No additional launch. |
| Dec 28 | EM-CHECK | Trace mismatches to their first tick, state and rule. Retain the sample result and test both sides of the terminal tick on each implementation. |
| Dec 28 | TP | Keep the pre-correction reference available and identify which convention each implementation used. |
| Dec 28 | TQ | Check the first-tick extent and spectrum of each control. Preserve the invalid attempt. |
| Dec 28 | KA | Separate the frozen-walker result from the collision and heat test. Report any unbalanced step. |
| Dec 28 | KB | Publish the first failed distance, time window or guard and the field energy change. |
| Dec 28 | KC | Keep the timing exceptions and both detection transcripts. Report where the predicted speedup fails. |
| Dec 28 | KD | Record the first case, tick, component and ambiguous sentence. Keep the frozen reference. |
| Dec 28 | KE | Keep the midnight decisions tied to their run notes. Correct any mismatch before using the summary. |
| Dec 28 | TR | Report incomplete replays, undetected changes and checks that rely only on source identity separately. |
| Dec 28 | TS | Distinguish conclusions from the supplied text from any independent reproduction. Leave unverified results open. |
| Dec 28 | LA | Retain the first echo errors and original solver. Publish diagnostics separately. Use a fresh plan for a new score. |
| Dec 28 | LB | Preserve both implementations. Report the first case, tick, component and contract line. Separate the unscored probes. |
| Dec 28 | LC | Keep the disputed history and proof. Report any erroneous rollback, survival or CPU forecast miss separately. Retain full replay. |
| Dec 28 | LD | Publish the missed frequency, direction, window or guard and the relevant control. Keep the two sources separate. |
| Dec 28 | LE | Check disputed figures against the named records and repeat the documentation tests. Keep the previous editions available. |
| Dec 28 | TT | Identify the exact test that catches a change. Clear stale bytecode before retesting. |
| Dec 28 | TU | Separate the document review from any execution. State which fraction was wrong and which data were available. |
| Dec 28 | NA | Report the first failed balance, control or forecast. If the new state cannot supply the work, state the obstruction and its assumptions. Keep XB-12 closed. |
| Dec 28 | NB | Identify the first disagreement by job, tick and account. Compare with the contract and propose an erratum if needed. |
| Dec 28 | NC | Keep the [original timing FAIL](../runs/2026-12-28_data_availability.md). Report each new miss, including any honest bond loss, profitable false challenge or missed deadline. |
| Dec 28 | ND | Reconcile any mismatch with the cited record and repeat the documentation checks. |
| Dec 28 | TX | Keep the solver threshold covered by the [OC rejection test](../runs/2026-12-28_near_far.md#independent-checks-and-limitations). Reopen the gap if the weaker rule survives. |
| Dec 28 | TY | Preserve the scope of the original scores and distinguish a proposed explanation from a test. |
| Dec 28 | RM-1 | Keep all three failed gates. Publish any revised census separately. |
| Dec 28 | RM-1b | Retain all densities and both seeds. Register a new test before attributing the deficit to an interaction. |
| Dec 28 | OA | Publish each missed mode, angle, energy or mixture limit. Keep v0.1 available. |
| Dec 28 | OB | Record the first differing field and tick. Identify the relevant wording and preserve both histories. |
| Dec 28 | OC | Report each radius and control. Keep failed radiation predictions separate from the echo test. |
| Dec 28 | OD | Report the missing shares, reconstruction result, proof cost and timing misses. Retain full replay. |
| Dec 28 | OE | Recheck the run tables and linked revisions. Repeat the documentation tests after correction. |
| Dec 28 | TZ | Separate chemistry findings from the bound-walker review. Preserve any change that escapes the behavioural tests. |
| Dec 28 | UA (review) | Keep suggested explanations distinct from measurements and preserve the [scope of the scores](reviews/REVIEW_UA_ReactiveMD_XB13_Gemini_2026-12-28.md#scores). |
| Dec 28 | PA | Publish the first differing integer, unsafe acceptance or changed in-range root. Separate any change of law from a clarification. |
| Dec 28 | PB | Report missed energy scaling and mixture limits independently. Preserve all densities and time steps. |
| Dec 28 | PC | Isolate the first differing root before using the fast path. Keep any missed product or energy prediction in the record. |
| Dec 28 | PD | Identify the first balance error or unresolved turn. Report both charges and all controls. |
| Dec 28 | PE | Reconcile both documents with the run notes and repeat the documentation checks. |
| Dec 28 | UB | Retain the original escape and the later failing test for each deliberate change. |
| Dec 28 | UC | Keep proposed causes and approximate real-gas comparisons separate from scored results. |
| Dec 29 | QA | Record the first differing root or rejected substep and retain all energy failures under the original limits. |
| Dec 29 | QB | Report the joint energy residual and any count misses. Keep the original target and any absence of a water majority visible. |
| Dec 29 | QC | Identify each missed frequency, energy or changed pair curve. Do not substitute a different reference after the run. |
| Dec 29 | QD | Report the signed remainder at each radius and the effect of the closing current separately. |
| Dec 29 | QE | Correct any inconsistent decision or broken evidence link and repeat the documentation tests. |
| Dec 29 | UD (review) | Keep the four reported survivors visible until each has a proof of equivalence or a test exposing a real gap. |
| Dec 29 | UE (review) | Keep the physical interpretation separate from the mixture verdict and the proposed cooling range separate from measurements. |
| Dec 29 | RA | Report both seeds, the observed inventory, any receipt error and whether H₂ levelled off. Preserve a missed majority or forecast. |
| Dec 29 | RB | Report any remote influence or mismatch at eight steps, and keep timing and energy decisions separate. |
| Dec 29 | RC | Publish the first differing tick and field. Separate ambiguities in the text from implementation errors. |
| Dec 29 | RD | Document any surviving changes. Preserve every missed impulse prediction without refitting. |
| Dec 29 | RE | Reconcile both editions with the pinned records and repeat the documentation checks. |
| Dec 29 | SA | Report both gaps, both inventories and the early history. Count changes between saved views only where the record supports them. |
| Dec 29 | SB | Preserve the isolated and mixture decisions separately. Flag any well outside the counting range. |
| Dec 29 | SC | Give the first differing field and tick, or document any input disagreement outside the compared histories. |
| Dec 29 | SD | Identify the energy reference and basis. Keep device predictions separate from offline results. |
| Dec 29 | TA | Publish any residual secondary well, barrier miss or missed count threshold. Keep earlier laws replayable. |
| Dec 29 | TB | Distinguish unresolved encounters from zero events. Record each starting mixture and the gap after the temperature ladder. |
| Dec 29 | TC | Report spectral, energy and entanglement checks separately. A failed forecast leaves the hardware proposal open. |
| Dec 29 | TD | Stop on the first changed historical digest. Record whether a surviving change affects the physical result. |
| Dec 29 | TE | Reconcile both documents with the run records and rerun all documentation checks. |
| Dec 29 | VA | Report path fits, reaction energies and all three gas comparisons separately. Keep the original count windows. |
| Dec 29 | VB | Retain each reset interval and seed. Distinguish changes in the bond count from fragment escape. |
| Dec 29 | VC | If the precision check fails, keep hardware on hold and record the measurement budget. |
| Dec 29 | VD | Separate a missed change from an equivalent edit and a skipped test. |
| Dec 29 | WE | Check both documents against the same base and retain the failed predictions. |
| Dec 29 | WA / RM-15 | Keep the original rate comparison and its precision misses. Report other references and extra samples separately. |
| Dec 29 | WC | Keep hardware on hold after offline failure. A new design requires a fresh review and an enforceable time limit. |
| Dec 29 | WB / RM-16 | Keep the recrossing failure even though the direction test passed. Separate isolated trials from box histories. |
| Dec 30 | XA / RM-17 | Retain TRANSFER as control. Keep the full sample and both requirements. |
| Dec 30 | XB / RM-18 | Report bulk and species temperatures separately. Check fresh geometries before generalizing. |
| Dec 30 | XC / WE-AB-3 | Keep hardware on hold if any approval or time check is missing. A rehearsal gives no hardware result. |
| Dec 30 | XD | Match the integer starts before comparing the dynamics. Preserve the original RM-15 decision. |
| Dec 30 | YA / RM-19 | Retain TRANSFER. Keep the longer control replay separate from the registered comparison. |
| Dec 30 | ZA / RM-20 | Preserve the original YB identifiers in the freeze. Use the integrated identifiers for new comparisons. Keep the pressure trend open. |
| Dec 30 | YC | Compare the starting frames, then the state at the same tick, then the observer fields. Keep hardware on hold. |
| Dec 30 | YD / UR | Record which test caught each change and which tests skipped. Keep the two sets separate. |
| Dec 30 | ZB / RM-21 | Retain TRANSFER as the control. Keep the failed law and its paired outcomes available for diagnosis. |
| Dec 30 | ZE / RM-22 | Report the negative occupancy result. Leave the escape fraction undefined until qualifying losses occur. |
| Dec 30 | ZD / AA | Keep both hardware designs on hold. If timing, layout, budget, witnessing or approval is uncertain, leave the allocation unspent. |
| Dec 30 | UT / AC | Retain the tests that caught M8, M9 and M11. For a force disagreement, save the first unequal frame and separate the added force from the common base. |
| Dec 30 | AB / RM-23 | Keep the failed rate and all original tables. Register any change to the weighting or the force separately. |
| Dec 30 | ZC | Preserve the merged bath and collision controls. Separate the author’s targeted tests from checks repeated after integration. |
| Dec 30 | UV / UW | Report each missed change or reason for equivalent behaviour. Keep suggested mechanisms separate from measured outcomes. |
| Dec 30 | BA / BB | Preserve the failed electronic-only and singlet tests alongside the separate entrance-barrier result. Keep alternate references visible. |
| Dec 30 | BE / CB | Keep the frozen comparison. Publish the first differing kick and the conventions used in any new replay. |
| Dec 30 | BC | Leave the job on hold if any release condition lacks evidence. The numerical screen cannot authorize a launch. |
| Dec 30 | CA / RM-26 | Preserve the failed count test and its resolution limit. Keep the seeded control outside the rate calculation. |
| Dec 30 | CC / RM-27 | Keep the 1,500 K decision separate from other temperatures, fitted molecular data and later energy filters. |
| Dec 30 | CE | Keep both submissions on hold if the timing bounds, live balance or separate approvals lack evidence. |
| Dec 31 | CF / CG | Report the scope of each software check. Preserve raw rates and separate proposed diagnostics from registered decisions. |
| Dec 31 | DA / RM-28 | Retain the raw verdict and the failed filtered points together. Identify any fresh sample separately. |
| Dec 31 | DB / RM-27b | Keep law 19 experimental. Preserve the slope intervals and count residence among paths that formed HOCO. |
| Dec 31 | DC / RM-29 | Flag the branching limit at 1,500 K. Keep the paired sample distinct from the four historical cases. |
| Dec 31 | DD / RM-26b | Preserve the count decision and its uncertainty. Do not infer an isolated rate from final occupancy. |
| Dec 31 | DF / DG | Distinguish the two software environments. Keep review proposals separate from the tests actually run. |
| Dec 31 | EA / RM-27c | Keep timeouts in the launch count. Separate first-episode censoring from occupancy after a return. Freeze any longer follow-up separately. |
| Dec 31 | EB / RM-26c | Preserve the early net count, both reference comparisons and their uncertainty. Report the isolated replay separately. |
| Dec 31 | EC | Check the snapshot and the corrected reference against their own pins before interpreting a replay difference. |
| Dec 31 | EE / RM-30 | Preserve the forward and reverse conventions. Withhold equilibrium claims. Require both absolute rates and balance in any successor. |
| Dec 31 | EF / EG | Record which tests ran and which values were recalled. Separate each review’s edit IDs. |
| Dec 31 | FA / RM-27d | Keep both deadlines, the original launch counts and the failed median. Review any future lifetime target independently. |
| Dec 31 | FB / RM-31 | Keep the slope warning visible alongside the rate pass. Test both properties before using the result to forecast a new temperature. |
| Dec 31 | FC | Distinguish detection of a code change from its effect on reachable states. Keep the energy comparison separate from measured branching. |
| Dec 31 | FE / RM-32 | Preserve the heating control. Reject fixed-temperature inference if the temperature or composition checks fail. |
| Dec 31 | FF / FG | Preserve each review’s scope, test skips and unverified estimates. |
| Dec 31 | GA / RM-33 | Withhold the equilibrium verdict on inadequate counts or unstable composition. Preserve the empty event table and the full length of the unrun plan. |
| Dec 31 | GB / RM-34 | Keep both slopes, all individual rate and balance limits and all labelled returns. Report the high N + O₂ rate alongside the improved slope. |
| Dec 31 | GC | Retain the first differing state or receipt on disagreement. Keep the frozen implementation and the GC and GF mutation lists distinct. |
| Dec 31 | GE / RM-27e | Keep unverified reference values unknown. Neither indirect comparison replaces the primary result or the earlier failure. |
| Dec 31 | GF / GG | Preserve both boundary cases and distinguish reviewer estimates from inputs to the tests. |
| Dec 31 | HA / RM-35 | Keep both starts and every replica. Report any failed direction, temperature or information check. Keep the contact replay separate and the cooler equilibrium question open. |
| Dec 31 | HB | Preserve the first differing block and both receipts on disagreement. Track equivalent edits separately from detected faults. |
| Dec 31 | HC / RM-36 | Retain all four count misses. Trace the route and survival of each CO₂ before proposing a new rate. A replay adds no independent observations. |
| Dec 31 | HE / RM-37 | Test both periods and energy bounds separately. A contact example cannot rescue a failed oscillation test or establish a stable yield. |
| Dec 31 collection | HF / HG | [IE detected the cutoff change](#what-did-hf-and-hg-review). Keep the continuous gas and the isolated model separate. |
| Dec 31 | IA / RM-38 | Keep each temperature and the shared control visible. Preserve the master equation as a diagnostic in this edition. |
| Dec 31 | IB / RM-36b | Keep the matched control, all 20 counts and unresolved lifetimes. A replay adds no new draw. |
| Dec 31 | IC / RM-39 | Report drift at both boundaries even when the replay agrees and both controls escape. |
| Dec 31 | IE / RM-27f | Keep every unfinished case in the bounds on product fractions. Preserve each decay miss. |
| Jan 1 | IF / IG | Test the missing temperature case. Verify proposed rate targets before using them. |
| Jan 1 | JA / RM-36c | Preserve both 9/12 results. Separate instantaneous counts from event histories before changing a route. |
| Jan 1 | JB / RM-38b | Keep both missed limits. The independent rate estimate cannot rescore either temperature. |
| Jan 1 | JC / RM-39b | Keep the original drift failure, the two clocks, the control escapes and the endpoint of each observation. |
| Jan 1 | JE / RM-27g | Retain unresolved cases in the product bounds. Score the thermal slope separately. |
| Jan 1 | JF | Keep the original missed edit and [KC’s regression check](#what-did-jf-find) together. |
| Jan 1 | KA / RM-36d | Keep the original mixture score. Report which atoms contributed to each count and how long they stayed together. |
| Jan 1 | KB / RM-27h | Keep classical and quantum targets separate. Show the sampling interval at the lowest energy and retain the thermal failure. |
| Jan 1 | KC / RM-40 | Report both clocks and energy accounts. Keep all 48 draws in the denominator, including the three shallow cases. |
| Jan 1 | KE | Preserve the original text-only failure alongside the explanation of rounding and the exploratory energy minima. |
| Jan 1 | KF / KG | Keep each score on its own study and each missed change on its tested revision. |
| Jan 1 | LA / RM-36e | Keep the old and revised forecasts separate. Preserve the replay, the held-out panel and the law 24 comparison. |
| Jan 1 | LB / RM-41 | Keep timeouts in the denominator. Report upper bounds for zero counts and leave missing slopes undefined. |
| Jan 1 | LC / RM-42 | Separate the first turn from later echoes. Account for energy removed at the edge. |
| Jan 1 | LE / RM-43 | Report every lost identity. Check individual errors even when the average passes. |
| Jan 1 | MA / RM-44 | Keep the calibration panel separate. Record every lost identity and the worst error as well as the mean. |
| Jan 1 | MB / RM-36f | Retain both N beams separately. Distinguish episode labels from distinct products and isolated rates. |
| Jan 1 | MC / RM-45 | Stop at the last accepted tick. Score centred and periodic controls separately. |
| Jan 1 | ME / RM-46 | Retain the one-event miss and the zero-count limit. Leave the H magnitude untested. |
| Jan 1 | NA / RM-47 | Keep [the fitted rule](#what-did-fitting-the-methane-barriers-change) experimental. Retain zeros and unresolved counts in the rate assessment. |
| Jan 1 | NB / NF | Keep [agreement on arithmetic](#why-restrict-the-rule-to-static-energies) separate from the HOCO defect. Test physical quantities directly. |
| Jan 1 | NC / RM-36g | Retain [all three groups](#did-slower-no-loss-restore-the-count) separately. Do not promote the rule on the isolated pass. |
| Jan 1 | NE / RM-45b | Retain the [failed pulse](#how-much-of-the-wave-came-back) even after the resistive option passed. |
| Jan 2 | OA / RM-36g | Keep the [replay pass](#did-slower-no-loss-restore-the-count) separate from the mixture failure. Check all three count bands after any change. |
| Jan 2 | OB / RM-48 | Keep the [static pass](#what-did-the-co-entry-repair-change) tied to the sampled paths. Record the first disagreement on new reactions without refitting the comparison set. |
| Jan 2 | OC / RM-49 | Preserve the [v0.1 counterexample](#how-will-the-ledger-handle-light-in-three-dimensions). A failed magnetic check under v0.2 must be reported even if the wave tests pass. |
| Jan 2 | OE / RM-45c | Keep [heat and signed work](#what-changed-at-the-resistive-boundary) separate. Preserve the original windows and publish a failed return or escape at any width. |
| Jan 2 | QA / RM-53 | Preserve [the measured brackets](#when-do-two-ions-stay-together) on their original rule. Log a changed decision after any force repair separately. |
| Jan 2 | QC / RM-54 | Record every missing connection. Keep the [off-plane contact](#what-did-law-32-fix) as a separate test. |
| Jan 2 | QE / RM-55 | Keep short streams and the [three-box total](#did-law-33-leave-enough-free-nitrogen) unscored. Trace energy transfer before revising rate estimates. |
| Dec 29 | READ | Stop on missing privacy information, identity problems or disagreement. Save the refusal privately, block REVIEW and spend no hardware time. |
| Dec 30 | REPLAY | Preserve both files and the first bad height and entries. Trace the first differing cell and tick. Pause NET and dependent comparisons. |
| Dec 31 | SCH2-REVIEW | Record missing independence, evidence or signature. Seek an eligible reviewer and leave the review open. Keep both verdicts closed. |
| Jan 2 | SETTLE | Publish the failed case, surviving fault or discrepancy. Without a signed balance check keep the replacement isolated and postpone NET. |
| Jan 3 | SCH2 | Publish every attempt and the miss. Keep both IDs closed. Record any missing independent review retrospectively. New work needs a new ID citing both failures, fresh reviews, freeze and typed approval. |
| Jan 3 | NOISE | Publish all available rows and preserve partial files on interruption. Missing or invalid evidence means no decision. Reserve NONE for three valid passes with all seven rows present. No selective repeats or changed seeds. |
| Jan 4 | VISITS | Record short recruitment, help, timeouts and dropouts. Revise the first stumbling point and retest with new readers. |
| Jan 5 | EM2 | Report any missing pre-run evidence or failed invariant. Keep local predictions distinct from external registration. Report frequency and energy misses separately. Keep the original tolerances. |
| Jan 6 | GPU | Withhold speed claims on any mismatch. If card access slips, publish processor-only results and leave GPU open. |
| Jan 8 | CUBE | Publish any missing pair or mismatch. Limit conclusions to the flat world until a correct prototype completes all pairs. |
| Jan 9 | AB | Report the flux and first mismatching tick or detector. A failed field, support, norm or gauge check defeats the claim. Record absent joint commitments and timing evidence explicitly. |
| Jan 10 | REVIEW | List blockers and missing signatures. Keep live submission disabled and PLAN on hold. |
| Jan 12 | NET | Postpone without prerequisites or independent reviewers. Preserve both logs, label the failed gate or missing data and limit claims to local tests. No extra draws. |
| Jan 14 | PLAN | Discard a late plan. Record missing proofs, excessive estimates or late publication. Require a compliant fresh publication before a job. |
| Jan 17 | BLOCK | Without approval or prior passes, withhold submission. Record every failure or evidence gap. Never resubmit automatically. Wait and resume only for the exact delayed pulse. Halt on unknown status. Persistently quarantine a permanent gap or conflict and count the missing height. |
| Jan 19 | REPRO | If nobody is recruited, log NOT RUN, keep it open and rebook. For an attempted failure or help, publish the first divergence or intervention and record FAIL. Retest separately with a new volunteer. |

### Exit tests

A pass covers only the named test. [Evidence](ROADMAP_EVIDENCE.md) preserves the numbered requirements and quantum history.

#### Rules, gas and speed

A **speed ratio** divides old time by new time. Above one means faster. **Extra cost in physics steps** compares time spent checking with time spent moving the gas one tick. A root costing 68.8 steps adds that much work every time you record it. At that rate, recording every tick of a 1,000-tick run would add roughly 68,800 steps' worth of time. Recording less often means replaying intervening ticks to check them.

| Phase and test | Result | Record |
| --- | --- | --- |
| 0.1 Design review and worked examples | Passed | [Evidence §0](ROADMAP_EVIDENCE.md#phase-0) |
| 1.1–1.6 Particle count, motion including walls and forces, small replays, sound, friction, history checks and publication of failed predictions | Listed checks passed. The 510 validation cases exist and Python, C and Go pass them. Since 2026-12-20 the JavaScript ledger the browser runs (`viewer/stledger.js`) passes all 510 too, through a node command-line verify tool checked in CI. An in-page browser verifier is still not built. Large replay is a separate open test | [Evidence §1](ROADMAP_EVIDENCE.md#phase-1) and [white paper](WHITEPAPER.md) |
| 1 Fluid memory | Box-size prediction failed. Cause undecided | [Retest](../runs/2026-12-12_fhp_tail_box3.md) and [follow-up](../runs/2026-12-13_fhp_tail_fourpoint.md) |
| 2.2, 2.6–7 Flat cone, moving observer and storage limit | Passed. A one-cell query became slower than a full box at 65 ticks for width 128 and 396 for width 512 | [Evidence §2](ROADMAP_EVIDENCE.md#phase-2) and [timings](../runs/2026-12-12_cone_crossover.md) |
| 2 Local EM replay | Exact in both planar laws. [EMCone3D](#how-will-the-ledger-handle-light-in-three-dimensions) also reproduced the queried words on accepted 3D histories. In the original measurements, the one-cell timing advantage reversed between ticks 4 and 8 on the 16 × 16 torus. | [UC](../runs/2026-12-25_em_cone.md) |
| 2 Coupled replay | Exact on the sampled histories. First EM input saving at side 13 for a 4 × 4 patch at delay four. Sparse timing switches reversed. | [VB-1](../runs/2026-12-25_coupled_cone.md) |
| 2.1, 2.3–5 GPU agreement, speed, fingerprint budget and both three-dimensional fluids | Not run | [Evidence §2](ROADMAP_EVIDENCE.md#phase-2) |
| 2 Cost of recording roots | All predictions passed. Added time was 1,998% every tick and 118% every sixteenth tick. Changing the tie method added 351% in a separate comparison with different motion | [Overhead](../runs/2026-12-19_ledger_overhead.md) |
| 2 Faster full rebuild | All 16 roots matched. Median paired speed ratio 1.79, median extra cost 68.8 physics steps. Both predictions passed | [Rebuild](../runs/2026-12-19_fast_state_root.md) |
| 2 Updating changed cells | All roots matched. Dense and sparse speed ratios 0.959 and 3.64, extra costs 87.4 and 23.3 steps respectively. All four predictions passed | [Update](../runs/2026-12-19_incremental_root.md) |

The overhead run used Python 3.13.18 instead of 3.12. Different versions can change execution time. The faster rebuild ran on a shared host. These tests exclude network and storage costs.

#### Workers, fields, quantum devices and learning

The **Schwinger model** describes charges interacting through an electric field along a line. Its small size lets us compare a quantum device with an exact calculation and ask whether it captures the field’s effect.

| Phase and test | Result | Record |
| --- | --- | --- |
| 3.1–3.8 Worker checks | Local sampling, cost, whole-box repair and single-source penalties passed. Two-source shortcut failed detection. Overlapping repairs, planted regional errors, replacement settlement and network trial open | [Evidence §3](ROADMAP_EVIDENCE.md#phase-3) |
| 3 EM chain and sampling | Two 1,000-block histories verified. Sampling can miss a changed tile. Authentication still scans the full states. | [UE](../runs/2026-12-25_em_ledger.md) |
| 3 Volumetric EM replay | 1,000 charged blocks accepted. A changed magnetic bit failed replay despite exact charge accounting. | [OC](../runs/2027-01-02_rm49.md#exact-checks-on-the-charged-rule) |
| 3 Coupled chain | Four final roots matched. One sampled height still costs a full grid update. ZC-1 checks regions separately. | [YC-1](../runs/2026-12-26_coupled_ledger.md) |
| 3 Two-way local replay | **PASS.** Requested values matched. All 13 detection rates met their bounds. One wrong cell escaped 962 of 1,024 checks. | [ZC-1](../runs/2026-12-26_coupled_local_replay.md) |
| 3 Rational-phase chain | **PASS.** Full replay required for acceptance. Sampling catches one hidden published cell with probability 1/250 in the timed design. | [AC-1](../runs/2026-12-26_rphase_ledger.md) |
| 3 Sampled EM verification | **JC detection PASS, cost FAIL. KC registered FAIL.** The tenfold target passed at side 64 with 16 draws. The timing bands failed. Full replay governs acceptance. | [JC](../runs/2026-12-27_em_spot.md) and [KC](../runs/2026-12-28_spot_crossover.md) |
| 3 Pending EM steps | **LC PASS.** No invalid step became final. A node doing both checks still paid for full replay. Public availability remains open. | [LC](../runs/2026-12-28_sampled_challenge.md) |
| 3 Local data availability | **MC registered FAIL.** All detection, byte and behaviour checks passed. One producer time missed. A complete verified copy was required. | [DataAvailability v0.1](../runs/2026-12-28_data_availability.md) |
| 3 Publication | **NC-A PASS.** Same bytes on both paths. Fresh paired CPU limits passed. | [Timing](../runs/2026-12-28_publication.md) |
| 3 Watchers | **NC-B PASS** under the stated local assumptions. At low attack rates neither watcher enters. Replay required. | [Incentives](../runs/2026-12-28_watcher_incentives.md) |
| 3 Coded square | **OD local PASS** for recovery, detection, proof and cost checks. Remote service open. Full replay required. | [Square](../runs/2026-12-28_availability_square.md) |
| 4.1–4.6 Waves, energy and gravity | Formal phase tests remain open. EM1 measured wave dispersion and energy drift. A4 derives current work. Independent replay agreed on the sample and the [terminal tick check](../tests/test_lattice_em_differential.py) now agrees. | [Evidence `4](ROADMAP_EVIDENCE.md#phase-4) and [EM1](../runs/2026-12-25_lattice_em_first.md) |
| 4 Light in a volume | **RM-49 PASS** on dispersion, spreading and finite energy drift. Exact electric balance. v0.1 can introduce magnetic divergence. | [OC](../runs/2027-01-02_rm49.md) |
| 4 Magnetic balance | **RM-49b PASS** on the shared-edge field. [QB](../runs/2027-01-02_qb.md) confirmed zero local divergence even when energy drift exceeded 0.1%. | [PB](#which-field-should-a-new-run-use) |
| 4 Moving ions | **RM-50 capture FAIL** at 0.350 meV. **RM-53 PASS** for the new finite-time grid. Self-force remains open. | [PA](#why-did-the-pair-escape-in-three-dimensions) and [QA](#when-do-two-ions-stay-together) |
| 4 Light in plasma | EM2 met both slab predictions. The v0.3 test met ten free-wave predictions and both driven profiles. | [EM2](../runs/2026-12-25_lattice_em_plasma.md) and [UB](../runs/2026-12-25_light_in_plasma.md) |
| 4 Magnetized plasma | Signed turns, constrained oscillations and both free modes passed. Exact magnetic work was zero. [WC](../runs/2026-12-25_magnetized_differential.md) matched all 9,757 checkpoints. Long runs remain open. | [VA](../runs/2026-12-25_magnetized_plasma.md) |
| 4 Mobile ions | Recoil and both pressure modes passed. The two-species rule remains a draft outside the chain. | [WB](../runs/2026-12-25_two_species.md) |
| 4–5 Shared fields and walk | Both static and evolving fields gave the predicted detector weights in software. A [second program](../runs/2026-12-25_coupled_differential.md) reproduced the joint states. These first two tests used one-way coupling. | [AB](../runs/2026-12-25_walk_aharonov_bohm.md) and [UA-1](../runs/2026-12-25_coupled_block.md) |
| 4–5 Backreaction | The walk changed the field and its own interference. The joint charge and signed work checks passed. XE-1 matched all 2,420 histories. | [WA-1](../runs/2026-12-25_walk_backreaction.md) and [XE-1](../runs/2026-12-25_backreaction_ref.md) |
| 4–5 Energy and recoil | Signed energy and momentum balanced. Outward energy crossed 12 empty cuts. The v0.3 support stayed fixed. | [XA-1](../runs/2026-12-25_closed_system.md) |
| 4–5 Moving scatterer | The light body turned both packets. The heavy case reproduced all 51 reference field snapshots. Local grains took the remaining impulse. | [YA-1](../runs/2026-12-26_recoiling_walker.md) |
| 4–5 Independent recoil | **PASS.** All 1,111 snapshots and fingerprints agreed across 262 histories. | [ZB-1](../runs/2026-12-26_recoiling_walker_cleanroom.md) |
| 4–5 Walk plasma | **FAIL.** The four-tick oscillation persisted without feedback. This test could not resolve dilute scaling. | [XB-1](../runs/2026-12-25_walk_plasma.md) |
| 4–5 Dilute limit | Smooth response inaccessible in CoupledBlock v0.2 and v0.3. Numerical subtotal **FAIL**, later supplement **PASS**. | [XB-2](../runs/2026-12-26_walk_plasma2.md) |
| 4–5 Uniform walk plasma | **PASS.** All nine periods fell outside the brackets but within 0.0095% of both ends. All met the 1% criterion. | [XB-3](../runs/2026-12-26_walk_plasma3.md#measured-periods) |
| 4–5 Independent uniform walk | **PASS.** All 65,080 pairs of states and fingerprints agreed. Two unreachable imports exposed different checks. | [AB](../runs/2026-12-26_rational_phase_walk_cleanroom.md) |
| 4–5 Standing walk waves | **PASS.** Four periods and both spatial records met their limits. Eight controls held the field constant. | [XB-4](../runs/2026-12-26_walk_plasma4.md) |
| 4–5 Independent spatial walk | **PASS.** All 3,825 pairs agreed. | [BB](../runs/2026-12-26_walk_waves_cleanroom.md) |
| 4–5 Two rhythms and sign reversal | **FAIL overall.** P1 passed. P2 failed on 6/39 pairs at the same edge. | [BC](../runs/2026-12-26_spectral_xb34.md) |
| 4–5 Reflected sign reversal | **PASS.** All 768 third-hop comparisons agreed with the formula. The same-edge prediction stays failed. | [CE-1](../runs/2026-12-26_sign_symmetry.md) |
| 4–5 Transverse light in the walk plasma | **PASS.** Two densities, one direction. Below cutoff the field faded. Above cutoff the phase advanced. | [XB-5](../runs/2026-12-26_walk_light5.md) |
| 4–5 Direction and speed | **PASS.** Mirror split 2.04%, diagonal packet 0.4682 cells per tick, smooth relative correction 4×. | [XB-6](../runs/2026-12-26_walk_light6.md) |
| 4–5 Independent transverse walk | **PASS.** Zero differences over 3,488 transitions. Import checks alone cannot prove a history. | [CB](../runs/2026-12-26_walk_light_cleanroom.md) |
| 4–5 Mirror pairs | **DB PASS.** Predicted differences and ties, 160 histories. | [DB](../runs/2026-12-26_walk_light_chiral.md) |
| 4–5 Wave growth | **EA PASS.** Three growing waves and a bounded control during the test. | [EA](../runs/2026-12-27_walk_instability.md) |
| 4–5 Magnetic motion | **Original XB-7 FAIL.** Turning orbit PASS. Separate short feedback pilot PASS. | [XB-7](../runs/2026-12-26_walk_landau7.md) |
| 4–5 Crossed fields | **XB-8 PASS.** Nine cases passed. [FB](../runs/2026-12-27_FB_cleanroom_ERRATA.md) matched all 2,352 transitions. | [XB-8](../runs/2026-12-27_walk_crossed8.md) |
| 4–5 Drift error | **XB-8b registered FAIL.** The current period passed. The rate and component tests did not. | [GD](../runs/2026-12-27_walk_crossed8b.md) |
| 4–5 Signed drift | **XB-8c PASS.** All 27 forecasts in nine windows met their tolerance. | [HC](../runs/2026-12-27_walk_crossed8c.md) |
| 4–5 Outward energy | **XB-9 FAIL, 0/2.** Both energy changes opposed the damping forecast. | [FA](../runs/2026-12-27_walk_radiate9.md) |
| 4–5 Energy attribution | **XB-9b PASS.** The same orbit and wave allow opposite changes in K. Mechanical damping remains open. | [GC](../runs/2026-12-27_XB9_DIAGNOSIS.md) |
| 4–5 Closed boundaries | **XB-9c registered FAIL.** Outward flow at both distances. [Longitudinal subtraction](../runs/2026-12-27_XB9C_DIAGNOSIS.md) explains the work miss. | [HB](../runs/2026-12-27_walk_radiate9c.md) |
| 4–5 Finite pulse | **XB-9d INVALID.** Mean-current control reached the guard. No scored flight time. | [IB](../runs/2026-12-27_walk_radiate9d.md) |
| 4–5 Energy in transit | **XB-9e FAIL. XB-9f PASS.** The later tapered replay measured finite-distance transport only. | [JA](../runs/2026-12-27_walk_radiate9e.md) and [KB](../runs/2026-12-28_walk_radiate9f.md) |
| 4–5 Directed power | **XB-9g PASS.** Lattice Larmor law for prescribed currents. Recoil and mechanical damping remain open. | [LD](../runs/2026-12-28_walk_radiate9g.md) |
| 4–5 Guided source | **XB-10 and KD PASS.** No differences on 391 shared trajectories. Four input disagreements outside scoring. | [JD](../runs/2026-12-27_walk_slab.md) and [KD](../runs/2026-12-28_walk_slab_cleanroom.md) |
| 4–5 Grover source | **XB-10b PASS.** Cold scattering and modelled heating. The support paid for the energy. Orbital damping remains open. | [KA](../runs/2026-12-28_grover_slab.md) |
| 4–5 Independent heat record | **LB PASS.** Every integer matched. Guard disagreement outside scoring. | [LB](../runs/2026-12-28_grover_slab_cleanroom.md) |
| 4–5 Magnetized walk | **XB-11 registered FAIL.** Only the transient echoes missed. The solver audit is separate. | [LA](../runs/2026-12-28_walker_magnetized_plasma.md) |
| 4–5 Fresh echoes | **XB-11b PASS.** All eight conditional echoes and 64 signed optical cases passed. | [MA](../runs/2026-12-28_stable_echo.md) |
| 4–5 Independent magnetized walk | **MB PASS.** Zero differences on ten XB-11 jobs. Optical score unchanged. | [MB](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md) |
| 4–5 Radiation reaction | **XB-12 obstruction PASS, damping FAIL, dipole prediction FAIL.** Neither unsupported walker moved. Only one dipole met both prediction limits. | [MD](../runs/2026-12-28_walk_reaction.md) |
| 4–5 Recoil replay | **NB PASS.** All 14 terminal pairs matched, including the refused starts. | [XB-12 replay](../runs/2026-12-28_nb_recoil.md) |
| 4–5 Bound walker | **XB-13 PASS** for funding and forecast at both settings. Distant radiation remains open. | [NA](../runs/2026-12-28_massive_walker.md) |
| 4–5 Energy across a boundary | **XB-14 registered FAIL.** Both storage tests passed. Only the larger charge changed the turn. | [OC](../runs/2026-12-28_near_far.md) |
| 4–5 Moving centre | **XB-15 PASS.** Both charges changed turn. Field and centre balanced without a support. | [PD](../runs/2026-12-28_free_recoil.md) |
| 4–5 Boundary momentum | **XB-16 groups 1, 3, 4 PASS. Group 2 FAIL under the strict reading.** Exact balance throughout. The first impulse varied. | [QD](../runs/2026-12-29_xb16_momentum_ledger.md) |
| 4–5 First impulse | **XB-17 PASS.** Both components and arrival tick matched in 48/48 charged comparisons on the same wave family. | [RD](../runs/2026-12-29_xb17_first_impulse.md) |
| Chemistry in PR 129 | **RM-1 FAIL. RM-1b FAIL.** Both starts agreed but missed the predicted mixture. Spreading out the gas failed the registered trend. | [Hydrogen](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md) |
| Chemistry with bent water | **RM-2 FAIL.** Geometry and vibrations passed. The hot hydrogen energy check failed. | [OA](../runs/2026-12-28_reactive_md_rm2.md) |
| Independent chemistry | **ReactiveMD v0.1 FAIL.** Printed widths changed histories. The later diagnostic matched. | [OB](../runs/2026-12-28_reactive_md_cleanroom.md) |
| Chemistry with pinned widths | **v0.1.1 guards PASS.** Repeat on the known cases. OB remains FAIL. | [PA](contracts/CONTRACT_ReactiveMD_v0.1.1.md) |
| Chemistry with shorter steps | **RM-3 research PASS.** All three hot cases passed at eight substeps. The equilibrium check passed at four densities. | [PB](../runs/2026-12-28_reactive_md_rm3.md) |
| Molecular mixture | **Kernel PASS. RM-H₂O FAIL.** Water appeared. Free H led as predicted. Three averages missed. | [PC](../runs/2026-12-28_rm_h2o.md) |
| Chemistry block admission | **RM-4 PASS.** Four histories met the fixed eight-step rule. | [QA](../runs/2026-12-29_reactive_md_rm4.md) |
| Cooled molecular mixture | **RM-5 FAIL.** More water persisted. Both the census and majority tests missed. | [QB](../runs/2026-12-29_rm5.md) |
| Isolated water calibration | **RM-6 PASS.** All five gates passed for the draft rule. The yield remains open. | [QC](../runs/2026-12-29_reactive_md_rm6.md) |
| Staged cooling | **RM-7 FAIL.** The H₂ count levelled off with too little water. | [RA](../runs/2026-12-29_rm7.md) |
| Adaptive steps | **RM-8 PASS.** 3.94× across implementations, 1.44× in the later native control. | [RB](../runs/2026-12-29_reactive_md_rm8.md) |
| Long cooling | **RM-9 FAIL.** 46 versus 78 waters after 52.12 ps. | [SA](../runs/2026-12-29_rm9.md) |
| Water and oxygen refit | **RM-10 FAIL.** Fitted minima passed, ignited counts missed. | [SB](../runs/2026-12-29_reactive_md_rm10.md) |
| Independent replay | **SC PASS.** Two bath prefixes and four adaptive histories matched. | [SC](../runs/2026-12-29_sc_clean_room.md) |
| 5 Quantum chemistry | **QuantumH2 v0.1 offline PASS.** Small-basis H₂ overbinds. Hardware unrun. | [SD](../runs/2026-12-29_quantum_h2.md) |
| Oxygen refit | **RM-11 FAIL.** Late HO₂ averaged 15.75 and water 6.75. | [TA and VA replay](#rm-11-source) |
| Staged cooling | **RM-12 FAIL.** Endpoint and late agreement each passed 0/3. | [TB](../runs/2026-12-29_rm12.md) |
| H₂ + OH transfer under v0.6 | **Exploratory.** Constrained rise about 1.07 eV against about 0.24 eV. | [TB scan](../runs/2026-12-29_rm12.md#what-a-direct-hydrogen-transfer-costs) |
| 5 Quantum chemistry | **QuantumH2 v0.2 offline PASS.** 512/512 simulated jobs. Hardware unrun. | [TC](../runs/2026-12-29_quantum_h2_v02.md) |
| Chemistry software | **TD replay.** Earlier records matched in the selected checks. | [TD](../runs/2026-12-29_td.md) |
| Transfer barriers | **RM-13 FAIL.** Seven path targets passed. More water sightings, fewer H₂ pairs consumed. | [VA](../runs/2026-12-29_rm13.md) |
| HO₂ tracking | **RM-14 FAIL.** The middle reset interval gave the highest count. | [VB](../runs/2026-12-29_rm14.md) |
| 5 Quantum chemistry | **QuantumHeH v0.1 offline FAIL.** 0/512 qualified. Hardware on hold and unrun. | [VC](../runs/2026-12-29_quantum_heh.md) |
| Chemistry software | Regression checks for UJ, including RM-9 starts without the native extension. | [VD](WHITEPAPER.md#which-errors-do-the-new-tests-catch) |
| Collision rates | **RM-15 PASS** on 6/7 point estimates for TRANSFER at 1,500 K. Only 6/21 precise across all three laws. | [WA](../runs/2026-12-29_rm15.md) |
| Matched encounters | **RM-16 FAIL** on returns. Six lasting waters on ATCT, none on TRANSFER. | [WB](../runs/2026-12-29_rm16.md) |
| Collision rates | **RM-17 FAIL** on 5/7 point estimates with six required. Both saddle geometries passed. | [XA](../runs/2026-12-30_rm17.md) |
| HO₂ tracking | **RM-18 PASS** on capped duration at matched bulk temperature in one starting arrangement. | [XB](../runs/2026-12-30_rm18.md) |
| H + HO₂ branching | **RM-19 FAIL** on the ratio of splits to abstractions. | [YA](../runs/2026-12-30_rm19.md) |
| OH + HO₂ rate | **RM-20 point PASS** after the port. Argon trend unresolved. | [ZA](../runs/2026-12-30_rm20.md) |
| H + HO₂ products | **RM-21 FAIL** on both split rate and branching. Reproduced byte for byte. | [ZB](../runs/2026-12-30_rm21.md) and [replay](reviews/VERIFY_ZA-ZE_Claude_2026-12-30.md) |
| Species temperatures | **RM-22 temperature PASS, buffered HO₂ FAIL, escape UNRESOLVED.** | [ZE](../runs/2026-12-30_rm22.md) |
| Nitric oxide | **RM-23 FAIL** on N + O₂. O + N₂ met both requirements. The rerun matched all four tables. | [AB](../runs/2026-12-30_rm23.md) and [verification](reviews/VERIFY_AA-AD_ZC_Claude_2026-12-30.md) |
| Electronic weights and entrance barriers | **RM-24 FAIL**, **RM-24b PASS** at 2,500 K. Isolated encounters only. | [BA](../runs/2026-12-30_rm24.md) |
| Singlet capture | **RM-25 FAIL** on rate and product ratio. | [BB](../runs/2026-12-30_rm25.md) |
| Law 15 arithmetic | **BE FAIL** on the original text. **CB PASS** on the clarified rule for every tested frame. | [BE](../runs/2026-12-30_be.md) and [CB](../runs/2026-12-30_cb.md) |
| Hot-air box | **RM-26 FAIL**. Gas rate unresolved. Seeded control made NO. | [CA](../runs/2026-12-30_rm26.md) |
| Carbon | **RM-27 FAIL HIGH** at 16.53× despite bound linear CO₂. | [CC](../runs/2026-12-30_rm27.md) |
| NO temperature dependence | **RM-28 raw PASS**, six rates and two slopes on reused data. | [DA](../runs/2026-12-31_rm28.md) and [replay](reviews/VERIFY_DA-DD_Claude_2026-12-31.md) |
| CO + OH with two saddles | **RM-27b FAIL** on slope and HOCO residence. | [DB](../runs/2026-12-31_rm27b.md) |
| H + HO₂ at 20 ps | **RM-29 low branching** at 1,500 K. No late split. | [DC](../runs/2026-12-31_rm29.md) and [scope](drafts/H_HO2_CLASSICAL_LIMIT.md) |
| Seeded gas | **RM-26b FAIL LOW**, 0.330× the predicted initial rate. | [DD](../runs/2026-12-31_rm26b.md) |
| Bent HOCO | **RM-27c FAIL** on the endpoint slope and the unresolved cold median. | [EA](../runs/2026-12-31_rm27c.md) |
| Seeded gas after one thermal draw | **RM-26c PASS** at 3,000 and 2,500 K for early net production. | [EB](../runs/2026-12-31_rm26c.md) |
| Law 15 replay | One corrected reference. Blind BE FAIL and corrected CB PASS stand. | [EC](../runs/2026-12-31_ec_REGISTRATION_ADDENDUM.md) |
| Reverse Zeldovich reactions | **RM-30 FAIL**, 2 of 4 passed. No equilibrium prediction. | [EE](../runs/2026-12-31_rm30.md) |
| Extended HOCO trajectories | **RM-27d FAIL** on the 1,000 K median alone. | [FA](../runs/2026-12-31_rm27d.md) |
| Reversible nitrogen barrier | **RM-31 PASS** on isolated rates and balance. The N + O₂ slope was 47% too steep. | [FB](../runs/2026-12-31_rm31.md) |
| H + HO₂ | **Shortfall confirmed** for these laws. Errors in exit energies may contribute. | [FC](drafts/H_HO2_CLASSICAL_LIMIT.md) |
| Gas past peak NO | **RM-32 INCONCLUSIVE** for equilibrium after heating above 8,000 K. | [FE](../runs/2026-12-31_rm32.md) |
| Heat bath and NO | **RM-33 INCONCLUSIVE**. Counts and temperatures passed, with zero qualifying exchanges. | [GA](../runs/2026-12-31_rm33.md) |
| Carried electronic state | **RM-34 PASS**. All 12 kinetic checks and 64 exact returns. | [GB](../runs/2026-12-31_rm34.md) |
| Law 21 clean-room replay | **GC PASS**. All 320 local cases and 64 round trips matched. All 20 changes detected. | [GC](../runs/2026-12-31_gc_clean_room.md) |
| Fresh HOCO sample | **RM-27e INCONCLUSIVE** against the literature despite passing rates and slope. | [GE](../runs/2026-12-31_rm27e.md) |
| Hot exchange cell | **RM-35 PASS** for opposite starts at 4,500 K. Cooler gas still open. | [HA](../runs/2026-12-31_rm35.md) |
| Independent law 22 replay | **HB PASS** on 66,624 blocks and 24/24 faults. | [HB](../runs/2026-12-31_hb_clean_room.md) |
| Mixed H/O/C/N gas | **RM-36 FAIL**. Only 8/12 counts passed. | [HC](../runs/2026-12-31_rm36.md) |
| Combined test 4 | **RM-37 PASS** on two ion oscillations. Contact unscored. | [HE](../runs/2026-12-31_rm37_chem_em.md) |
| Lower-temperature cell | **RM-38 PASS** at 3,000 and 3,500 K. Master equation unscored. | [IA](../runs/2026-12-31_rm38.md) |
| Screened mixture | **RM-36b FAIL** on four counts. | [IB](../runs/2026-12-31_rm36b.md) |
| Ion pair | **ChemistryEM replay PASS**, **RM-39 FAIL** on drift. | [IC](../runs/2026-12-31_rm39.md) |
| Prepared HOCO | **RM-27f FAIL** on rates, **INCONCLUSIVE** on product fractions. | [IE](../runs/2026-12-31_rm27f.md) |
| Four paired boxes | **RM-36c FAIL**, 9/12 under both laws. | [JA](../runs/2027-01-01_rm36c.md) |
| Colder NO cell | **RM-38b FAIL** at 2,500 K. | [JB](../runs/2027-01-01_rm38b.md) |
| Ion pair with smaller steps | **RM-39b PASS** at both spacings. | [JC](../runs/2027-01-01_rm39b.md) |
| HOCO escape | **RM-27g FAIL**. Product fractions passed twice, one **INCONCLUSIVE**. | [JE](../runs/2027-01-01_rm27g.md) |
| Methane and ammonia | **Demonstration** in four enriched chambers. | [PR 151](https://github.com/ChapmIndustries/simulation-theory/blob/769fa898d611b0726d5f98d76c1bc491acd23515/runs/2027-01-01_nature_chamber.md) |
| Mixture attribution | **RM-36d diagnosis**, four exact replays. Law 25 remains experimental. | [KA](../runs/2027-01-01_rm36d.md) |
| HOCO reference | **RM-27h ZPE-stripped RRKM PASS**, quantum **FAIL** retained. | [KB](../runs/2027-01-01_rm27h.md) |
| Capture convergence | **RM-40 PASS**, three grids and 32/48 head-on captures. | [KC](../runs/2027-01-01_rm40.md) |
| Valence reproduction | **Original text FAIL**, all differences explained. | [KE](../handoff/patches/KE_valence_clean_room_2027-01-01b/2027-01-01_valence_clean_room.md) |
| Persistent products | **RM-36e FAIL**, 10/12 replay, 11/12 held out. | [LA](../runs/2027-01-01_rm36e.md) |
| Methane abstraction | **RM-41 FAIL**, all three channels. | [LB](../handoff/patches/LB_2027-01-01c/runs_2027-01-01_rm41.md.txt) |
| Classical 2D capture | **RM-42 PASS** through tick 720. See RM-45 for later times. | [LC](../runs/2027-01-01_rm42.md) |
| Binding energies | **RM-43 FAIL**, acetylene 30.9% low, two identities lost. | [LE](../handoff/patches/LE_2027-01-01c/runs_2027-01-01_rm43.md.txt) |
| Prepared structures | **RM-44 PASS** for static atomization only, 8/8, 4.59% mean absolute percentage error. | [MA, PR 151 patch](../handoff/patches/MA-ME_2027-01-01d/0001-land-MA-ME-on-PR151-7f1ba65.patch) |
| NO balance | **RM-36f FAIL** on isolated loss rates. N + OH formation short in both panels. | [MB](../runs/2027-01-01_rm36f.md) |
| Late capture | **RM-45 primary FAIL** on completion. All four controls passed. | [MC](../runs/2027-01-01_rm45.md) |
| Methane barriers | **RM-46 FAIL** for the joint rate explanation on law 27. | [ME, PR 151 patch](../handoff/patches/MA-ME_2027-01-01d/0001-land-MA-ME-on-PR151-7f1ba65.patch) |
| Carbon chemistry | [**Static energies only until fixed**](#why-restrict-the-rule-to-static-energies). Exact agreement on 100 starting frames cannot resolve excessive HOCO binding. | [NB](https://github.com/ChapmIndustries/simulation-theory/blob/3870a0bd73f476bd6ca9c1f85c25b81e32265f14/handoff/patches/NA-NB_2027-01-01e/0002-Land-NB-CONTRACT_BondOrderValence_v0.1-clean-room-im.patch#L1922-L1945) and [NF](reviews/REVIEW_NF_Grok_2027-01-01e.md) |
| Methane rates | **RM-47 FAIL** for all three joint checks under both rules. | [NA](#what-did-fitting-the-methane-barriers-change) |
| NO after slower removal | **RM-36g FAIL**, 11, 16 and 14 versus 16–63 each. **OA PASS** on the replay. | [NC](#did-slower-no-loss-restore-the-count) and [OA](../runs/2027-01-02_oa.md) |
| CO entry | **RM-48 static PASS**, law 31 experimental. No reaction-rate evidence. | [OB](#what-did-the-co-entry-repair-change) |
| Ammonia and HOCO | **RM-51 and RM-54 FAIL**. The lower ammonia barrier under law 32 leaves both saddle sets incomplete. | [PC](#how-high-is-the-barrier-for-ammonia) and [QC](#what-did-law-32-fix) |
| Free nitrogen | **RM-52 and RM-55 FAIL**. Hydrogen transfer appeared under law 33. Atomic-N recombination and NO totals still miss. | [PE](#what-removed-the-free-nitrogen) and [QE](#did-law-33-leave-enough-free-nitrogen) |
| Offset absorbers | **RM-45b dynamics and net return PASS. Pulse FAIL** at all three widths. | [NE](../runs/2027-01-01_rm45b.md) |
| Resistive boundary | **RM-45c PASS**, including both wave tests and capture at 293 in three planar boxes. | [OE](../runs/2027-01-02_rm45c.md) |
| Added forces | **AC zero differences** on 96 selected paths. No rate inference. | [Replay](../runs/2026-12-30_ac.md) |
| Independent replay | **XD FAIL** on the starting draws. **YC 456/456** on status and product mask with supplied starts. | [XD](../runs/2026-12-30_xd.md) and [YC](../runs/2026-12-30_yc.md) |
| Chemistry software | YD caught all four UP changes. [ZC](https://drive.google.com/file/d/1Mva6XexEwmQm1BnhyUiyFucJBepVPPD9/view?usp=drivesdk) caught the seven UR changes on its own base. | [YD](https://drive.google.com/file/d/1FvPflc7o9PTMBfSmMvNoEygpAnAqlEx8/view?usp=drivesdk) and [UR](reviews/REVIEW_XA-XD_Collection_UR_Grok_2026-12-30.md) |
| Software review | AC caught all three UT changes. [BC](https://drive.google.com/file/d/1XR_AKCaGzjXUtf8YRlUgtHRUdjtFsPWw/view?usp=drivesdk) detected six specified UV edits. [CB](../runs/2026-12-30_cb.md#grok-ux-mutations) added checks for all five UX edits. Six different edits escaped [CF’s targeted set](reviews/REVIEW_BA-BE_Collection_CF_Grok_2026-12-30.md). | [UT follow-up](../runs/2026-12-30_ac.md#three-ut-mutations) and [UV](reviews/REVIEW_ZA-ZE_Collection_UV_Grok_2026-12-30.md) |
| Follow-up tests | [CF regression cases](../tests/test_cf_survivors.py) cover six earlier edits. [EC’s boundary tests](WHITEPAPER.md#which-reference-is-live) address the three remaining DF cases. [FC](../runs/2026-12-31_fc.md) caught five earlier EF edits with and without compiled code. [FF](#what-did-ff-and-fg-review) detected 13 different edits. | [DF and DG](#what-did-df-and-dg-review) and [EF and EG](#what-did-ef-and-eg-review) |
| 5 Gauge walk | **WE-AB-3 offline PASS** for the sign of a quarter-turn. YC independently reproduced the result. Hardware on hold and unrun. | [XC](../runs/2026-12-30_gauge_walk_hw3.md) and [YC](../runs/2026-12-30_yc.md) |
| 5 Gauge walk | **WE-AB-4 offline PASS** with zero differences in AA. [BC](../scripts/hw4_preflight.py) cleared the numerical screen. [CE](../runs/2026-12-30_hw4_ce.md) kept both the probe and hardware run on **HOLD**. | [ZD](../runs/2026-12-30_gauge_walk_hw4.md) and [AA](../runs/2026-12-30_gauge_walk_hw4_AA_GO_HOLD.md) |
| 5 Quantum chemistry | **QuantumHeH v0.2 offline FAIL.** 0/512 qualified. Hardware on hold and unrun. | [WC](../runs/2026-12-29_quantum_heh_wc.md) |
| 3–5 Radiating walk | **HD replay PASS.** Two 32-step histories matched at every height. | [Ledger record](../runs/2026-12-27_radiate_ledger.md) |
| 3–5 Independent replay | **IC FAIL.** Undefined total. The separate support-inclusive check matched 4,299 heights. | [IC](../runs/2026-12-27_radiate_ledger_cleanroom.md) |
| 3–5 Corrected replay | **JB PASS.** All 4,299 heights matched with support included. The earlier IC verdict stands. | [JB](../runs/2026-12-27_radiate_ledger_cleanroom2.md) |
| 3 Local replication | **ID PASS on loopback.** All 192 clean steps and four recoveries agreed. Two hosts pending. | [ID](../runs/2026-12-27_replica_runner.md) |
| 5 Gauge walk | **Rehearsal PASS.** Fake Torino missed both flux targets. **Fez science PASS** on one archived job. ED agrees. Provider origin unverified. | [WE-AB-1](../runs/2026-12-27_WE-AB-1_ibm_fez.md), [ED](../runs/2026-12-27_ED_WEAB1_comparison.md) |
| 5 Position register | **[FE local PASS](../runs/2026-12-27_FE_second_builder.md). Hardware registration frozen.** [Retry guard, schema, seed and forecasts covered offline](../tests/test_weab2_live.py). Awaiting one Fez run. | [WE-AB-2](../runs/2026-12-27_WE-AB-2_REGISTRATION.md), [earlier draft](../runs/2026-12-27_WE-AB-2_REGISTRATION_DRAFT.md) |
| 5.1 and 5.3 Walks and replay | Basic walk and independent record checks passed. Interference split | [Evidence §5](ROADMAP_EVIDENCE.md#phase-5), [Kingston](../runs/2026-12-13_walk_momentum_ibm_kingston.md) and [Fez](../runs/2026-12-14_walk_momentum_v2_ibm_fez.md) |
| 5.2 Schwinger model of charges on a line | Noise rehearsal passed 17 of 17 with little room on the limiting checks. **Both hardware runs were registered FAIL.** On each, 16 of 17 checks passed and one failed. Kingston (2026-12-23) missed tick-4 density, 0.040 against 0.037, with every field and closeness check passing. Fez (2026-12-24) missed tick-6 distance, 0.096 against 0.080. Both IDs are closed. [Both v3 reviews](#two-different-hardware-decisions) are in. The [revised plan](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) remains DRAFT after a [freeze recommendation](../runs/2026-12-26_schwinger_v3_FREEZE.md). | [Kingston](../runs/2026-12-23_schwinger_v1_ibm_kingston.md), [Fez](../runs/2026-12-24_schwinger_v2_ibm_fez.md) and [classical control](../runs/2026-12-24_schwinger_noise_v1_RESULT.md) |
| 5 Supplier influence and registration | No changed outcomes in paired tests. Six simulated blocks replayed with real, already published pulses. Advance publication remains unproved | [Paired tests](../runs/2026-12-17_qblock_steer_v7.md) and [registration](../runs/2026-12-17_qblock_registration6_beacon_attack.md) |
| 5 Hardware rules | Initial 23 tests passed. Revised suites passed 72 including refusal of edited counts. Simulated device only | [First draft](../runs/2026-12-18_qrg6_hardware_profile.md) and [revision](../runs/2026-12-19_qrg6_hw_v0.2.md) |
| 5 Independent retrieval | 46 offline tests. No live read, new job or registered hardware block | [Rehearsal](../runs/2026-12-19_ibm_readonly_rehearsal.md) |
| 6.1 Timed visit and independent article review | Both unrun | [Evidence §6](ROADMAP_EVIDENCE.md#phase-6) |
| 6 Light & plasma | Offline browser check passed. All four trajectories agreed with Python. [XC](../runs/2026-12-25_viewer_em.md) added 216 starts to automated checks. | [VE](../runs/2026-12-25_explorer_lesson8.md) |
| 6 Walker feedback | Detector swap and first arrivals reproduced offline. No learning outcome measured. | [YE-1](../runs/2026-12-26_explorer_lesson9.md) |
| 6 Recoil | **PASS.** Seven examples agreed across 40 frames. Tab 10 shows recoil. Timed visits remain open. | [ZE-1](../runs/2026-12-26_explorer_lesson10.md) |
| 6 Walk plasma | **Reproduction PASS, predictions FAIL.** Lesson 11 matched the integer traces. Two predictions missed their targets. | [AE-1](../runs/2026-12-26_explorer_lesson11.md) |
| 6 Walk waves | **PASS.** Lesson 12 matched four XB-4 histories. | [BE-1](../runs/2026-12-26_explorer_lesson12.md) |
| 6 Light cutoff | **PASS.** Lesson 13 reproduced the four driven histories. That release had 42 questions. | [CE-2](../runs/2026-12-26_explorer_lesson13.md) |
| 6 Turning light and crossed fields | **Reproduction PASS.** Lessons 14 and 15 brought the quiz to 48 questions. With lesson 16 on molecules, the quiz is now on tab 17. Independent source review and timed visits remain open. | [FD](../runs/2026-12-27_explorer_fd.md) |

The [schedule test](../runs/2026-12-16_qblock_chain5_review_fixes.md) with 16 schedules hit the target 98.20% of the time with late choice versus 22.10% with early registration. The first review found 12 faults, three blocking. Eleven have tested fixes. The second found 11 more, four blocking. See the [review accounting](ROADMAP_EVIDENCE.md#review-accounting).
