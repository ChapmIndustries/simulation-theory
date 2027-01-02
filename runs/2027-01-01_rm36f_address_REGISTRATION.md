# RM-36f | Independent projectile marks

Supplement to ba3c07363e2696b8f31e54a4c7f00c9bec5327ba242f35b9305038da89eb5869.
Frozen while the first ordinary campaign and boxes were running, after
five single-address wiring checks (i=0 in streams 0–4) and normalization
checks. No N campaign rates or box outcomes inspected. The original
registration stands as written, with its literal outcomes reported.

Mixed marks hash seed + site. For X,N,O with X=N the original sequence
tries target addresses base+1, base+2, ... . On accepting a>0, site 0
uses base+a, the just-rejected target address. This forces mark 6 and
violates the intended unconditional entrance. Expect 75% closed N in
stream 0. The first-attempt subset a=0 is unbiased, with about half
the original count. Report this diagnostic as well. This issue cannot
affect the one-mark H or O streams.

Run a new independent corrected estimate with j=5, N=8192, i=0..8191,
all the ordinary N settings and forecasts unchanged. Use frame seed
512*(address mod 2^54) + 2*a, 0 ≤ a < 256, first binding target.
Only odd offsets determine acceptance. All projectile offsets are
even. Never reject on projectile. Verify disjoint address ranges.
Give both point gates, with the corrected run the physical N estimate
and the original run a sampling control. No pooling. Keep the same
aggregate worker cap, subtracting ordinary and corrective costs before
tail runs. If aggregate resources prevent completion of stream 5,
identify the first-attempt subset separately and report any truncation.
No dynamics, thresholds, literature inputs or hypotheses changed.
