# Brief CC (ChatGPT): a falsifiable account of the 5.9% excess viscosity (research + DRAFT registration + code)

Repo https://github.com/ChapmIndustries/simulation-theory at the commit named in the chat message (raw files from raw.githubusercontent.com at that commit).

Background (read first): `docs/WHITEPAPER.md` section 4.1 (search "It is not mainly a long-time tail"), `runs/2026-12-12_fhp_green_kubo.md`, `runs/2026-12-12_fhp_anisotropy.md`, `experiments/fhp_green_kubo.py` (or whatever produces the Green-Kubo sum), `src/simtheory/fhp_obs.py`. The FHP-I lattice gas at density 1/4 has viscosity levelling off near 0.704, 5.9% above the Boltzmann value 0.665; the Green-Kubo sum reaches about 0.700 within 64 ticks. The paper says "We have no theory for the 5.9% itself, nor for the transient."

Goal: turn that sentence into a registered, falsifiable test the team can run on four CPU cores in under two hours.

Deliverables (complete files, each as `FILE: path` then one fenced block, with SHA-256; UTF-8, LF, one trailing newline):
1. `docs/research/excess_viscosity_v0.1.md`: literature (with citations you have actually checked: e.g. Frisch-Hasslacher-Pomeau 1986, d'Humieres-Lallemand, Ernst/Dorfman ring-kinetic theory of lattice gases, Brito-Ernst, Kadanoff-McNamara-Zanetti) on corrections to Boltzmann viscosity in FHP from correlated recollisions (ring/repeated-ring events). State what size of correction theory predicts at density 1/4 and its sign, if any source gives it. Mark every claim you could not verify.
2. A quantitative prediction we can compute before seeing new data: e.g. decompose the measured stress autocorrelation into the Boltzmann (uncorrelated-collision) part and the remainder tick by tick, or compute a ring-kinetic correction numerically; say exactly what is predicted (number with uncertainty, lag window) and why.
3. `experiments/fhp_excess_viscosity.py` + `tests/test_fhp_excess_viscosity.py`: code that measures the quantity on fresh seeds (seed domain string "CC-v1/", offsets you choose and list; must not collide with other domains in the repo: grep for "-v1/"), with --smoke (seconds) and --registered modes, reusing `simtheory.fhp_obs` helpers instead of copying them. Tests must include at least one mutation test shown to fail on a mutant and pass on an unchanged copy.
4. `runs/2026-12-20_excess_viscosity_REGISTRATION_DRAFT.md`: one question, the prediction, decision rules with numbers (confirm / refute / inconclusive), budget (<= 25920 worker CPU seconds on 4 cores), and what each outcome would and would not show.

Run ruff and the new tests yourself and paste the output. Do NOT run --registered. Do not save to Drive or a zip; paste everything here.
