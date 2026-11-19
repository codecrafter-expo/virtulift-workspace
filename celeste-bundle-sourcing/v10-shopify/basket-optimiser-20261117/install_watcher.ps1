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
    [switch]$NoElevate,   # internal: set on the elevated relaunch so it cannot loop
    [int]$Every = 20,
    [int]$AlertAfter = 6,
    [string]$TaskName = "CelesteV10OrderRewrite"
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

# Am I running as administrator? This is the one fact the installer used to leave
# unsaid, and its absence cost a confused re-run: the output read "Access is
# denied" identically whether or not the window was elevated, so the transcript
# could not tell you which one you had. Now it says.
$isAdmin = (New-Object Security.Principal.WindowsPrincipal(
              [Security.Principal.WindowsIdentity]::GetCurrent())
           ).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

# An elevated relaunch opens its own window, which closes the moment it finishes
# and takes its output with it. Record it so the parent can show you what it did.
$elevLog = Join-Path $here "install-elevated.log"
if ($NoElevate) { try { Start-Transcript -Path $elevLog -Force | Out-Null } catch {} }

function Fail($msg) { Write-Host ""; Write-Host "REFUSED: $msg" -ForegroundColor Red; exit 1 }
function Ok($msg)   { Write-Host "  [ok]   $msg" -ForegroundColor Green }
function Note($msg) { Write-Host "  [note] $msg" -ForegroundColor Yellow }

