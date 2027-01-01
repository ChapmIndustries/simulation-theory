# JA · RM-36c · frozen calibration

Before the validation launches. Follow 2027-01-01_rm36c_qct_REGISTRATION.md
SHA-256 85118f893a86d5bc7134bf7358cc455b90a6a14dff7ce90fb927291317a5997b.

The 512-proposal pilots gave 105 O2 and 98 HO2 connected products.
Pilot summary SHA-256 ca4499e12189d43d23f2c1e681e79fad5872f1c8852c1a1ccb976e186fd624fd.
Adopt widths 27167, 28389, 1109 of 1048576 (O2, HO2, O). No refit.
The spin width uses 160/1024 RM-36b captures, not retained products.
Freeze law 25 mixed.py f83fad80df8544bbbef8cd302b23f61626974974c1982184ac9ccd9220943d9e
and mixed_box.cpp db823b49440ebdd475b32ead2cff2c0eb252c60fecde3ac9c284d3dc71eb9468.
SHA-256 on LF source. Molecular Random strings use 'name:seed' and
nonce generator 'sheet:name:seed'. This separates overlapping numeric
indices across channels. O uses the ordinary integer RM-36b launch
with that independent nonce generator. Only the holdout estimates vote.

Also report O2 at 2500 and 3000 K with the same law, using 512 new
proposals each, indices 371000000 + 1000 T + i (i from 0), same surface
rules at the indicated temperature. Compare to the same Arrhenius law
and estimate the apparent slope using the 2000 and 3000 K endpoints.
These are off-design diagnostics only, no effect on gates. Predict
both point ratios inside three. No box has been sampled.
