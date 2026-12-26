# WE-AB-1 | Chris’s one-page operator guide

**Today, run only the local check.** Use PowerShell 7.1+ at the reviewed
repository root. Install dependencies once. No account is needed for
simulation or file verification. Keep the pinned server-side sampler for
its five recoverable inputs. It is deprecated. Stop if unavailable.

## Local check

    py -3.12 -m venv .venv
    $py = '.\.venv\Scripts\python.exe'
    & $py -m pip install numpy==2.3.5 qiskit==2.6.3 qiskit-aer==0.18.4 qiskit-ibm-runtime==0.52.1 qiskit-qasm3-import==0.6.0 pytest
    $env:PYTHONPATH = 'src'
    $run = 'experiments/walk_gauge_hardware.py'
    $tmp = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
    & $py $run --dry-run $tmp
    & $py $run --verify "$tmp\fake_fez.json"

Expect MATCH with Fez and Kingston PASS, Torino FAIL. Compare with the
[transcript](../runs/2026-12-26_gauge_walk_hw_stdout.txt). Exit 0 means
the predictions matched for the combined rehearsal or PASS for one file.
Exit 1 means mismatch or scientific FAIL. Exit 2 means stop and investigate.

## Future live job only after separate approval

Have a witness archive the [registration](../runs/2026-12-26_gauge_walk_hw_REGISTRATION.md),
manifest and reviewed public Git commit. Check the clean checkout against
that independent commit. Confirm no previous attempt, one sub-job, 16.336 s
estimated and 20 QPU seconds available. IBM’s timer can lag. **Stop if the
20 s ceiling must be guaranteed.** The command below can spend QPU time.
Use the IBM Quantum Platform API key only at the masked prompt. Never save,
paste into commands, print or send it.

    $rev = Read-Host 'Witnessed 40-character commit'
    $env:QISKIT_IBM_TOKEN = Read-Host 'IBM API key' -MaskInput
    try { & $py $run --submit $rev } finally { Remove-Item Env:QISKIT_IBM_TOKEN }

At the pause, have the witness archive the displayed intent hash and
`intent.json` from the folder below. Confirm the billing instance and queues.
Only Chris may type the final approval. Archive the job ID immediately.
Keep the entire folder. Never delete the reservation or resubmit.

## Verify and return

    $dir = Join-Path $HOME '.simtheory\WE-AB-1'
    $id = Read-Host 'Witnessed IBM job ID'
    $pin = Read-Host 'Witnessed intent SHA-256'
    & $py $run --verify "$dir\job.json" --job $id --intent $pin

If interrupted with a known receipt or usage pending, repeat the masked
prompt and use this retrieval command in place of submission.

    try { & $py $run --collect --job $id --intent $pin } finally { Remove-Item Env:QISKIT_IBM_TOKEN }

With no receipt, reconcile provider history first. Send Claude **job.json**
with the independent ID and hash, even for FAIL. If no file was produced,
report the stop and preserve the journal and raw reads. Have a second reader
compare provider inputs, shots, charge and history. Origin stays unverified
until corroborated.
