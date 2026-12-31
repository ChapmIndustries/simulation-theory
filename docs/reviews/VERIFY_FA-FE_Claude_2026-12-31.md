# VERIFY | Claude checks of the FA-FE collection (2026-12-31, 12 PM ET run)

Base: all six handoffs were built on 5d05fd0; main dbc17ff differs from it only by handoff briefs, so no 3-way merges were needed. No delivered path appears in two handoffs. Every FILE block matched its SHA-256 (extract.py).

| Item | Check | Result |
| --- | --- | --- |
| FB / RM-31 law 21 | Full re-run from scratch (cuts, 64 mirror trajectories, 390,000 launches with fresh `_air.so`, analysis), 4 workers, 421 s wall | `rates`, `balance`, `fates`, `cuts`, `mirror` TSVs byte-identical; RM-31 kinetics PASS 10/10; mirror 64/64 |
| FB code review | `zeldovich_saddle.py` read against brief | position-only barrier (no launch gate), integer fixed point, central-O home cell owns energy, endpoints inside nitrogen's 7 Å halo (neighbour reads only) |
| FA / RM-27d | see below | pending |
| FE / RM-32 | not re-run (2.56 CPU-h); tests run | see below |
| FC | tests run | see below |
| FD | docs only | Roadmap v1.9.48 / WP v1.0.62 exported to PDF |
| Lint | `ruff check .`, `mypy src` | clean |

Gemini FG's recalled JANAF constants agree with the repo values within ~10% (see REVIEW_FG note).
