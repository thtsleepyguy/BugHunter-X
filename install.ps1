# One-command, project-scoped skill installation. No Python, Git or admin rights.
[CmdletBinding()]
param(
    [string]$Project = (Get-Location).Path,
    [ValidateSet('codex','antigravity','claude','opencode','all')]
    [string[]]$Agent = @('codex','antigravity'),
    [switch]$DryRun,
    [string]$SourcePath
)
$ErrorActionPreference = 'Stop'
$revision = '6f89776473d065c75835225e725cddbbf994b5e6'
$expected = [ordered]@{
    'bhx-dependencies' = 'c3fa7f85ba0ccea59cdebc702e8e4de42d0e17acae177ebb72228df1938b3f25'
    'bhx-remediation' = '96e926921c5f989c6145b7b419faac95fbdcefd9a70f4466eccd988595c1bf5f'
    'bhx-report' = 'fedf65d8a3254a2c3ac61a4adf4e169515245366322efcbef1434a7ded1340c4'
    'bhx-source-review' = '29146a13204c01d1af322c8f89b201954b227ce57e2b266dc2e90a8187cdb48c'
}
$destinations = @{'codex'='.agents/skills'; 'antigravity'='.agents/skills'; 'claude'='.claude/skills'; 'opencode'='.opencode/skills'}
if ($Agent -contains 'all') { $Agent = @('codex','antigravity','claude','opencode') }
if ($Agent.Count -eq 0) { throw 'Select at least one agent.' }
$projectItem = Get-Item -LiteralPath $Project -Force
if (-not $projectItem.PSIsContainer -or $projectItem.PSProvider.Name -ne 'FileSystem') { throw 'Open an existing project folder first.' }
$root = $projectItem.FullName
$utf8 = New-Object System.Text.UTF8Encoding($false)
function Get-CanonicalBytes([string]$Text) { return ,$utf8.GetBytes($Text.Replace("`r`n", "`n")) }
function Get-Digest([byte[]]$Bytes) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($sha.ComputeHash($Bytes))).Replace('-','').ToLowerInvariant() }
    finally { $sha.Dispose() }
}
function Assert-Target([string]$Relative) {
    $current = $root
    $parts = $Relative -split '/'
    for ($index = 0; $index -lt $parts.Count; $index++) {
        $current = [IO.Path]::Combine($current, $parts[$index])
        if (Test-Path -LiteralPath $current) {
            $item = Get-Item -LiteralPath $current -Force
            if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Refusing a link or junction: $current" }
            if ($index -lt $parts.Count - 1 -and -not $item.PSIsContainer) { throw "Not a directory: $current" }
            if ($index -eq $parts.Count - 1 -and $item.PSIsContainer) { throw "Not a file: $current" }
        } else {
            # Get-Item also catches dangling links that Test-Path cannot resolve.
            $dangling = Get-Item -LiteralPath $current -Force -ErrorAction SilentlyContinue
            if ($dangling) { throw "Refusing an unresolved link: $current" }
        }
    }
    return $current
}
$sources = @{}
if ($SourcePath) { $SourcePath = (Resolve-Path -LiteralPath $SourcePath).Path }
$oldProtocol = [Net.ServicePointManager]::SecurityProtocol
try {
    if (-not $SourcePath) { [Net.ServicePointManager]::SecurityProtocol = $oldProtocol -bor [Net.SecurityProtocolType]::Tls12 }
    foreach ($name in $expected.Keys) {
        if ($SourcePath) {
            $content = [IO.File]::ReadAllText([IO.Path]::Combine([string[]]@($SourcePath, 'bughunter_x', 'skills', $name, 'SKILL.md')), $utf8)
        } else {
            $url = "https://raw.githubusercontent.com/thtsleepyguy/BugHunter-X/$revision/bughunter_x/skills/$name/SKILL.md"
            $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 30
            $content = if ($response.Content -is [byte[]]) { $utf8.GetString($response.Content) } else { [string]$response.Content }
        }
        $bytes = Get-CanonicalBytes $content
        if ((Get-Digest $bytes) -ne $expected[$name]) { throw "Integrity check failed for $name. No project files were changed." }
        $sources[$name] = $bytes
    }
} finally { [Net.ServicePointManager]::SecurityProtocol = $oldProtocol }
$plan = @()
$seen = @{}
foreach ($selectedAgent in $Agent) {
    foreach ($name in $expected.Keys) {
        $relative = "$($destinations[$selectedAgent])/$name/SKILL.md"
        if ($seen.ContainsKey($relative)) { continue }
        $seen[$relative] = $true
        $target = Assert-Target $relative
        if (Test-Path -LiteralPath $target) {
            $existing = Get-CanonicalBytes ([IO.File]::ReadAllText($target, $utf8))
            if ((Get-Digest $existing) -ne $expected[$name]) { throw "Existing file differs: $target. Nothing was overwritten. Move it aside after reviewing your changes." }
        }
        $plan += [PSCustomObject]@{Target=$target; Relative=$relative; Name=$name}
    }
}
foreach ($entry in $plan) {
    if ($DryRun) { Write-Host "Would install $($entry.Relative)"; continue }
    if (-not (Test-Path -LiteralPath $entry.Target)) {
        [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($entry.Target)) | Out-Null
        $stream = [IO.File]::Open($entry.Target, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
        try { $stream.Write($sources[$entry.Name], 0, $sources[$entry.Name].Length) } finally { $stream.Dispose() }
    }
}
if ($DryRun) { Write-Host 'Preview complete. No project files changed.' }
else {
    Write-Host "BugHunter-X is ready in $root" -ForegroundColor Green
    Write-Host 'Installed 4 skills. Restart your coding agent in this project.'
    Write-Host 'Try: Use bhx-source-review to review this project. Confirm the authorized scope before reading files.'
    Write-Host 'The optional Python scanner is separate. Guide: https://github.com/thtsleepyguy/BugHunter-X/blob/main/docs/getting-started.md'
}
