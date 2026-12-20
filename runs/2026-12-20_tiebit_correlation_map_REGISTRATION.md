# BD Q4 v1 | Collision-bit agreement | 2026-12-20

Prospective simulation diagnostic against 99d7303. Push plan, code and
tests first. Do the ledger collision choices agree more or less often
than chance at any registered separation?

    PYTHONPATH=src python -m pytest -q tests/test_tiebit_correlation_map.py
    PYTHONPATH=src python experiments/tiebit_prf.py --correlation-map pilot

Use Python 3.12 and NumPy. Record commit and versions. Publish
runs/2026-12-20_tiebit_correlation_map_pilot.json including every cell.
Run once after the control. No seed replacement or optional extension.
The smoke argument instead uses two separate smoke seeds on 16^3 cubes.

## Inputs and map

For i=0..7 use the 32 SHA-256 bytes of ASCII BD-Q4-v1/pilot/i,
substituting unpadded decimal i. Generate fast.tie_bits for all cells
q,r=0..63 and ticks 0..63. Include unused choices. No lazy zero filling.
Pool counts over seeds without ever pairing different seeds.

Axes are (tick,r,q). Cross delays 0,1,2,4,8 with spatial offsets (0,0)
and (0,d),(d,0),(d,-d) for lattice distances d=1,2,4,8. Drop only
the all-zero offset. These 64 directed cells are the whole family.
No wrapping. For each offset take valid origins whose coordinate on
the first nonzero axis divided by that positive step has even floor.
Each partner has odd floor and translation is injective, so pairs
within a cell are disjoint.

## Limits and control

Under independent fair choices the n agreement indicators in a cell
are independent Bernoulli(1/2). Report n, hits and hits/n minus 0.5.
Alarm strictly outside plus or minus sqrt(log(2*64/0.05)/(2*n)).
Two-sided Hoeffding and Bonferroni give at least 95% simultaneous
null coverage even with shared bits across cells.

First draw default_rng(194204).integers(2,size=(2,16,16,16),dtype=uint8).
Copy every even tick to the following odd tick. Require an alarm at
(1,0,0) with excess +0.5. Otherwise stop as invalid and investigate.
This synthetic control is separate from the inference family.

PASS if all fresh cells stay inside inclusive limits. FAIL the screen
if any alarm fires. Publish all flagged offsets and require a new
registration and fresh inputs for follow-up. Missing data or invalid
control are inconclusive. A pass applies only to this map and sampling
rule. It cannot establish independence or rule out effects on viscosity.
