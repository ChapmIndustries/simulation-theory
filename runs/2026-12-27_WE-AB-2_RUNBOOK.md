# WE-AB-2 operator runbook | ibm_fez | 27 December 2026

This procedure is for the reviewed release on Chris's PC. The rehearsal
uses no QPU time. The live block requests one paid or allocation-consuming
job. Keep it separate from the rehearsal. Never run this document as a
single script.

## 1. Check the checkout and freeze

Use an interactive Windows PowerShell console in the designated user
account. Git and 64-bit CPython 3.12 must be available. Obtain the
**release commit with GA integrated** from the independent reviewer.
The earlier base and brief commits lack this release. Leave the checkout
and all evidence in place throughout. Keep credentials outside both.

~~~powershell
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath 'C:\Users\cchap\Downloads\simulation-theory'
$Reviewed = (Read-Host 'Paste the independently reviewed 40-character release commit').Trim()
$Head = git rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or $Reviewed -cnotmatch '^[a-f0-9]{40}$' -or $Head -cne $Reviewed) { throw 'Wrong release' }
$Changes = git status --porcelain --untracked-files=all
if ($LASTEXITCODE -ne 0 -or $Changes) { throw 'Check the working tree' }
$Py = Join-Path $PWD.Path '.venv\Scripts\python.exe'
if (!(Test-Path -LiteralPath $Py)) {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 venv failed' }
}
$env:PYTHONPATH = 'src;.'
$env:PYTHONHASHSEED = '0'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:NUMEXPR_NUM_THREADS = '1'
$env:RAYON_NUM_THREADS = '1'
$env:QISKIT_NUM_PROCS = '1'
$env:QISKIT_PARALLEL = 'FALSE'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$Runner = 'experiments\walk_gauge_hardware2.py'
$Reg = 'runs\2026-12-27_WE-AB-2_REGISTRATION.md'
$Key = 'C:\Users\cchap\Downloads\apikey.json'
$Journal = Join-Path $HOME '.simtheory\WE-AB-2'
$Expected = '6dddc033afe36ef296f118575572f13d5bc72f79ffc8467814426b08f131b988'
$Actual = & $Py -c "import hashlib,pathlib,sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes().replace(b'\r\n',b'\n')).hexdigest())" $Reg
if ($LASTEXITCODE -ne 0 -or $Actual -cne $Expected) { throw 'Registration differs' }
Write-Host "Release $Head  registration SHA-256 $Actual"
& $Py -c "import platform,sys; print(platform.python_version()); sys.exit(int(platform.python_implementation()!='CPython' or sys.version_info[:2]!=(3,12)))"
if ($LASTEXITCODE -ne 0) { throw 'Require CPython 3.12' }
~~~

The digest uses UTF-8 with LF, including the last LF. A raw CRLF file
hash will differ. Have the witness independently archive the release,
registration, hash and ordered Fez manifest SHA-256
`5ac79ec8b6671027ed15051ce1ee3325e35330d63dbec34edbb85d82e4df2c47`.
Check that no attempt exists in provider history or on another machine.
If the journal already exists, skip the live block even if it is empty.

## 2. Rehearse offline

Install these dependencies into the project venv if needed. This
installation uses the package index. All checks that follow in this
section run locally. Keep the same Python patch for both saved replays.

