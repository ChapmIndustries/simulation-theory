# Does more singlet capture produce more 2OH?

BB · RM-25 · 30 December 2026 · proposed law 17 SINGLET_CAPTURE

The H + HO₂ singlet can enter a deep peroxide well without an entrance
saddle. Some of those trajectories recross, while some form water or two
OH radicals. Separate three questions. Did the reactants reach short range?
Did opposite OH arms form while OO was still bonded? Did two OH survive
separation? The second question defines the primary capture proxy here.

Jasper et al., [DOI 10.3389/fphy.2022.1003010](https://doi.org/10.3389/fphy.2022.1003010),
Sec. 3.2 and Figs. 2–4, support the barrierless route and substantial
back reaction. Their distance and dividing-surface diagnostics differ
from our hysteretic graph. The brief's ≥98% share at this temperature is
unverified here and plays no role in the force, labels or scoring.

## An independent estimate of the attraction

All inputs below were fixed without adjusting to RM-15 or RM-21 rates.
Table I of von Lilienfeld & Tkatchenko,
[DOI 10.1063/1.3432765](https://doi.org/10.1063/1.3432765), gives these
polarizabilities and self dispersion coefficients in atomic units.

| Site proxy | α in a₀³ | Cᵢᵢ in Eₕ a₀⁶ | Mixed with free H |
|---|---:|---:|---:|
| Free H | 4.50 | 6.5 | — |
| Bound H | 2.75 | 2.42 | 3.96610 |
| O sp² | 4.92 | 13.0 | 8.89618 |
| O sp³ | 4.81 | 12.4 | 8.69068 |

Use the single-oscillator combination rule in Tkatchenko & Scheffler,
[DOI 10.1103/PhysRevLett.102.073005](https://doi.org/10.1103/PhysRevLett.102.073005),
Eq. 6, Cᵢⱼ = 2 Cᵢᵢ Cⱼⱼ / [(αⱼ/αᵢ) Cᵢᵢ + (αᵢ/αⱼ) Cⱼⱼ]. Summing
for one bound H and one of each O proxy gives 21.55296 atomic units.
Assigning an sp² proxy to the terminal O and sp³ to the hydroxyl O,
then adding independent atom contributions, is **unverified for HO₂**.
Only the sum enters the dynamics, which treat both oxygens symmetrically.

Saito & Matsumura, [DOI 10.1016/0022-2852(80)90268-4](https://doi.org/10.1016/0022-2852%2880%2990268-4),
report μ = 2.090 ± 0.034 D for HO₂. A dipole gives squared field
μ²(1+3 cos²θ)/r⁶ in atomic units. Averaging over isotropic orientations
and multiplying by −α_H/2 gives induction coefficient α_H μ² = 3.04257.
The isotropic average is a modeling assumption. From CODATA 2022,
[DOI 10.1103/RevModPhys.97.025002](https://doi.org/10.1103/RevModPhys.97.025002),
Eₕ = 27.211386245981 eV, a₀ = 0.529177210544 Å and e a₀ ≈ 2.54174647 D
using 1 D = 10⁻²¹/299792458 C m. Thus one atomic unit is 0.597526902
eV Å⁶. Total C₆ ≈ 24.59553 atomic units or 14.69649 eV Å⁶. Fix **14.70**
at two decimal places. These digits specify a reproducible proxy.
There is no measured H–HO₂ C₆ or fitted electronic potential in this model.

## Scalar and state

One prepared isolated encounter has permanent order incoming H (0),
resident H (1) and O (2,3). Assign 1 or 3 at preparation using exactly
the [law 14 draw](PROPOSAL_SPIN_WEIGHTED_HHO2.md), including its
st-chem-v13 personalization for paired labels. Unpolarized doublets
have 1 singlet and 3 triplet substates. Retain the label through the
whole trial. The state field contact means label tick (0 in a prepared
quartet, −1 on spectators). The separate observer starts its clock only
at the first cross distance ≤2 Å. Earlier labeling leaves triplet paths
unchanged since all incoming occupancies in the original triplet term
and their probes are zero beyond 2 Å. There is no second draw or final
spin reweighting. This assumption retains the law 14 H exchange bias.

Use the unchanged law 14 potential, including its 0.265 eV and 5.105 eV
proxies traced to Jasper et al. in that proposal. Add the following
energy only on the singlet, with distances in Å.

    r = |d02 + d03|/2
    A = F12(1.25,1.68)     B = F13(1.25,1.68)
    G = F23(1.60,2.00) [1 − (1 − A)(1 − B)]
    W = F_r(3.50,4.00)
    ΔV = −G W C₆ / (r⁶ + 2⁶)

F falls from one to zero with the existing quintic. At full connectivity
the radial derivative is attractive, the depth is bounded by 14.70/64
eV and the force stays finite at the origin. At r = 3 Å the addition
is about −0.01854 eV. OO rupture or loss of both resident OH arms
turns the energy off smoothly. Separated product asymptotes keep their
old energies. The gate changes internal forces during dissociation, and
the finite short-range addition can bias the well and branching. Real
induction and dispersion also act on triplets. Applying this effective
term only on the singlet isolates the requested intervention.

The following **unverified model and numerical choices** have no claimed
experimental calibration. The oxygen midpoint approximates the HO₂ center.
The OO and OH windows are inherited from the v0.8 fitted wells
(`coordination.py` and `rm15_fit.h` on 2d8db97). The cap length equals
the RM-21 contact radius. The 4 Å cutoff leaves 0.5 Å inside the fixed
4.5 Å launch sphere. Use another 0.5 Å for the taper. In the launch
geometry the HO₂ center differs from the midpoint by at most
(1.30 + 1.60/2) m_H/(2 m_O + m_H) < 0.065 Å plus rounding. Check that
the launch clears support explicitly. Damping and truncation make the
effective tail weaker than the ideal power law and remove its infinite
range. No choice was selected by scanning trajectory outcomes.

## Local integer implementation

Use the existing Q = 2³² ticks/Å, S = 2⁹⁶ radial scale, U = 2⁵⁹ per eV,
and eight fine steps per block. As in the
[freeze](../../runs/2026-12-30_rm25_REGISTRATION.md), floor each S
length and apply the original integer taper. Round ties to even on
conversion to U and on every U product. With d in Q ticks, choose
u = round(|d02+d03|²/2048) to represent (r/4)² in U. Cube by two U
products to v. Use depth = round(C₆_U U/(4096 v + 64 U)). Form the
energy as −((G × W) × depth), rounding each product. The normalization
keeps u ≤ U on support and the depth numerator below 15 U², within
signed 128 bits. Python uses unbounded integers. Native root and taper
use the inherited multiprecision helpers. No floating point enters a kick.

Probe each of 02, 03, 12, 13, 23 independently at ±1 per coordinate.
Apply V(−1) − V(+1) to i and its negative to j. Both incoming edges
perturb the same sum. Each still contributes a separate kick. Include
all gate derivatives and preserve the original bond graph. On support,
both incoming O distances are ≤4 + 2/2 = 5 Å. The resident H is at most
another 1.68 Å away, hence the diameter including a probe is <7 Å.
The 7 Å cells and their 26 neighbours suffice. Retain the one-quantum
edge halo. For a prepared box require width ≥11 Å so each active arm
has a unique nearest image. Reject opposite-face false midpoints when
|d02 − d03| exceeds 2Q+2 ticks. Native isolated runs stay in the middle
half of the 4096 Å box, so their unwrapped differences already implement
the minimum image. This law has no rule for competing bulk encounters.

State and receipt roots use 0x434D0010 and st-chem-v16. The full schedule
checks exact momentum and the inherited cross-energy band at every
boundary and interior tick. Undo reconstructs and verifies the parent.
Off-ledger trajectories use the native stepper, endpoint momentum checks
and cross-energy diagnostics. They do not certify interior block bands.

## Capture comparison and decision

For an ideal central −C₆/r⁶ potential at collision energy E and impact b,
maximize E b²/r² − C₆/r⁶ and set its maximum to E. Then r*⁶ = 2 C₆/E,
b*² = 3 r*²/2. The unit-absorption area is π b*². See Jachymski et al.,
[arXiv:1407.8030](https://arxiv.org/abs/1407.8030), classical Langevin
limit. The RM-21 flux law has density x exp(−x) for x = E/(kBT), so
the effective area is (3π/2) Γ(5/3) (2 C₆/kBT)^(1/3). This is 25.968 Å²
at 1500 K using kB = 8.617333262145 × 10⁻⁵ eV/K (CODATA, qct.KB).
Also average min(πR², π b*²) on sampled singlet energies. This corrects
disk size only. Neither calculation includes gating, anisotropy,
recrossing, damping, competing exits or finite launch dynamics.

Estimate each singlet area as πR² times successes divided by **all**
singlet draws. Give the ideal statistical 1/4 weight and the empirical
singlet-weighted area separately. The rate uses all 3300 launches once.
Baulch et al., [DOI 10.1063/1.1748524](https://doi.org/10.1063/1.1748524),
Table 4.1 p. 780, give 7.4 × 10⁻¹⁰ exp(−700/T) for channel 4 at
250–1000 K. The requested 1500 K gate extrapolates this expression.
Use the literal 3.888 for the branching target. The in-range sensitivity
uses the inherited RM-19 Tsang & Hampson expression (1986, DOI
10.1063/1.555759, NIST record 1986TSA/HAM1087:218). None of these
benchmarks enters the potential.
