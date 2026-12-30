# RM-15 | WA | frozen design 2026-12-29f
Base aa725ef34d509fe607f9554555cfdb56356916d7. No collisions inspected.
Question: does correcting seven constrained paths reproduce thermal rates?
Predict FAIL. Gate G is at least 5/7 TRANSFER point ratios in [1/3,3]
at 1500 K, using the declared proxy and extrapolations. Report their status,
and direct in-range comparisons separately. Also give Wilson-compatible and
wholly-in-band counts. Do not infer agreement from an interval including zero.
Predict each model rate within x10 (same factor for its ratio). This broad
forecast is separate from G. Rough Arrhenius scaling from guessed 1500 K
normalizations and the RM-13 barriers or heuristic effective energies.
No fitted trajectory parameters. Zero hits miss the point forecast, but
need a sufficiently low upper limit to exclude it.

1 H2+OH -> H2O+H
2 O+H2 -> OH+H
3 H+O2 -> OH+O
4 H+HO2 -> 2OH
5 H+HO2 -> H2+O2
6 OH+HO2 -> H2O+O2
7 H+O2 -> HO2* residence, compare to high-pressure association only as proxy
Baulch et al., J Phys Chem Ref Data 34 (2005), doi:10.1063/1.1748524
https://srd.nist.gov/jpcrdreprint/1.1748524.pdf Tables 4.1/4.2, pages
782,777,780,780,780,783,797 respectively. T in kelvin, cm^3 molecule^-1 s^-1.
1 3.6e-16 T^1.52 exp(-1740/T) [250,2500]
2 6.34e-12 exp(-4000/T)+1.46e-9 exp(-9650/T) [298,3300]
3 3.43e-10 T^(-.097) exp(-7560/T) [800,3500]
4 7.4e-10 exp(-700/T) [250,1000]
5 1.75e-10 exp(-1030/T) [250,1000]
6 1.54e-8 exp(-8810/T) [1300,2000] high-T branch
7 1e-11 (.32 T^.56+2.9e4 T^-1.7) [298,1500] k_inf
Outside ranges these are extrapolations. For 6 also compare NIST kinetics
2013HON/LAM565-571:1 comments (250-2200 K) separately.

id T ref ADAPTIVE pred/ref ATCT pred/ref TRANSFER pred/ref
1 1000 2.29419380e-12 5.20587e-17 0.000022692 4.37393e-11 19.065 1.58863e-12 0.69246
1 1500 7.58891372e-12 4.00000e-15 0.00052708 6.50000e-11 8.5651 5.00000e-12 0.65886
1 2000 1.57047814e-11 3.65839e-14 0.0023295 8.26763e-11 5.2644 9.25530e-12 0.58933
2 1000 2.10182478e-13 7.53602e-16 0.0035855 2.20564e-12 10.494 1.16661e-13 0.55505
2 1500 2.78686910e-12 3.00000e-14 0.010765 1.10000e-11 3.9471 1.40000e-12 0.50236
2 2000 1.25767943e-11 1.97496e-13 0.015703 2.56312e-11 2.0380 5.06029e-12 0.40235
3 1000 9.14171835e-14 2.09540e-16 0.0022921 9.57633e-15 0.10475 9.57633e-15 0.10475
3 1500 1.09236828e-12 4.00000e-15 0.0036618 1.80000e-13 0.16478 1.80000e-13 0.16478
3 2000 3.74507974e-12 1.82349e-14 0.0048690 8.14246e-13 0.21742 8.14246e-13 0.21742
4 1000 3.67473125e-10 8.31865e-12 0.022637 6.12372e-11 0.16664 6.12372e-11 0.16664
4 1500 4.64045923e-10 1.50000e-11 0.032324 7.50000e-11 0.16162 7.50000e-11 0.16162
4 2000 5.21469186e-10 2.10163e-11 0.040302 8.66025e-11 0.16607 8.66025e-11 0.16607
5 1000 6.24762181e-11 3.95739e-12 0.063342 6.95419e-12 0.11131 7.09000e-12 0.11348
5 1500 8.80688863e-11 9.00000e-12 0.10219 1.60000e-11 0.18168 1.60000e-11 0.18168
5 2000 1.04562604e-10 1.41614e-11 0.13543 2.53223e-11 0.24217 2.50786e-11 0.23984
6 1000 2.29819214e-12 2.39674e-12 1.0429 2.28619e-11 9.9478 2.28619e-11 9.9478
6 1500 4.33275831e-11 4.00000e-12 0.092320 2.80000e-11 0.64624 2.80000e-11 0.64624
6 2000 1.88128039e-10 5.39171e-12 0.028660 3.23316e-11 0.17186 3.23316e-11 0.17186
7 1000 1.55465181e-10 7.85516e-12 0.050527 7.75672e-11 0.49894 7.75672e-11 0.49894
7 1500 1.93359634e-10 1.00000e-11 0.051717 9.50000e-11 0.49131 9.50000e-11 0.49131
7 2000 2.26510477e-10 1.17725e-11 0.051973 1.09697e-10 0.48429 1.09697e-10 0.48429

Protocol
Use fixed independent index seeds per case and T shared across laws. Cases
HH|OH, O|HH, H|OO, H|HOO, OH|HOO feed 1,2,3+7,4+5,6. Flux Boltzmann
E/kT ~ Gamma(2,1), uniform azimuth and uniform b^2 on launch disks of radii
4,2.7,2.9,4.5,5.6 angstrom. Reference effective cross section is pi R^2
times success probability, k = cross section times Maxwell mean speed.
Finite shell of same radius. No force between partners at launch. Inspect
outer 10% of radius by channel for residual reactions and contacts. Flag
any outer products for extension, report limits even if none. Classical
canonical internal coordinates conditioned on intact inner bonds (HOO
nonbridged, terminal OH beyond 1.8), isotropic, Gaussian atom velocities
minus each COM. No ZPE on these effective wells. Integer launch, J stagger,
then exact n=8 fine kick-drift, no bath, no changes to any law. Off-ledger
sampling, diagnostics and statistics only. Compare native to reference.

Require separated fragments with correct atom identities and connectivity.
Use inner bonds HH/OH/OO 1.10/1.30/1.60 A to form, keep through excursions
up to 1.70/1.80/2.00 A. Start survival at all interproduct pairs beyond
2.2 A, require same products, partners disjoint beyond 2 A continuously
for >=200 fs, reset on loss. 7 has no two departing fragments. Separately
record continuous HOO residence >=200 fs from association, no stabilized
product claim. Track transient target topologies and encounter losses.
Allow separation starts up to 300 fs from first encounter, finish survival
windows beyond the deadline. Track unresolved, unreacted and invalid entries.
Use full launches as denominator. Inspect close approaches, incident energy
and b, short-lived products and trapping to distinguish candidate causes.
No unique causal inference. No law optimization or follow-up bath run.

Budget about 10800 CPU seconds. Use a separate timing pilot and disjoint
production seeds. Set fixed batch sizes by cost, prioritize 1500 K and
rare channels. Mathematically identical H+O2 laws 8 and 9 may share paths.
Do not stop on hits. Freeze production allocation before looking at its rates.
Report two-sided 95% Wilson intervals and relative precision, target both
endpoints within 30% of point at 1500. If impractical or zero, report
inadequate precision and upper bounds explicitly. Do not change G.
