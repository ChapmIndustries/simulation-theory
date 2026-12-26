# WE-AB-1 | CC rehearsal | 26 December 2026

**Rehearsal PASS. Hardware untested.** Fez and Kingston switched the
occupied detector and passed the one-arm control. Torino missed both
flux targets and passed the control, as predicted. Keep its FAIL. These
are local, seeded simulations using saved calibrations. They used zero
QPU seconds and supplied no evidence of execution on an IBM device.

## Results

Each entry is a count of bit 0 out of 8,192 shots. The last two are
shared readout diagnostics. Contrast is (X_0 − X_pi)/8192. P and F list
the three science decisions in order. The [transcript](2026-12-26_gauge_walk_hw_stdout.txt)
contains both bins and exact rational bootstrap statistics.

| Snapshot and job file | X_0 | X_pi | single_0 | all0 | all1 | Contrast | Cases | Science |
|---|---:|---:|---:|---:|---:|---:|---|---|
| [fake_fez](quantum/2026-12-26_gauge_walk_hw_fake_fez.json) | 8087 | 114 | 4055 | 8094 | 87 | 0.973267 | PPP | PASS |
| [fake_kingston](quantum/2026-12-26_gauge_walk_hw_fake_kingston.json) | 8103 | 83 | 4045 | 8114 | 69 | 0.979004 | PPP | PASS |
| [fake_torino](quantum/2026-12-26_gauge_walk_hw_fake_torino.json) | 6854 | 1329 | 4044 | 6830 | 1329 | 0.674438 | FFP | FAIL |

The draft already reported Fez. Its five histograms reproduced exactly.
The readout-only forecasts were fixed before these runs. Torino's saved
wire-0 readout error was about 16.7%, large enough to predict a miss at
the flux endpoints. A balanced target is much less sensitive to symmetric
bit flips. This pattern alone does not isolate a cause. Torino is Heron r1
and serves only as a local stress test. No device is selected by its score.

## Ordering and reproduction

- Code base `8f21374b8721f297a7c716db4b16cdb37585a63c`. The brief came
  from `36ec8964078c90bcf5c051f17479006ccdca2b52`.
- [Registration](2026-12-26_gauge_walk_hw_REGISTRATION.md) SHA-256
  `7a9226aa12cbef7fc8bbe69fc0a2e35621c6d1cf91e5d731d709147a8237dc41`. Local commit
  `f279f76e3cda3e3ae16b4208a7b724bcd20246f1` contains only that file.
  The digest was recorded before compilation or sampling. The QASM pins
  came from historical Fez text. Noise forecasts used the pinned wheel's
  property files. This local ordering has no external timestamp.
- Three full runs produced byte-identical stdout and matching job files
  for every backend. The second used a Python traceback timer on stderr.
  The third used the final runner and passed the CI transcript comparison.
  An extra Fez-only simulator timing check used the same seed and counts.
  These repeats do not increase sample size. The archived JSON copies
  add a final LF for this handoff. The packet digest covers canonical
  content excluding the outer sha256 field.
- Linux x86-64, CPython 3.12.16, NumPy 2.3.5, Qiskit 2.6.3, Aer 0.18.4,
  IBM Runtime 0.52.1, qiskit-qasm3-import 0.6.0. The simulations and pytest used
  an external Python audit hook blocking socket connections, DNS and
  sendto. No cloud dry run or real provider connection was used.
- **stdout SHA-256** `32f2d18f85356a95c0fd05c9925876a46d2685bf7d1d7117575ddf58c76858cb`.
  Hash stdout only, LF bytes including the final LF, from a fresh folder.

From the repo root with those packages installed, use Bash.

    export PYTHONPATH=src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 QISKIT_NUM_PROCS=1 RAYON_NUM_THREADS=1
    work=$(mktemp -d)
    python experiments/walk_gauge_hardware.py --dry-run "$work/jobs" > "$work/stdout"
    sha256sum "$work/stdout"
    cmp runs/2026-12-26_gauge_walk_hw_stdout.txt "$work/stdout"
    python -m pytest -q tests/test_gauge_packet.py tests/test_gauge_submission.py tests/test_gauge_walk_hw.py

This example scores the archived Fez file using the standard library alone.

    PYTHONPATH=src python -S experiments/walk_gauge_hardware.py --verify runs/quantum/2026-12-26_gauge_walk_hw_fake_fez.json

## Checks and boundaries

All three stand-alone verifications with site packages disabled matched
their transcript sections. Fez and Kingston exited 0. Torino exited 1.
An independent NumPy replay of the top 13 SplitMix64
bits per draw reproduced all nine T, U and B values. It used 1,000 blocks
of 8,192 draws for each case seed and checked the sorted index 994.
Repeated hashes and self-consistency cannot authenticate a provider.

The two new suites passed 82 tests. The existing draft suite passed 43,
including the original local Fez rehearsal. Two additional documentation
checks passed. Synthetic structure tests
stub the upper statistic. The rehearsals use the full scalar bootstrap.
An intercepted SamplerV2 on FakeFez exercised RuntimeEncoder/Decoder,
the five ordered input triples, classified output format and 20 s option.
A separate test used a service double and a deliberately failing return.
With the repository CI lock, Ruff passed on src, tests and experiments.
Mypy passed all 74 source files. Earlier checks outside that environment
hit unrelated NumPy typing errors. No unrelated source was changed.
Runtime warns that its server-side primitive is deprecated. Stop if
support is withdrawn. No live API, Windows session or hosted CI was tested.

[PC instructions](../docs/RUNBOOK_GaugeWalkHardware.md) require a reviewed,
published commit and separate typed approval. The packet checks the
selected instance's allocation and both timing estimates, refuses
unknown queues and disables HTTP retries and redirects for submission.
The fixed home-directory journal stops repeat launches on that profile.
A new profile or deleted journal defeats local exclusion. Preserve
independent witnesses and reconcile provider history. No offline check
can distinguish a fully fabricated internally consistent return from a
genuine one. The 20 s timer can lag. Keep hardware on hold if a guaranteed
physical limit is required.

## Existing files changed

Before editing, I looked for each old SHA-256 with git grep. Neither edited
file had a matching pin. These are the only existing paths changed.

| Path | Old SHA-256 | Change |
|---|---|---|
| experiments/walk_gauge_hardware.py | 68b6a56e62c8de251c5c0a3b7721c95571941e96b318c55d780ebda0dad3456b | Extend the actual runner and retain its old draft commands. |
| .github/workflows/tests.yml | 406a6ab567a899aaa52e8eb0e800b765c4fdc0911aaa5062313ba4cab259bba0 | Pin NumPy in quantum-dryrun and compare stdout with the archived transcript. |

The draft module is at `src/simtheory/quantum/gauge_walk_hw.py`.
Its SHA-256 `e37bb4eaf2f997d8628cafca6a7f6d61772521de244186620978863446f0b25c`
appears in the historical rehearsal. It remains intact. No contract,
old registration, saved transcript, draft dictionary or position-walk
PREREG v2 changed. The [Schwinger note](2026-12-26_schwinger_v3_FREEZE.md)
records only a proposed status change.
