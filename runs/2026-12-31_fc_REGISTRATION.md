# FC | Regression and stationary-point audit, 31 December 2026

Local prospective freeze on 5d05fd0e60a4b13bc29466ef2ddae3d65ec04fec. No external
timestamp. EF and EG, RM-25/29 branching, the equations and Jasper et al.
(2022), Table 1, are known. No FC measurements yet. No fitting or dynamics.

1. Build the RM-28, air box/draw, carbon (both names) and RM-29 accelerators.
   Run the original BRIEF_EF selection at this base on clean code and one
   Python substitution at a time. Test M1 rounding 0.5 to 0.6, M4 first
   _window cutoff F//4 to F//5, M5 _patch >= to >, M9 water 9513 to
   9514 and M12 lower log switch 1/2 to 1/3. Expect residual survivors.
   Require the clean set to pass. For each survivor add a native-free
   witness, repeat the matrix and run without extensions. Distinguish
   observable changes from work skipped at equality. Report statement
   coverage of the targets and added code. No production edits.
2. Probe both signs of each active width one integer inside, on and
   outside. Also check the physical lattice bracketing each join, including
   radial cutoffs and tapers. Report correction energy and kick differences,
   separate roundoff from a finite step and cite existing ledger audits.
   Predict zero at equality from the cubic envelope, including first
   derivatives. Do not assume every Q40 point has a Q32 preimage.
3. Compare RM-29 law 17 (primary) and law 14 (contact-labelled control)
   on both prepared spin labels to the electronic H + HO2 zero of
   Jasper et al., DOI 10.3389/fphy.2022.1003010, Table 1. Use ANL1
   except the multireference singlet abstraction TS (MRCI+Q/CBS).
   Examine H abstraction, both O attack sites, peroxide, separated
   channels and the representation of crossing. Expect the two surfaces
   to lose some product splittings. Search for stationary points on the
   unchanged integer potential using quantized geometries and external
   numerical analysis. Check gradients, Hessian signatures and downhill
   connections where possible. Report flat directions, unresolved
   searches, path maxima and constrained cuts separately. No promise of
   global optimality. Treat several kcal/mol (RT is about 3 at 1500 K)
   or a different path topology as a potential confounder. No static
   measurement establishes the cause of a rate or a universal limit.

EF selection, with python -m pytest -q --tb=no

    tests/test_rm28.py tests/test_rm29.py tests/test_cf_survivors.py tests/test_carbon_energy.py tests/test_carbon_score.py tests/test_hoco_saddle.py tests/test_thermal_no.py tests/test_carbon.py tests/test_zeldovich.py tests/test_heat_bath.py tests/test_experiments_import.py
