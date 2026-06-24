# Fires on every Stop event. Parses the session transcript and appends a
# structured entry to tracking/sessions.jsonl.
#
# Payload received on stdin (from Claude Code):
#   { "session_id": "...", "transcript_path": "...", "stop_hook_active": true }

$rawInput = [Console]::In.ReadToEnd()
$event = $null
if ($rawInput.Trim()) {
    try { $event = $rawInput | ConvertFrom-Json } catch {}
}

$sessionId     = if ($event -and $event.session_id)     { $event.session_id }     else { [guid]::NewGuid().ToString() }
$transcriptPath = if ($event -and $event.transcript_path) { $event.transcript_path } else { $null }

# Parse transcript for turns, tool calls, and character volume
$turns     = 0
$charCount = 0
$toolCounts = @{}

if ($transcriptPath -and (Test-Path $transcriptPath)) {
    foreach ($line in (Get-Content $transcriptPath -Encoding UTF8)) {
        try {
            $msg = $line | ConvertFrom-Json
            if ($msg.type -eq "assistant" -and $msg.message) {
                $turns++
                if ($msg.message.content) {
                    foreach ($block in $msg.message.content) {
                        if ($block.type -eq "tool_use" -and $block.name) {
                            $n = $block.name
                            if (-not $toolCounts.ContainsKey($n)) { $toolCounts[$n] = 0 }
                            $toolCounts[$n]++
                        }
                        if ($block.type -eq "text" -and $block.text) {
                            $charCount += $block.text.Length
                        }
                    }
                }
            }
        } catch {}
    }
}

# Git context
$gitSha    = try { (git rev-parse --short HEAD 2>$null) } catch { "" }
$gitBranch = try { (git branch --show-current 2>$null)  } catch { "" }

# Infer spec from branch name, e.g. "spec/incident-classifier" → "incident-classifier"
$spec = if ($gitBranch -match "^spec/(.+)$") { $Matches[1] } else { $null }

$entry = [ordered]@{
    ts         = (Get-Date -Format "yyyy-MM-ddTHH:mm:ssZ")
    session_id = $sessionId
    turns      = $turns
    token_est  = [int]($charCount / 4)
    tool_calls = $toolCounts
    git_sha    = $gitSha
    git_branch = $gitBranch
    spec       = $spec
}

# Write to tracking/sessions.jsonl (two levels up from .claude/hooks/)
$logDir = Join-Path $PSScriptRoot "..\..\tracking"
if (-not (Test-Path $logDir)) {
    New-Item -ItemType Directory $logDir -Force | Out-Null
}

($entry | ConvertTo-Json -Compress -Depth 3) |
    Add-Content (Join-Path $logDir "sessions.jsonl") -Encoding UTF8
