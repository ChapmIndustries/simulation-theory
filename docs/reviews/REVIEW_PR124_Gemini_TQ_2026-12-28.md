# TQ | Gemini review of the XB-9c diagnosis, XB-9d, the contract erratum and the replica runner | saved by Claude (condensed)

Chat: https://gemini.google.com/app/0b70796f864d31b0 (input Doc INPUT_GeminiTQ_2026-12-27, files at 7ea25eb). Collected 2026-12-28 12 AM ET. Document review only: Gemini did not re-run code or re-hash files (it says so).

**Scores:** A XB-9c diagnosis 9.5; B XB-9d registration + run 7.5; C clean-room + erratum 9.0; D replica runner 8.5. **WHOLE 8.5/10.**

## Findings
1. **Diagnosis A agrees quantitatively** with Gemini's earlier TO review: the 15.06% work excess is the nonlocal longitudinal subtraction -<M_T,J_L>_A = -0.040311504109 (98.78% of W_T); no physics disagreement.
2. **XB-9d INVALID is honest.** Two things were underestimated in its design: (a) the mean-current control's support starts at extent 47 on tick 1, so the guard needs L/2 > 47 + 255 + 2 = 304 (L >= 610 or a shorter coast), and a binary64 rounding seed 2^-157 grows to 2^-605 at the guard by tick 226 (Gemini checked 157 + 224*2 = 605); (b) a rectangular 39-tick envelope leaks about 68% of its own energy into the 1/39 band, so <= 10% leakage was unattainable. **P0 for any successor:** size the box for the control's support, or use a tapered envelope.
3. **Erratum:** resolves the `total` gap. P0 wording: the worksheet line called H+DK "all four accounts". P1: say the u32 length is little-endian, reject negative zero, name psi port order. **All addressed 2026-12-28 by Claude** in CONTRACT_RadiatingWalkLedger_v0.1.md (checked against `radiate_ledger.py`, which already rejects sign > 1, negative zero and nonminimal magnitudes).
4. **Replica runner:** fair first step. Two-machine test needs a real network, cross-version determinism (hash uncompressed snapshots; zlib bytes can differ), authenticated transport. Adversarial test needs an independent replica implementation, equivocation/replay/stall/zip-bomb cases and external root pinning.
5. **Prior art for sampled light-cone verification:** Al-Bassam, Sonnino, Buterin, fraud and data-availability proofs, arXiv:1809.09044 (checked by Claude: correct). GKR doubly-efficient interactive proofs: Gemini gave doi:10.1145/22145.22192, which is **not a valid DOI**; the journal version is Goldwasser, Kalai, Rothblum, JACM 62(4) 2015, doi:10.1145/2699436 (Claude's correction, from memory, verify before citing). Pinocchio (Parno, Howell, Gentry, Raykova), CACM 2016, doi:10.1145/2856449.
6. P2: note that the XB-9c beat fit uses the fixed P = 19.7378021 from XB-7; persist XB-9d receiver first-passage times as they complete.