~~~powershell
& $Py -m pip install 'numpy==2.3.5' 'qiskit==2.6.3' 'qiskit-aer==0.18.4' 'qiskit-ibm-runtime==0.52.1' 'qiskit-qasm3-import==0.6.0' 'pytest==9.2.0'
if ($LASTEXITCODE -ne 0) { throw 'Pinned install failed' }
& $Py -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Package conflict' }
& $Py -c "from simtheory.quantum.weab2_batch import software,MANIFEST; print(software(),MANIFEST)"
if ($LASTEXITCODE -ne 0) { throw 'Version mismatch' }
$Work = Join-Path $env:TEMP ('WE-AB-2-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $Work | Out-Null
$First = Join-Path $Work 'first'
$Second = Join-Path $Work 'second'
$FE = Join-Path $Work 'fe'
foreach ($Dir in @($First,$Second)) {
    & $Py $Runner --dry-run $Dir
    if ($LASTEXITCODE -ne 0) { throw 'Dry run failed' }
}
foreach ($Name in @('fake_fez','fake_kingston','fake_torino')) {
    $A = Join-Path $First ($Name + '.json')
    $B = Join-Path $Second ($Name + '.json')
    if ((Get-FileHash $A).Hash -ne (Get-FileHash $B).Hash) { throw "Replay differs for $Name" }
    & $Py $Runner --verify $A
    if ($LASTEXITCODE -ne 0) { throw "Offline check failed for $Name" }
}
& $Py experiments\weab2_layout_check.py
if ($LASTEXITCODE -ne 0) { throw 'Layout check failed' }
& $Py experiments\weab2_compare.py --sample $FE
if ($LASTEXITCODE -ne 0) { throw 'FE batch failed' }
& $Py experiments\weab2_compare.py $First $Second $FE
if ($LASTEXITCODE -ne 0) { throw 'Independent comparison failed' }
$env:WEAB2_FE_RUN = $Work
& $Py -m pytest -q tests\test_gauge_walk_hw2.py tests\test_weab2_second_builder.py tests\test_weab2_live.py
if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
~~~

Require the three local passes, byte matches, FE primary and paired
passes, and no skipped release tests. The independent FE implementation
retains a redundant all1 barrier. Expect two text differences per backend
and zero paired shot differences. Production has no barrier on either
readout control. Check Fez layout 141 142 143 136 123 124, 73,728 shots,
27,804,800 planned microseconds and zero QPU use.

## 3. One live job, only after release

Stop without sending if the device, account, one-subjob feasibility,
calibration, witness, approval or available budget is uncertain. Confirm
at least 40 seconds available on the billing instance and in Chris's
current project budget. The prior balance was 277 seconds. The estimate
is a planning figure. The service timer can lag. If an absolute physical
ceiling cannot be ensured as required, do not launch.

Use the local IBM Cloud key download with one JSON string field named
`apikey`. The runner also accepts `api_key`, `token` or `QISKIT_IBM_TOKEN`
as the sole key field. For an already provisioned QISKIT_IBM_TOKEN omit
`--key-file $Key` and the file-existence check. Never display the key,
pass its value as an argument, or put it in a bundle or transcript.
Do not pipe the live command. It needs an interactive terminal.

~~~powershell
if (Test-Path -LiteralPath $Journal) { throw 'Prior reservation. Never submit again.' }
if (!(Test-Path -LiteralPath $Key -PathType Leaf)) { throw 'Missing local key file' }
& $Py $Runner --live $Reviewed --key-file $Key
$LiveExit = $LASTEXITCODE
Write-Host "Live exit $LiveExit  journal $Journal"
~~~

Enter `REVIEWED WE-AB-2` only after review. At the second prompt, pause.
Have the witness copy intent.json outside the operator's control and
check the digest independently, including the instance, layout,
calibration, options and estimate. In a second PowerShell window run

~~~powershell
(Get-FileHash -Algorithm SHA256 -LiteralPath "$HOME\.simtheory\WE-AB-2\intent.json").Hash.ToLowerInvariant()
~~~

Only after confirmation and Chris's explicit authorization type the
displayed `APPROVE WE-AB-2 40s ` followed immediately by the exact
64-character digest. Record the job ID independently upon receipt.
Preserve the journal under all outcomes. A missing response can follow
a successful submission. Never clear the journal, switch machines,
retry submission, replace or cancel. Reconcile history with the witness.

## 4. Recover or verify the same job

Reuse the console variables from step 1. In a new console repeat only
step 1 on the identical reviewed release. Get both values from the
witness. A missing ID, missing receipt, conflicting record, overrun or
unexplained failure means HOLD for review. Never infer a new job ID.

~~~powershell
$JobId = (Read-Host 'Witnessed job ID').Trim()
$Intent = (Read-Host 'Witnessed lowercase intent SHA-256').Trim()
if ($JobId -cnotmatch '^[a-z0-9]{20}$' -or $Intent -cnotmatch '^[a-f0-9]{64}$') { throw 'Check receipt pins' }
$Saved = Join-Path $Journal 'job.json'
$Ack = Get-Content -Raw -LiteralPath (Join-Path $Journal 'receipt.json') | ConvertFrom-Json
if ($Ack.job -cne $JobId -or $Ack.intent_sha256 -cne $Intent) { throw 'Receipt mismatch' }
~~~

Only for a known job awaiting a complete return or final usage, wait
for the provider to settle, then perform this **read-only** retrieval.
It cannot submit. A zero usage report is pending. Each read has a
separate directory. Skip this block if job.json already exists.

~~~powershell
if (!(Test-Path -LiteralPath $Saved)) {
    & $Py $Runner --collect --job $JobId --intent $Intent --key-file $Key
    Write-Host "Collection exit $LASTEXITCODE"
}
~~~

Verify the saved result offline, without a key. The result includes the
raw samples, the plan and the submitted input texts. Never execute QASM
from a received file.

~~~powershell
if (!(Test-Path -LiteralPath $Saved)) { throw 'No final packet. Preserve evidence.' }
& $Py $Runner --verify $Saved --job $JobId --intent $Intent
$Verdict = $LASTEXITCODE
Write-Host "Offline verification exit $Verdict"
~~~

Exit 0 means science PASS, 1 a valid science FAIL and 2 INVALID or HOLD.
Report every outcome, including failures. Local agreement cannot prove
origin. A second reader must compare the provider job and history,
charges, input order, samples and external witness record.

## 5. Package evidence for upload

In the original console, preserve even an incomplete journal. This block
copies only named evidence, never the key, home tree or repository. The
ZIP goes outside the checkout. Inspect the manifest and restrict upload
to the agreed project destination. Send the ZIP digest separately.

~~~powershell
$Stage = Join-Path $env:TEMP ('WE-AB-2-evidence-' + [guid]::NewGuid().ToString('N'))
$Zip = Join-Path 'C:\Users\cchap\Downloads' ((Split-Path -Leaf $Stage) + '.zip')
New-Item -ItemType Directory -Path $Stage | Out-Null
Copy-Item -LiteralPath $Reg -Destination $Stage
@("release $Reviewed","registration_lf_sha256 $Expected") | Set-Content (Join-Path $Stage 'release.txt') -Encoding ASCII
foreach ($Leaf in @('intent.json','properties.json','receipt.json','job.json')) {
    $File = Join-Path $Journal $Leaf
    if (Test-Path -LiteralPath $File -PathType Leaf) { Copy-Item -LiteralPath $File -Destination $Stage }
}
foreach ($Read in (Get-ChildItem -LiteralPath $Journal -Directory -Filter 'read-*')) {
    $Target = Join-Path $Stage $Read.Name
    New-Item -ItemType Directory -Path $Target | Out-Null
    foreach ($Leaf in @('raw.json','status.json','usage.json','inputs.json')) {
        $File = Join-Path $Read.FullName $Leaf
        if (Test-Path -LiteralPath $File -PathType Leaf) { Copy-Item -LiteralPath $File -Destination $Target }
    }
}
$Sums = Get-ChildItem -LiteralPath $Stage -File -Recurse | Sort-Object FullName | ForEach-Object {
    $Relative = $_.FullName.Substring($Stage.Length + 1).Replace('\','/')
    (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLowerInvariant() + '  ' + $Relative
}
$Sums | Set-Content -LiteralPath (Join-Path $Stage 'SHA256SUMS') -Encoding ASCII
$Sums
Compress-Archive -Path (Join-Path $Stage '*') -DestinationPath $Zip
Get-FileHash -Algorithm SHA256 -LiteralPath $Zip | Format-List
~~~

Keep the rehearsal directories separately. The witness should store
the job ID and intent digest independently of the ZIP.
