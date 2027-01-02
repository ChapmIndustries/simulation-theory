# VALENCE_CHEMISTRY v0.1.1 · law 27

Ruleset `0x434D001A`, domain `st-chem-v26`. Experimental, not registered.
v0.1.1 (errata): the integer arithmetic below is now normative, after the
KE clean-room check could not reproduce v0.1 bit for bit from prose alone.
No behaviour changed.
Law 27 is [MIXED_CHEMISTRY (law 23)](CONTRACT_MixedChemistry_v0.1.md) with
one change: the bond order of C–H and N–H bonds knows that carbon has
valence 4 and nitrogen valence 3. Module `reactive_md/valence.py`.

## Why

Laws 18–23 divide each bond's attraction `a_e` by the norm
`n_e = sqrt(sum of a_j^2 over every bond j touching either end of e)`. For
n equal bonds on one atom this gives `n R − sqrt(n) A`; for a Morse pair the
relaxed minimum of that is the depth of a single bond, whatever n is. So
carbon and nitrogen held one hydrogen each: relaxed CH2, CH3 and CH4 all
bound 3.64 eV (the CH depth) and NH2, NH3 3.60 eV, against measured 8.27,
13.35, 18.23 and 7.92, 12.92 eV. The natural-abundance chamber therefore
made CH and NH but never methane or ammonia.

## Rule

Everything is law 23 (graph, N preparation, TRANSFER substitution, HOCO
terms, barrier, mechanics, energy denominator, receipts) except the pair
kernel `pairs`, which replaces `carbon._evaluate` inside HOCO_PATH's
evaluation of the active graph. The four-site HOCO basin keeps subtracting
the law-20 pair energy of its isolated motif. The H/O-only subtraction is
unchanged, because it has no C or N.

### Integer arithmetic (normative, errata v0.1.1)

Everything is integer. `F = 2^40`, `Q = 2^32`. `near(x, m)` for `m > 0` is
round-to-nearest of `x/m`, ties to even (`q, r = divmod(x, m)`; add 1 if
`2r > m` or `2r = m` and `q` is odd), also for negative `x`.
`mul(x, y) = near(x·y, F)`. `isqrt` is the floor square root. Pair rows
`(R, a, R', a')` come from `carbon.radial(kind, r)` with `r = isqrt(|d|^2)`;
an edge whose row is all zero is dropped before anything below. Expressions
are evaluated exactly in the order written; the reference is
`valence.pairs`, and `experiments/mixed_box.cpp::stars_valence` matches it
bit for bit.

Constants:

- `V[C] = 4`, `V[N] = 3`. `KAPPA = 4`.
- `NU` by kind index (HH, HO, OO, NH, NO, NN, CH, CO, CN, CC) =
  (0, 0, 0, 1, 2, 3, 1, 2, 3, 1).
- `ALPHA[kind] = radial(kind, near(int(r_e · 10^9) · Q, 10^9))[1]`, with
  `r_e` the decimal string `carbon.PARAM[kind][1]` read exactly.
- `BETA[C] = near(118408799 · F, 10^9)`, `BETA[N] = near(94220757 · F, 10^9)`.

Per bond j with `NU > 0`: `t = near(a_j · F, ALPHA)`. If `t ≥ F`:
`w = F`, `w' = 0`; else `u = F − t`, `u2 = mul(u, u)`, `w = F − mul(u2, u)`,
`w' = 3·u2`. Per atom k that is C or N: `P_k = Σ NU_j · w_j` over its
bonds. `S_v = Σ a_j^2` over the bonds at atom v (unrounded).

For each edge `factor_e` starts at 0. For a C–H or N–H edge e (centre k,
hydrogen h, attraction a):

    E = P_k − V_k·F
    PSI, PSI' = (0, 0) if E ≤ 0;
                (KAPPA·near(E·E, F), KAPPA·2E) if E < F/2 (F/2 = F // 2);
                (KAPPA·(E − F//4), KAPPA·F) otherwise
    x = P_k − w_e;  m = V_k − 1
    g, g' = (F + BETA_k, 0) if x ≥ m·F;
            else q = F − near(x, m):
                 (F + mul(BETA_k, F − mul(q, q)), mul(BETA_k, near(2q, m)))
    n = isqrt(S_h + a · mul(a, PSI));  bs = near(a·F, n) if n else 0
    share = mul(g, bs);  norm = n;  skip the rest if n = 0
    sb = mul(share, bs);  big = mul(sb, bs)
    factor_e += 2·share − mul(big, F + PSI) − near(mul(big, mul(PSI', mul(t_e, w'_e))), 2)
    for f ≠ e at h:  factor_f −= mul(near(a_f·F, n), sb)
    for f ≠ e at k:  rho = mul(near(a·F, ALPHA[kind f]), w'_f)
                     factor_f += NU_f · (mul(g', mul(rho, bs)) − near(mul(big, mul(PSI', rho)), 2))

Every other edge e (ends i, j): `n = isqrt(S_i + S_j − a^2)`,
`share = near(a·F, n)` if `n` else 0; if `n > 0`: `s2 = mul(share, share)`,
`factor_e += 2·share`, and for every edge f in the union of the stars of
i and j (e included once) `factor_f −= mul(near(a_f·F, n), s2)`.

Energy (owner i of edge (i, j)) adds `R − mul(a, share)`; the slope is
`R' − mul(a', factor_e)`, and the impulse on each axis is
`near(−slope·d_k, r·2^12)` at i and its negative at j. The C–O bend terms
and the final `<< 19` are law 18's. All other bonds keep the law-23 norm
over both stars (C–H and N–H attractions still enter a C–O or C–N norm at
the carbon, as before). Bond census: as law 23, `2a > norm` and inside the
inner radius.

Inside law 23 the swap is exact: potential and kick of law 27 equal law 23's
minus `carbon._evaluate` plus `pairs`, both on law 23's active graph (all
edges except N–O edges at a sextet-marked N); bonds come from `pairs`.

