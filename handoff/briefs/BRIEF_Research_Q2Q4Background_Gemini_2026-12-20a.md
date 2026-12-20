# Brief BH (Gemini, Deep Research): background for the two lattice-gas pilots | 2026-12-20a

Our 2D FHP-I lattice-gas simulator has two registered pilots (not yet run):
Q2 residual stress: does the part of the shear stress NOT explained by the slow hydrodynamic modes
(ordinary and "staggered" modes up to |k| = 0.3) stay correlated with those modes over 64 to 256 ticks,
and does that differ between 64- and 128-wide periodic boxes? Background: our measured viscosity sits
about 5.9% above the Boltzmann (no-memory) value and a registered box-size prediction of the stress
long-time tail failed (measured 0.71 and 0.57 of predicted).
Q4 tie bits: each head-on collision picks one of two outcomes with a hash-derived bit; do these bits
agree more or less than chance at small separations in space and time?

Deliverable: a research note RESEARCH_LatticeGasMemory_Q2Q4_v0.1_Gemini_2026-12-20 (Google Doc in
04_Research_Notes), 2,000 to 3,500 words, with numbered sources (journal, year, DOI or stable URL)
and a one-line claim per source. Cover: (1) measured long-time tails and viscosity corrections in FHP
and related lattice gases (Frisch, Hasslacher, Pomeau; d'Humieres, Lallemand; Ernst, van der Hoef,
Frenkel; Rivet, Boon; Kadanoff, McNamara, Zanetti), with the reported magnitudes of the viscosity
excess over the Boltzmann value and the box-size dependence; (2) staggered (checkerboard) spurious
invariants in FHP and how they contaminate stress correlations; (3) what is known about whether
pseudo-random collision choices bias transport coefficients, and what correlation levels would matter;
(4) for each pilot, what result the literature would predict, with numbers where they exist, marked
clearly as prediction and kept separate from our own unpublished results. Say "not found" rather
than guess; do not invent citations. If you cannot write to Drive, say so in your first line and give
the full note in the chat.
