# VERIFY | Claude's checks on the HA-HE collection (2026-12-31 8 PM run)

Base of all five handoffs: ee0b5fa. Every delivered file matched its SHA-256 (HA 15, HB 9, HC 18, HD 2, HE 8). No delivered path changed between ee0b5fa and this branch, and no two handoffs touched the same path, so all files were overlaid unchanged.

Re-runs in this container (Python 3.13, 4 cores, natives built from source):
- RM-35 (HA): full references + simulate (--jobs 3) + analyze + contacts. All result tables byte-identical to the delivered ones (approach, bins, contacts, equilibrium, events, plan, replicas, scores). The audit table differs only in cpu_s; all 17 raw SHA-256 and bin hashes are identical. PASS at 4500 K reproduced (late NO 2.2556 / 2.5787, pooled 2.4172 vs 2.7056; 53/50 and 80/77).
- RM-36 (HC): one full run (98,304 blocks, 356 CPU s here). Final root af6b5030... equals the delivered replay root; checkpoint digests match the transcript. FAIL reproduced.
- RM-37 (HE): experiments/rm37_chem_em.py reproduces final, roots and unscored-bond hashes from the transcript; PASS; mutation runner 16/16 killed.
- HB clean-room: rm34-clean (4 workers, 42 s) summary byte-identical; 0 differences, 64/64 mirrors.
- 146 targeted tests pass; ruff and mypy (220 files) clean; docs tests pass.

Grok HF survivors re-checked on this branch: height(3) and the 7Q locality edit are now killed by HB's tests; zeldovich_saddle.py:30 `s >= 2 * Q` -> `s >= 3 * Q` still survives (sent to IE).
