# Rebuild PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf from the private parts.
# Binary-safe. Checks every part before writing. Does not touch a Play+ or an SD card.
# Success is printed only after the size and SHA-256 both match.

param(
    [string]$PartsDir = $PSScriptRoot,
    [string]$OutFile
)

$ErrorActionPreference = 'Stop'

$ExpectedBytes = 4270809
$ExpectedSha = 'd2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100'

$Expected = @(
    @{ Name = 'PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf.part001'; Bytes = 700000; Sha = 'eae162235ee724f927ba4f2ee7a269655606affafcdffcd0204dfd69942b66b5' }
    @{ Name = 'PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf.part002'; Bytes = 700000; Sha = 'a746c93f96cf837f7489aa41e9e0157c3a592de7456148bc443e0032df1cad90' }
    @{ Name = 'PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf.part003'; Bytes = 700000; Sha = '041f4c30404d811b4ba3499ce7fddc2f55077c9cf4abeb5b35b3ba9f4f4297fb' }
    @{ Name = 'PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf.part004'; Bytes = 700000; Sha = 'c0d9a68d8da63cb4f45e33573c8ced0ad56d23fac371cc4ac7b3ef769f71b65e' }
    @{ Name = 'PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf.part005'; Bytes = 700000; Sha = '693d3f15759e676f48ec3bc49aec2ed7e377d542d7a1fd8a1ca5b33797bc5b8f' }
    @{ Name = 'PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf.part006'; Bytes = 700000; Sha = 'fc86c2253e3bdb06d05a5645e940e0c223c1aa501e4341c0027436e1b82ce6f2' }
    @{ Name = 'PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf.part007'; Bytes = 70809;  Sha = '65ba741fe4847985016fcec3de18ede14c10117d0dc8b090c0b09fe43102d00e' }
)

function Get-Sha256Hex([string]$Path) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    $stream = [System.IO.File]::Open($Path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::Read)
    try {
        $hash = $sha.ComputeHash($stream)
    } finally {
        $stream.Dispose()
        $sha.Dispose()
    }
    return ([System.BitConverter]::ToString($hash)).Replace('-', '').ToLowerInvariant()
}

if (-not $OutFile) {
    $OutFile = Join-Path $PartsDir 'PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf'
}

$outName = [System.IO.Path]::GetFileName($OutFile)
if ($outName -eq 'PlayPlus_FreePlay_01.ppf') {
    throw 'Refusing to write PlayPlus_FreePlay_01.ppf. This script does not install firmware.'
}
if (Test-Path -LiteralPath $OutFile) {
    throw "Refusing to overwrite existing file: $OutFile"
}

if ($Expected.Count -ne 7) {
    throw 'Internal part table is not 7 entries.'
}

$paths = @()
for ($i = 0; $i -lt $Expected.Count; $i++) {
    $part = $Expected[$i]
    $path = Join-Path $PartsDir $part.Name
    if (-not (Test-Path -LiteralPath $path)) {
        throw "Missing part $($i + 1): $path"
    }
    $len = (Get-Item -LiteralPath $path).Length
    if ($len -ne $part.Bytes) {
        throw "Part $($i + 1) size $len does not match $($part.Bytes): $($part.Name)"
    }
    $got = Get-Sha256Hex $path
    if ($got -ne $part.Sha) {
        throw "Part $($i + 1) SHA-256 mismatch: $($part.Name)"
    }
    Write-Output ("part {0:d3} ok  {1} bytes  {2}" -f ($i + 1), $len, $got)
    $paths += $path
}

$outStream = $null
try {
    $outStream = [System.IO.File]::Open($OutFile, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
    foreach ($path in $paths) {
        $inStream = [System.IO.File]::Open($path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::Read)
        try {
            $inStream.CopyTo($outStream)
        } finally {
            $inStream.Dispose()
        }
    }
} catch {
    if ($outStream) { $outStream.Dispose(); $outStream = $null }
    if (Test-Path -LiteralPath $OutFile) {
        Remove-Item -LiteralPath $OutFile -Force
    }
    throw
} finally {
    if ($outStream) { $outStream.Dispose() }
}

$finalLen = (Get-Item -LiteralPath $OutFile).Length
$finalSha = Get-Sha256Hex $OutFile
if ($finalLen -ne $ExpectedBytes -or $finalSha -ne $ExpectedSha) {
    Remove-Item -LiteralPath $OutFile -Force
    throw "Reassembly failed. size=$finalLen sha256=$finalSha. Incomplete file removed."
}

Write-Output "SUCCESS"
Write-Output "file   $OutFile"
Write-Output "bytes  $finalLen"
Write-Output "sha256 $finalSha"
Write-Output "Do not copy this file to a Play+ SD card. Installation is not authorized."
