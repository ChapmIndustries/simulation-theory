# Next 20 seconds of QPU time | Decision for Chris and Claude

**GO for independent review of hw4. HOLD both submissions.** Reserve
the next allocation for a single hw4 batch on Fez if it clears the
remaining checks. Keep hw3 available as the signed-phase reference.
No QPU time has been spent on this comparison.

| Decision factor | [hw3](2026-12-30_yc.md) | [hw4](2026-12-30_gauge_walk_hw4.md) |
|---|---|---|
| Question | Can a detector tell opposite quarter-turns apart? | Does flux move a walker between measured position and coin states? |
| Device operations | One qubit, no entanglers | Two position qubits and one coin, 4–12 CZ per walk |
| Exposure | 12 × 3,072 shots | Same |
| Local checks | Independent YC replay, ideal and FakeFez | Integer walk, unitary check, ideal, FakeFez and FakeKingston, fresh replay |
| Fez serial estimate | 11.334997 s | 11.602261 s |
| Baseline / planning limit | 14.9024 / 18.7456 s | 14.9024 / 18.7456 s |

## Why prioritize the ring

The [US review](../docs/reviews/REVIEW_RM16-18_hw3_US_Gemini_2026-12-30.md)
identified a missing experimental step. hw3 reduces the arms to one
relative phase. hw4 executes a controlled shift at each step, records
the entire three-bit result and compares peaks at two different depths.
Across the two archived noise models, the weaker lower contrast was
0.653494 against a required 0.45. Even separate fitted global mixing
rates on a fully dephased walk allow at most 0.125.

The cost of that extra information is native depth up to 85, exposure
to entangler and readout errors, and loss of the signed quarter-turn
test. Zero and pi cannot determine orientation. Site parity is fixed
by depth for this start. This small Clifford experiment tests a
compiled walk in a prescribed static field. It cannot establish general
quantumness, dynamical gauge fields or chemical binding.

## Conditions before reconsidering HOLD

1. Independently reproduce the full signed-off release, circuit hashes
   and scores. Review a separate single-attempt submission and recovery
   procedure. The delivered module is offline only.
2. On an authorized machine, confirm the same layout, native exports,
   current calibration, fault checks, both allocations and one subjob.
   Independently bound total overhead at 4 s and every inclusive shot
   at 400 µs. Require assurance of total physical usage below 20 s.
   A 19 s timer is insufficient on its own.
3. Obtain Chris's explicit approval for the witnessed job. Preserve all
   evidence, including a failed or uncertain attempt. No automatic retry
   or substitution of another layout, chip or hw3.

If any condition remains open, keep the time unspent.
