# RM-24b | BA | Two entrance barriers for N + O2

Local freeze, 2026-12-30. Same base and samples as RM-24, SHA-256
9bd05ed9ee3839d29ed0f75ab9ee3aaa9888a4a0a214d064321881620f81fa6c.
The registered single-sheet factor already fails from the frozen RM-23
counts. At T = proposal = 2500 K every case 7 thermal weight is one,
so p = 11617 / 180000 after weighting. Full trajectory replay and
endpoint diagnosis may still be running. This gate is conditional on
successful reproduction. No cut or restricted rate has been tried.

Prediction: PASS on both point ratios, with substantial suppression
of case 7, especially the quartet. No fit or change to any force.

ZELDOVICH_ENTRY, law 16, ruleset 0x434D000F, domain st-chem-v15.
Prepare an isolated ordered triad on the RM-23 launch sphere. At
genesis determine whether the incoming channel is admitted. A closed
branch is a terminal zero for exchange with its launch preserved.
It cannot advance. This describes reactive admission only, with no
prediction of elastic scattering on closed channels. On open branches
use exactly the same reversible kicks, potential, block energy audit
and survival observer as law 15. Bind the decision and sheet in state
and receipts. Use integers and exact fractions. No late veto on products.

For O + N2 use the original single triplet of RM-24. No additional cut.
For N + O2 use San Vicente Veliz et al., 10.1039/C9CP06085E, Table 1,
TS1 relative to the N + O2 limit (Delta E2), and weights after eq 6.

    sheet   g      rNO/a0   rOO/a0   angle NOO/deg   kcal/mol
    2A'     2/12    3.46     2.33       112.1          8.07
    4A'     4/12    3.26     2.39       108.0         15.01

Use a line-of-centers approximation. It is our hypothesis, not a
published hard cutoff. From angle at the nearer O, saddle distance
squared of N to O2 center is R^2 = x^2 + y^2/4 - x*y*cos(angle)
for bond lengths x,y in angstroms. Take a0 = 0.529177210903 A.
Freeze R^2 to nearest 1e-9 A^2 as 4.581790183 and 4.050136504.
Use 4184 J per kcal and exact SI e and Avogadro constant.

At launch let D = 2*x0 - x1 - x2 using consistent nearest images
relative to the incoming site in Q32. In this isolated zero-COM
preparation p = p0 is already centered. Let P = p.p, m incoming
integer mass, n single target integer mass. Then
E = P*(m+2*n)/(1024*2^59*m*2*n) eV and
b^2 = ((D.D)*P - (D.p)^2)/(4*2^64*P) A^2.
Open each sheet iff E*(1 - b^2/R^2) >= its barrier, including equality.
This subtracts the orbital centrifugal energy at the saddle. It ignores
steering, orientation dependence at fixed b, changes to orbital angular
momentum and energy transfer from internal modes before crossing.
No change to the potential, no added activation energy on open paths.

Reuse all matched RM-23 paths after exact raw replay. Check every case 7
launch root and classify all starts independently of outcome. Integrate
out the sheet label exactly. Score one row per launch with weight
I_doublet/6 + I_quartet/3, keeping the full original denominator. Also
report separate sheet contributions without renormalizing. Retain
case 6 unchanged. Use RM-24 temperatures, uncertainty groups, ZPE
definition, references and PASS iff both 2500 K point ratios are in
[1/3,3]. Raw counts count a path once if any contributing sheet opens.
A trajectory common to both sheets is one sampling unit. No grid search,
post hoc scale or second gate. Compare distinct sheets to the common-
dynamics proxy, also compare the restricted doublet to the single sheet.
