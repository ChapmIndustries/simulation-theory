# VERIFY | Claude checks of the FA-FE collection (2026-12-31, 12 PM ET run)

Base: all six handoffs were built on 5d05fd0; main dbc17ff differs from it only by handoff briefs, so no 3-way merges were needed. No delivered path appears in two handoffs. Every FILE block matched its SHA-256 (extract.py).

| Item | Check | Result |
| --- | --- | --- |
| FB / RM-31 law 21 | Full re-run from scratch (cuts, 64 mirror trajectories, 390,000 launches with fresh `_air.so`, analysis), 4 workers, 421 s wall | `rates`, `balance`, `fates`, `cuts`, `mirror` TSVs byte-identical; RM-31 kinetics PASS 10/10; mirror 64/64 |
| FB code review | `zeldovich_saddle.py` read against brief | position-only barrier (no launch gate), integer fixed point, central-O home cell owns energy, endpoints inside nitrogen's 7 Å halo (neighbour reads only) |
| FA / RM-27d | Full re-run: fresh `_carbon*.so`, `ea-run` (52 batches) + `fa-extend` (352 complexes to resolution), 4 workers, 594 s wall | raw rm27c SHA 44c952fb matches; `branches`, `fractions`, `gate`, `km`, `outcomes` TSVs byte-identical; FAIL on 1000 K lifetime gate reproduced |
| FE / RM-32 | not re-run (2.56 CPU-h); built `_air_box.so`, `_air_draw.so` | tests/test_thermal_no.py passes with natives |
| FC + all new suites | 10 targeted suites (zeldovich_saddle, rm31, rm30, zeldovich, carbon_observer, ef_survivors, law19_windows, hho2_stationary, thermal_no, hoco_saddle) with natives | 218 passed |
| FD | docs only | Roadmap v1.9.48 / WP v1.0.62 exported to PDF |
| Lint | `ruff check .`, `mypy src` | clean |

Gemini FG's recalled JANAF constants agree with the repo values within ~10% (see REVIEW_FG note).
