param(
    [Parameter(Mandatory=$true)][string]$Project,
    [ValidateSet('codex','antigravity','claude','opencode')][string[]]$Agent = @('codex','antigravity'),
    [string]$Python = 'python',
    [switch]$DryRun
)
$ErrorActionPreference = 'Stop'
$Project = (Resolve-Path -LiteralPath $Project).Path
$sourceRoot = Split-Path -Parent $PSScriptRoot
$arguments = @('-m','bughunter_x','install','--project',$Project)
foreach ($selectedAgent in $Agent) { $arguments += @('--agent',$selectedAgent) }
if ($DryRun) { $arguments += '--dry-run' }
Push-Location -LiteralPath $sourceRoot
try {
    & $Python @arguments
    if ($LASTEXITCODE -ne 0) { throw "Skill installation failed (exit $LASTEXITCODE)" }
} finally { Pop-Location }
