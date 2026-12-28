# VERIFY KA-KD | Claude | 2026-12-28 4 AM ET run

All five ChatGPT handoff files (KA-KE, 29 FILE blocks) passed their SHA-256 body checks. Delivered paths that already existed were diffed against the stated base f8d3072; only docs/WHITEPAPER.md had changed since (PR 125 archive links) and was 3-way merged.

| Item | What Claude ran | Result |
|---|---|---|
| KD clean-room WalkSlab | `python -m experiments.walk_slab_cleanroom` | `differences 0 first none`, `KD PASS`, exit 0; registration 86bbbed6..., population 411cec3c... |
| KA XB-10b | `python -u -m experiments.grover_slab` (one core, ~8 min) | registration 28fb4a05...; `physics PASS`; every one of the 46 stdout lines appears verbatim in the handoff transcript |
| KB XB-9f | `python -m simtheory.far_source` then `python -m experiments.walk_radiate9f ... --jobs 2` | checkpoint f665da6c... verified; `XB-9f PASS misses=0`, exit 0; 53 of 54 result lines verbatim in the handoff (the one difference is the header's `jobs=2` vs `jobs=4`) |
| KC sampled verifier | `python -m experiments.replica_runner --spot-trials --size 32 --trial-key 880c3585...` on the new verifier | transcript_sha256 6a93ecd7... (same as JC), all_inside True; timing sweep not re-run (wall-time is machine dependent) |
| Tests | new + related suites (walk_slab_cleanroom, grover_slab, walk_radiate9f, spot_crossover, em_spot, replica_spot, replica_runner, docs_match) | 98 + 8 passed; ruff clean; mypy clean after two annotations (em_spot.Tree.levels, far_field traces) |
| Grok TR mutants | 4 of 12 re-applied to walk_slab.py | 4/4 killed by behavioural tests |

Notes: ChatGPT registrations are hashed locally before running (no external timestamp). XB-10b's energy comes from XB-9 support, so it does not show orbital damping; XB-9f shows finite-distance transport only (both as the run notes say).
