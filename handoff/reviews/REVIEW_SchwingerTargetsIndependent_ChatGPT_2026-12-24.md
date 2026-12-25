# Independent fraction-only Schwinger targets (ChatGPT, brief QE, 2026-12-24) — saved by Claude

Chat: https://chatgpt.com/c/6b2d222f-fa50-83e9-b2c1-9e5c500e6f2e · commit da3393e (contract byte-identical at f221cbd).

**PASS.** Written from CONTRACT_Schwinger_v0.2 alone, hashed before the repository code was opened, then compared:
192/192 outcome probabilities and 6/6 model densities equal at ticks 2-7 (tick-4 density included), 6/6 field-free
densities equal, 384/384 complex amplitudes equal; the contract's published tick-5 full-state hash reproduced;
17/17 of its own tests passed. Canonical target JSON 22,366 bytes, BLAKE2b-256
cc570cfbab08a72d7ab8c3cdbaa04f6eb1e23da8ce886a916100502b90f4f6f8, against PREREG
12da7e5a4300ee449580a434eff7ab2e6d9671f7ee4a8fd9978ba0b11626d2fb.
Source files (tools/schwinger_targets_independent.py SHA 849253..., its test 3828f9...) are in the chat's
QE-handoff.txt; not yet imported into the repository.

Meaning: neither Schwinger hardware FAIL can be blamed on wrong targets; an independent implementation agrees exactly.
