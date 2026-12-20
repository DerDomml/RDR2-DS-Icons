# Install, switch, or remove DualSense / DualShock 4 prompt symbols.
param(
    [ValidateSet("install", "uninstall", "status")]
    [string]$Action = "install",
    [ValidateSet("ds5", "ds4", "")]
    [string]$Pack = "",
    [string]$Game = "",
    [string]$OpenRage = "",
    [switch]$Rebuild
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

function Find-Python {
    $candidates = @()
    foreach ($name in @("py", "python", "python3")) {
        $cmd = Get-Command $name -ErrorAction SilentlyContinue
        if ($cmd) { $candidates += $cmd.Source }
    }
    $local = Join-Path $env:LOCALAPPDATA "Programs\Python"
    if (Test-Path $local) {
        $candidates += Get-ChildItem $local -Filter python.exe -Recurse -ErrorAction SilentlyContinue |
            Select-Object -ExpandProperty FullName
    }
    foreach ($candidate in $candidates) {
        try {
            $version = & $candidate --version 2>&1 | Out-String
            if ($version -match "Python 3\.(1[0-9]|[2-9]\d)") {
                return $candidate
            }
            if ($candidate -like "*\py.exe") {
                $version = & $candidate -3 --version 2>&1 | Out-String
                if ($version -match "Python 3") { return $candidate }
            }
        } catch {
            continue
        }
    }
    return $null
}

function Test-GameWritable([string]$GameDir) {
    $probe = Join-Path $GameDir "lml"
    if (-not (Test-Path $probe)) { $probe = $GameDir }
    try {
        $testFile = Join-Path $probe (".symbols-write-test-" + [guid]::NewGuid().ToString())
        Set-Content -Path $testFile -Value "ok" -Encoding ASCII
        Remove-Item $testFile -Force
        return $true
    } catch {
        return $false
    }
}

function Find-GameFolder([string]$Explicit) {
    if ($Explicit -and (Test-Path (Join-Path $Explicit "RDR2.exe"))) {
        return (Resolve-Path $Explicit).Path
    }
    $config = Join-Path $root "symbols.ini"
    if (Test-Path $config) {
        foreach ($line in Get-Content $config) {
            if ($line -match "^\s*game\s*=\s*(.+)$") {
                $fromConfig = $Matches[1].Trim().Trim('"')
                if ($fromConfig -and (Test-Path (Join-Path $fromConfig "RDR2.exe"))) {
                    return $fromConfig
                }
            }
        }
    }
    $guesses = @(
        "${env:ProgramFiles}\Rockstar Games\Red Dead Redemption 2",
        "${env:ProgramFiles(x86)}\Steam\steamapps\common\Red Dead Redemption 2",
        "D:\SteamLibrary\steamapps\common\Red Dead Redemption 2",
        "E:\SteamLibrary\steamapps\common\Red Dead Redemption 2"
    )
    foreach ($guess in $guesses) {
        if ($guess -and (Test-Path (Join-Path $guess "RDR2.exe"))) {
            return $guess
        }
    }
    return $null
}

$python = Find-Python
if (-not $python) {
    Write-Host "Python 3.10 or newer is required to build the symbols from your own game files."
    Write-Host "Install it from https://www.python.org/downloads/ and tick 'Add python.exe to PATH'."
    exit 1
}

$gameDir = Find-GameFolder $Game
if (-not $gameDir) {
    Write-Host "Could not find Red Dead Redemption 2 automatically."
    $gameDir = Read-Host "Paste the folder that contains RDR2.exe"
}
if (-not (Test-Path (Join-Path $gameDir "RDR2.exe"))) {
    Write-Host "RDR2.exe was not found in $gameDir"
    exit 1
}

if (-not (Test-GameWritable $gameDir)) {
    $isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
        [Security.Principal.WindowsBuiltInRole]::Administrator
    )
    if (-not $isAdmin) {
        Write-Host "Windows needs administrator permission to write into the game folder."
        $argList = @(
            "-NoProfile",
            "-ExecutionPolicy", "Bypass",
            "-File", $PSCommandPath,
            "-Action", $Action
        )
        if ($Pack) { $argList += @("-Pack", $Pack) }
        $argList += @("-Game", $gameDir)
        if ($OpenRage) { $argList += @("-OpenRage", $OpenRage) }
        if ($Rebuild) { $argList += "-Rebuild" }
        $elevated = Start-Process -FilePath "powershell.exe" -Verb RunAs -ArgumentList $argList -Wait -PassThru
        exit $elevated.ExitCode
    }
    Write-Host "The game folder is still not writable: $gameDir"
    exit 1
}

$pyArgs = @("$PSScriptRoot\install_mod.py", $Action, "--game", $gameDir)
if ($Pack) { $pyArgs += @("--pack", $Pack) }
if ($OpenRage) { $pyArgs += @("--openrage", $OpenRage) }
if ($Rebuild) { $pyArgs += "--rebuild" }

if ($python -like "*\py.exe") {
    & $python -3 @pyArgs
} else {
    & $python @pyArgs
}
exit $LASTEXITCODE
