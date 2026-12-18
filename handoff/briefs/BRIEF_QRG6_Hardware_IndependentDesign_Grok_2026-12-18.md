# Brief: independent design + attack review for the first real-hardware quantum block — Grok, 2026-12-18

Repo: https://github.com/ChapmIndustries/simulation-theory at commit 8fa23c1e7dae99f25fe2d7a2c67d059a25f4acd2 (branch claude/project-thread-tgsjoa). Clone it; Python 3.11.

Context: the quantum chain (chain 5, `src/simtheory/quantum/qblock_chain5.py`) plus the strict registration layer
QRG6 (`src/simtheory/quantum/qblock_registration6.py`) admit only SYNTHETIC measurements. ChatGPT is separately
writing a hardware admission profile (contract + code). We want YOUR independent design first, so we can compare
the two and attack both. Read `handoff/raw/U_QBlockHardware_ChatGPT_2026-12-18_summary.md` for the blocker.

## Deliver (in this chat)
1. A design note (markdown, complete): how a real IBM measurement should be admitted. Cover registration of
   backend/circuits/shots/max attempts before the start pulse; attempt accounting (how to stop a supplier from
   running a job, disliking the histogram, and reporting FAIL or a second job — note the successor is forced, so say
   exactly what a supplier could still gain, e.g. selective "verified" labels); publication proof for the
   registration (OpenTimestamps and/or Sigstore Rekor; which clock is trusted); missing pulses.
2. An attack list: at least 8 concrete attacks on any such profile, each with what it gains, how a verifier detects
   it, and whether the current QRG6 code already stops it (cite file:line).
3. Complete Python file `tests/test_qrg6_hw_attacks_grok.py` that encodes your attacks as pytest tests against a
   small INTERFACE you define at the top of the file (`admit_hardware_reveal(registration, journal, record) -> code`)
   with a minimal reference stub, so the tests can later be pointed at ChatGPT's implementation. Include a control
   test where an honest record is admitted. Run it and paste the real output.
4. Scores 1-10: how close the project is to an honest first hardware quantum block today, and the Quantum
   dimension as a whole.

Each file complete after a `FILE: path` line. No placeholders. Do not claim outputs you did not see.
