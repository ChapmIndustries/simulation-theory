# Gemini SP review: gauge-walk hardware draft, CoupledBlock v0.2, LatticeEM v0.5 (saved by Claude, condensed)

Chat: https://gemini.google.com/app/84d71e92e403354f (collected 2026-12-25 8 PM ET run).

- Fringe prediction re-derived: X_0 4/4 to D+, X_pi 4/4 to D-, single_0 50/50; one-qubit compression exact.
- Gates: Hoeffding + union bound 6 exp(-6.5536) = 0.00855 matches the draft; 16.336 QPU s estimate exact.
- Skeptic points: Rz(pi) is virtual on Heron (X_0 and X_pi same physical gates); no spatial propagation on device (draft says so); provenance needs an external timestamp and archived job ID; fixed wire 0 can only postpone.
- Freeze-ready: NO, pending: non-empty software.repo_commit from a clean checkout (P1); external timestamp of manifest hash + job ID archive step (P1); virtual-Z note (P2). Claude added all three to the draft this run.
- Contracts: discrete continuity, Gauss preservation, signed work identity, both v0.5 branches (s = u+v ion recoil; ion-acoustic uv/(u+v)), all worked checks and the Fitzpatrick citation verified. P0 none. P2 clarity notes on sign conventions.
- Scores: hardware draft 8, CoupledBlock v0.2 physics 9.5, LatticeEM v0.5 physics 9.5, newcomer clarity 8, WHOLE 9.
