diff --git a/docs/WHITEPAPER.md b/docs/WHITEPAPER.md
index 4ef0a96..dd76753 100644
--- a/docs/WHITEPAPER.md
+++ b/docs/WHITEPAPER.md
@@ -6,3 +6,3 @@

-**White paper v1.0.15** · 2026-12-20 · Editorial revision of v1.0 with no new experimental replication. See Appendix D for changes and credits.
+**White paper v1.0.16** · 2026-12-20 · Editorial revision of v1.0 with no new experimental replication. See Appendix D for changes and credits.

@@ -16,3 +16,3 @@
 >
-> In our flat test world, this shortcut gave exactly the same answer as computing the whole grid. We also tested how closely the fluid follows theory. Some predictions failed. A faithful record lets us investigate why, without assuming our own universe runs this way.
+> On our two-dimensional grid, we computed only the region that could affect the observation. At the chosen place and time, the particles and their directions matched the full-grid calculation exactly. We also tested how closely the fluid follows theory. Some predictions failed. A faithful record lets us investigate why, without assuming our own universe runs this way.

@@ -145,5 +145,5 @@

-Two fluid predictions failed the tests we set in advance. In a separate experiment we watched ripples in the fluid’s velocity fade. As we increased the distance between crests, viscosity (resistance to flow) rose faster than predicted over one range and then levelled off. As the box grew, **stress memory** changed less than predicted. It measures how closely internal forces at one moment track those at a later moment. Section 4.1 explains both failures.
+Two fluid predictions failed the tests we set in advance. First, we watched ripples in the flow fade. As the distance between crests grew, viscosity (resistance to flow) rose faster than predicted over one range and then levelled off. Second, increasing the box size changed **stress memory** less than predicted. Stress memory measures how closely internal forces at one moment track those at a later moment. Section 4.1 explains both failures.

-The **position-distribution test** asks how often a particle ends up at each location. It passed on two IBM processors. A stricter **interference-sensitive test** checks for a pattern produced when quantum paths reinforce or cancel each other. It passed on one processor and failed on the other.
+On IBM quantum computers we ran a different experiment, a **quantum walk** in which a single particle hops along a line. Both processors passed the **position-distribution test**, which checks how often the particle lands at each spot. Only one passed the stricter **interference-sensitive test**, which checks for the pattern made when paths reinforce or cancel each other. The other failed.

@@ -264,3 +264,3 @@

-We can call that computational limit c = 1 in lattice units.
+We borrow the letter physicists use for the speed of light and write the grid’s speed limit as c = 1 (one cell per tick).

@@ -429,3 +429,3 @@

-Observers moving steadily relative to each other see slightly different fluid behavior in this model. That small departure from Galilean invariance is one limitation. We also need to average measurements to reduce noise. The model reaches only modest Reynolds numbers, which limits its use for strongly turbulent flows.
+If you watch the flow from a steadily moving train, the laws of fluid motion should be the same as on the platform. This principle is called **Galilean invariance**. Our model departs slightly from it. We also have to average measurements to reduce noise. The **Reynolds number** compares inertia with the damping effect of viscosity. Our model reaches only modest values, which limits how much turbulence we can study.

@@ -447,3 +447,3 @@

-The measured sound speed was 0.7078 ± 0.0013 cells per tick. The theory of this lattice gas predicts 1/√2 ≈ 0.7071 cells per tick.
+To predict the sound speed, look at how fast particles move along the wave’s direction. Averaging the square of that component over the six equally spaced directions gives 1/2. Its square root gives the predicted sound speed of 1/√2 ≈ 0.7071 cells per tick. We measured 0.7078 ± 0.0013 cells per tick.

@@ -457,3 +457,5 @@

-We measured how fast a ripple in the flow faded, using cells for distance and ticks for time. At the first wavelength we found a viscosity of 0.692 ± 0.011 in those units. That is about 4% above the **Boltzmann estimate** of 0.665, a textbook calculation that treats successive collisions as unrelated. A longer ripple gave 0.7024 (about 5.6% high). At the longest wavelengths the values levelled off near 0.704 (5.9% high). See Appendices A and F.
+A longer ripple spans more cells, so it lets us ask whether the grid gives the same resistance to flow at different scales. We timed how fast ripples faded, measuring distance in cells and time in ticks.
+
+At the first wavelength we found a viscosity of 0.692 ± 0.011, about 4% above the **Boltzmann estimate** of 0.665. That estimate treats successive collisions as unrelated. A longer ripple gave 0.7024 (about 5.6% high). At the longest wavelengths the values levelled off near 0.704 (5.9% high). See Appendices A and F.

