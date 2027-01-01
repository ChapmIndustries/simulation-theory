# RM-38b | Does the prefix master equation predict NO at 2500 K?

JB, 2027-01-01. Base 0a7734f6d54ee410efebf9ba95252d33e87d07e8.
Local SHA-256 before any new trial, test draw or forecast evaluation.
No external timestamp. The RM-34, RM-35 and RM-38 data are known.
I decomposed the existing equilibrium constants, checked the one-radical
identities and inspected historical prefix cuts before this registration.
I found no law defect. Keep law 22. No corrected-law 3500 K arm.

Prediction for the primary 2500 K test is **FAIL on abundance**. The
known one-monomer equilibrium mean is below half the continuous mean.
I expect the prefix master gate and 4500 K control to pass. Treat
3500 K analyses as retrospective diagnostics only. Do not use late
data to refit a scoring prediction or to choose paths, lengths or gates.

## Arms and streams

Inherit runs/2026-12-31_rm38_REGISTRATION.md (SHA-256
a28cf5ebd7f57af2e1ce5b17cbbcc3fe44d023b93e4e2b813e63519a9d2b95cb)
including its bath, marks, ledger, observer, counting and SEs.
Use the same fixed cell and time convention, 16 independent roots
per temperature, 8 each at 0 and 8 NO. N=32 and O=9 nuclei in
14³ cubic angstroms, one free atom plus 20 dimer slots. Count all
uniform slot proposals including nulls. Observe after each trial.
Score the last two of eight equal eighths, training only on the first
six. Split after six by current x=NO. Each child starts with the
entire integer state and digest and has exact weight B/m. Each
prefix is simulated once with mass B. No pruning or outcome reuse.

| T (K) | L trials per path | B | m at zero | m otherwise |
| ---: | ---: | ---: | ---: | ---: |
| 2500 | 268435456 | 8 | 8 | 6 |
| 4500 | 2719744 | 2 | 3 | 2 |

The RM-35 screen suggests about 3e-8 products per trial at 2500 K.
8,589,934,592 weighted late trials target about 258 events. The split
favours escape from zero. Run a fresh enhanced 4500 K control. The
reference is the archived ordinary RM-35 score with SHA-256
6d55f471b55052130db761b65b9ca6817e995c69051df687957d575778d3bf0d.

For root r=0..15 use seed 381000000+100*T+r. Key = 16*seed + j,
where j=0 for training, j=1..m for children. As in RM-38,
Random(2*key) supplies a u64 proposal seed then four u64 inner seeds
(+6,+7,-6,-7) per batch, Random(2*key+1) supplies disk geometry.
Use mt19937_64 for native streams. Keep 65536 for O and 2048 for N
as maximum speculative widths, clipped to the eighth. Commit through
the first product only and regenerate the used prefix for accounting.
The first nonce is 256 * (2^32 * (2^23 + (16*T+r)*16+j) + trial),
trial one-based along the path. Use the first active of 256 tag-zero
marks after exact thinning by ha_active(T). Same sheet throughout.
Only the actual local triad is used. All pre-flux RA02 contacts
contribute, one for O and eight for N, last for speed. Keep the
0.10 eV screen, 0.05 eV product tolerance, 0.01 eV endpoint bound,
exact momentum, 300 fs isolation deadline and 200 fs hold. Only
fate 1 changes identities. Check the heat, recoil, binding and ID
accounts and replay bins, flights and branch weights. Integer or
rational state only. Floating geometry and scoring stay off ledger.

## Decision

For each fresh temperature require a full audited census, >=150
distinct AND >=150 weighted late products, >=20 actual per reversible
pair from >=2 roots per pair, >=1000 raw pre-flux samples per species
and four positive fitted directions with positive exposures. Missing
information, an audit failure or a budget stop gives INCONCLUSIVE.
Otherwise require all the following inclusive gates for 2500 K.

1. Both start means positive and larger/smaller <=1.5.
2. Pooled NO / continuous RM-35 model NO in [1/2,2]. Keep this
   comparator even at low occupancy. Conditional NO is diagnostic.
3. For EACH of 6 and 7, |weighted F-R| <= 3 sqrt(sum of event w²).
   Report unweighted bands separately.
4. All five weighted pre-flux COM temperatures within 3% of T.
5. Fresh enhanced 4500 K pooled NO / RM-35 control in [2/3,1.5]
   AND absolute difference <=3 combined independent pooled SE.
   Average siblings within each root. Per start use sample variance
   of eight roots divided by eight. Pooled variance is one quarter
   the sum for both starts.
6. NEW. Both means positive and stationary master NO / pooled NO
   in [2/3,1.5]. Use RM-38's four prefix-only product/selection
   ratios before thinning, no pseudo-counts or balance constraint.
   Normalize exact adjacent ratios y*p6/((x+1)*p-6) at even x,
   z*p7/((x+1)*p-7) at odd x with y=N2 and z=O2. Report all ten
   masses. Fit before using late observations in the comparison.

PASS requires every gate. Otherwise FAIL when information is complete.
Report the four local checks and new master check also at 4500 K
as a separate verdict. Only the shared control and its information
requirement propagate from 4500 K to 2500 K as in RM-38. No top-ups,
event stopping, retry with new keys, or passing on a subset.

## Execution

From the repo root, build the optional _air and _air_draw libraries
as in RM-38. Use PYTHONPATH=src and a fresh directory OUT.

    python -u -m experiments.thermal_no OUT --rm38b --stage simulate --jobs 9
    python -u -m experiments.thermal_no OUT --rm38b --stage analyze

Record raw stream hashes, timings, audit, bins, products, rates, master,
approach, replica, score and diagnostic tables. Stop production near
13000 aggregate process CPU seconds to leave room for checks under
14400 total. Charge builds, analysis, tests and development too.
Performance changes must preserve the specified draws and integer
decisions. Diagnostic sensitivity calculations including retrospective
window fits, partition corrections and finite-time propagation cannot
change any gate.
