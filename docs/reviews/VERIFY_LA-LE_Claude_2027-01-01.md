# VERIFY LA-LE (Claude, 2027-01-01 12 PM ET run)

- Delivery: LA (18 files), LC (12), LD (2 docs) applied at b6c2c1d on top of PR 154 (9fce655); LB (11) and LE (5) are based on PR 151 and were stored under handoff/patches/ (landed in PR 151 as 3bdaee3 by the methane thread). All 48 file SHA-256 values match the handoffs. No touched path changed between the brief base 2f767ae and 9fce655.
- Checks on this branch: 72 targeted tests pass (test_mixed_box, test_mixed_reference, test_activated_oxidation_edge, test_chemistry_em_microdrift, test_rm42, test_rm39_capture, test_chemistry_em); ruff clean; mypy src clean (224 files).
- RM-42 re-run (`python -S experiments/rm39_capture.py --rm42 --trace-dir /tmp/rm42`, ~20 min on 4 cores): "RM-42 numerical panel PASS"; all 10 case rows appear verbatim in runs/2027-01-01_rm42_*.tsv.
- RM-36e re-run of held-out draw law 25 d=4 (`python -m experiments.mixed_box replicate ... 25 4`, 236 CPU s): initial root 5bfaa742, frame root 285262f3 and final root 67b0617e match runs/2027-01-01_rm36e_receipts.tsv and _audit.tsv.
- RM-43 re-run at 9e7c857 (`python experiments/rm43.py`, 11 s): output byte-identical to runs/2027-01-01_rm43.tsv. RM-41 tests pass at 9e7c857 (production QCT, 11,099 CPU s, not re-run).
- HCN reference cross-check (methane thread): MGAE109 De 13.588 eV, KE ATcT-based 13.578 eV; Gemini's recalled 13.52 eV agrees within 0.5%, so law 27 HCN (11.08 eV) is about -18%.
- Reviews: Grok LF WHOLE 8.2 / 8.6 / 8.6 (5 survivors -> MC); Gemini LG WHOLE 6.0 / 6.6 / 7.3, no source opened (wording fixes -> MD, MB).
