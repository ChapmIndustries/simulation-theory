# RM-21 | Spin surfaces and observation time | ZB | 2026-12-30

Base 57b241126e53f1f7e0f75f55c16b1c4213eb9d1b. Local freeze by SHA-256
before new launches, force evaluations, tests or replay. No independent
timestamp. No fitting or optional stopping. The earlier RM-19 results
and review US are known. This registration supersedes no earlier gate.

## Intervention

One prepared, isolated encounter per launch. Case 3 has permanent roles
H incoming (0), H resident (1), O (2,3). Label it once at the first
minimum-image separation <= 2 Å of 0 from any target site, including
tick zero. Until contact use TRANSFER. Key BLAKE2b with the 16-byte
little-endian unsigned launch seed, person st-chem-v13, digest_size=32,
message the unsigned 8-byte little-endian encounter counter (zero here).
Low two bits of digest byte 0 equal 0 selects singlet, otherwise triplet.
Retain through exits and recrossings. Untagged controls stay on TRANSFER.

Law 14 SPIN_WEIGHTED, ruleset 0x434D000D, receipt domain st-chem-v13.
Add a scalar term to TRANSFER. Let W be v0.8 pair occupancy, L the OO
pair taper (1.60 to 2.00 Å), all converted from S to U by nearest-even.
Write * for nearest-even fixed-U multiplication, coefficients rounded
to U first. Singlet adds (0.265 * L) * (W01 * (W12 + W13)) eV.
Triplet adds (5.105 * L) * (W02 + W03) eV. Missing edges are zero.
Take the same independent ±1 graph probes as the baseline. The singlet
penalizes abstraction in the reactant complex. On triplet cancel most
incoming OH binding and penalize addition while OO is intact. Scales
come from (8.4−2.3) kcal/mol and 4.411 eV + 16.0 kcal/mol, rounded to
meV. These are structural proxies, with no claim to reproduce saddles.
Expect fewer triplet captures and a lower overall split fraction.
No spin conversion, product assignment, rate weighting or heat injection.

## Design and observer

T = 1500 K. Cases 0..4 respectively N = 128,128,128,3300,128 with
indices 0..N−1. Seed = 2120261230000000 + case × 1000000 + index.
Use qct.sample with the full RM-15 radii and unchanged canonical,
flux-weighted draw. Compare identical integer starts across laws 9
and 14. Compute both deadlines on each. Budget about four CPU hours
including full RM-15 compatibility replay. Omit optional COUPLED to
reserve the replay and primary pairs. No discarded starts.

In case 3 run two RM-19 extended judges per path. Use hysteretic links
as in rm15.cpp and independent partner clocks. Latest start after first
contact is floor(D/DT), D=300 or 2000 fs. Require ceil(200/DT) further
steps, allowed past D, with start beyond 2.2 Å and reset at <=2 Å or
graph loss. First confirmation absorbs. Keep original escape test every
16 steps and 301750-step precontact guard. Record two OH (4), H2+O2
(5), water+O, H+HO2 including exchange or original escape, intact HOOH
at censoring (OO plus two OH with distinct O and H, extra links OK),
other unresolved, and guard separately. Use the final hysteretic graph
at the judge stop. Intact is censored, never called stabilized.

Formation is the first such HOOH graph at or after contact. Record
first subsequent hysteretic OO loss, even if it reforms, and separately
the start of retained 2OH separation. Report formation-to-first-loss
and formation-to-retained-split distributions in fs (edges 0, 50, 100,
200, 300, 500, 1000, 2000, infinity, upper inclusive), medians, counts
without formation, without loss and without retained fission. Direct
splits without formation stay in the rate. Report endpoint cross-energy
defects and require conserved integer momentum. Cases 0,1,2,4 retain
their RM-15 observers with the same two latest-start limits and fixed
precontact guard. Channel 7 remains only a residence proxy.

## Single decision

PASS iff on SPIN_WEIGHTED at 2000 fs the point rate k4/reference4 is
in [1/3,3], (n4/n5)/(reference4/reference5) is in [1/2,2] with positive
denominator, and the five spectator channels 1,2,3,6,7 have exactly
matching paired event indicators at both deadlines. The last is stricter
than statistical agreement because those starts have no encounter tag.
Invalid, incomplete, unpaired or guard-exhausted campaigns cannot pass.

Use RM-19 reference19 at 1500 K including in-range Tsang–Hampson
for 4 and 5. Also disclose the full rate and branching comparison to
extrapolated RM-15 Baulch at 1500 K, outside 250–1000 K, without
switching the primary. k = pi R² mean_speed × 1e−9 times hits/N in
cm³ molecule⁻¹ s⁻¹. One split is one event. Use 95% Wilson intervals
on event fractions and transform n4/(n4+n5) to odds. Treat references
as fixed. Show paired 4 gains/losses by deadline, deadline gains by law
and the difference of differences of hit proportions with paired
standard error over independent launches. All auxiliary comparisons
are descriptive. No arm selection. Replay the full RM-15 plan and
check the sorted complete LF lines including header against SHA-256
39b7a18923ba26c7fde8fa7fbffefd1048cd94246f08e9149fabfcdb96c22c10.
