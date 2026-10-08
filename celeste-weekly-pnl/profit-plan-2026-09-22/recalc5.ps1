param([string]$Path, [string]$OutPath)
Get-Process EXCEL -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 1
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false
try {
  $wb = $null
  try { $wb = $xl.Workbooks.Open($Path); "plain open OK" } catch { "plain open failed: " + $_.Exception.Message; $wb = $xl.Workbooks.Open($Path, 0, $false, 5, "", "", $true, 2, "", $false, $false, 0, $false, $true, 1); "repair open OK" }
  $xl.CalculateFull(); $n=0; $errs=@()
  foreach ($ws in $wb.Worksheets) { foreach ($c in $ws.UsedRange.Cells) { if ($c.HasFormula) { $n++; if (([string]$c.Text) -match '^#(NAME|VALUE|REF|DIV|N/A|NUM|NULL)') { $errs += ($ws.Name + '!' + $c.Address($false,$false) + ' ' + $c.Formula) } } } }
  "FORMULAS=$n ERRORS=$($errs.Count)"; $errs | Select-Object -First 25
  try { $wb.SaveAs($OutPath, 51); "SAVEAS OK" } catch { "SaveAs failed: " + $_.Exception.Message; try { $wb.Save(); "SAVE OK" } catch { "Save failed: " + $_.Exception.Message } }
  $wb.Close($false)
} finally { $xl.Quit(); [System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl) | Out-Null; Start-Sleep 1; Get-Process EXCEL -ErrorAction SilentlyContinue | Stop-Process -Force }
