# RM-57 | RB | One local change to each three-body surface

Parent a9766fa0dfd577f257b076e01723a5214ecc6908418eff83788908a0596ffe16.
Freeze after law 33 diagnosis and before the first law 34 computation.
The QCT comparison uses the same 4096 atomic addresses for the paired
part only. Keep all registered target functions, sample sizes and gates.
Independently tabulate agreement with Yao & Zhao, Fig. 1, DOI
10.1139/cjc-2012-0404 (29.9 forward, 2.1 reverse, +27.8). The brief's
4.4 is not that figure's reverse number. Do not switch the gate.

W(a,b;r) is the law 33 decreasing quintic, distances A and energies eV.
Keep both isolated effective wells, hence the 24.9045 kcal/mol difference.
At q=(1-cos(theta))/2 replace the bridge angular weight q^2 by
f=q^2(3-2q) and C(s) by C(s)+0.125 (1-W(1.05,1.18;s)) W(1.18,1.70;s).
Retain W(1.35,1.85;r) on NH and both H choices. The added height
approximates the smallest eighth-eV step spanning the forward shortfall.
Flatten the angular penalty near linear attack in view of the fast rise
of the true bent crests and the parent slow reverse rate. Preserve all
body orders below three. Both intended changes are hypotheses.

For each unordered pair of N arms around N replace the parent penalty by

    W(1.40,1.95;r) W(1.40,1.95;s) *
        [1.80 + 1.60 (r-s)^2 + K (cos(theta)+1/2)^2] - 0.08 L(r)L(s)
    K = 8 for cos(theta) < -1/2, else 1/2
    L(r) = (1-W(1.35,1.80;r)) W(1.80,2.50;r).

The 1.8 plus the underlying ~0.12 and the rise ~0.14 at 0.30 A
imbalance aim for the Wang center and flanks. The angular asymmetry
penalizes linear approach more strongly without tripling a large angular
penalty on compact triangles. The outer term tests missing encounter
range. Only 28 of 4096 law 33 launches reached two simultaneous arms
below 2 A. A correction confined to those frames cannot fix incidence.
Even with all unresolved and all joint contacts captured, the ratio is
only 0.086. The outer term models weak interaction of stretched arms
within the original 2.52 A stencil, leaves intact N2 alone, and is
neither a dispersion fit nor the missing 4.182 A van der Waals well.
Count simultaneous <2.5 A occupancy too on the candidate's paired subset.
No free scatter exit while a three-body force could still act. Neither
target k nor a damping coefficient enters a force. No further fitting.
