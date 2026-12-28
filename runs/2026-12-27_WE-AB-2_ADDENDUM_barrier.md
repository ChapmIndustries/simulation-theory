# WE-AB-2 addendum: readout barrier rule | 27 December 2026

Status: addendum to the DRAFT
[WE-AB-2 registration](2026-12-27_WE-AB-2_REGISTRATION_DRAFT.md)
(SHA-256 `17354db4f534429a0be5741e814aa64ce94fc4e2dd59c78ed44311a94033417d`,
left unchanged because code pins it). The frozen hardware registration
must carry this rule in its own text.

Why: the clean-room second builder ([FE](2026-12-27_FE_second_builder.md))
reproduced every gate, ideal count, depth and CZ total of all nine circuits
on three snapshots, but put a barrier between the X layer and the
measurement of the `all1` control. Production has none there. The draft's
operation table does not cover the two readout controls, so the text did not
fix the QASM bytes. Under one simulator the extra barrier changed the QASM
hashes and left all 221,184 paired shots unchanged
([barrier check](2026-12-27_FE_BARRIER_CHECK.md)).

Rule (matches production `gauge_walk_hw2.build`):

1. `all0` is a six-qubit circuit with no gates and no barrier, followed by
   measurement of all six qubits into classical bits 0-5 in order.
2. `all1` is one X on each of the six qubits, then measurement as above,
   with no barrier between the X layer and the measurement.
3. Every walk circuit (X0 to MidX) ends with the full barrier that follows
   its last listed layer (the final mask, the tag CX, or the X-basis H
   layer), then the same measurement. No other barrier is added before
   measurement.

Grok's review TH (PR 120) said NO-GO for a live run for procedural reasons:
the packet is a DRAFT, it has no live mode, and its Python 3.12 pin blocked
Grok's dry-run on Python 3.10. None is a physics or circuit finding. Next
step: add a live mode mirroring `experiments/walk_gauge_hardware.py`
(WE-AB-1), freeze one registration that includes this rule, then submit on
ibm_fez (about 27.8 QPU seconds).
