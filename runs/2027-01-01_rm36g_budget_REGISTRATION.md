# RM-36g | Diagnostic nitrogen accounting

Parent 19a6b1abb2ec19b3fd00ef0e27aa3567b7b36ae2c5d3eea57fe3fe549978c902.
Freeze before new channel attribution. The old controls are running.
Motivation includes prior RM-36f evidence from the retained pairs.
Nothing here changes selection or gates.

Count N, OH, H2, NH, N2, O, O2 and NO only as isolated components.
For each draw integrate actual pair populations over the half-open
graph intervals to the three times. No products of cross-box totals.
N+N2 exchanges return a free N. Compare total incident energy above
the N2 minimum for exchange to the 2.05 eV classical N3 barrier of
Wang et al. AIAA 2004-0337. This is an energy scale, not k.

Compare N+H2 and N+NH exposure predictions with graph transitions.
Record the first entry of every new continuous NH or N2 pair spell
lasting ≥5 fs, except genesis. Search at most 50 fs back and no
further than the last exit of that same pair. Choose the most recent
isolated disjoint partition of its two sites persisting ≥5 fs. Require
the named third site free for the first 5 fs of the product and no
outside bond on those sites between precursor and product for a strict
binary assignment. Keep unmatched spells. Report free+free associations
separately without identifying a third body. Finite residence, bath
steps and limited graph information preclude an asymptotic rate.

For scale only, estimate the N+N+M event count as the time integral of
N(N-1) times [7.6e-32 N2 / sqrt(T) + 3.8e-32 (O2+O+NO) / sqrt(T)
+ 6.5e-27 max(N-2,0) / T^1.5] / V² in cm and seconds. Taylor row in
NBS TN 866 p. 33 (8.8M), lower limit at 2000 K. This convention has
loss 2k[N]^2[M]. Keep unidentified colliders out. These rates and
graph labels are diagnostic and do not enter the frozen ODE or law.
