# Brief for Grok: settlement court round 7 (2026-12-15)

Your round 6 files were run unchanged: 48 named tests pass, property tests pass, 34 of 36 seeded faults killed (survivors: easy_reward2, easy_miss2). The module (sha256 f12c4e4b...) is unchanged from round 5. The files are at commit 812efd23f2ed78463b28a0d41a782a23be3c0e9a under handoff/settlement_court/ with the suffix _grok_round6.py.txt (module: pos_contract_grok_round5.py.txt). The contract is https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/812efd23f2ed78463b28a0d41a782a23be3c0e9a/docs/contracts/CONTRACT_Settlement_v0.1.md .

The module is still NOT in src/. It goes in when (a) every seeded fault is killed, (b) the harness is safe for CI, (c) the three weak points you named yourself are closed, and (d) an outside adversarial review finds nothing open.

Deliver COMPLETE files, each preceded by a line "FILE: path", one fenced block each, followed by its sha256. Files first, prose after. Run everything and paste the terminal output.

1. FILE: src/simtheory/pos_contract.py. Close your own three weak points, each with the contract clause it implements:
   - a CLAIMED assignment whose claimant never proves must retire after a stated deadline (add the timeout and the forced resolution, and say who gets the escrow and the reserve);
   - the journal rewrite on rebuild must be crash-safe: write to a temporary file, flush, fsync the file, rename over the journal, fsync the directory; a crash at any point must leave either the old or the new journal, never a torn one;
   - after a forfeiture, a later expire on any assignment of the same source must leave the reserve accounting exact (state the invariant and enforce it).
   Also add a public method check_invariants() that raises if minted minus burned differs from balances plus bonds plus escrows plus reserves, and call it at the end of every event when a constructor flag strict=True is set.
2. FILE: tests/test_pos_contract.py. All earlier tests kept, plus tests for the three fixes (the crash-safety test must simulate a crash at each of the five steps by monkeypatching os.replace and os.fsync), plus tests that assert the exact constant values so that easy_reward2 and easy_miss2 die.
3. FILE: tests/test_pos_contract_mutants.py. At least 45 seeded faults (the 36, plus at least 9 new ones aimed at the new code). REWRITE THE HARNESS: it must never edit the file under src/. Copy the module text to a temporary directory, apply the fault there, and run the named test in a subprocess with that directory first on PYTHONPATH (or import the mutated copy under the name simtheory.pos_contract by a conftest-free mechanism you document). It must be safe under pytest -n 4. Every fault is wrong behaviour, not a disabled guard. All must be killed.
4. FILE: tests/test_pos_contract_properties.py. 300 seeds by 400 random events with check_invariants after every event; journal cut at every byte of the last three records; replay equals live state after every event; the same event stream applied to two instances gives identical journal bytes.
5. FILE: src/simtheory/pos_court_adapter.py and FILE: tests/test_pos_court_adapter.py, updated to the new module, replaying the pos_settle scenario through the court with balances equal to the credited amounts.
6. Prose: a table of every contract clause against the test that pins it; the five event orders you consider most dangerous and what happens in each; your whole-dimension score for Useful proof of work out of 10, with what a 9.5 needs.

Do not describe a file instead of pasting it. Do not use OLD/NEW fragments.

Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.
