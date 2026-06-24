# Reads tracking/sessions.jsonl and prints an effort summary.
# Usage: powershell -File tracking/report.ps1

$logPath = Join-Path $PSScriptRoot "sessions.jsonl"

if (-not (Test-Path $logPath)) {
    Write-Host "No sessions logged yet. Run a Claude Code session first."
    exit 0
}

$sessions = Get-Content $logPath -Encoding UTF8 |
    Where-Object { $_.Trim() } |
    ForEach-Object { try { $_ | ConvertFrom-Json } catch { $null } } |
    Where-Object { $_ -ne $null }

if (-not $sessions) {
    Write-Host "sessions.jsonl exists but contains no valid entries."
    exit 0
}

$total       = @($sessions).Count
$totalTokens = ($sessions | Measure-Object -Property token_est -Sum).Sum
$totalTurns  = ($sessions | Measure-Object -Property turns -Sum).Sum

# Rough cost at Sonnet 4.6 output rate ($15/1M) as a conservative proxy
$costEstimate = [math]::Round(($totalTokens / 1000000) * 15, 2)

Write-Host ""
Write-Host "=== Effort Summary — Incident Triage System ==="
Write-Host ""
Write-Host ("  Sessions logged   : {0}" -f $total)
Write-Host ("  Total turns       : {0}" -f $totalTurns)
Write-Host ("  Output token est. : {0}K  (~`${1} at Sonnet 4.6 output rate)" -f [math]::Round($totalTokens / 1000), $costEstimate)
Write-Host ""

# Per-spec breakdown
$bySpec = @($sessions) | Group-Object -Property { if ($_.spec) { $_.spec } else { "(untagged)" } }
if ($bySpec.Count -gt 0) {
    Write-Host "  By spec / context:"
    foreach ($grp in ($bySpec | Sort-Object Name)) {
        $specTokens   = ($grp.Group | Measure-Object -Property token_est -Sum).Sum
        $specSessions = $grp.Group.Count
        $specTurns    = ($grp.Group | Measure-Object -Property turns -Sum).Sum
        Write-Host ("    {0,-32} {1,2} sessions   {2,3} turns   ~{3,5}K tokens" -f `
            $grp.Name, $specSessions, $specTurns, [math]::Round($specTokens / 1000))
    }
    Write-Host ""
}

# Recent sessions
Write-Host "  Recent sessions (last 5):"
@($sessions) | Select-Object -Last 5 | ForEach-Object {
    $specLabel = if ($_.spec) { $_.spec } else { "—" }
    Write-Host ("    {0}   turns={1,3}   ~{2,4}K tokens   spec={3}" -f `
        $_.ts, $_.turns, [math]::Round($_.token_est / 1000), $specLabel)
}

Write-Host ""
Write-Host "  Token estimate is output-only (chars/4). Actual API cost includes input tokens."
Write-Host "  Run /cost in Claude Code after each session for the true dollar figure."
Write-Host ""
