param(
    [Parameter(Mandatory = $true)]
    [string]$OpenRage,
    [Parameter(Mandatory = $true)]
    [string]$Game
)

$ErrorActionPreference = "Stop"
$keyPath = Join-Path (Join-Path $env:APPDATA "openrage") "rdr2.keys"
if (Test-Path -LiteralPath $keyPath) {
    exit 0
}

$expectedExe = [System.IO.Path]::GetFullPath((Join-Path $Game "RDR2.exe"))
$runningProcesses = @(Get-Process -Name "RDR2" -ErrorAction SilentlyContinue)
$matchingProcess = $null
$processAccessError = $null
foreach ($candidate in $runningProcesses) {
    try {
        $processExe = [System.IO.Path]::GetFullPath($candidate.MainModule.FileName)
        if ([string]::Equals($processExe, $expectedExe, [System.StringComparison]::OrdinalIgnoreCase)) {
            $matchingProcess = $candidate
            break
        }
    } catch {
        $processAccessError = $_.Exception.Message
    }
}

if (-not $matchingProcess) {
    if ($runningProcesses.Count -eq 0) {
        Write-Host "Start Red Dead Redemption 2 in offline Story Mode, then run the installer again."
        exit 1
    }
    if ($processAccessError) {
        Write-Host "Could not inspect the running RDR2 process: $processAccessError"
        Write-Host "Close the game and retry. If the problem continues, run the installer as administrator."
        exit 1
    }
    Write-Host "RDR2 is running from a different folder. Close it and launch the game from: $Game"
    exit 1
}

Write-Host ""
Write-Host "OpenRAGE needs archive keys from your running game for the first install."
Write-Host "The installer will create a temporary full-memory dump and pass it to OpenRAGE on this PC."
Write-Host "A dump can contain login data. It will be deleted after key extraction; OpenRAGE's rdr2.keys file will remain."
Write-Host "Continue only if this game is in offline Story Mode, never Red Dead Online."
$confirmation = Read-Host "Type YES to create and process the temporary dump"
if ($confirmation -cne "YES") {
    Write-Host "Key setup canceled. No dump was created."
    exit 2
}

Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;

public static class Rdr2SymbolsMiniDump
{
    [DllImport("kernel32.dll", SetLastError = true)]
    public static extern IntPtr OpenProcess(
        uint desiredAccess,
        [MarshalAs(UnmanagedType.Bool)] bool inheritHandle,
        uint processId);

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    public static extern bool CloseHandle(IntPtr handle);

    [DllImport("Dbghelp.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    public static extern bool MiniDumpWriteDump(
        IntPtr processHandle,
        uint processId,
        SafeFileHandle fileHandle,
        uint dumpType,
        IntPtr exceptionParam,
        IntPtr userStreamParam,
        IntPtr callbackParam);
}
'@

$dumpDirectory = Join-Path $env:TEMP ("RDR2-DS5-Symbols-" + [guid]::NewGuid().ToString("N"))
$dumpPath = Join-Path $dumpDirectory "RDR2.dmp"
$processHandle = [IntPtr]::Zero
$dumpFile = $null
$exitCode = 0

try {
    New-Item -ItemType Directory -Path $dumpDirectory | Out-Null

    # Query information, read memory, and duplicate handles for this RDR2 process only.
    $processHandle = [Rdr2SymbolsMiniDump]::OpenProcess(0x0450, $false, [uint32]$matchingProcess.Id)
    if ($processHandle -eq [IntPtr]::Zero) {
        $win32Error = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
        throw "Windows could not open the RDR2 process: $([System.ComponentModel.Win32Exception]::new($win32Error).Message)"
    }

    $dumpFile = [System.IO.File]::Open(
        $dumpPath,
        [System.IO.FileMode]::CreateNew,
        [System.IO.FileAccess]::Write,
        [System.IO.FileShare]::None
    )
    $written = [Rdr2SymbolsMiniDump]::MiniDumpWriteDump(
        $processHandle,
        [uint32]$matchingProcess.Id,
        $dumpFile.SafeFileHandle,
        0x00000002,
        [IntPtr]::Zero,
        [IntPtr]::Zero,
        [IntPtr]::Zero
    )
    $dumpFile.Dispose()
    $dumpFile = $null

    if (-not $written) {
        $win32Error = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
        throw "Windows could not create the temporary dump: $([System.ComponentModel.Win32Exception]::new($win32Error).Message)"
    }

    Write-Host "Extracting RDR2 keys with OpenRAGE..."
    & $OpenRage "rdr2-keys" "--dump" $dumpPath $Game
    if ($LASTEXITCODE -ne 0) {
        throw "OpenRAGE key extraction failed with exit code $LASTEXITCODE."
    }
    if (-not (Test-Path -LiteralPath $keyPath)) {
        throw "OpenRAGE did not create its expected key file: $keyPath"
    }
} catch {
    Write-Host "OpenRAGE key setup failed: $($_.Exception.Message)"
    $exitCode = 1
} finally {
    if ($dumpFile) {
        $dumpFile.Dispose()
    }
    if ($processHandle -ne [IntPtr]::Zero) {
        [void][Rdr2SymbolsMiniDump]::CloseHandle($processHandle)
    }
    if (Test-Path -LiteralPath $dumpPath) {
        try {
            Remove-Item -LiteralPath $dumpPath -Force -ErrorAction Stop
        } catch {
            Write-Host "Could not delete the temporary dump. Delete it manually: $dumpPath"
            $exitCode = 1
        }
    }
    if (Test-Path -LiteralPath $dumpDirectory) {
        try {
            Remove-Item -LiteralPath $dumpDirectory -Force -ErrorAction Stop
        } catch {
            Write-Host "Could not remove the temporary dump folder. Check: $dumpDirectory"
            $exitCode = 1
        }
    }
}

if ($exitCode -eq 0) {
    Write-Host "OpenRAGE RDR2 keys are ready. The temporary memory dump was deleted."
}
exit $exitCode
