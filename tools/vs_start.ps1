# The workplace VS's desk environment, the same every time (workplace VS, 2026-12-01; workplace Claude's sono3, item 1).
# Author: The Architect <love.os.architect@proton.me>
#
# Dot-source it so that the venv and PYTHONPATH stay in the session:
#   . tools\vs_start.ps1 -PsfOs <psf-os 0.3.3 folder> [-Venv <venv folder>] [-Install] [-Job <job folder>]
#
#   -PsfOs    a psf-os checkout at e652257 (0.3.3), or an unpacked copy holding psf_os/; put first on PYTHONPATH
#   -Venv     the venv to use (made when missing); default: .venv-vs beside the notebook folder ($PSScriptRoot\..\..)
#   -Install  install the pinned packages ($Pins below) into the venv (only when asked, or when the venv was just made)
#   -Job      a job folder (job/circuits.qpy, job/manifest.json): tools/heaviest_circuit_time.py is run on it last
#
# pip's certificate is passed for this call only (PIP_CONFIG_FILE=NUL and --use-feature=truststore, as on 2026-11-26);
# truststore is also set as PIP_USE_FEATURE for the same call, so that the pip subprocess that fetches build dependencies
# (a local package's setuptools) gets it too: the flag alone does not reach it (2026-12-02, home's decision 6).
# No pip or system setting is written. No user name or path is written in this file. It never reaches a device.
# ASCII only: Windows PowerShell 5.1 misreads non-ASCII text in a UTF-8 file without a BOM.

param(
    [Parameter(Mandatory = $true)][string]$PsfOs,
    [string]$Venv = "",
    [switch]$Install,
    [string]$Job = ""
)

$ErrorActionPreference = "Stop"
$Notebook = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
if (-not $Venv) { $Venv = Join-Path (Split-Path $Notebook -Parent) ".venv-vs" }
# Pins: the versions of the fresh venv of 2026-12-01 (sono4's try; home decided on qiskit-aer 0.18). A dry run's raw
# counts may change with the Aer version even for the same seed (a guess, not measured): write the Aer version in
# every dry run's record.
# numpy follows the venv's Python (sono7): numpy 2.5 needs Python 3.12 or later. On the desk (Python 3.11) numpy is
# 2.4.6; when the desk gives a number, its record writes the numpy version too.
$Pins = @("qiskit==2.6.2", "qiskit-aer==0.18.4", "pytest")
$NumpyFor = @{ "3.11" = "numpy==2.4.6" }               # 3.12 and later: numpy==2.5.5
$PsfOsCommit = "e652257"
$PsfOsVersion = "0.3.3"

# 1. the venv
$Py = Join-Path $Venv "Scripts\python.exe"
$made = $false
if (-not (Test-Path $Py)) {
    Write-Host "vs_start: making the venv"
    python -m venv $Venv
    $made = $true
}
if ($Install -or $made) {
    $pyver = (& $Py -c "import sys; print('%d.%d' % sys.version_info[:2])").Trim()
    $major, $minor = $pyver.Split(".") | ForEach-Object { [int]$_ }
    if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 11)) {
        throw "vs_start: the venv's Python is $pyver; Python 3.11 or later is needed (nothing installed)"
    }
    $numpy = if ($NumpyFor.ContainsKey($pyver)) { $NumpyFor[$pyver] } else { "numpy==2.5.5" }
    $Pins = $Pins + @($numpy)
    Write-Host "vs_start: Python $pyver -> installing $($Pins -join ', ')"
    $old = $env:PIP_CONFIG_FILE
    $oldFeature = $env:PIP_USE_FEATURE
    $env:PIP_CONFIG_FILE = "NUL"                       # this call only: no pip.ini is read
    $env:PIP_USE_FEATURE = "truststore"                # this call only: reaches pip's build-isolation subprocess too
    try {
        & $Py -m pip install -q --use-feature=truststore @Pins
        if ($LASTEXITCODE -ne 0) { throw "pip install failed ($LASTEXITCODE)" }
    } finally {
        $env:PIP_CONFIG_FILE = $old
        $env:PIP_USE_FEATURE = $oldFeature
    }
}
$env:VIRTUAL_ENV = $Venv
$env:PATH = (Join-Path $Venv "Scripts") + ";" + $env:PATH

# 2. psf-os 0.3.3 on PYTHONPATH
$PsfOs = (Resolve-Path $PsfOs).Path
if (-not (Test-Path (Join-Path $PsfOs "psf_os"))) { throw "vs_start: no psf_os folder under -PsfOs" }
if (Test-Path (Join-Path $PsfOs ".git")) {
    $head = (git -C $PsfOs rev-parse --short=7 HEAD).Trim()
    if ($head -ne $PsfOsCommit) { throw "vs_start: psf-os is at $head, not $PsfOsCommit" }
}
$env:PYTHONPATH = $PsfOs
$ver = (& $Py -c "import psf_os; print(psf_os.__version__)").Trim()
if ($ver -ne $PsfOsVersion) { throw "vs_start: psf-os $ver, not $PsfOsVersion" }

# 3. the versions
& $Py -c "import sys, qiskit, qiskit_aer, numpy, pytest, psf_os; print('python', sys.version.split()[0]); print('qiskit', qiskit.__version__); print('qiskit-aer', qiskit_aer.__version__); print('numpy', numpy.__version__); print('pytest', pytest.__version__); print('psf-os', psf_os.__version__)"
if ($LASTEXITCODE -ne 0) { throw "vs_start: a package is missing (run with -Install)" }

# 4. the import check
& $Py -c "import psf_os, qiskit_aer"
if ($LASTEXITCODE -ne 0) { throw "vs_start: import psf_os, qiskit_aer failed" }
Write-Host "vs_start: import psf_os, qiskit_aer: ok"

# 5. the heaviest circuit of a job (optional)
if ($Job) {
    & $Py (Join-Path $Notebook "tools\heaviest_circuit_time.py") $Job
    if ($LASTEXITCODE -ne 0) { throw "vs_start: heaviest_circuit_time failed" }
}
