# VERIFY | WA, WC, WE collection + UN/UO reviews | Claude | 2026-12-30

Run of 2026-12-30 12:04 AM ET. Base of the handoffs aa725ef; none of the
delivered paths changed between aa725ef and main aaf1ad9, so the files
were applied as delivered. All 35 FILE blocks SHA-256 OK.

## WA (RM-15, matched collision rates vs measured k(T)) — reproduced exactly
- Built experiments/_qct.so with the note's g++ command (GCC, GMP 64-bit).
- Re-ran both registered tables from scratch: precision 25,980 rows
  (~4 min, 4 workers) and primary 46,470 rows (~10 min).
- Every row equal to the delivered raw TSVs (keyed by law, case, T, index:
  0 differences), and rm15_score prints sorted_rows_sha256
  39b7a18923ba26c7fde8fa7fbffefd1048cd94246f08e9149fabfcdb96c22c10, the
  value in the run note. Per-law scores identical (TRANSFER 6/7 in band).
- Gemini UO's independently checked 1500 K reference values agree with
  RM-15's frozen references within 7% for the four channels it verified.

## WC (QuantumHeH v0.2, offline FAIL, hold)
- tests/test_heh.py: 24 passed, 3 skipped after one fix: test_wc_service_guard
  assumed qiskit was installed (CI has none, so preflight stopped at the
  package-version check before reaching the service). The test now
  monkeypatches the pinned versions. Not submitted to IBM; WC itself says
  do not submit. heh_preflight.py was not run live (offline FAIL => HOLD).

## WE (Roadmap v1.9.39, WP v1.0.53)
- tests/test_docs_match.py passes. Folded as delivered.

## Not collected
- WB (RM-16 encounter replay, registered FAIL per its chat): 29 MB file is
  over the Drive connector's 10 MB limit; ChatGPT asked to re-save in parts.
- WD (UL survivors + helper move): still running in its chat at 12:30 AM.

## Reviews
- Grok UN WHOLE 7.6 (VA 8.2, VB 7.2, VC 7.2); no full-suite summary lines.
  Claude spot-checked two of its mutants on the targeted suites: blocks.py
  BOUNDARY_RULESET 0x434D0004->5 (2 failed, 173 passed) and heh_draft
  SHOTS last 1024->1025 (1 failed, 23 passed): both killed, as Grok said.
- Gemini UO WHOLE 8 (RM-13 8, RM-14 8, HeH 9).

ruff clean; mypy src clean (163 files). No score change this run.
