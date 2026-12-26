# schwinger-n4-v3 | Status-only FREEZE recommendation | 26 December 2026

**FREEZE the revised protocol with the single field change below. Hardware remains on hold.**
At commit `8f21374b8721f297a7c716db4b16cdb37585a63c`, the [registration](2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md)
and [source dictionary](../src/simtheory/quantum/schwinger_v3.py) still say DRAFT.
This note records the proposed change for review. It leaves both files intact.

| Canonical dictionary | BLAKE2b-256 |
|---|---|
| Revised draft, `PREREG_V3` | `1809f6aeb62d38329daace4f037e3b5e3d166d89dd4e636917c73d24f6ab8a59` |
| Only `status` changed from `"DRAFT"` to exactly `"FROZEN"` | `6a52fb5eb1c14c0deea6b007a9c90f7f56829dafdf7f1be63e04cfa6efe8bab1` |

I checked both hashes in memory using `record.blake(record.canonical(p))`.
The second row uses `p = dict(PREREG_V3, status="FROZEN")`. Adding a date or
comment to that field changes the digest. Stop on any mismatch. The [existing
test](../tests/test_schwinger_v3.py) pins the draft. When adopting the change,
retain its hash as historical evidence and check the new status and digest separately.
Preserve the draft rehearsal under its original identity.

[Grok SF](../handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md)
recommended freeze. [ChatGPT VF](../handoff/reviews/REVIEW_SchwingerV3_ChatGPT_VF_2026-12-25.md)
required wording changes. The revision now treats the isolated CZ echoes as
descriptive. The two reference rates, 0.004 and 0.008, cannot identify the cause
of a miss. Every valid batch still needs all 17 checks on charge-zero outcomes
at ticks 2–7, with 16,384 shots per circuit and unchanged margins. Echoes cannot
override the science verdict. Incomplete or corrupt evidence is INVALID.

[Kingston v1](2026-12-23_schwinger_v1_ibm_kingston.md) and [Fez v2](2026-12-24_schwinger_v2_ibm_fez.md)
remain closed FAILs, each 16/17. No v3 run is claimed here.
The [runner](../experiments/schwinger_run.py) refuses v3 hardware even after a
status change. A future job needs independent scientific review under the
[roadmap](../docs/ROADMAP.md), a reviewed hardware path, the full plan priced
against the remaining allocation and Chris’s explicit typed approval. The gauge
walk budget covers no Schwinger work.