Inherited O–C–O bend (law 18, restated for reproduction): at each carbon
keep C–O arms with r > 0 and a > 0, oriented d = x_C − x_O. Set
A₀ = near(44192422881 F, 10⁹), B = near(12928893272 F, 10⁹),
t = min(F, near(a F, A₀)), w = mul(t, 2F − t),
w′ = mul(2(F − t), near(a′ F, A₀)). For each unordered arm pair i, j set
c = clamp(near(F d_i·d_j, r_i r_j), −F, F) and W = mul(B, mul(w_i, w_j)).
Add mul(W, c) once in Q40. For both arm orders and each axis set
h_i = near(F d_i,axis, r_i) and likewise h_j,
L = mul(c, mul(B, mul(w′_i, w_j))),
G = mul(L, h_i) + near(Q mul(W, h_j − mul(c, h_i)), r_i); add near(−G, 4096)
to C and its opposite to O_i. The HOCO saddle and basin terms are those of
`hoco_saddle.py` and `hoco_path.py` at the PR 151 revision, shared with
law 23 and not restated here.

## Frame hash

Law-23 frame hash computed with law 27's domain, ruleset and ID, then
BLAKE2b-256 personalized by `st-chem-v26` over ASCII `valence` and that
32-byte hash.

## Worked examples (tests/test_valence_chemistry.py)

1. Tetrahedral CH4 at 1.063 Å binds 18.228 eV (measured De 18.228,
   fitted). NH3 at 0.997 Å with tetrahedral angles binds 12.88 eV
   (relaxed 12.924, measured 12.923, fitted).
2. An additional H costs energy on a short approach (1.15 Å from the
   carbon of CH4 or the nitrogen of NH3). The benchmark start for CH5
   reaches the CH4 + H energy to displayed precision, and the symmetric
   NH4 start stays symmetric. Other starts give shallow extra-H wells
   without an extra census bond: about 20 meV below CH4 + H at 1.83 Å and
   28 meV below NH3 + H at 1.76 Å (KE clean-room check,
   runs/2027-01-01_valence_clean_room.md), against 4.9 and 4.7 eV for a
   real fourth or fifth bond. At 2000 K (kT = 0.17 eV) they hold nothing.
3. Molecules with no C–H or N–H bond (CO2, N2 + O, water with a distant CO,
   H/O) evaluate bit-identically to law 23.
4. Radial kicks use the specified rounded analytic slopes. A centred
   difference checks them approximately (relative tolerance 3e-3 at a
   2^-16 Å step); literal integer equality with a finite difference is
   not expected.
6. The KE clean-room reference `impl/valence_ref.py`
   (tests/test_valence_differential.py) reproduces every pair and
   full-frame result of this module once the arithmetic above is applied.
5. A block conserves energy within the band, replays and undoes.

## Measured checks (runs/2027-01-01_valence_benchmark.md)

Fitted only to CH4 and NH3. Out of sample: CH2 +0.1%, CH3 +0.0%, NH2
+4.2%, HCN −18.5%, H2CO +13.0%, C2H2 −31%, C2H4 −19%, C2H6 −9%. Law 23
left all of these at a single bond's depth or in fragments.

## Known limits

- Heavy–heavy pairs are still single diatomic curves: C–C is the C2
  molecule and C–O is carbon monoxide, with no single/double/triple
  distinction, so multiple-bonded hydrocarbons are underbound, methanol
  splits into CH3 + OH, and C–C in ethane is short (1.27 Å).
- H/O TRANSFER (laws 9 and up) was fitted to D0 (H2 4.478, H2O 9.51 eV),
  while the C–H, N–H and heavy pairs follow De. Against H2, methane is
  favoured by about 0.5 eV more than the De difference.
