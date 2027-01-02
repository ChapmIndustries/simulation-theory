# RM-51 | Numerical recovery of unresolved connections

This is a separate diagnostic on PC, 2027-01-02b. Main paths, wells,
all two-distance follow-up seeds and part of the primary Cartesian run
are known. The extra seeds at EO and MO have ~0.42 eV/Å Cartesian
residual despite stationarity on the cut. Test whether the root solver
is losing the saddle along very soft modes. Freeze before executing.
No law or target changes. This cannot change the original decision.

For each transfer lacking a verified connection in the union of previous
searches, try regularized eigenvector following starting at each of the
two original interior seeds plus a late seed (r = relaxed r + 0.53 Å,
s = nominal s + 0.01 Å). WO/WH use one geometry. Also start at each
failed additional two-distance root, using its last Cartesian iterate.
At each step project out rigid motions, move uphill along the most
negative internal mode and downhill along all others with absolute
curvatures floored at 0.1 eV/Å². Limit the total step to 0.075 Å.
Use up to 40 steps and stop at max force < 0.0001 eV/Å. Test the final
iterate with the original two Hessians, central residual, negative
curvature and two-sided relaxation. Include failed starts. Keep this
third set of outcomes separate, with the expanded comparison taking
the lowest verified connection across all starts. No other rescue.
Use the same CPU budget.
