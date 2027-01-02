# NB · Law 28 specification and clean-room check · 2027-01-01e

Freeze this text before the two baseline replays and all NB measurements.
Input is the 7f1ba65 PR 151 tree plus the single MA/ME mail patch from
8016899, SHA-256 848995c06d3321bf4a1a130eb50232203df859d666b30f54d9a5554cbca2d18f.
The law under test has SHA-256 586407aa015ff15e685bc48e45d3f3e600b18427439e8fa3620fa08622e35f2c.
The original test file has SHA-256 d670ff2b24661fc515330932e97154e228d5e6959621e021af0b19350d309616.

1. First reproduce the already published RM-44 and RM-46 results, requiring
   byte equality of the one and four TSVs respectively. Stop on an unexplained
   mismatch. The prior two registrations govern their scientific conclusions.
2. Write the contract, freeze it and give only its text to a fresh context.
   Freeze the independent implementation after static checks and before
   comparison. Do not tune it against production. Log any discrepancy as a
   contract erratum, preserve the original result and use a new blind
   implementation from corrected text for any repeat.
3. Evaluate both law-28 implementations on every initial geometry emitted by
   every RM-43 target and every RM-44 molecule, including controls. Keep
   repeated geometries with separate labels. Also compare 4096 seeded local
   H/O/N/C configurations, Python random.Random(0x434D001B), 2 to 10 atoms,
   varying compactness and including periodic seams. No fitting or selection
   on output. Compare potential and every signed integer kick component with
   zero tolerance. Also compare bond lists and other returned observables
   where specified. Require zero discrepancies on all cases. Report counts
   and reproducible hashes. A comparison failure or exception cannot be
   dropped. Any supplemental boundary probes are separately identified.
4. Run at least 12 distinct single behavioural mutations of the original
   law in isolation against tests/test_bond_order_valence.py. Freeze the
   mutation list before scoring. An assertion failure kills, an all-pass
   survives, and collection or tool errors do not count as kills. Confirm
   surviving changes with witnesses, extend the tests, repeat the whole
   panel and require no demonstrated behavioural survivor. Report both
   scores and the unmutated controls.
5. Run ruff and mypy on new modules and targeted native-free regression
   tests. Limit total computation to 10800 CPU seconds. This is a test of
   reproducibility and specification, with no new physical accuracy claim.
