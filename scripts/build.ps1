param(
    [Parameter(Mandatory = $true)][string]$Version,
    [string]$Python,
    [switch]$Offline
)
. "$PSScriptRoot/common.ps1"
Push-Location $ProjectRoot
try {
    Assert-ReleaseVersion $Version
    $basePython = Resolve-BuildPython $Python
    Assert-Python $basePython
    $env:PYINSTALLER_CONFIG_DIR = Join-Path $ProjectRoot '.tools/pyinstaller-cache'
    $buildEnvironment = Join-Path $ProjectRoot '.venv-build'
    if (-not (Test-Path "$buildEnvironment/Scripts/python.exe")) {
        Invoke-Checked $basePython @('-m', 'venv', $buildEnvironment)
    }
    $buildPython = Join-Path $buildEnvironment 'Scripts/python.exe'
    Assert-Python $buildPython
    $installArguments = @('-m', 'pip', 'install', '--disable-pip-version-check',
        '--cache-dir', (Join-Path $ProjectRoot '.tools/pip-cache'), '-r', 'requirements/build.txt')
    if ($Offline) { $installArguments += @('--no-index') }
    Invoke-Checked $buildPython $installArguments
    Invoke-Checked $buildPython @('-m', 'pip', 'check')
    Invoke-Checked $buildPython @('scripts/verify_environment.py')
    # Release tests do not need persisted results; avoid cache writes in synced folders.
    Invoke-Checked $buildPython @('-m', 'pytest', '-q', '-p', 'no:cacheprovider')
    Invoke-Checked $buildPython @('scripts/prepare_build.py', '--version', $Version)
    $env:CLOCK_VERSION = $Version
    foreach ($generatedPath in @('build/pyinstaller', '.tools/pyinstaller-cache', 'dist/clock')) {
        Clear-GeneratedReadOnly $generatedPath
    }
    Invoke-Checked $buildPython @('-m', 'PyInstaller', '--noconfirm', '--clean',
        '--distpath', 'dist', '--workpath', 'build/pyinstaller', 'packaging/clock.spec')
    # Successful process termination also proves packaged startup can load Qt.
    $smoke = Start-Process -FilePath (Join-Path $ProjectRoot 'dist/clock/clock.exe') -ArgumentList '--smoke-test' -WindowStyle Hidden -PassThru
    if (-not $smoke.WaitForExit(15000)) { $smoke.Kill(); throw 'Packaged smoke test timed out.' }
    if ($smoke.ExitCode -ne 0) { throw "Packaged smoke test failed: $($smoke.ExitCode)" }
    Write-Output "Build verified: dist/clock/clock.exe ($Version)"
} catch {
    Write-Error $_
    exit 1
} finally {
    Pop-Location
}
exit 0
