# Give the watcher a way to reach you when you are not at this machine.
#
#   powershell -ExecutionPolicy Bypass -File setup_alert_email.ps1
#   powershell -ExecutionPolicy Bypass -File setup_alert_email.ps1 -Test
#
# WHY
# ---
# The watcher already alerts on two channels: a file (ALERT-UNREWRITTEN.txt) and
# a Windows toast. Both only reach someone sitting at this computer. The failure
# they announce is a paid order that nothing bought - because 8057659490355 is
# unmapped in AutoDS, an order nothing rewrites buys NOTHING, and the first
# other symptom is a customer asking where their leggings are. A six-hour alert
# that only lands on a screen nobody is watching is not an alert.
#
# WHY THIS IS A PROMPT AND NOT A CONFIG FILE IN THE REPO
# -----------------------------------------------------
# The password is typed here, straight into the same .env the Shopify token
# already lives in. It never goes through a chat box, a commit, or a transcript.
# alerting.py reads those keys and does nothing at all if they are absent.
#
# GMAIL
# -----
# Use an App Password, not the account password: Google account -> Security ->
# 2-Step Verification -> App passwords. Host smtp.gmail.com, port 587.

param([switch]$Test, [switch]$Show)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$env_ = "C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env"

function Ok($m)   { Write-Host "  [ok]   $m" -ForegroundColor Green }
function Note($m) { Write-Host "  [note] $m" -ForegroundColor Yellow }

if (-not (Test-Path $env_)) { Write-Host "No .env at $env_" -ForegroundColor Red; exit 1 }

$keys = @("SMTP_HOST","SMTP_PORT","SMTP_USER","SMTP_PASS","SMTP_FROM","ALERT_EMAIL_TO")

function Current {
    $have = @{}
    foreach ($line in (Get-Content $env_)) {
        if ($line -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=') {
            if ($keys -contains $matches[1]) { $have[$matches[1]] = $true }
        }
    }
    return $have
}

Write-Host ""
Write-Host "Alert email for the V10 order watcher" -ForegroundColor Cyan
Write-Host "-------------------------------------"

$have = Current
foreach ($k in $keys) {
    # Never print a value - only whether it is set. This script is run in a
    # console that may be shared on a screen or in a transcript.
    if ($have[$k]) { Ok "$k is set" } else { Note "$k is NOT set" }
}

if ($Show) { exit 0 }

if (-not $Test) {
    Write-Host ""
    Write-Host "Enter the details. Blank keeps what is already there." -ForegroundColor Cyan
    $vals = [ordered]@{}
    $h = Read-Host "SMTP host     [smtp.gmail.com]"; if ($h) { $vals["SMTP_HOST"] = $h } elseif (-not $have["SMTP_HOST"]) { $vals["SMTP_HOST"] = "smtp.gmail.com" }
    $p = Read-Host "SMTP port     [587]";            if ($p) { $vals["SMTP_PORT"] = $p } elseif (-not $have["SMTP_PORT"]) { $vals["SMTP_PORT"] = "587" }
    $u = Read-Host "SMTP user     (the sending address)"; if ($u) { $vals["SMTP_USER"] = $u }
    $sec = Read-Host "SMTP password (app password - not echoed)" -AsSecureString
    $plain = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
             [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
    if ($plain) { $vals["SMTP_PASS"] = $plain }
    $t = Read-Host "Send alerts to"; if ($t) { $vals["ALERT_EMAIL_TO"] = $t }

    if ($vals.Count -gt 0) {
        # Rewrite in place: replace a key that is already there, append one that
        # is not. Anything else in the file is left untouched byte for byte -
        # this file holds the Shopify admin token and is not ours to reformat.
        $lines = [System.Collections.ArrayList](Get-Content $env_)
        foreach ($k in $vals.Keys) {
            $done = $false
            for ($i = 0; $i -lt $lines.Count; $i++) {
                if ($lines[$i] -match "^\s*$k\s*=") { $lines[$i] = "$k=$($vals[$k])"; $done = $true; break }
            }
            if (-not $done) { [void]$lines.Add("$k=$($vals[$k])") }
        }
        Set-Content -Path $env_ -Value $lines -Encoding utf8
        Write-Host ""
        Ok "wrote $($vals.Count) key(s) into the .env (values not shown)"
        $plain = $null
    }
}

Write-Host ""
Write-Host "Sending a REAL test alert through every channel..." -ForegroundColor Cyan
Push-Location $here
try { & python -I alerting.py } finally { Pop-Location }

Write-Host ""
Note "'email' in that list means it sent. 'email:not-configured' means the keys"
Note "are still missing. The test also wrote ALERT-UNREWRITTEN.txt; the watcher"
Note "clears it on its next pass, within about 20 seconds."
