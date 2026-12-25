# Spot-check of RESEARCH_LatticeEM_PriorWork_Gemini_2026-12-25 (Claude)
Gemini scores physics correctness 9/10 and recommends integer momentum per token for v0.2 (what TB built).
One claim is wrong: it says half-even rounding of curlE/4 "breaks exact time-reversibility in general". The rounded
term depends only on E, which the Faraday step does not change, so the inverse step subtracts the same integer and the
vacuum is exactly reversible (tests/test_lattice_em.py::test_vacuum_exactly_reversible, 300 ticks forward then back).
