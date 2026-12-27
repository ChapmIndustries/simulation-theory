# XB-7C | Coefficient field correction, prospective

26 December 2026. Parent plan SHA-256
609a54a2465e6607343dbcf87af7226ff3b78534193a595eb4f6f4631a13594b.
Written after freezing that plan, before executing the static spectrum
or trajectory code. The separately registered feedback pilot and old
experiment replays do not compute Harper spectra.

An algebra review identified an error. In tr((4D)^4) there are eight
oriented elementary loops per starting site contributing 8 cos(2πp/q)
in total per site. Newton's identities give the phase-dependent part
of the s^(q−4) coefficient as −2q cos(2πp/q), since shorter closed
walks enclose no area. Thus cancellation of all nonconstant cyclotomic
components is false already at 1/8. Preserve and score that requirement
as written. A successful correction does not turn the original gate
into a pass.

Additional prospective gate, identical design, twists and tolerances.
Compute the exact P as a polynomial over the real subring of Z[z],
z=exp(2πi/q), using integer coefficient vectors modulo z^(q/2)+1.
Require every coefficient invariant under conjugation. For each case
require the s^(q−4) coefficient's non-rational part to equal that of
−q(z^p+z^(−p)). Use rational bounds for the real embedding to certify
the registered corner brackets and the exact central multiplicity.
Keep all the original physical comparisons. Distinguish failure of the
coefficient assertion from failure of a measured band or orbit.
