# PB | Preliminary diagnosis only | 2026-12-28

Use the known RM-2 seed 581 snapshot at tick 18530 and its one original
step, before specifying the main experiment. Reproduce the cross-energy
jump, nearest pair and coordination. Decompose it into isolated pair and
rest if atoms 6 and 13 are isolated. Report the v0.2 rigorous drift
roundoff term and compare the one-step energy jump with Hermite
interpolation replaced everywhere by direct Decimal Morse evaluation,
retaining the same kick stencil and taper. Also compare the HH switch
region at a deterministic 0.001 Å mesh from 1.10 through 1.70 Å
(energy and axial impulse differences). Expect an isolated core,
a jump above 4 eV dominated by that pair, both drift term and table
effect below 0.001 eV. With synchronized initial conditions compare
ordinary energy defects for 1, 3, 6 and 12 subdivisions of this one
interval. Expect a >50-fold reduction at 12. These are targeted
diagnostics informed by the published RM-2 replay, excluded from the
main data. No density calculation or production ladder until a separate
registration is fixed. Base 3ebfda1ffbbb368444404d12f92e9cf671355626.
