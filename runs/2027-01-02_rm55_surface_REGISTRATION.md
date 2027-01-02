# RM-55 | Single candidate | 2027-01-02

Parent 64211777bec7eb860af329c06b1ffb4e4ce7307415e42f2717f3af6707bce883.
Freeze after static law-30 probes and before law-33 dynamics. At fixed H–H
the collinear ridge reaches about -1.864 eV near 1.306 Å because the H/O
replacement vanishes by 1.40 Å but the subtracted H–H lasts to 1.70 Å.
Isolated H2 uses D0 = 4.478 eV while NH still uses 3.598039 eV. N2
has a good well but two equal N–N bonds near 1.23 Å cost almost nothing
above N2. Preserve the N2 pair law and add no heat removal.

Use law 30 with three local corrections in 33. No new randomness.
All switches W(a,b;r) are one through a, zero from b, complement
of smootherstep in between. Distances in Å, energies in eV.

1. Add 0.200 W(1.35,1.85;r_NH) to put NH on the H2 D0 convention.
   The NH inner canonical draws and all separated H/O forces are unchanged.
2. For each N–H–H path add C(s) W(1.35,1.85;r) ((1-cos theta)/2)^2,
   r=N–H, s=H–H, theta at transferring H. C=0 outside 1.05..1.70.
   Tabulate on the old 0.005 Å mesh. Inside, subtract the relaxed
   collinear energy at s (minimum r in 1.01..1.25, isolated N–H arm,
   with the 0.200 shift) from a cubic Hermite bridge. Start at 1.05
   matching energy and slope, pass through the peak at 1.180 with
   zero slope and -3.398039+0.10074 eV, finish at 1.70 with zero
   slope and -3.398039 eV. This maps the Adam reverse barrier onto
   effective wells. Use centered tabular tangents and clamped ends.
   The angular width is a model assumption, not a fitted cross section.
3. For each unordered pair of N neighbours at N add
   2.05 W(1.45,2;r) W(1.45,2;s) max(0,1-((r-s)/0.65)^2)^3.
   This lifts the near-degenerate two-arm exchange path to the
   Wang et al. energy scale (10.1016/j.cplett.2003.08.042).
   The width and angle independence are assumptions. No change to
   free N+N, no claim that this models electronic stabilization.

Use local differentiated terms, Q40 with the inherited pulse convention,
no graph-gated changes. Use the parent N–Ar prescription only for
the extra inert collider experiment. Keep all parent gates and addresses.
