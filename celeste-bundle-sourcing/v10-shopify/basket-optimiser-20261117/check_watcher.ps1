# Is the V10 order-rewrite watcher alive?
#
#   powershell -ExecutionPolicy Bypass -File check_watcher.ps1
#
# Worth running because the failure is silent. 8057659490355 is unmapped in
# AutoDS, so an order nothing rewrites buys NOTHING - it does not fall back to
# four singles. A dead watcher looks exactly like a quiet day.
#
# The heartbeat is watch-orders.log's modified time. Every pass writes a "pass:"
# line whether or not it found anything, so at a 20s interval a log older than a
# couple of minutes means the watcher is not running. No extra heartbeat file is
# needed - and using the log means the check cannot disagree with the evidence.

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$log  = Join-Path $here "watch-orders.log"
$alert = Join-Path $here "ALERT-UNREWRITTEN.txt"

Write-Host ""
Write-Host "Celeste V10 order-rewrite watcher" -ForegroundColor Cyan
Write-Host "---------------------------------"

# --- process -----------------------------------------------------------------
$procs = @(Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' OR Name='python.exe'" |
           Where-Object { $_.CommandLine -like "*watch_orders.py*" })
if ($procs.Count -eq 0) {
    Write-Host "  process    NOT RUNNING" -ForegroundColor Red
} elseif ($procs.Count -eq 1) {
    Write-Host "  process    running, pid $($procs[0].ProcessId), up since $($procs[0].CreationDate)" -ForegroundColor Green
} else {
    Write-Host "  process    $($procs.Count) copies - only one holds the writer lock, the others exit" -ForegroundColor Yellow
    $procs | ForEach-Object { Write-Host "               pid $($_.ProcessId)" }
}

# --- am I even looking at the right copy? ------------------------------------
# This script reads $here\watch-orders.log. Run it from a SECOND checkout - a
# git worktree, an old copy - and it reads that copy's long-dead log and reports
# STALE while the real watcher is perfectly healthy. That is the checker
# disagreeing with the evidence, which is the one thing it exists not to do. So
# take the directory from the live process's own command line and follow it.
if ($procs.Count -ge 1 -and $procs[0].CommandLine -match '"([^"]*)\\watch_orders\.py"') {
    $liveDir = $matches[1]
    if ($liveDir -and ($liveDir.TrimEnd('\') -ne $here.TrimEnd('\'))) {
        Write-Host "  note       the live watcher runs from a different copy:" -ForegroundColor Yellow
        Write-Host "             $liveDir" -ForegroundColor Yellow
        Write-Host "             reporting on that one, not on this directory" -ForegroundColor Yellow
        $here  = $liveDir
        $log   = Join-Path $here "watch-orders.log"
        $alert = Join-Path $here "ALERT-UNREWRITTEN.txt"
    }
}

# --- heartbeat ---------------------------------------------------------------
if (Test-Path $log) {
    $age = (Get-Date) - (Get-Item $log).LastWriteTime
    $secs = [int]$age.TotalSeconds
    if ($secs -le 120) {
        Write-Host "  heartbeat  fresh - log written ${secs}s ago" -ForegroundColor Green
    } else {
        Write-Host "  heartbeat  STALE - log last written ${secs}s ago ($([int]$age.TotalMinutes) min)" -ForegroundColor Red
        Write-Host "             a running watcher writes a line every 20s" -ForegroundColor Red
    }
} else {
    Write-Host "  heartbeat  no log at all - it has never run here" -ForegroundColor Red
}

# --- is it armed? ------------------------------------------------------------
if (Test-Path $log) {
    # "ARMED - this pass", not "ARMED": the latter also matches a second copy's
    # "ANOTHER ARMED WATCHER IS ALREADY RUNNING", which would report a refused
    # duplicate as proof the live watcher is armed - the opposite of the truth.
    $armed = Select-String -Path $log -Pattern "ARMED - this pass" -CaseSensitive -ErrorAction SilentlyContinue |
             Select-Object -Last 1
    if ($armed) { Write-Host "  armed      $($armed.Line.Trim())" -ForegroundColor Green }
    else        { Write-Host "  armed      no ARMED line - it may be a DRY RUN, editing nothing" -ForegroundColor Yellow }

    $dupes = @(Select-String -Path $log -Pattern "ANOTHER ARMED WATCHER" -CaseSensitive -ErrorAction SilentlyContinue)
    if ($dupes.Count -gt 0) {
        Write-Host "  duplicates $($dupes.Count) second-copy launch(es) refused by the writer lock - working as intended"
    }
}

# --- the thing that restarts it ----------------------------------------------
# Worth its own line: once the task owns startup, a deleted or disabled task is
# invisible from the process list. The watcher would look perfectly healthy
# right up until the moment it died and nothing brought it back.
$task = Get-ScheduledTask -TaskName "CelesteV10OrderRewrite" -ErrorAction SilentlyContinue
if ($task) {
    $ti = Get-ScheduledTaskInfo -TaskName "CelesteV10OrderRewrite" -ErrorAction SilentlyContinue
    if ($task.State -eq "Disabled") {
        Write-Host "  task       DISABLED - it will not restart a watcher that dies" -ForegroundColor Red
    } else {
        Write-Host "  task       $($task.State), next check $($ti.NextRunTime)" -ForegroundColor Green
    }
} else {
    Write-Host "  task       NOT REGISTERED - nothing restarts a watcher that dies" -ForegroundColor Yellow
    Write-Host "             re-add it with install_watcher.ps1 (approve the prompt)" -ForegroundColor Yellow
}

# --- overdue orders ----------------------------------------------------------
if (Test-Path $alert) {
    Write-Host ""
    Write-Host "  ALERT IS RAISED - orders are paid and not rewritten:" -ForegroundColor Red
    Get-Content $alert | Select-Object -First 12 | ForEach-Object { Write-Host "    $_" -ForegroundColor Red }
} else {
    Write-Host "  alerts     none raised"
}

# --- recent work -------------------------------------------------------------
Write-Host ""
Write-Host "  recent rewrites / refusals:" -ForegroundColor Cyan
if (Test-Path $log) {
    # -CaseSensitive matters: without it "0 refused" on every routine pass line
    # matches REFUSED, and this section fills with idle passes instead of the
    # real events. It did exactly that the first time it ran.
    $done = Select-String -Path $log -Pattern "REWRITTEN|REFUSED:" -CaseSensitive -ErrorAction SilentlyContinue |
            Select-Object -Last 8
    if ($done) { $done | ForEach-Object { Write-Host "    $($_.Line.Trim())" } }
    else       { Write-Host "    none yet - no V10 bundle order has arrived since this log started" }
}

Write-Host ""
Write-Host "  follow the log:  Get-Content '$log' -Tail 20 -Wait"
Write-Host ""
