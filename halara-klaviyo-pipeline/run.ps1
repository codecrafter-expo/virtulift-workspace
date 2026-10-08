<#
  Halara x Klaviyo pipeline — one-file Windows runner (no WSL, no Make needed).
  Sets up a venv, installs deps, loads .env, then renders + QA + (optionally) pushes
  templates and creates flows in Klaviyo.

  USAGE (from this folder, in PowerShell):
    powershell -ExecutionPolicy Bypass -File .\run.ps1                 # build all 9 flows (push if KLAVIYO key present)
    powershell -ExecutionPolicy Bypass -File .\run.ps1 -Flow abandoned_cart
    powershell -ExecutionPolicy Bypass -File .\run.ps1 -CreateFlows    # also create flows in Klaviyo (DRAFT)
    powershell -ExecutionPolicy Bypass -File .\run.ps1 -Flow abandoned_cart -CreateFlows -SetLive   # go live (intentional)

  Prereq: Python 3.10+  (winget install Python.Python.3.12   if you don't have it)
#>

param(
  [string]$Flow = "all",
  [switch]$CreateFlows,
  [switch]$SetLive,
  [switch]$NoPush
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$Flows = @("abandoned_cart","browse_abandon","welcome","post_purchase",
           "product_review","back_in_stock","winback","birthday","vip")

function Find-Python {
  foreach ($c in @("py -3","python","python3")) {
    try { $v = & ([scriptblock]::Create("$c --version")) 2>$null; if ($LASTEXITCODE -eq 0) { return $c } } catch {}
  }
  Write-Host "Python not found. Install it with:  winget install Python.Python.3.12" -ForegroundColor Red
  exit 1
}

# 1) venv
$py = Find-Python
if (-not (Test-Path ".venv")) {
  Write-Host "[setup] creating virtual environment..." -ForegroundColor Cyan
  & ([scriptblock]::Create("$py -m venv .venv"))
}
$venvPy = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

# 2) deps (runtime only; CLI does not need playwright)
Write-Host "[setup] installing dependencies..." -ForegroundColor Cyan
& $venvPy -m pip install --quiet --upgrade pip
& $venvPy -m pip install --quiet jinja2 pyyaml requests anthropic typer

# 3) .env -> session environment
if (-not (Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
  Write-Host "[setup] created .env from template — edit it to add your keys, then re-run." -ForegroundColor Yellow
}
Get-Content ".env" | ForEach-Object {
  if ($_ -match "^\s*([^#=]+)\s*=\s*(.*)\s*$") {
    $name = $matches[1].Trim(); $val = $matches[2].Trim()
    [System.Environment]::SetEnvironmentVariable($name, $val, "Process")
  }
}
$hasKlaviyo = [bool]$env:KLAVIYO_API_KEY -and $env:KLAVIYO_API_KEY -notmatch "pk_xxx"
if ($hasKlaviyo) { Write-Host "[env] Klaviyo key detected — templates will be pushed." -ForegroundColor Green }
else { Write-Host "[env] no Klaviyo key — running offline (render + QA only)." -ForegroundColor Yellow }

# 4) regenerate flow definitions from YAML
Write-Host "[defs] regenerating flow definitions..." -ForegroundColor Cyan
& $venvPy -m pipeline.build_definitions

# 5) build
$targets = if ($Flow -eq "all") { $Flows } else { @($Flow) }
$pushArg = if ($NoPush) { "--no-push" } else { "--push" }

foreach ($f in $targets) {
  Write-Host "`n=== $f ===" -ForegroundColor Cyan
  $args = @("-m","pipeline.cli","build","--flow",$f,$pushArg)
  if ($CreateFlows) { $args += "--create-flow" }
  if ($SetLive)     { $args += "--set-live" }
  & $venvPy @args
  if ($LASTEXITCODE -ne 0) { Write-Host "[FAIL] $f" -ForegroundColor Red; exit 1 }
}

Write-Host "`n[done] build complete. Rendered HTML is in .\build\" -ForegroundColor Green
if (-not $SetLive) { Write-Host "[note] flows created in DRAFT only (nothing sends). Use -SetLive when ready." -ForegroundColor Yellow }
