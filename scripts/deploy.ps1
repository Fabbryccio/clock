param(
    [Parameter(Mandatory = $true)][string]$Version,
    [string]$Python,
    [string]$Iscc,
    [switch]$Offline
)
. "$PSScriptRoot/common.ps1"
Push-Location $ProjectRoot
try {
    Assert-ReleaseVersion $Version
    if (-not $Iscc) {
        $localCompiler = Join-Path $ProjectRoot '.tools/inno/ISCC.exe'
        if (Test-Path $localCompiler) { $Iscc = $localCompiler }
        else { $Iscc = (Get-Command ISCC.exe -ErrorAction Stop).Source }
    }
    $Iscc = (Resolve-Path -LiteralPath $Iscc).Path
    $compilerBanner = (& $Iscc '--version' 2>&1 | Out-String)
    if ($LASTEXITCODE -ne 0 -or $compilerBanner -notmatch '\b7\.1\.1\b') {
        throw 'Inno Setup 7.1.1 is required.'
    }
    & "$PSScriptRoot/build.ps1" -Version $Version -Python $Python -Offline:$Offline
    if ($LASTEXITCODE -ne 0) { throw 'Build failed; release generation aborted.' }
    $release = Join-Path $ProjectRoot "dist/releases/$Version"
    New-Item -ItemType Directory -Force $release | Out-Null
    $zip = Join-Path $release "clock-$Version-windows-x64.zip"
    Invoke-Checked (Join-Path $ProjectRoot '.venv-build/Scripts/python.exe') @(
        'scripts/package_portable.py', '--source', (Join-Path $ProjectRoot 'dist/clock'), '--output', $zip)
    Invoke-Checked $Iscc @("/DAppVersion=$Version", "/DSourceDir=$ProjectRoot/dist/clock",
        "/DReleaseDir=$release", 'packaging/clock.iss')
    $installer = Join-Path $release "clock-$Version-windows-x64-setup.exe"
    $hashLines = foreach ($artifact in @($zip, $installer)) {
        $hash = Get-FileHash -LiteralPath $artifact -Algorithm SHA256
        '{0}  {1}' -f $hash.Hash.ToLowerInvariant(), (Split-Path -Leaf $artifact)
    }
    $hashLines | Set-Content -LiteralPath (Join-Path $release 'SHA256SUMS.txt') -Encoding ASCII
    Write-Output "Release prepared: $release"
} catch {
    Write-Error $_
    exit 1
} finally {
    Pop-Location
}
exit 0
