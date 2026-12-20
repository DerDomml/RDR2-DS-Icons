# Build DualSense / DualShock 4 LML packs from a local RDR2 install.
param(
    [string]$Game = "",
    [string]$OpenRage = "",
    [string]$FromExport = "",
    [ValidateSet("both", "ds5", "ds4")]
    [string]$Pack = "both"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$python = $null
foreach ($candidate in @("py", "python", "python3")) {
    $cmd = Get-Command $candidate -ErrorAction SilentlyContinue
    if (-not $cmd) { continue }
    try {
        $version = & $cmd.Source --version 2>&1 | Out-String
        if ($version -match "Python 3") {
            $python = $cmd.Source
            break
        }
    } catch {
        continue
    }
}

if (-not $python) {
    Write-Error "Python 3.10 or newer is required. Install it from https://www.python.org/downloads/ and re-run this script."
}

$argsList = @("$PSScriptRoot\build_symbols.py", "--pack", $Pack)
if ($Game) { $argsList += @("--game", $Game) }
if ($OpenRage) { $argsList += @("--openrage", $OpenRage) }
if ($FromExport) { $argsList += @("--from-export", $FromExport) }

& $python @argsList
exit $LASTEXITCODE
