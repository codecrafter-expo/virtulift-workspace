# win_ocr.ps1 - read text with Windows' built-in OCR (Windows.Media.Ocr), an engine unrelated to RapidOCR.
# Each input line is an image path; each output line is JSON {"p": path, "lines": ["...", ...]}.
#   powershell -NoProfile -ExecutionPolicy Bypass -File win_ocr.ps1 -List paths.txt -Out out.jsonl
param([string]$List, [string]$Out)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
[void][Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType = WindowsRuntime]
[void][Windows.Storage.StorageFile, Windows.Foundation, ContentType = WindowsRuntime]
[void][Windows.Storage.Streams.IRandomAccessStream, Windows.Foundation, ContentType = WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
  $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Wait-Op($op, $type) { $t = $asTask.MakeGenericMethod($type).Invoke($null, @($op)); [void]$t.Wait(); $t.Result }
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$w = New-Object System.IO.StreamWriter($Out, $false, (New-Object System.Text.UTF8Encoding($false)))
try {
  foreach ($p in [System.IO.File]::ReadLines($List)) {
    $lines = @()
    try {
      $f = Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($p)) ([Windows.Storage.StorageFile])
      $s = Wait-Op ($f.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
      $d = Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
      $b = Wait-Op ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
      $r = Wait-Op ($engine.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult])
      $lines = @($r.Lines | ForEach-Object { $_.Text })
      $b.Dispose(); $s.Dispose()
      $w.WriteLine((ConvertTo-Json -Compress @{ p = $p; lines = $lines }))
    } catch { $w.WriteLine((ConvertTo-Json -Compress @{ p = $p; err = "$_" })) }
  }
} finally { $w.Close() }
