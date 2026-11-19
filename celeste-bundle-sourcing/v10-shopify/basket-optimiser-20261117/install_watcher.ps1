# Install the V10 order-rewrite watcher as a Windows scheduled task.
#
#   powershell -ExecutionPolicy Bypass -File install_watcher.ps1
#   powershell -ExecutionPolicy Bypass -File install_watcher.ps1 -Uninstall
#   powershell -ExecutionPolicy Bypass -File install_watcher.ps1 -WhatIf
#
# WHY THIS EXISTS
# ---------------
# Everything about the rewrite is automatic except the part that keeps it
# running. Up to now the watcher has only ever run in the foreground of a Claude
# session, which means it stopped the moment that session ended. An automation
# nobody started is not an automation.
#
# THE GUARD THAT MATTERS
# ----------------------
# This script REFUSES to install from a git worktree. The project currently
# lives at
#
#   ...\.claude\worktrees\variant-combinations-mapping-edc22f\celeste-bundle-...
#
# and a worktree is temporary - `git worktree prune`, a cleanup, or finishing
# the branch removes it. A scheduled task pointing there would silently stop
# firing, and the first symptom would be a customer asking where their leggings
# are, because an order nothing rewrites buys NOTHING now that 8057659490355 is
# unmapped. So the branch has to land on main first, and the task has to point
# at the permanent Desktop path.

param(
    [switch]$Uninstall,
    [switch]$WhatIf,
    [switch]$Force,
    [int]$Every = 20,
    [int]$AlertAfter = 6,
    [string]$TaskName = "CelesteV10OrderRewrite"
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

function Fail($msg) { Write-Host ""; Write-Host "REFUSED: $msg" -ForegroundColor Red; exit 1 }
function Ok($msg)   { Write-Host "  [ok]   $msg" -ForegroundColor Green }
function Note($msg) { Write-Host "  [note] $msg" -ForegroundColor Yellow }

if ($Uninstall) {
    $t = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if (-not $t) { Write-Host "No task named '$TaskName' - nothing to remove."; exit 0 }
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "Removed '$TaskName'. Nothing is watching orders now." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "Installing the V10 order-rewrite watcher" -ForegroundColor Cyan
Write-Host "----------------------------------------"

# ---- 1. refuse to install from a worktree -----------------------------------
if (($here -match '\\\.claude\\worktrees\\') -and -not $Force) {
    Fail @"
this copy lives in a git worktree, which is temporary:

  $here

A scheduled task pointing here would stop firing without warning the moment the
worktree is cleaned up, and because 8057659490355 is unmapped in AutoDS, an
order nothing rewrites buys nothing at all. The failure would be silent.

Land the branch on main first, then run this from the permanent checkout:

  C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify\basket-optimiser-20261117

(Pass -Force only if you genuinely want a throwaway task for testing.)
"@
}
if ($here -match '\\\.claude\\worktrees\\') {
    Note "-Force: installing from a WORKTREE. This task will break when the worktree goes."
} else {
    Ok "not a worktree path"
}

# ---- 2. the pieces the task needs -------------------------------------------
$script = Join-Path $here "watch_orders.py"
if (-not (Test-Path $script)) { Fail "watch_orders.py is not next to this script ($here)" }
Ok "watch_orders.py found"

# pythonw, not python: a logon task started with python.exe pops a console
# window on every sign-in, and this machine already has that complaint logged.
$pythonw = $null
foreach ($c in @("C:\Python314\pythonw.exe",
                 "C:\Python313\pythonw.exe",
                 "C:\Python312\pythonw.exe")) {
    if (Test-Path $c) { $pythonw = $c; break }
}
if (-not $pythonw) {
    $p = (Get-Command python -ErrorAction SilentlyContinue)
    if ($p) { $cand = Join-Path (Split-Path $p.Source) "pythonw.exe"; if (Test-Path $cand) { $pythonw = $cand } }
}
if (-not $pythonw) { Fail "could not find pythonw.exe - install Python or pass the path in by hand" }
Ok "interpreter: $pythonw"

# The Shopify token. Checked here rather than at 3am on a live order.
$envFile = "C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env"
if (-not (Test-Path $envFile)) { Fail "the .env holding the Shopify admin token is missing: $envFile" }
Ok "credential file present"

# ---- 3. prove it can actually talk to Shopify before scheduling anything ----
Write-Host ""
Write-Host "Dry run (reads orders, writes nothing)..." -ForegroundColor Cyan
$py = Join-Path (Split-Path $pythonw) "python.exe"
$dry = & $py -I $script --once 2>&1 | Out-String
$dry.Trim() -split "`n" | Select-Object -Last 6 | ForEach-Object { Write-Host "       $($_.Trim())" }
if ($dry -notmatch "pass: \d+ candidate") {
    Fail "the dry run did not complete a pass - fix that before scheduling it.`n$dry"
}
Ok "dry run completed a pass"

if ($WhatIf) {
    Write-Host ""
    Write-Host "-WhatIf: everything checks out, nothing was installed." -ForegroundColor Yellow
    exit 0
}

# ---- 4. register the task ---------------------------------------------------
$existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existing) {
    Note "replacing the existing '$TaskName' task"
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

$action = New-ScheduledTaskAction -Execute $pythonw `
    -Argument "-I `"$script`" --send --every $Every --alert-after $AlertAfter" `
    -WorkingDirectory $here

# At logon, and again every 10 minutes. The repeating trigger is the recovery
# path: the writer lock means a second copy exits harmlessly within a second, so
# a trigger that fires while the watcher is healthy costs nothing - and if the
# watcher has died, the next tick brings it straight back. That is a far more
# reliable restart than RestartCount, which only reacts to a non-zero exit.
$tLogon  = New-ScheduledTaskTrigger -AtLogOn
$tRepeat = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) `
    -RepetitionInterval (New-TimeSpan -Minutes 10)

$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -StartWhenAvailable -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Seconds 0) `
    -RestartInterval (New-TimeSpan -Minutes 1) -RestartCount 3

Register-ScheduledTask -TaskName $TaskName -Action $action `
    -Trigger @($tLogon, $tRepeat) -Settings $settings `
    -Description "Rewrites paid Celeste V10 bundle orders into their cheapest supplier basket so AutoDS buys packs. See basket-optimiser-20261117/SWITCHOVER-STATE.md." | Out-Null
Ok "task '$TaskName' registered"

Start-ScheduledTask -TaskName $TaskName
Start-Sleep -Seconds 12
$info = Get-ScheduledTaskInfo -TaskName $TaskName
$state = (Get-ScheduledTask -TaskName $TaskName).State
Ok "state: $state   last result: $($info.LastTaskResult)"

$log = Join-Path $here "watch-orders.log"
if (Test-Path $log) {
    Write-Host ""
    Write-Host "Tail of watch-orders.log:" -ForegroundColor Cyan
    Get-Content $log -Tail 5 | ForEach-Object { Write-Host "       $_" }
}

Write-Host ""
Write-Host "The watcher is now running and will restart at logon." -ForegroundColor Green
Write-Host "It edits orders. It does NOT buy anything - Auto Order in AutoDS is still yours to turn on."
Write-Host ""
Write-Host "  check    Get-ScheduledTaskInfo -TaskName $TaskName"
Write-Host "  log      Get-Content '$log' -Tail 20 -Wait"
Write-Host "  stop     powershell -File install_watcher.ps1 -Uninstall"
Write-Host ""
