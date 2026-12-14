# Newcomer test of white paper v1.0.4 by Gemini (full text pasted into the chat)

Condensed and saved by Claude, 2026-12-14 8 AM ET run. Source chat: https://gemini.google.com/app/2253f9f9bc22ac1d
Proof of reading checked against docs/WHITEPAPER.md: first sentence of section 1, title of section 3 and the last
sentence are all quoted correctly, so the whole 149,000 characters were read.

**Scores.** Clarity for a newcomer 7.5. Honesty of claims 9.0. Reproducibility as described 5.5. Educational value 8.5.

**Why reproducibility is 5.5.** The paper names files and pull requests but gives no command. A reader who wants to
reproduce one result in an afternoon (Gemini picked the integer Yee rounding experiment or the file of tampered
chains) finds no shell command, no set-up step and no parameters in the paper; they are in the README's "Reproduce
every result" table, which the paper only mentions. Fix: an appendix "Reproduce three results in an afternoon"
with the exact commands.

**Where a 16-year-old stops (44 items, with rewordings).** Densest: the header lines about point releases and the
lower-score rule; "in CI"; "registered"; "system accounts, like contract accounts on Ethereum"; Merkle root; pure
function; light cone; "cubic to quadratic ... skin-eviction theorem"; genesis; occupation numbers per velocity
channel; fixed-point; grinding; HPP and FHP with isotropy, Galilean invariance and Reynolds number in one sentence;
p = 0.003; lattice Boltzmann D3Q19; axial coordinates; Yee scheme; Bell's theorem; lattice gauge and Schwinger;
total variation distance; fungible and ERC-20; fused multiply-add; verifier's dilemma; qubit memory; Gaussian and
kernel; gas and storage slot; Lorentz invariance and GRB 090510; Courant number, Green-Kubo, one-time signature,
loopback. Density spikes in sections 4.1 to 4.3, 6.2, 7.3 and 8, where intervals, pull-request numbers and jargon
share one paragraph.

**Claims a sceptical graduate student would trim (7).** "Follows the Navier-Stokes equations" (say which features
were measured and which predictions failed); "the slow stress correlation is demonstrated" (detected in one box,
box-size scaling below prediction at p = 0.003); integer Yee (one 1D test, one pulse); the quantum walk (3 to 4
qubits, outcome distributions only, thin margins on Kingston); Proof of Simulation (one machine, assumed prices;
the 44-tick figure assumes 10% duplicates and no cartel); observer and skin theorems (2D prototype, 60% more wall
time); novelty ("we found no prior system in a preliminary search"). Gemini notes the paper already qualifies each
of these in the next sentence; the edit is to put the qualifier in the same sentence.

**Ten quiz questions** on the four core ideas, with answers and section numbers (kept in the chat; to be used for
the explorer's quiz).

**Top five edits** (old text to new text): the light-cone sentence in section 1; the mining sentence in section 1;
collide and stream in 4.1; split and commit-first in 6.2; the 210-cell example in 7.3. All five replace a term with
its meaning in the same sentence.
