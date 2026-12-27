# CB registration addendum | Verify both parts of XB-5

2026-12-27, EB. Base 9adeaa0a17b1d5ea05676b248ac9ef6a8f6e7bc0.
This addendum applies to the source check in
`experiments/walk_light_differential.py`. The original plan
`runs/2026-12-26_walk_light_cleanroom_REGISTRATION.md` remains
frozen at SHA-256
`b37f6d7c49248f78c5ba3866dbd44108376e3b433c2949ce46ce44135bdee2e2`.
The base tree contains the old runner digest only in that plan
(line 20) and its historical report
`runs/2026-12-26_walk_light_cleanroom.md` (line 261).

## Source substitution

The seventh original input, `experiments/walk_light5.py`, had SHA-256
`f6b2e6a1a9720137979c313b3e75d8b61e8ec122d7acc03a98e6893baa605f56`.
For this checkout require BOTH of the following SHA-256 pins, in order.

    1c54a06bbb07858ae8143625baa648c553f4010a162bae01db47bfacdc86898d  experiments/walk_light5.py
    074ec1559facc0ed7c99cc381697bbb50fcc267e9b49ad7f510c91ef724524de  src/simtheory/walk_light_xb5.py

The driver authenticates this file before reading its two rows. It
requires the same CB registration and all six unaffected inputs.
There is no fallback to the old runner. A missing or changed file
stops the check. The runner still orchestrates the experiment and
scores it. The shared module holds the preparations, schedules,
fixed-point math, fits and XB-5 registration check. Its path to runs/
ascends one extra directory. CB checks the runner on disk and checks
the origin of the package module it now uses directly for launch and
sheets. The runner must expose those same objects.

## Reading the CB output

The eight leading sha256 lines reproduce the original CB registration
and its input declarations, including the historical seventh pin.
They identify the frozen comparison protocol. Use the two rows above
for the current source bytes. The driver verifies the live files before
printing the manifest, in every worker and after processing. Neither
the reference nor any case, diagnostic, gate or digest order changes.

The prospective check in `runs/2026-12-27_xb5_helper_move_REGISTRATION.md`
has SHA-256 `7f727d3505b82aed6605386e91cbb0be4c789bd6112d9812cf1689483bf951e9`.
Require the full 2578-byte CB stream, including its manifest, with
SHA-256 `ee6c97cc534e433db1a10ac257626144cbbbd0ee6d758002d5264435504d926f`.