@@ -463,2 +465,4 @@

+**Prediction only.** What if a pair of particles carries a memory of earlier collisions? A [pair-correlation calculation](research/excess_viscosity_v0.1.md) predicts a running viscosity of 0.6979 through 64 ticks. This sums stress memory over time and measures something different from the fading of a long ripple. The [registration is a draft](../runs/2026-12-20_excess_viscosity_REGISTRATION_DRAFT.md). The test has not run.
+
 **Directional viscosity — demonstrated**
@@ -539,3 +543,3 @@

-The seed identifies the run, the tick tells us when and the coordinates tell us where. Combining all three into a fingerprint lets any computer repeat the choice using one bit of that fingerprint. We aim for a fair coin toss whenever a collision needs a choice. Even if the two outcomes are equally likely, knowing one toss might still help predict another. We have no proof that the choices are independent. An auditor can recompute one cell's collision step and its streaming step separately from the published post-collision and post-streaming states.
+The seed identifies the run, the tick tells us when and the coordinates tell us where. Every computer combines all three into the same fingerprint and reads the last binary digit of its first byte. A 0 turns the pair one step around the hexagon in the direction of decreasing channel numbers. A 1 turns it the other way. We aim for a fair coin toss whenever a collision needs a choice. Even if the two outcomes are equally likely, knowing one toss might still help predict another. We have no proof that the choices are independent. An auditor can recompute one cell's collision step and its streaming step separately from the published post-collision and post-streaming states.

@@ -594,7 +598,7 @@

-The challenge is preventing manipulation.
+In software tests, a supplier could steer the result by choosing which attempts to report, so we changed how the simulation picks what happens next.

-A supplier might generate many acceptable measurement sets, choose a favorable one, cancel an unfavorable attempt, or delay submission.
+A **state** is one possible arrangement of the particles and field. A **retry** lets the supplier discard an unwanted result and try again.

