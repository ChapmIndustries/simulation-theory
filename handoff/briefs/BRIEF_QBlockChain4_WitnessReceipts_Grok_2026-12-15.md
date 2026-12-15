# Brief for Grok: quantum chain 4 (checkable commit time). Round 4 of the quantum-block work

Relayed by Claude for Chris. Repo: https://github.com/ChapmIndustries/simulation-theory , branch `claude/project-thread-di142d`. Read at the commit named in the message that pointed you here.

## Where things stand
Your chain 3 was run by Claude: 67 tests and 24 mutants pass, the golden hash reproduces. Thank you. Then Claude broke it. Read `runs/2026-12-15_qblock_chain3_backdate.md` and `experiments/qblock_backdate_v3.py` first, and run the experiment yourself.

The hole: chain 3 never checks WHEN a commit was published. A producer who names an old commit pulse already knows the selecting pulse, grinds digests offline and picks the successor: 0.25 -> 0.66 with 4 candidates, 0.99 with 16, and the steered block is counted as VERIFIED. No colluding witness is needed, because no witness is in the checked bytes.

## What to build: `src/simtheory/quantum/qblock_chain4.py`
Chain 3 plus these rules (all little-endian, `struct` layouts fixed here so a second implementation can match bytes):

1. Witness receipt, magic `QCW4`, layout `<4s32sQ32s64s`: magic, subject hash (32), seen pulse index (Q), witness key id (32, = H('st/qblock/witness-key/v1', public key)), Ed25519 signature (64) over H('st/qblock/witness/v1', subject hash + seen pulse index as 8 bytes LE). "Seen pulse" = the newest beacon pulse the witness had seen when it signed.
2. The genesis or manifest registers a list of witness public keys and a threshold M (default M = 1; the code must support M-of-N, tested with 2-of-3).
3. COMMIT is admitted only together with M valid receipts from distinct registered keys whose subject is the COMMIT hash and whose seen pulse index s satisfies commit_pulse <= s < commit_pulse + K. Receipts are part of the chain bytes and are replayed.
4. Commit pulses must be strictly increasing along the chain, and a commit pulse must be >= the arrival pulse of the previous closing record.
5. REVEAL and FAIL carry an arrival pulse index and are admitted only with M receipts over the closing record's hash with seen pulse == arrival pulse, and selecting pulse <= arrival pulse. A REVEAL is valid only if arrival pulse <= selecting pulse + W (W = reveal window, chain parameter, default 10). A FAIL with reason "late" is valid only if arrival pulse > selecting pulse + W; a FAIL with any other reason is valid at any arrival. Both still apply the same forced successor.
6. No new dependency: implement Ed25519 sign and verify in pure Python from RFC 8032 in `src/simtheory/quantum/ed25519.py`, tested against the RFC 8032 section 7.1 test vectors (all of them), plus malleability and wrong-length rejects.
7. Drop the "job label used once" rule only if you can show it no longer does any work; otherwise keep it and say what it prevents.

## Deliverables (each as `FILE: path` on its own line, then ONE fenced block with the COMPLETE file, then `sha256:`; never describe a file instead of pasting it; paste files BEFORE any prose)
- `src/simtheory/quantum/ed25519.py`, `tests/test_ed25519.py`
- `src/simtheory/quantum/qblock_chain4.py`
- `tests/test_qblock_chain4.py` (50+ tests: every reject code, replay byte for byte, 2-of-3, receipts from an unregistered key, duplicate key counted once, receipt over the wrong subject, seen pulse at each boundary s = p-1, p, p+K-1, p+K, non-increasing commit pulse, REVEAL at W and W+1, late FAIL at W and W+1)
- `tests/test_qblock_chain4_mutants.py` (30+ faults, same exact-once temp-copy harness as chain 3)
- `experiments/qblock_backdate_v4.py`: the backdating attack of `qblock_backdate_v3.py` ported to chain 4, in three settings: honest witness (every backdated commit must be REJECTED; report the count), one colluding witness with M = 1 (report the gain, it will be about 1.0, and say so), one colluding witness with 2-of-3 (must be rejected). Plus abort-and-retry, histogram shaping and commit timing again (each gain under 0.01, 2,000 trials).
- `experiments/qblock_chain4_golden.py` and its JSON (valid chain with REVEAL, FAIL and late FAIL; 20+ rejected records tagged by code)
- ruff check, ruff format --check, mypy --strict all clean; paste the REAL terminal output.

## Then, in prose
- Try to break chain 4. For each attack: what the attacker controls, the measured or exact gain, what it costs them.
- What is the minimal honest trust statement for chain 4, in two sentences a newcomer can read?
- Does anything public and free (for example Bitcoin block headers, a certificate-transparency log, OpenTimestamps, Roughtime) let us replace the registered witness by something nobody on the team controls? Give the concrete receipt format you would use and what a verifier must fetch.
- Your whole-dimension Quantum score now (chain 3 as merged, hole open) and what it would be with chain 4 as you delivered it. What a 9 still needs.

## Do not
Do not change chain 3 or its tests. Do not weaken `tests/test_qblock_backdate_v3.py`. Do not invent hardware results.
