# VERIFY OA-OD (Claude, 2026-12-28 8 PM ET run)

All five ChatGPT handoffs (raw copies in handoff/raw/2026-12-28e/) extracted with every FILE block SHA-256 OK (33 files). No delivered path had changed on the branch since its base (ROADMAP/WHITEPAPER unchanged since 35308bc; reactive_md unchanged since 2864ae4), so no 3-way merges.

Re-runs in this container (Python 3.13, CI lock):
- OA RM-2 `water` and `hot` parts: both state roots in each output appear verbatim in the OA handoff; water angle 104.4999997, hot-H energy span 5.184512164 eV (registered G3 FAIL reproduced).
- OD `python -m experiments.availability_square`: exit 0; all 9 digests in the output appear in the OD handoff (detection 3,674/4,096 reproduced).
- OC `near_far.py forecast` + `all`: forecast JSON SHA cef4dbcd... matches; all 48 non-empty stdout lines of `all` are verbatim in the OC handoff (XB-14 registered FAIL reproduced).
- New tests: 88 passed, 1 xfailed (reactive_bend, near_far*, stable_echo_square, availability_square, square_mutants, reactive_md_cleanroom). Docs tests 8/8.
- OB clean-room: not re-run (its verdict is a FAIL with errata; PA brief fixes the contract and re-runs the differential).

Fixes by Claude: mypy (Decimal/str rebinding and map(tuple) in reactive_bend.py; var-annotated override for four new modules in pyproject.toml), ruff unused import in tests/test_reactive_bend.py.

Grok TZ spot-check: impulse sign-flip mutant KILLED but 6 failed / 9 passed, not the pasted "10 failed, 5 passed".
