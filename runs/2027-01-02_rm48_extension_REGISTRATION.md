# RM-48 | Extension on partial contacts | 2027-01-02a

The primary protocol and its one frozen candidate remain reported separately.
The primary candidate was 5a0e8be3be10002dbe64b730c9c3b5f9b16346078483d4e3362aa98032d3fbc7.
The original registration was 3d147c6f67fb4a08b89a211702e2362ac5262bd999d2981b773311c8c94f07ef.
A post hoc rigid stretch and relaxation exposed an extra 30.53 kcal/mol
stationary well near 1.687 Å in the first implementation, with a CO + OH
census. The chemistry panel and static results are known. This follow-up
is a corrective check on the same law ID. Do not pool outcomes.

Use a single algebraic change, with no parameter selection. For each of
the three groups (terminal CO, attached CO, both OH edges together), apply
I - (1-s) R to the isolated pair difference. Here R removes the group
before evaluating and s is the original contact, including the existing
OH union switch. The operators use weights evaluated on the original graph.
This preserves the old pair surface through partial contact for the part
that vanishes on deleting the arm. Keep all constants and the external
screen unchanged. Freeze the implementation by SHA-256 before evaluating.

The follow-up requires every original gate on the revised law and all
of the following. Starting at PATH trans, translate both attached O and
H along positive x by 0.28, 0.34, 0.45 and 0.60 Å separately, then use
the same RM-44 descent. Require residual <= 0.002 eV/Å and either the
registered trans tree and depth band, or a separated CO + OH census with
depth <= 5 kcal/mol. Both radial cuts (translate OH or extend OH with
its direction fixed, 0 to +0.90 Å in 0.005 Å steps) must have no point
more than 0.01 eV below the initial PATH energy. Report local dips even
if above it. Include a bent HCO diagnostic without fitting any angle.
Rerun the controls, regression tests, finite differences and mutation
checks. A failure stands. This is the only follow-up candidate.
