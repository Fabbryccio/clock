param([string]$Doxygen = 'doxygen')
. "$PSScriptRoot/common.ps1"
Push-Location $ProjectRoot
try {
    $tool = (Get-Command $Doxygen -ErrorAction Stop).Source
    $version = (& $tool --version | Out-String).Trim()
    if ($version -notmatch '^1\.18\.0(?:\D|$)') { throw 'Doxygen 1.18.0 is required.' }
    New-Item -ItemType Directory -Force 'docs/_build' | Out-Null
    Invoke-Checked $tool @('Doxyfile')
} finally { Pop-Location }
