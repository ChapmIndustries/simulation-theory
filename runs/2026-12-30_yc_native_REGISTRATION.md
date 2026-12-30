# YC supplemental diagnostic | Native trajectories at common clocks

Log this hash before running the following additional diagnosis. This does
not change YC's registered comparison. The matched XD replay has started.
The launch file and harness spot checks are available. No XD outcome from
the new replay was available to the author when specifying this diagnosis.

For all 456 frozen keys separately, start the native RM-15 stepper on the
verified regenerated launch. Run to its own stop and compare all original
output fields except common (an execution reuse flag) to the archived row.
Predict all match. Additionally compare the native final state digest at
the XD stop tick against XD's terminal digest for every key. Run the native
stepper in fixed-length mode for different stopping times. Predict exact
agreement at a common tick. Report counts, all exceptions and the escape
time lag distribution. An equal endpoint cannot establish an equal history.
No use of native answers to set an XD outcome or change any gate.
