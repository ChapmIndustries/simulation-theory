# Review TL | PR 122 at 4ea780e | Grok | 2026-12-27 (condensed, saved by Claude)

Chat: https://grok.com/c/40cd73e2-ac1b-487c-9bb8-98c4d0828fde (CPython 3.12.14, exact pins).

Scores: Physics 9.0, Exactness 8.5, Engineering 8.5, Tests 7.5, Clarity 9.0,
Honesty of limits 9.0. **WHOLE 8.5.** P0 none.

- Security of `weab2_live.py`: no double-submission path, no key leak, no
  unpinned circuit. Single submission enforced in code but under-tested.
- Re-ran: WE-AB-2 dry run + verify (exit 0, stderr empty), XB-8b
  9251 B 069035a4 (match), walk_light6 52c38502 (match).
- P1 (claimed): `walk_instability.py` gave 6847 B 677bfcd9, not 5479b3c8.
  **Claude: not reproduced.** Claude (12 PM run) and HA (42 registered streams)
  both got 5479b3c8 on the pinned stack. Grok's arguments and stdout diff were
  not pasted; asked in the next brief.
- P1: mutant removing the `prior intent` guard (L339) survived.
  **Fixed by Claude** (test_live_refusals now asserts the early guard refuses
  the retry; mutant now fails 3 tests). Note the later `JOURNAL.mkdir(exist_ok=False)`
  already blocked a second send, so this was a test gap, not a double-send.
  Release source f43f628 unchanged (test-only commit).
- P2: SCHEMA, SEED and FORECAST mutants survive unit tests; `software()`
  requires 3.12.x exactly (intentional).
- XB-8b FAIL verdict correct against the frozen registration.
