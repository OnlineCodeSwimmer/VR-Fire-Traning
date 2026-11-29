param([switch]$Apply)

$ErrorActionPreference = 'Stop'
$projectRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$assetPath = Join-Path $projectRoot 'Assets\XR\Settings\Open XR Package Settings.asset'
$metaPath = $assetPath + '.meta'
$packageRoot = Join-Path $projectRoot 'Library\PackageCache\com.unity.xr.openxr@1.14.3'
$originalBytes = [IO.File]::ReadAllBytes($assetPath)
$original = [IO.File]::ReadAllText($assetPath)
$updated = $original
$plan = @()

if ([IO.File]::ReadAllText($metaPath) -notmatch '(?m)^guid: a9a6963505ddf7f4d886008c6dc86122\s*$') {
    throw 'This script is for the inspected VR Work OpenXR settings asset only.'
}

$repairs = @(
    @{ Id = '-1557233674024107270'; Name = 'DPadInteraction Standalone'; Class = 'Unity.XR.OpenXR:UnityEngine.XR.OpenXR.Features.Interactions:DPadInteraction'; Script = 'Runtime\Features\Interactions\DPadInteraction.cs' },
    @{ Id = '4451366187881382638'; Name = 'PalmPoseInteraction Standalone'; Class = 'Unity.XR.OpenXR:UnityEngine.XR.OpenXR.Features.Interactions:PalmPoseInteraction'; Script = 'Runtime\Features\Interactions\PalmPoseInteraction.cs' },
    @{ Id = '9102471286040768883'; Name = 'Standalone'; Class = 'Unity.XR.OpenXR:UnityEngine.XR.OpenXR:OpenXRSettings'; Script = 'Runtime\OpenXRSettings.cs' }
)

foreach ($repair in $repairs) {
    $pattern = '(?ms)^--- !u!114 &' + [regex]::Escape($repair.Id) + '\r?\n.*?(?=^--- !u!|\z)'
    $blocks = [regex]::Matches($updated, $pattern)
    if ($blocks.Count -ne 1) { throw "Expected one object with ID $($repair.Id)." }
    $block = $blocks[0].Value
    if ($block -notmatch ('(?m)^  m_Name: ' + [regex]::Escape($repair.Name) + '\r?$')) {
        throw "Unexpected object name for $($repair.Id)."
    }

    $scriptPath = Join-Path $packageRoot $repair.Script
    if (-not (Test-Path -LiteralPath $scriptPath)) { throw "Required package script is missing: $scriptPath" }
    $guidMatch = [regex]::Match([IO.File]::ReadAllText($scriptPath + '.meta'), '(?m)^guid: ([0-9a-f]{32})\r?$')
    if (-not $guidMatch.Success) { throw "Invalid script metadata: $scriptPath" }
    $binding = '  m_Script: {fileID: 11500000, guid: ' + $guidMatch.Groups[1].Value + ', type: 3}'
    if ($block -match ('(?m)^' + [regex]::Escape($binding) + '\r?$')) {
        $plan += "Already bound: $($repair.Name) [$($repair.Id)]"
        continue
    }
    if ($block -notmatch '(?m)^  m_Script: \{fileID: 0\}\r?$' -or
        $block -notmatch ('(?m)^  m_EditorClassIdentifier: ' + [regex]::Escape($repair.Class) + '\r?$')) {
        throw "Script state changed for $($repair.Id); no changes have been written."
    }
    $fixedBlock = [regex]::Replace($block, '(?m)^  m_Script: \{fileID: 0\}(?=\r?$)', $binding)
    $fixedBlock = [regex]::Replace($fixedBlock, '(?m)^  m_EditorClassIdentifier: [^\r\n]*(?=\r?$)', '  m_EditorClassIdentifier: ')
    $updated = $updated.Replace($block, $fixedBlock)
    $plan += "Restore binding: $($repair.Name) [$($repair.Id)]"
}

$mockId = '3125381194089690783'
$mockPattern = '(?ms)^--- !u!114 &' + $mockId + '\r?\n.*?(?=^--- !u!|\z)'
$mockBlocks = [regex]::Matches($updated, $mockPattern)
if ($mockBlocks.Count -gt 1) { throw 'Multiple MockDriver objects match; no changes have been written.' }
if ($mockBlocks.Count -eq 1) {
    $mockBlock = $mockBlocks[0].Value
    if ($mockBlock -notmatch '(?m)^  m_Name: MockDriver Standalone\r?$' -or
        $mockBlock -notmatch '(?m)^  m_enabled: 0\r?$' -or
        $mockBlock -notmatch '(?m)^  m_Script: \{fileID: 11500000, guid: 96efa89124dda0941802f28ad8249b87, type: 3\}\r?$') {
        throw 'MockDriver state changed; no changes have been written.'
    }
    $referencePattern = '\{fileID:\s*' + $mockId + '(?:\s*[,}])'
    foreach ($directory in @('Assets', 'ProjectSettings')) {
        $files = Get-ChildItem -LiteralPath (Join-Path $projectRoot $directory) -File -Recurse |
            Where-Object { $_.Extension -in @('.asset', '.unity', '.prefab') }
        foreach ($file in $files) {
            if ([IO.File]::ReadAllText($file.FullName) -match $referencePattern) {
                throw "MockDriver is referenced by $($file.FullName); no changes have been written."
            }
        }
    }
    $updated = $updated.Replace($mockBlock, '')
    $plan += 'Remove unreferenced, disabled MockDriver Standalone record.'
} else {
    $plan += 'MockDriver record is already absent.'
}

if ($updated -match '(?m)^  m_Script: \{fileID: 0\}\r?$' -or
    $updated -match '96efa89124dda0941802f28ad8249b87') {
    throw 'Unexpected remaining missing script reference; no changes have been written.'
}

$plan | ForEach-Object { Write-Output $_ }
if ($updated -eq $original) { Write-Output 'No changes are needed.'; return }
if (-not $Apply) {
    Write-Output 'PREVIEW ONLY. The Unity asset has not been modified. Close Unity, then run with -Apply.'
    return
}
if (Get-Process -Name Unity -ErrorAction SilentlyContinue) {
    throw 'Close Unity before applying, so editor caches cannot overwrite the repair.'
}
if ([IO.File]::ReadAllText($assetPath) -cne $original) {
    throw 'The asset changed during inspection; rerun the script.'
}

$backupDir = Join-Path $projectRoot ('output\xr-repair-backups\' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
New-Item -ItemType Directory -Path $backupDir | Out-Null
[IO.File]::WriteAllBytes((Join-Path $backupDir 'Open XR Package Settings.asset'), $originalBytes)
[IO.File]::WriteAllBytes((Join-Path $backupDir 'Open XR Package Settings.asset.meta'), [IO.File]::ReadAllBytes($metaPath))
$hasBom = $originalBytes.Length -ge 3 -and $originalBytes[0] -eq 239 -and $originalBytes[1] -eq 187 -and $originalBytes[2] -eq 191
$encoding = New-Object System.Text.UTF8Encoding($hasBom)
[IO.File]::WriteAllText($assetPath, $updated, $encoding)
if ([IO.File]::ReadAllText($assetPath) -cne $updated) { throw "Write verification failed. Backup: $backupDir" }
Write-Output 'Repair applied. Reopen Unity and check the Console and OpenXR Project Validation.'
Write-Output "Backup: $backupDir"
