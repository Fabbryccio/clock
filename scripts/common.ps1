# Shared build helpers. All subprocess failures must stop the release workflow.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$script:ProjectRoot = Split-Path -Parent $PSScriptRoot

function Invoke-Checked {
    param([string]$Executable, [string[]]$Arguments)
    $command = (Get-Command $Executable -ErrorAction Stop).Source
    $previousPreference = $ErrorActionPreference
    try {
        # Windows PowerShell may wrap native stderr (including normal build logs)
        # as ErrorRecords when redirected. Only the process exit code is failure.
        $ErrorActionPreference = 'Continue'
        & $command @Arguments 2>&1 | ForEach-Object { $_.ToString() }
        $commandExitCode = $LASTEXITCODE
    } finally { $ErrorActionPreference = $previousPreference }
    if ($commandExitCode -ne 0) { throw "Command failed ($commandExitCode): $Executable" }
}

function Assert-ReleaseVersion {
    param([string]$Version)
    if ($Version -notmatch '^\d+\.\d+\.\d+$') { throw 'Version must have the form major.minor.patch.' }
    $source = Get-Content (Join-Path $script:ProjectRoot 'src/clock/__init__.py') -Raw
    if ($source -notmatch ('__version__ = "' + [regex]::Escape($Version) + '"')) {
        throw 'Version must match __version__ in src/clock/__init__.py.'
    }
}

function Resolve-BuildPython {
    param([string]$Python)
    if ($Python) { return (Get-Command $Python -ErrorAction Stop).Source }
    $localPython = Join-Path $script:ProjectRoot '.venv/Scripts/python.exe'
    if (Test-Path -LiteralPath $localPython) { return $localPython }
    return (Get-Command python -ErrorAction Stop).Source
}

function Assert-Python {
    param([string]$Python)
    Invoke-Checked $Python @((Join-Path $script:ProjectRoot 'scripts/verify_environment.py'), '--python-only')
}

function Clear-GeneratedReadOnly {
    param([string]$RelativePath)
    # OneDrive can mark generated directories read-only after synchronization.
    # Normalize only the known build/output tree before PyInstaller replaces it.
    $root = [System.IO.Path]::GetFullPath($script:ProjectRoot).TrimEnd('\') + '\'
    $target = [System.IO.Path]::GetFullPath((Join-Path $root $RelativePath))
    if (-not $target.StartsWith($root, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw 'Generated output path must remain inside the project.'
    }
    if (Test-Path -LiteralPath $target) {
        $items = @(Get-Item -LiteralPath $target -Force) + @(Get-ChildItem -LiteralPath $target -Recurse -Force)
        foreach ($item in $items) {
            if ($item.Attributes -band [System.IO.FileAttributes]::ReadOnly) {
                $item.Attributes = $item.Attributes -band (-bnot [System.IO.FileAttributes]::ReadOnly)
            }
        }
    }
}