-The project has tested five successive chain designs.
+We tested five successive designs in software. Each range shows how often the supplier got its preferred state, first with a single attempt or choice and then with the extra chances shown. For example, 0.2225 means 22.25% of trials. [Appendix C](#attack-measurements-and-design-changes) gives the trials and limits.

@@ -603,3 +607,3 @@
 | Choice of measurements | A supplier could construct acceptable measurements that selected any of six states. | All six states selectable |
-| Retries | Measurement selection and retry behavior remained exploitable. | Ten retries: 0.2225 to 0.9385 |
+| Retries | The supplier could discard a loss and start again. | Ten retries raised the target share from 0.2225 to 0.9385. |
 | Dated commitments | A submission could falsely appear to have been registered earlier. | Sixteen candidates: 0.250 to 0.9925 |
@@ -608,3 +612,3 @@

-These are results of adversarial software experiments, not demonstrations of attacks against a live hardware-backed production chain. Each range is the lowest and highest probability of a chosen outcome that the tested cheat could reach within its retry or selection budget (scripts, seeds and trial counts in Appendix C).
+These tests used simulated measurements. We have yet to test a live chain backed by quantum hardware.

@@ -638,3 +642,3 @@
 - The project added checks for advance registration. They currently accept only simulated measurements. Draft rules for accepting hardware evidence arrived on 18 December and are under independent review.
-- Could a supplier change the outcome? We tried nine ways to cheat with simulated measurements and a fixed schedule, both with and without registration. For each strategy in each setup, we compared 500 pairs of honest and manipulated runs using identical pulses. No pair differed. For each strategy at each tested step, the one-sided 95% upper confidence bound on the gain was 0.6% per block. This says nothing about other strategies or live hardware (Appendix C).
+- With the schedule fixed, none of the tricks we tried changed the outcome in a paired comparison. Other tricks and live hardware remain untested here. See [how much gain the trials could miss](#supplier-tests) in Appendix C.
 - The hardware runner now records a provider job ending in `ERROR` or `CANCELLED` as an `ERROR` outcome. Each journal event type accepts exactly its specified fields.
@@ -722,3 +726,3 @@

-*In plain words: two honest computers must get exactly the same answer, down to the last bit, or nobody can check anybody. So every rule uses whole numbers only, and randomness comes from a published seed. The proof that this works is that four separately written programs produce identical fingerprints for every block.*
+*We replayed the same records in four independently written programs and got matching fingerprints after fixing a bug. That agreement lets one computer check another’s work down to the last bit.*

@@ -731,3 +735,3 @@

-How do we know the tests are demanding enough? In 300 random chains, 5 exposed a bug the published examples missed. The fingerprint routine processes data in chunks of 128 bytes. When the input filled an exact number of chunks, the C program sometimes produced the wrong fingerprint. We fixed it and added a test all four ledgers must pass. The automated checks cover Python 3.11 to 3.13 and 1,000 blocks recorded on another machine. The graphics processor (GPU) engine is still unbuilt. Appendix C gives the implementation details.
+Random tests caught a mistake the published examples missed. The fingerprint routine reads the message in fixed chunks of 128 bytes and must mark the last chunk as final. When no bytes were left over, the C program sometimes produced the wrong fingerprint. We fixed it and added a test all four ledgers must pass. The graphics processor (GPU) engine is still unbuilt. See [replay checks](#replay-checks) in Appendix C.

@@ -759,3 +763,3 @@

-A **source** supplies data from the previous tick, a **worker** computes the next tick for a region and an **auditor** checks the work.
+A **source** supplies data from the previous tick, a **worker** computes the next tick for a region and an **auditor** checks the work. In our simulations a second worker helped catch errors, but that protection largely disappeared when the workers teamed up.

@@ -776,3 +780,3 @@
 |---|---|
-| Can a second worker help? | In the network simulation, the catch rate fell from 28% to 4.5% per tick when every duplicate joined the cheater's group. Predictions fell within the 95% intervals. |
+| Can a second worker help? | In the network simulation, the catch rate fell from 28% to 4.5% per tick when every duplicate joined the cheater's group. See [Appendix B](#appendix-b-the-proof-of-simulation-experiments-in-the-order-they-were-run) for the comparison with predictions. |
 | Can a late discovery be repaired? | Recomputing only changed cells in the box pilot took 0.04% to 14% of a full replay. Cone claims still lack this repair. |
@@ -780,7 +784,7 @@
 | Could a duplicate collect pay by copying? | Yes. A second worker copied the first worker’s public fingerprint without doing the work. Detection fell from 29% to 6% per tick. We kept the first worker’s detailed results private until the check ended and made the second worker show how the sampled cells matched its own fingerprint. With an honest worker replacing a copier who failed that check, detection returned to 29%. |
-| Can we tell who checked the inputs? | In the 256-cell incentives test, checking consumed 78% of the cost for a worker keeping no local state. Skipping it leaves no trace in the answer. Planted errors can deter trust in one source at a high enough bond, but never caught the worker comparing two sources. |
-| Who pays for false inputs? | Sources sign their replies. In the 256-cell test the lying source’s deposit covered refunds in 489 of 489 cases where bad data cost a worker its deposit. None of the forged claims succeeded (0 of 1,200). About 70% of wrong regions still became final when workers skipped checks. |
+| Can we tell who checked the inputs? | A worker without a saved copy of the previous tick had to fetch its inputs afresh. In the 256-cell incentives test, checking those inputs accounted for 78% of that worker’s cost. Skipping it leaves no trace in the answer. Planted errors can deter trust in one source at a high enough bond, but never caught the worker comparing two sources. |
+| Who pays for false inputs? | Each source signs its reply so a worker can prove who supplied bad data. In the 256-cell test the lying source’s deposit covered refunds in 489 of 489 cases where bad data cost a worker its deposit. None of the forged claims succeeded (0 of 1,200). About 70% of wrong regions still became final when workers skipped checks. |
 | What deposit deters a lying source? | The required bond grows with the gain, the fee and the risk of a late claim. Holding fees back failed to reduce it. Nine identities taking turns kept every fee. |
 | Can programs recover from failures? | Three programs on one computer passed 14 of 14 registered checks. A stopped worker recovered its claim 300 times out of 300. With authenticated messages, 600 of 600 attacked ticks ended unharmed. Separate machines remain untested. |
-| Did the rewards cover costs? | The settlement test spent 8,517 credits per 256-cell region against 7,500 issued. Paying auditors raised issuance to 9,045 and covered costs. At those prices verification cost 16.6 times a bare recomputation. An honest worker broke even only below about a 1.35% crash rate. |
+| Did the rewards cover costs? | The settlement test spent 8,517 credits per 256-cell region against 7,500 issued. When the system also paid auditors, it issued 9,045 credits in total and covered costs. At those prices verification cost 16.6 times a bare recomputation. An honest worker broke even only below about a 1.35% crash rate. |
 | Can someone willing to lose money still cheat? | Yes. Appendix B calculates the expected price of each wrong region that becomes final. |
@@ -817,2 +821,4 @@
 ### 7.3 Lazy light-cone rendering (the "infinite cosmos")
+We followed moving views across the grid and found we could discard the interior of each past light cone without repeating work. The prototype saved memory but ran more slowly.
+
 Because of locality, the state of a region of radius R at tick t depends only on genesis within radius R + t. So:
@@ -825,3 +831,3 @@
   - After T ticks, the stored cell count matched the formula exactly. The count grows roughly as T squared. Keeping the whole cone takes roughly T cubed cell states. At T = 128 the whole cone took 13 times as many stored bytes. Peak memory tracked by the prototype fell by a factor of 4.1 because temporary calculations needed about four times the space of the saved layers.
-  - We also measured how quickly the byte count grew. A power of 2 means growth with the square of time. We measured 1.89 for the layers and 2.44 for full storage. Full storage **failed** the registered test requiring a power above 2.5 over this range.
+  - Keeping everything used more bytes, but the byte count grew more slowly than we predicted. That growth test **failed** even though the shortcut saved space. See [storage growth](#storage-growth) in Appendix C.
   - The NumPy prototype took about 60% longer. To revisit a discarded tick we must start again from the initial state or a saved frame (Appendix C).
@@ -848,3 +854,3 @@

-**What we measured.** All ten registered checks passed. With 64 checks per 40,000-cell region, auditors used 0.941% as many tie-bit hashes as workers, meeting the roadmap target. Counting all hashes, including fingerprint proofs, raised that to 1.305%. The first tested size below 1% on that measure was 57,600 cells (0.922%). The exact crossover remains unknown.
+**What we measured.** We set a target of less than 1% so that checking collision choices would cost little compared with making them. With 64 spot checks per 40,000-cell region, auditors used 0.941% as many hashes as workers for those choices. Counting all hashes on both sides, including those for choosing cells and proving they belong to the published Merkle tree, raised the ratio to 1.305%. The first tested size below 1% on that measure was 57,600 cells (0.922%). The exact crossover remains unknown. All ten registered checks passed.

@@ -871,3 +877,3 @@
 - **A grid can give away its directions.** The laws of physics look the same in every direction and for observers moving at different constant velocities (Lorentz invariance). A grid breaks that symmetry at small scales. Hexagonal or weighted grids can look direction-independent for long waves to a first approximation, but the symmetry is still incomplete.
-  - How big could one such effect be? The Fermi telescope timed light from gamma-ray burst GRB 090510. Suppose each equal increase in a light particle’s energy changes its speed by the same amount. Then the energy scale governing that change must exceed about 1.2 times the Planck energy, an extremely high reference energy derived from fundamental constants (Abdo et al., Nature 2009).
+  - Could higher-energy light travel a little more slowly and arrive later? The Fermi telescope timed light from gamma-ray burst GRB 090510. If the slowdown grows in direct proportion to energy, the timing leaves room for only a tiny effect. Physicists describe its strength using an energy scale where a larger scale means a smaller delay. That scale must exceed about 1.2 times the Planck energy, a reference energy derived from fundamental constants (Abdo et al., Nature 2009).
   - This limit applies only to particular models of how the symmetry might break. The comparison with our grid is an analogy. Our cells are enormously larger than the Planck length, so the grid leaves large effects by design. Measuring those effects is part of the lesson.
@@ -999,3 +1005,3 @@

-Section 6.2 gives the present answers. Read the figures below by experiment. A one-time hash signature signs one message per key using fingerprints. Loopback means that programs on the same computer talk through its network interface.
+Section 6.2 gives the present answers. Read the figures below by experiment. A one-time hash signature signs one message per key using fingerprints. Loopback means that programs on the same computer talk through its network interface. In the network test, predicted catch rates fell within the measured 95% intervals.

@@ -1021,3 +1027,17 @@

-**Sections 5 and 7.** The C ledger (`impl/c/stledger.c`) shares no code and implements BLAKE2b independently. Automated checks run C with runtime error detectors (sanitizers). JavaScript runs in the explorer. Grok implemented Go from SPEC_CoreLedger and the lattice-gas contract alone, reproducing every ledger rule from the text.
+### Supplier tests
+
+With and without advance registration, we tried nine strategies using simulated measurements and a fixed schedule. For each strategy in each setup, we compared 500 pairs of honest and manipulated runs. Each pair shared the same public pulses and produced matching outcomes. For each strategy at each tested step the one-sided 95% upper confidence bound on the gain was 0.6% per block ([run note](../runs/2026-12-17_qblock_steer_v7.md)).
+
+### Storage growth
+
+A power of 2 means stored bytes grow with the square of elapsed ticks. We measured 1.89 for the two outer layers and 2.44 for the whole cone. Full storage failed the registered requirement of a power above 2.5 over the tested range. The test concerned bytes, while the exact formulas count cell states.
+
+### Replay checks
+
+Of 300 random chains, 5 exposed the C fingerprint bug. Automated checks cover Python 3.11 to 3.13 and 1,000 blocks recorded on another machine.
+
+### Implementation details for sections 5 and 7
+
+The C ledger (`impl/c/stledger.c`) shares no code and implements BLAKE2b independently. Automated checks run C with runtime error detectors (sanitizers). JavaScript runs in the explorer. Grok implemented Go from SPEC_CoreLedger and the lattice-gas contract alone, reproducing every ledger rule from the text.

@@ -1744,3 +1764,5 @@

-**Changes since v1.0.14 (2026-12-20).** Explained uncertainty, fluid tests, quantum evidence, audit roles, memory use, Ethereum costs and symmetry limits. Added collision and cone diagrams, moved run references to Appendix C and qualified the grid comparison timing by computer. ChatGPT, brief BU, following Gemini’s newcomer review and Grok’s timing check. No earlier experimental result changed. Added by Claude on landing: the registered Q2 follow-up result (INCONCLUSIVE, hint not reproduced) in the residual-stress entry.
+**Changes since v1.0.15 (2026-12-20).** Clarified the examples and moved statistical details to Appendices B and C. Linked the residual-stress pilot and follow-up, added the sparse-index timing and distinguished the untested viscosity prediction from measurements. ChatGPT, brief CF, following Gemini’s newcomer review and Grok’s request.
+
+**Changes since v1.0.14 (2026-12-20).** Explained uncertainty, fluid tests, quantum evidence, audit roles, memory use, Ethereum costs and symmetry limits. Added collision and cone diagrams in the repository, moved run references to Appendix C and qualified the grid comparison timing by computer. ChatGPT, brief BU, following Gemini’s newcomer review and Grok’s timing check. No earlier experimental result changed. Added by Claude on landing: the registered Q2 follow-up result (INCONCLUSIVE, hint not reproduced) in the residual-stress entry.

@@ -2138,3 +2160,8 @@

-**Residual stress pilot (2026-12-20) — registered, then run: INCONCLUSIVE** (`runs/2026-12-20_fhp_residual_stress_REGISTRATION.md`, result `runs/2026-12-20_fhp_residual_stress.md`). Over 256 seeds per box size, the modelled slow-mode part changed strongly between the 64- and 128-wide boxes, but none of the three residual terms showed a box-size difference above three standard errors (largest 2.2); the parts add up to the total to about 1e-19. So the missing piece of the failed stress-tail prediction was not found in the residual stress at this precision. **Follow-up (registered, then run: INCONCLUSIVE;** `runs/2026-12-20_q2_followup_REGISTRATION.md`, result `runs/2026-12-20_q2_followup_main.md`**).** The largest hint, the ordered residual-then-modelled term at 2.2 standard errors, was re-tested on 3,408 fresh seeds with a two-hour budget fixed in advance: the box-size difference came out at -0.55e-6 ± 0.74e-6, the opposite sign and well within noise. Neither an effect nor equivalence at the registered 10% margin was shown, and the original hint was not reproduced. The pilot builds on `experiments/fhp_tail_fourpoint.py`. Does the stress left unexplained track itself over time (autocorrelation)? Does it track the part we modeled (cross-correlation)? (`runs/2026-12-12_fhp_viscosity_prereg.md`, `runs/2026-12-12_fhp_viscosity_sources.md`, `runs/2026-12-12_fhp_tail_box3.md`, `runs/2026-12-13_fhp_tail_measured.md`, `runs/2026-12-13_fhp_tail_fourpoint.md`)
+**Residual stress (Q2, 2026-12-20).** Both registered tests were **INCONCLUSIVE**. Does the stress our model explains at one time track the unexplained stress later (RQ)? We compared the 128-wide box with the 64-wide box, subtracting the smaller box’s value.
+
+- [Pilot](../runs/2026-12-20_fhp_residual_stress.md) ([plan](../runs/2026-12-20_fhp_residual_stress_REGISTRATION.md)). The largest hint was the RQ difference at +2.21 standard errors, reported as 2.2 in the original summary.
+- [Follow-up](../runs/2026-12-20_q2_followup_main.md) ([plan](../runs/2026-12-20_q2_followup_REGISTRATION.md)). With 3,408 fresh seeds and a two-hour budget set in advance, the same difference was -0.55e-6 ± 0.74e-6. The sign reversed and the hint did not reproduce. The data established neither a difference nor equivalence within the registered 10% margin.
+
+In the pilot, with 256 seeds per box size, the modelled slow modes changed strongly with box size. None of the three residual terms cleared three standard errors (largest 2.2). The parts summed to the total to within about 1e-19. The missing contribution remains unexplained. The pilot builds on `experiments/fhp_tail_fourpoint.py`. It tested whether unexplained stress tracks itself over time (autocorrelation) or the modelled part (cross-correlation). (`runs/2026-12-12_fhp_viscosity_prereg.md`, `runs/2026-12-12_fhp_viscosity_sources.md`, `runs/2026-12-12_fhp_tail_box3.md`, `runs/2026-12-13_fhp_tail_measured.md`, `runs/2026-12-13_fhp_tail_fourpoint.md`)

@@ -2158,4 +2185,6 @@

-**Reported changes (2026-12-20) — registered, then run: correctness PASS, speed FAIL** (`runs/2026-12-20_dirty_set_REGISTRATION.md`, result `runs/2026-12-20_dirty_set.md`). Letting the collision rule report which cells changed gave exactly the right cells and roots on every tick, and a single omitted cell was caught. It was not faster: on the sparse world it took about 0.7% longer than scanning, because comparing two 256 by 256 grids takes only a few microseconds or less (it depends on the computer). The remaining cost that grows with the grid is copying it and the full-length masks inside the tree, so we keep scanning.
+**Reported changes (2026-12-20) — registered, then run: correctness PASS, speed FAIL** (`runs/2026-12-20_dirty_set_REGISTRATION.md`, result `runs/2026-12-20_dirty_set.md`). Letting the collision rule report which cells changed gave exactly the right cells and roots on every tick, and a single omitted cell was caught. It was not faster: on the sparse world it took about 0.7% longer than scanning, because comparing two 256 by 256 grids takes only a few microseconds or less (it depends on the computer). We kept the scan as the baseline.
+
+A [second attempt](../runs/2026-12-20_sparse_root.md) listed changed cells by index and reproduced every fingerprint, but advancing the sparse grid and updating its fingerprint together took about 3.6% longer than the same work with the scan on the test machine. Hashing still took most of the time in both failed attempts.
+
 | Cost layer | Measured | Unit | Source |
