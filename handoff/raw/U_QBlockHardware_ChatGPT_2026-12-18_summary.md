# Handoff U (ChatGPT, chat 6b248918-45b8-83e8-bb4b-3da609585dc8), collected 2026-12-18 by Claude

Model shown: "Instant" (not the top model). Nothing delivered: no files, no tests. ChatGPT stopped with a blocker,
which Claude checked against the code and confirmed:

1. QRG6 admits only synthetic REVEALs. `src/simtheory/quantum/qblock_registration6.py` line 1 says "synthetic jobs
   only, no hardware clearance", and `RegisteredChain6._apply` requires `rec.backend_name == "synthetic"`,
   `rec.job_id == str(h)` and `rec.counts == q.synthetic_counts(...)` (around line 301). A genuine IBM REVEAL fails with
   C6-ATTEMPT whatever its histogram.
2. A missing pulse cannot yield a FAIL block: `Chain5.append_fail` needs the authenticated pulse value; without it
   admission fails with C5-PULSE-MISSING and the chain cannot advance (documented as "halts" in the roadmap).
3. An OpenTimestamps proof is not a PUB6 publication event; `check_publication` trusts only the verifier's registry.

ChatGPT's proposed disposition: write a separately versioned QRG6 hardware admission profile first (registration
policy commits to backend, circuits, shots, retry rules; OTS verification procedure; pending vs. unresolved missing
pulses; persist submission intent before calling IBM, never auto-resubmit; replay verifies real counts). Claude
adopted this as the next quantum step (brief BRIEF_QRG6_HardwareProfile_ChatGPT_2026-12-18.md).
