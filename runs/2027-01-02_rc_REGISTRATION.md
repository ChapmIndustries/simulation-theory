# RC | QF guard, sampling and scoring checks | 2027-01-02d

Local preregistration before running tests, mutation trials or replays.
Use 51818d773a725020d008c4926c6eca89dbb78ac6 for EM and RM-52.
For RM-51 use its bundled PC patch on b1fdb715167c079d123e619f4551e255512cec5d.
Prior evidence includes the published failures, QF summary and existing
QB guards on the new base. Exact private chat edits are unavailable.
No new law, fit, physics prediction or change to a frozen registration.

1. Compare unmutated and single-fault pytest runs before and after
   adding witnesses. Require the clean tests to pass and each fault to
   cause a behavioral failure. Report pre-existing kills honestly.
   E7 drops the negative wide check. Use one extreme negative field word
   and zero elsewhere. L3 checks only the first magnetic divergence
   plane. Damage an in-plane face on another slice with a matching root.
   N2 changes Gamma shape 7/2 to 3. N3 changes b exponent 1/5 to 1/4.
   N5 and N6 relabel forward and reverse hydrogen products respectively.
   Check every registered binary hit and distinguish non-hits. N8 takes
   an outgoing instead of incoming root. Also test the latest entry.
   P1 relaxes the 3 and 6 limits. Test both limits separately at and
   beyond equality, with complete and incomplete panels. Additional
   isolated substitutions may check adjacent failure modes.
2. Check the eleven registered RM-51 targets and sets independently.
   On synthetic data check minimax, rigid mode removal, stationarity,
   index, connectivity and exact score gates. A known error sum above
   3 times full count or a worst error above 6 forces FAIL even with
   missing entries. Otherwise missing means INCOMPLETE. Require both
   complete passing eight-row saddle sets for physical PASS. Publish
   verdicts separately. Guard integrity under optimized Python. Rerun
   all seven original tables to fresh storage and compare with cmp.
3. Replay RM-52 law 30 with the original addresses, batch sizes, gates
   and 12 histories. Compare all six original tables with cmp. Test a
   separate portable manifest over the same ordered TSV fields with
   b_A and E_eV rounded from stored decimal text to 9 places, ties to
   even, header and LF, UTF-8. Only these two columns may be normalized.
   Check individual batch hashes and sensitivity to changed outcomes.
   Report raw differences if present, particularly j0_14336. Do not
   replace archived bytes or infer cross-platform identity from one host.
4. Use fresh output directories, keep raw trajectories out of the repo.
   Run focused pytest, ruff and mypy. Limit total CPU to 10800 seconds.
   If time runs short prioritize witnesses and batch regeneration, label
   any missing comparisons explicitly. Preserve negative outcomes.
