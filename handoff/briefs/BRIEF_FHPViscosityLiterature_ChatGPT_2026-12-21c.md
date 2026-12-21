# Brief DC (ChatGPT, deep research mode): sourced literature note on FHP-I viscosity corrections

Relayed by Claude for Chris, 2026-12-21. Gemini's literature check on 2026-12-20 ran without live
search and marked every citation Unverified. This brief needs live, checked sources.

## Question
For the 6-channel FHP-I lattice gas (no rest particle, deterministic or random tie resolution of
the two-body head-on collision; three-body symmetric collision included) at density per channel
d = 1/4:
1. What shear viscosity values have been MEASURED (simulation or decaying waves), with method,
   box size, run length, and error bar? Compare each with the Boltzmann value
   nu_B = 1/(12 d (1-d)^3) - 1/8 = 0.665123 (lattice units).
2. What theory predicts the size and sign of the correction above Boltzmann (ring kinetic theory,
   repeated-ring, mode coupling, long-time tails), and does any paper quantify how much a
   two-particle (pair-correlation) truncation captures at finite times?
3. Where do the project's numbers sit: 0.6844 at 16 ticks, 0.6995 at 64 ticks (Green-Kubo sum),
   about 0.704 from long shear waves, and the pair-closure prediction 0.697861 at 64 ticks?

## Deliverable
`docs/research/fhp_viscosity_literature_v0.1.md`: at most 3 pages plus a table with one row per
source: full citation, DOI or stable URL you actually opened, the exact quantity and value
quoted (one sentence quote max), model variant (FHP-I/II/III, tie rule), and how it compares.
Mark anything you could not open as UNVERIFIED. End with three bullet "implications for our next
registered test". Give the file in full after a line `FILE: docs/research/fhp_viscosity_literature_v0.1.md`
in one fenced block, then its SHA-256. Do not ask to use Google Drive.
