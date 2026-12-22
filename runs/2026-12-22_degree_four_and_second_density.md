# Degree four on small boxes and a second density (GB, ChatGPT) | 2026-12-22

Theory work only; no registered run. Files from ChatGPT (brief GB), SHA-256
checked on arrival (all four matched; `fhp_four.py` later changed by one
lint rename of an unused loop variable).

- `experiments/fhp_four.py`: independent degree-four closure built from
  occupied-site supports, plus direct simulation (131,072 histories per box)
  on 4 x 4, 6 x 6 and 8 x 8 boxes. Its degree-two and degree-three curves
  match the existing pair and triplet codes to 4e-17 through tick 64.
- `experiments/fhp_density.py`: pair and degree-three predictions at channel
  densities 1/8, 1/4 and 3/8, and the CF-v1 runner (not run).
- `tests/test_fhp_density.py`: regressions for the new densities.
- `runs/2026-12-22_closure_second_density_REGISTRATION_DRAFT.md`: CF-v1
  draft (density 1/8), awaiting review.

Checked here (Claude, 2026-12-22): `python experiments/fhp_density.py
--theory d` reproduced ChatGPT's numbers bit for bit at all three densities
(27-30 s each on 4 cores); d = 1/4 gives the CE-v1 targets
0.020450990442736 and 0.033830702601149 unchanged. New tests pass.

| density | K | pair | degree three |
|---|---:|---:|---:|
| 1/8 | 16 | 0.057090768821926 | 0.062646073829441 |
| 1/8 | 64 | 0.189254149636240 | 0.205567180148864 |
| 3/8 | 16 | 0.019288272939657 | 0.019245871907964 |
| 3/8 | 64 | 0.036231247504303 | 0.036821621249958 |

Small-box finding: on 8 x 8 at K=16, degrees three and four together remove
about 89% of the pair model's residual against simulation, but degree four
is still 3.3 standard errors low (7.7 at K=32). No useful rigorous
truncation bound at 64 x 64 was found; the degree-four increment ratio
exceeds 1 on 4 x 4 at K=64, so no geometric decrease can be assumed.
