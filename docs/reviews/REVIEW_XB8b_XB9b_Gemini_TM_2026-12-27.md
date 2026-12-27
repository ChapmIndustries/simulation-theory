# Review TM | XB-8b and XB-9b physics | Gemini | 2026-12-27 (condensed, saved by Claude)

Chat: https://gemini.google.com/app/ce224c58d8749ea0. Input: Drive doc INPUT_GeminiTM_XB8b_XB9b_2026-12-27 (base 4ea780e).

Scores: XB-8b registration physics 7, XB-8b honesty 10, XB-9b physics 9.5,
value of XB-8b 8, value of XB-9b 9.5. **WHOLE 8.8.**

- XB-8b: five-term identity sound; the magnitude model misjudged
  dominance. The coherence-loss/gradient term A cancels at weak field but the
  beta^2/4 bound was applied into the strong-field rows (b=64, 32, 24). At the
  weakest field the window-endpoint term D is ~70% of the error. FAIL is the
  correct verdict; local doubling slopes 0.69 -> 3.96 -> 0.44 show no
  asymptotic regime yet. (Matches the HC diagnosis independently.)
- Bloch control: tests what it claims (complex overlap on 512 slices, blind
  lag h=256, sign reversal, group velocity within 0.011).
- XB-9b answers the TK P0 decisively (exact U P = -P U symmetry flips the
  Floquet proxy with identical fields).
- XB-9c must register: closed-contour flux at two radii outside the source,
  annulus energy accounted; Helmholtz split before scoring; >= 3 charges with
  slope 2 +- eps and a null control; prescribed-source emission only.
  (HB's XB-9c registration covers all four.)
- P0 (future registrations): gate power laws only inside the weak-field window
  or register a crossover model. P1: larger q or smoother window before
  quoting an exponent. P2: circular-fit radius weighting also affects XB-7
  frequency comparisons.
- Literature: Arnault & Debbasch 2016 arXiv:1508.00038 (checked earlier);
  Arnault, Pepper & Perez 2020 PRA 101 062324 arXiv:2001.05346 (Gemini says
  checked; not checked by Claude).
