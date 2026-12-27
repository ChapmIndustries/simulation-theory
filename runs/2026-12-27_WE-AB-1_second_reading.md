# WE-AB-1 | Did the preferred detector switch?

**Yes, in the saved data.** When the circuit changed one setting, the
fraction of trials ending at the first detector fell from 98.79% to
4.49%. The two settings differ by about 94.30 percentage points. The
experiment passed all three rules for the detector counts.

## What changed

Imagine two routes that meet at an exit. Waves following those routes
can reinforce each other at one detector and cancel at the other.
The circuit uses the two states of one quantum bit to represent the
routes. A setting called the phase changes how the waves combine.
The device reports a zero for the first detector and a one for the
second. Each row below represents 8,192 trials.

| Setting | First detector | Second detector | Expected first share |
|---|---:|---:|---:|
| Two routes, phase zero | 8,093 | 99 | 100% |
| Two routes, phase half a turn | 368 | 7,824 | 0% |
| One route only | 4,415 | 3,777 | 50% |

With just one route there is no second wave to cancel the first. The
final operation should split the outcomes evenly. The observed split
was 53.89% to 46.11%. It leans toward zero, even though it falls inside
the agreed tolerance. Passing that rule does not establish a perfect
50–50 split. Two further checks prepared known values. Preparing zero
gave 71 ones. Preparing one gave 238 zeros. Both counts were kept, and
neither was used to correct the results.

## What can we conclude?

The saved outcomes match the predicted switch for a small circuit.
The full spatial walk was reduced to one bit. No particle was tracked
around a physical grid, and the half-turn can be a software change to
the qubit's reference frame. These two settings cannot tell clockwise
from counterclockwise phase changes. They establish no physical magnetic
flux, response of a field to a particle, entanglement, speed advantage
or claim about whether the universe is simulated.

I counted the recorded shots twice from two identical files. Together
they describe one experiment. The files support a check of the arithmetic.
Verifying that IBM ran exactly this job once would require independent
provider records and the witness's archive. No new hardware job was run.
