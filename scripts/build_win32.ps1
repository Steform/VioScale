#requires -Version 5.1
[CmdletBinding()]
param(
	[switch] $Clean
)

$ErrorActionPreference = 'Stop'

# Resolve paths
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Resolve-Path (Join-Path $scriptDir '..')
$mainScript = Join-Path $repoRoot 'scripts\move_screenshots_to_history.py'
$buildDir = Join-Path $repoRoot 'build'
$distDir  = Join-Path $repoRoot 'dist'
$exeName = 'ScreenshotHistoryMover'

if (-not (Test-Path $mainScript)) {
	throw "Main script not found: $mainScript"
}

Write-Host "Building 32-bit Windows executable with PyInstaller" -ForegroundColor Cyan

# Prefer a 32-bit Python via the py launcher
$pyLauncher = 'py'
$pythonTag = $env:PY_PYTHON_TAG
if (-not $pythonTag) { $pythonTag = '3.11-32' }

function Test-Is32BitPython {
	param([string] $Tag)
	try {
		& $pyLauncher -$Tag -c "import struct; assert struct.calcsize('P')*8==32" 2>$null
		return $true
	} catch {
		return $false
	}
}

if (-not (Test-Is32BitPython -Tag $pythonTag)) {
	Write-Warning "Python tag $pythonTag is not available or not 32-bit. Attempting to auto-detect a 32-bit Python installation."
	$tags = @('3.12-32','3.11-32','3.10-32','3.9-32','3.8-32')
	$detected = $false
	foreach ($t in $tags) {
		if (Test-Is32BitPython -Tag $t) { $pythonTag = $t; $detected = $true; break }
	}
	if (-not $detected) {
		throw "No 32-bit Python found. Install a 32-bit Python (x86) and ensure the 'py' launcher can see it (check with: py -0p)."
	}
}

Write-Host "Using Python tag: $pythonTag" -ForegroundColor Green

# Install PyInstaller in the selected interpreter
& $pyLauncher -$pythonTag -m pip install --upgrade pip | Out-Null
& $pyLauncher -$pythonTag -m pip install --upgrade pyinstaller | Out-Null

# Optionally clean
if ($Clean -or $true) {
	if (Test-Path $buildDir) { Remove-Item -Recurse -Force $buildDir }
	if (Test-Path $distDir) { Remove-Item -Recurse -Force $distDir }
}

# Build
& $pyLauncher -$pythonTag -m PyInstaller `
	--noconfirm `
	--clean `
	--onefile `
	--console `
	--name $exeName `
	$mainScript

$builtExe = Join-Path $distDir ($exeName + '.exe')
if (-not (Test-Path $builtExe)) {
	throw "Build failed, executable not found: $builtExe"
}

Write-Host "Build succeeded: $builtExe" -ForegroundColor Green