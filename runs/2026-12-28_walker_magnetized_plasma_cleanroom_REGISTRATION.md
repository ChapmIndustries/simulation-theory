# MB | XB-11 clean-room replay | 2026-12-28c

Base 142ec5ecf7f95e6d93726ffbcd29a4f570aa220b. This is a prospective
comparison of a new implementation against an existing experiment.
It does not register a new physical effect.

Freeze before the first simulation, import of the oracle or comparison

    2d2e730129d36d393717b766712454e0e8e95be22dd9ebe6e7ff5f33dc0c2482  impl/walker_magnetized_plasma_ref.py

## Hypothesis and decision

Expect zero differing integers, account coefficients and terminal hashes.
Use every distinct job from the pinned XB-11 schedule with its original
launch, geometry, parameters and duration. Read the job specifications
after freezing. Include the initial slice, then every successor up to
and including the terminal tick. A shared launch is input only. No state,
current, account, switch or measured waveform may cross between engines.
No tuning, early success, tolerances, dropped jobs, or reusing an oracle
update to build a reference state.

Compare every stored integer and integer-valued mask, including static
geometry, clock, scales, phases, spinor, both charges and background,
link current, fields, potentials, momenta, overlap, support and initial
checksum, plus all exposed energy accounts. Map axes and documented units
exactly in a separate adapter. Include both plasma terms and the total.
Compare terminal digests of the two independently formed records using
the same public serializer if available. If unspecified, also define a
complete deterministic comparison digest in the runner. Distinguish
agreement of records from independent validation of a codec. Check any
published terminal targets separately. Report exceptions, missing rows,
differences and first failing coordinate. An unavailable comparison is
incomplete. A mismatch fails the exact replication claim. Do not revise
the frozen reference after seeing the oracle.

## Unscored edges and controls

Run at least twelve additional paired trajectories, counting only
accepted cases, including N=16, both geometries, empty material, one
layer, the full seam, t=0, both nonzero guide magnitudes and densities,
opposite propagation/current signs and edge/guard columns. Use the
worked launch and port permutations, also Gaussian phases. Attempt
negative inverse guides, and if outside the public domain report the
rejection separately and test sign reversal in the frozen solve.
Exercise boundary rejections separately from successful comparisons.
Check the worked examples, quantizer ties and a close irrational,
the ring, charge, locality, magnetic sign, switch and sensitivity to
one-coefficient changes in the comparison. Probe failures are reported
separately. Do not count invalid inputs as successful replays.

## Independence

Use the linked physics texts and the frozen XB-9 convention only.
Read the existing job registration as an input manifest only after
this freeze. Use public calls, signatures and state attributes for the
adapter. No target source, original tests, analysis or experiment code
inspection. No remote services for the simulation. Use Python integers
and exact integer scales. All diagnostics are observers or checks.
