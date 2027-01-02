# RM-36e | Fixed reference at 2000 K

LA, 1 January 2027. Companion to
75b3f6555c81d5023e4954abd9e4b089706da3f620052e3def28c2025ae14964.
Old trajectories are in replay. Freeze before any new integration, score
or held-out launch. Use exactly 17 terms. Start with RM-36c including
its pinned ode_k entries. Replace two terms and append four. All effective
coefficients below are cm³ molecule⁻¹ s⁻¹, T = 2000 K. These are off-ledger
predictions with frozen initial colliders, no trajectory-dependent fitting.

Baulch et al. 2005, DOI 10.1063/1.1748524, Table 4.1 pp. 777, 780,
786 and O + OH sheet p. 806, molecular units directly.

- Replace the zero H + O2 → OH + O with 3.43e-10 T^-0.097 exp(-7560/T).
  Retain H + O2 → HO2 as a distinct measured retention proxy.
- Add O + OH → O2 + H at 2.00e-10 T^-0.352 exp(113/T).
- Add N + OH → NO + H at 1.8e-10 T^-0.2.
- Add N + NO → N2 + O at 3.5e-11. Its reverse is already present as
  measured O + N2. No detailed balance imposed on this hybrid.

Li et al. 2007, DOI 10.1002/kin.20218, Table I, reaction 20.
Replace CO + O (+M) → CO2 (+M). For R = 8.31446261815324/4.184 in
cal mol⁻¹ K⁻¹ and A = 6.02214076e23 mol⁻¹, use
kinf = 1.80e10 exp(-2380/(RT))/A and
k0 = 1.55e24 T^-2.79 exp(-4190/(RT))/A². Lindemann k = kinf L/(kinf+L)
where L = k0 (125+1.5*22+0.9*24) D, D = 1e24/18³ cm⁻³.
The only initial nonunit efficiencies are 2.5 for H2 and 1.9 for CO.

Taylor, High Temperature Air Kinetics in Garvin (1973), NBS IR 73-203,
DOI 10.6028/NBS.IR.73-203, p. 70 row 3. Add N + O + M → NO + M
at 2.8e-28 T^-1.5 (8+24+16+8) D for N2, O2, N, O only. NO starts at
zero. Exclude unlisted partners. Both third-order coefficients use
cm⁶ molecule⁻² s⁻¹ before multiplication by density. Take the continuous
limit from above at the open 2000 K boundary. No measured high-pressure
limit is supplied for this recombination. Its extrapolation in density
is a hypothesis, not a measurement. Do not identify all free histories
with reactions.

Nonvoting diagnostics only. Integrate forward extents, including NO
destruction, to explain changes. Check N + O with no stabilization
and with all 125 partners treated as air. Show the effect of removing
N + NO or N + OH one at a time. For other channels show one-at-a-time
reversions to RM-36c. Sensitivities never replace the primary prediction.