if ($Uninstall) {
    $did = @()
    $t = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if ($t) {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
        $did += "scheduled task"
    }
    $lnk = Join-Path ([Environment]::GetFolderPath('Startup')) "Celeste V10 Order Rewrite.lnk"
    if (Test-Path $lnk) { Remove-Item $lnk -Force; $did += "startup shortcut" }
    # Stop the live process too, or "uninstalled" would be a lie until reboot.
    $procs = @(Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' OR Name='python.exe'" |
               Where-Object { $_.CommandLine -like "*watch_orders.py*" })
    foreach ($p in $procs) { Stop-Process -Id $p.ProcessId -Force; $did += "pid $($p.ProcessId)" }
    if ($did.Count -eq 0) { Write-Host "Nothing was installed or running."; exit 0 }
    Write-Host "Removed: $($did -join ', ')." -ForegroundColor Yellow
    Write-Host "NOTHING is watching orders now. A paid V10 bundle order will not be" -ForegroundColor Yellow
    Write-Host "rewritten, and because 8057659490355 is unmapped it will buy nothing." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "Installing the V10 order-rewrite watcher" -ForegroundColor Cyan
Write-Host "----------------------------------------"

if ($isAdmin) { Ok "elevated - Task Scheduler will accept a registration" }
else { Note "NOT elevated - Task Scheduler refuses EVERY principal from a normal session" }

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

# Registering a scheduled task needs elevation on this machine. That is measured,
# not assumed: from a normal session Register-ScheduledTask returns "Access is
# denied" for DOMAIN\user, for the raw SID, and with no -Principal at all, while
# three other Celeste tasks sit registered here quite happily - so what is
# missing is elevation, not some correct principal shape.
#
# So: if this session is not elevated, ask Windows for it and register from a
# child that is. If that is declined or fails, fall back to a Startup-folder
# shortcut, which needs no elevation and still brings the watcher back at every
# logon. The difference is worth being plain about: the scheduled task also
# RESTARTS a watcher that has died mid-session; the shortcut only starts one at
# logon.
$scheduled = $false
try {
    if (-not $isAdmin -and -not $NoElevate) {
        Note "asking Windows for elevation - approve the UAC prompt"
        Note "(-NoElevate skips this and installs the Startup shortcut instead)"
        if (Test-Path $elevLog) { Remove-Item $elevLog -Force }
        $childArgs = @("-NoProfile","-ExecutionPolicy","Bypass","-File","`"$PSCommandPath`"",
                       "-NoElevate","-Every","$Every","-AlertAfter","$AlertAfter",
                       "-TaskName","`"$TaskName`"")
        if ($Force) { $childArgs += "-Force" }
        Start-Process -FilePath "powershell.exe" -ArgumentList $childArgs `
            -Verb RunAs -Wait -ErrorAction Stop | Out-Null

        if (-not (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue)) {
            if (Test-Path $elevLog) {
                Note "the elevated run did not register the task. Its log ended:"
                Get-Content $elevLog -Tail 15 | ForEach-Object { Write-Host "         $_" }
            }
            throw "the elevated run finished without registering '$TaskName'"
        }
        $scheduled = $true
        Ok "scheduled task '$TaskName' registered by the elevated run"
    }
    else {
        $principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" `
            -LogonType Interactive -RunLevel Limited
        Register-ScheduledTask -TaskName $TaskName -Action $action `
            -Trigger @($tLogon, $tRepeat) -Settings $settings -Principal $principal `
            -Description "Rewrites paid Celeste V10 bundle orders into their cheapest supplier basket so AutoDS buys packs. See basket-optimiser-20261117/AUTOMATION-STATE.md." `
            -ErrorAction Stop | Out-Null
        $scheduled = $true
        Ok "scheduled task '$TaskName' registered (starts at logon, self-heals every 10 min)"
    }

    # Two launch paths at logon would both be handled harmlessly by the writer
    # lock, but one is easier to reason about - and the task is the better one,
    # because it also restarts a watcher that died.
    $lnkPath = Join-Path ([Environment]::GetFolderPath('Startup')) "Celeste V10 Order Rewrite.lnk"
    if (Test-Path $lnkPath) {
        Remove-Item $lnkPath -Force
        Note "removed the Startup shortcut - the task owns startup now"
    }

    Start-ScheduledTask -TaskName $TaskName
    Start-Sleep -Seconds 12
    $info = Get-ScheduledTaskInfo -TaskName $TaskName
    Ok "state: $((Get-ScheduledTask -TaskName $TaskName).State)   last result: $($info.LastTaskResult)"
    $live = @(Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' OR Name='python.exe'" |
              Where-Object { $_.CommandLine -like "*watch_orders.py*" })
    if ($live.Count -gt 0) {
        Ok "watcher running, pid $($live[0].ProcessId)"
        Note "while that pid holds the writer lock the task's own copy exits at once -"
        Note "that is the design, not a failure"
    } else {
        Fail "the task ran but no watcher is alive - read watch-orders.log"
    }
} catch {
    $reason = $_.Exception.Message.Trim()
    Note "Task Scheduler refused: $reason"
    Note "falling back to a Startup-folder shortcut (no elevation needed)"

    $startup = [Environment]::GetFolderPath('Startup')
    $lnkPath = Join-Path $startup "Celeste V10 Order Rewrite.lnk"
    $w = New-Object -ComObject WScript.Shell
    $lnk = $w.CreateShortcut($lnkPath)
    $lnk.TargetPath = $pythonw
    $lnk.Arguments = "-I `"$script`" --send --every $Every --alert-after $AlertAfter"
    $lnk.WorkingDirectory = $here
    $lnk.Description = "Rewrites paid Celeste V10 bundle orders into their cheapest supplier basket. See AUTOMATION-STATE.md."
    $lnk.Save()
    Ok "startup shortcut: $lnkPath"

    # Start it now rather than waiting for the next sign-in. A duplicate launch
    # is harmless: the writer lock makes the second copy log and exit.
    $already = @(Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' OR Name='python.exe'" |
                 Where-Object { $_.CommandLine -like "*watch_orders.py*" })
    if ($already.Count -gt 0) {
        Note "already running (pid $($already[0].ProcessId)) - not starting a second copy"
    } else {
        Start-Process -FilePath $pythonw `
            -ArgumentList "-I","`"$script`"","--send","--every","$Every","--alert-after","$AlertAfter" `
            -WorkingDirectory $here -WindowStyle Hidden
        Start-Sleep -Seconds 25
        $now = @(Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" |
                 Where-Object { $_.CommandLine -like "*watch_orders.py*" })
        if ($now.Count -eq 0) { Fail "it started and then exited - read watch-orders.log" }
        Ok "running now, pid $($now[0].ProcessId)"
    }

    Write-Host ""
    if ($reason -match "cancel") {
        Note "The elevation prompt was dismissed, so the watcher has only the"
        Note "logon shortcut: it comes back when you sign in, but nothing"
        Note "restarts it if it dies mid-session."
        Write-Host ""
        Note "To add that, run this again and approve the prompt:"
    } else {
        Note "To get automatic RESTART of a watcher that dies mid-session, run"
        Note "this again (it asks Windows for elevation itself):"
    }
    Write-Host ""
    Write-Host "    powershell -ExecutionPolicy Bypass -File `"$($MyInvocation.MyCommand.Path)`"" -ForegroundColor White
    Write-Host ""
    Note "If no prompt appears, start PowerShell with Run as administrator and"
    Note "run that same line there."
    Note "Either way, check it with:  powershell -File check_watcher.ps1"
}

$log = Join-Path $here "watch-orders.log"
if (Test-Path $log) {
    Write-Host ""
    Write-Host "Tail of watch-orders.log:" -ForegroundColor Cyan
    Get-Content $log -Tail 5 | ForEach-Object { Write-Host "       $_" }
}

Write-Host ""
if ($scheduled) {
    Write-Host "The watcher is running, restarts at logon, and self-heals every 10 minutes." -ForegroundColor Green
} else {
    Write-Host "The watcher is running and will start again at every logon." -ForegroundColor Green
    Write-Host "It will NOT restart by itself if it dies mid-session - check_watcher.ps1 tells you." -ForegroundColor Yellow
}
Write-Host "It edits orders. It does NOT buy anything - Auto Order in AutoDS is still yours to turn on."
Write-Host ""
Write-Host "  check    powershell -ExecutionPolicy Bypass -File check_watcher.ps1"
Write-Host "  log      Get-Content '$log' -Tail 20 -Wait"
Write-Host "  stop     powershell -ExecutionPolicy Bypass -File install_watcher.ps1 -Uninstall"
Write-Host ""
