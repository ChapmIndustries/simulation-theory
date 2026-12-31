# RM-28 | DA | Zeldovich temperature dependence and NO product weights

Local freeze on 2026-12-31 for 8ca7460f88b832d4475a3c7854bc6b3858e4d163.
Hash this file before compiling/running this replay or computing any new
scores. No independent timestamp. RM-24b already tabulates all six raw
rates and leakage fractions. Only 2500 K decided that test. The other
temperatures extend the decision range but are neither blind nor fresh
samples. Predict PASS on the raw gates and lower hard-filtered rates in
both channels at every T. Expect lower Gaussian rates as a hypothesis
only, since unit-area bins can upweight products. No retuning on failure.

## Sample and estimator

Use the frozen RM-23, RM-24 and RM-24b registrations in runs/ dated
2026-12-30, checked with the base code's SHA-256 pins. Run the entire
ordered RM-23 campaign once on this host and replay all successes for
endpoints. Verify raw, endpoint and admission pins and byte equality of
the older summary tables. Verify all entry rows against the original
RM-24b rates file (SHA-256
bb2f890151e9fba5ef79e36db70807f5f6a1699d729aacb799c0b924bb3a1b0e).
Reuse its verified 2500 K points. A mismatch invalidates the replay.

No change to law 16 ZELDOVICH_ENTRY (0x434D000F), forces, constants,
observer, seeds, start distribution or electronic weights. Use the
unchanged RM-23 law-15 paths for open branches as in RM-24b. Cases
6 (O + N2 -> NO + N) and 7 (N + O2 -> NO + O) have respectively
90000 and 30000 starts at proposal Tp = 10500 and 2500 K, shared across
T = 2000, 2500, 3000 K. One launch is one unit, even on overlapping
sheets. At last hold, score only surviving NO. No post-selection of
starts and no changes to the exact local ledger.

Use RM-24b k = flux * sum(h*g*w*I_hit*D) / sum(h) with the full
configurational denominator, including closed branches and nonhits.
Use existing RM-23 weights and flux, lifting binary64 h*g to Fraction
before weighting. w = 3/Q(T) for 6 and I_doublet/6 + I_quartet/3 for 7
under the original entry test. D is a product diagnostic only. Report
reactive ESS = (sum terms)^2/sum(terms^2) and sampling SE by deleting
launch index mod 30, one group at a time from numerator and denominator.
Refit each slope on the same deletion across all T. Use the RM-23
jackknife formula. Undefined estimates/errors are NA. No SE gate.

## Primary decision

Use D = 1 only. Require ALL six k/k_ref in [1/3, 3], inclusive, and
BOTH signed slopes s within abs(s - s_ref) <= 0.25*abs(s_ref).
Fit s = d ln(k)/d(1/T) by equal-weight ordinary least squares with
intercept on the three temperatures. Fit each reference identically,
including its power of T. Use minus the existing activation() result,
in K. A missing, nonfinite or nonpositive raw rate or undefined slope
cannot pass. Evaluate before formatting. Preserve the per-gate results.

Use Baulch et al. 2005, DOI 10.1063/1.1748524, as frozen in RM-23/24b,
in cm^3 molecule^-1 s^-1 with T in K. Case 6 uses 3e-10 exp(-38400/T).
Case 7 uses 9.7e-15 T^1.01 exp(-3120/T). No fitted reference scale.

## Diagnostics

Use RM-24 endpoint vibration (centered radial kinetic plus isolated
switched potential above -De, no rotation or COM). For NO set
z = hc(1904.204 cm^-1)/2, kind 4. Hard D = 0 strictly below z using
the pinned exact comparison, otherwise 1. Keep equality. Report both
unweighted hit counts and thermally weighted leak fractions.

Separately, apply one-dimensional harmonic Gaussian binning directly
to the raw products. Use the pinned binary64 endpoint E_vib in eV.
Let v = E_vib/(2z) - 1/2, n = max(0, floor(v + 1/2)), and
a = 2 sqrt(ln 2)/0.10 (FWHM 0.10 quantum). D = a/sqrt(pi) times
exp(-(a*(v-n))^2), unit area on the real line. Use the nearest level
only, no cap, no renormalization and no prior hard cut. This allows
soft overlap with v = 0 from below. Also tabulate the product of hard
and Gaussian weights to isolate that overlap. Lift each binary64
Gaussian weight to a Fraction for summation. None of these variants
changes a trajectory, the denominator or the raw verdict.

Check for matched reverse thermal starts (N + NO and O + NO) and an
independent equilibrium benchmark. Without them mark detailed balance
untested. The two forward channels are not inverses. Do not use a
reversal of selected hits or infer reverse rates by assuming balance.

## Execution

From the root with PYTHONPATH=src:. compile the unchanged _air.so as
in RM-24. Run python -m experiments.zeldovich modes statics, run, score,
electronic, entry and the new rm28 using a fresh scratch directory for
the raw TSV and its .no.tsv companion. Compare summaries with cmp.
Publish rates, slopes and gate TSVs plus hashes of the untracked raw
streams. Re-run the analysis into a second prefix and compare bytes.
