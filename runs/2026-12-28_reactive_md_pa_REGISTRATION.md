# PA • ReactiveMD v0.1.1 differential • 2026-12-28

Local pre-run commitment against 3ebfda1ffbbb368444404d12f92e9cf671355626.
This is a replication on known cases. OB's printed-width failure stands.
Hash this UTF-8 file with its final LF before executing any prediction.
Do not change it after the hash. No external timestamp or blind claim.

## Prediction and gate

With the following literal widths replacing only field 2 (zero-based)
in each SPEC row of a private, freshly loaded copy of the frozen reference,
predict **zero differences** and no missing cases. Never change the file.
Order is HH, OH, OO. The exact strings are

    1.945044565699802395710257106106355133714
    2.295880844459319842215033256532971025106
    2.654344097940933611293905187126781041203

Use impl/reactive_md_ref.py SHA-256
5a639f51c306a649c8303f07febe614c5bf43c9783fba8c21dd619146f6ab819
and the unchanged tests/test_reactive_md_cleanroom.py harness SHA-256
7478eb350b224e5c4c88ba4dcae360fcbbee5aa43bf82bd12da9977fcb4ff6bb.
Use its seeded(0..95), 48 H-only then 48 mixed, and its water fixture
experiments/reactive_md_water.py at this base, initial_state(1), no cooling,
root 935fddacf4f702bc8e595ee8f8552d70c043b1048830d22ef26100f1328893d3.
Only the converted integer genesis is shared. Evolve each side independently.
Include forward 0..128 then reverse 127..0 from each side's own endpoint.
No dropping, reseeding, copying between engines mid-run or tuning inputs.

Compare 62,268 table integers including guard rows and all 24,929 views
(97 starts, 12,416 updates each way per engine). Require byte-identical
headers, species, X, P, mass agreement, roots, interaction counts by type,
bond graphs and molecular censuses evaluated at the observed coordinates.
Check element order, total momentum, tick and every inverse view against
its own forward history. Report counts by group and direction, differences,
first discrepancies and any exceptions. A difference or missing observation
fails. Keep failures in the handoff. Do not promote a corrected rerun to
a successful first attempt. Run the separately named pinned differential
test in tests/test_reactive_md_guards.py under pytest -s.

## Compatibility checks

Run tests/test_reactive_md.py and tests/test_reactive_md_cleanroom.py
unchanged. Expect the OB strict printed-width xfail and its pinned
752,147-row regression, no other failures and zero derived-width differences.
Compare production table digests with OB. Run the guard file clean and
separately in full on at least ten single behavioural mutants. Count a kill
only for an ordinary failing test on an otherwise runnable variant.

Independently check the four RM-1 800,000-tick endpoints (128 H, 30 Å,
40 eV, atoms seeds 1,2 then molecules seeds 1,2). The published prefixes
are d5a2a5d8, c40fd36d, ead56059, ab6554c3. Predict all four unchanged.
Compare old and new initializer states, HH tables and root encoders.
Allow an integer HH-only replay with matched Python one-step witnesses
at least every 1,000 ticks on both implementations. Report full computed
roots, distinguish published prefixes from new comparisons and identify
any additional direct Python coverage. Stop optional work within the
approximately 5,400 CPU-second budget. No RM-1 thermodynamic re-scoring.
