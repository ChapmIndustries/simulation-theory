# BB registration addendum | Split the XB-4 source pin

2026-12-26, DE. Applies to the helper move based on
d8746ace1a3065a5291d0021350246760a7f8993. The original BB plan
`runs/2026-12-26_walk_waves_cleanroom_REGISTRATION.md` stays frozen at
`db3e320550fd115406f27fbfbb0d37792713135e286d608daba65f555b6d846f`.
The original run note and its printed source hashes still describe
the earlier checkout.

BB used to pin the whole XB-4 runner. The wave and spectral runners
now share launch, pattern, reference, timing, their constants and the
registration check through the package. The plan path goes up one
more directory from there. Checking the shorter runner alone would
leave the moved code outside BB's source check.

| Source | SHA-256 of exact file bytes |
|---|---|
| Previous experiments/walk_plasma4.py | d6e00bc5d967e4bcce9fd429e95611ba8c5df8ad45fa6d16a6b944cd8aab7ef0 |
| Replacement experiments/walk_plasma4.py | 988a801eb77b627766eb785037fcedfd431a10110fcf3f6c08a2a06095fad53a |
| New src/simtheory/walk_plasma_xb4.py | bd32d3dd6d7f3f6e3a238208961f1bcd4bdd536b1c023911ebabaab01ae84121 |

In `experiments/walk_waves_differential.py`, require the replacement
and helper together, plus this addendum. Retain all six other pins.
Reject any drift. Keep the contract, independent implementation, BB
sample, root encoding, equality tests and all scientific gates intact.

The regression plan `runs/2026-12-26_xb4_helper_move_REGISTRATION.md`
has SHA-256 `c0a4ddb46c7d3b36000d51272c0376d4d0dccc36c78b9d4afa86df28605ba0cb`.
Only BB's source declaration lines should change. Require its output
from first_seed= onward to match the prior transcript byte for byte.
