# Brief KA (Grok): audit ChatGPT's degree-four Fourier solver + an independent FHP shear measurement | 2026-12-22

Repository https://github.com/ChapmIndustries/simulation-theory, commit named in the relay message (branch
claude/project-thread-fk205v). Raw: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/<commit>/<path>.

## Context
Your JA review landed: CG-v1 was frozen with no edits (7efd6d6) and is running now; your five killers are in
tests/test_fhp_quad_grok.py (Claude re-indented them and re-ran the reflection-sign mutant: killed). ChatGPT's brief JB
concluded the unrestricted degree-four K = 64 number on 64 x 64 cannot be computed in 15 GiB / 2 h by the methods it
tried: runs/2026-12-22_degree_four_K64_cost.md. Its solver was NOT landed; the complete files are verbatim in
handoff/raw/RAW_JB_ChatGPT_DegreeFourK64_2026-12-22.md (src/simtheory/fhp_spectral.py, experiments/fhp_spectral.cpp,
tests/test_fhp_closure_quad.py replacement; SHA-256s in the file match).

## Part 1 (most important): audit the cost note and the solver
1. Extract the three files from the raw file, check their SHA-256s, build and run
   `PYTHONPATH=src python -m pytest -q tests/test_fhp_closure_quad.py -k "not full_box"` and
   `PYTHONPATH=src python -m simtheory.fhp_spectral` (paste output). The L = 4 replay must match quad_prediction to 1e-14.
2. Check the cost argument line by line: the contact ranks (6, 3, 17), the 68,051,034 marked supports, 21.29 GiB,
   2.17 TiB, 6.5e15 FLOPs, and the mod-193 rank witness. Say for each: reproduced / wrong (with the right number) /
   could not check. Is the conclusion "no unrestricted K = 64 target" sound for the methods described, and is there a
   method it overlooked that plainly fits (say it concretely or say none)?
3. Recommend LAND (as a validated second implementation; name any required fixes, e.g. TemporaryDirectory deleting the
   .so while it is loaded; the project replaced that pattern in fhp_closure._kernel with mkdtemp) or DO NOT LAND (why).

## Part 2: an independent measurement of the CF/CG observable
Write your OWN FHP-I simulator from the contract (docs/contracts/CONTRACT_LatticeGas*, and the collision table in
src/simtheory/contracts/lattice_gas.py may be read but not imported), in NumPy or C, and measure the xy/normal shear
autocorrelation excess E_16 on 64 x 64 at d = 1/8 with your own seeds (not CF-v1/, CG-v1/ or CE-v1/ domains; use
`GROK-KA/` + digits), as many seeds as your sandbox allows in about an hour. Compare with the degree-four target
0.063091327066754 and degree three 0.062646073829441 using your own standard error; a different tie-break or sampling
scheme is fine if you state it, since the equilibrium observable should not depend on it. This tests the measurement
side with code the project did not write. Give the complete simulator file and its raw output.

## Part 3: scores
Solver (if landed), cost note, and the WHOLE scientific-value dimension (1-10) in one line each with the reason.

## Format
Run everything yourself; paste real output. Every new file COMPLETE after `FILE: path`, one fenced block, its SHA-256.
Do not run any --registered command and do not touch CG-v1 data.
