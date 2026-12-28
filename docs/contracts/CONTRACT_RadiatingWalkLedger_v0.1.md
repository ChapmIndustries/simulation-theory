# Radiating walk ledger v0.1

Rule `0x52500008` uses the unchanged XB-9 `Radiator.start` and
`Radiator.step`. One block advances the walk and the field together.
The support account balances their work difference. Successful replay
establishes a history under that law. The XB-9 damping test still fails.

## Bytes

Use little-endian integers and the core ledger's BLAKE2b-256 with the
ASCII personalization shown below. Z denotes a signed integer encoded
by `rational_phase_walk.encode` as a sign byte (1 for negative, else 0),
little-endian u32 magnitude length and minimal little-endian unsigned
magnitude bytes (no trailing zero byte). Zero is five zero bytes. A
validator rejects a sign byte above 1, negative zero (sign 1 with length
0) and any nonminimal magnitude. Coefficients are exact Python integers in the contract basis.

Settings are u32 rule, q, n, then u8 gauge and feedback (each 0 or 1).
The v0.1 profile admits q = 16 or 32 and square periodic meshes with
positive n divisible by q, up to 256. A genesis file is settings followed
by Z pairs for powers 0 and q/4 of the **ungauged** launch, in port, y, x
order with x fastest. Ports are E,N,W,S. Other powers start at zero.
Allow at most 4096 magnitude bytes per launch coefficient and 16 MiB per
file. Reject nonminimal values and trailing data. Rebuild the prepared
slice, including the gauge transform and background. Require its root
to equal a separately trusted 32-byte value.

The canonical snapshot concatenates the following records.

1. Settings, u64 tick, Z divisor D, then k, re, field, support and total
   in that order. Each vector has q/4 Z entries in ascending basis order.
   The wire field `total` is the conserved XB-9 balance
   `total = field + D*k + support` (units of 4D^2), so it obeys
   `total' = 16*total` exactly at every block. (Erratum 2026-12-27,
   from the IC clean-room replay: earlier text left `total` undefined.
   Historical roots are unchanged; the repository always used this sum.)
   The first clean-room reference (IC, [`archived: impl/radiate_ledger_ref.py`](https://github.com/ChapmIndustries/simulation-theory/blob/619e31e92b0d99883e39e80b979e3bb9572bd4d0/impl/radiate_ledger_ref.py)) was
   written before this erratum and encodes H+DK without support; it is
   retired (see docs/ARCHIVE.md) and its FAIL stays attributed to it. impl/radiate_ledger_ref2.py (JB) follows
   this text and matches every root.
2. One cell per site in y,x order. Start with u32 x and u32 y, then
   psi (four ports of q/2 Z values, ports E,N,W,S as in the genesis), rho, beta, e, b, a, j, then two
   compact link indices as u8 in [0,q). Each real component has q/4 Z
   entries. The edge quantities e, a, j and links use x then y at the
   tail. Coefficient index varies fastest.

Hash each cell with `st-rad-leaf`. Hash adjacent left and right digests
together with `st-rad-node`, promoting an unpaired last digest unchanged
until one remains. Hash record 1 followed by that digest with
`st-rad-root`. The genesis parent is the hash of the genesis file with
`st-rad-genesis`. Later links use the standard 148-byte header's
`st-block` hash. All gas fields and producer are zero.

## Acceptance and replay

Authenticate the detached predecessor against the accepted header,
including a fresh preparation at height zero. Check the child law,
height, reserved fields and link. Reconstruct the bias and frame, run
one exact tick with its continuity, Gauss and energy checks, and compare
the complete header and any supplied canonical claim. Only then append
the header and install the recomputed state. Above zero, a checkpoint
requires an already trusted header. Pin length and tip hash externally
if a valid prefix would be unacceptable.

From the repository root with NumPy installed, choose a fresh directory
for the example files.

    export PYTHONPATH=src:.
    python -m experiments.radiate_ledger_check --emit seam.bin > seam.chain
    python -m simtheory.verify_tool --verify --radiate seam.bin eefd8be4df8103f716deb63c3def4cbb44afbb5ce1f7d64b6bffb1d2dbed397e < seam.chain
    python -m experiments.radiate_ledger_check --xb9 16
    python -m experiments.radiate_ledger_check --xb9 32
    python -m experiments.radiate_ledger_check --bench

The seam verifier should print `ok 32`. The 96-square runs compare each
root against a separate bare run and replay the chain from its token.
The published XB-9 digests cover 125 energy records. HD supplies new
full-state roots. A supplemental retrospective check uses the GC
`--exact` worksheet (SHA-256
`c9015c657306fa96132a745b9d42cc8f3235f79394e0fabe52654eb71d4f459e`).
Start with its K0 numerator, D=N and H=S=0. At each step set D'=4D,
K'=4K+L_on, H'=16H-W_on, S'=16S+W_on-D'L_on. Hash K,H,S,H+DK for
ticks 0 through 32 with SHA-256, one space-separated ASCII integer
vector per line ending in LF. This checks the three account
vectors K, H, S and the partial sum H+DK independently of the Merkle
implementation. Note: the worksheet's fourth vector H+DK
omits support and is NOT the wire `total` (which is H+DK+S); the
published digest above is kept for continuity. Benchmark times include parent binding
on the first tick and exclude initial chain setup.
