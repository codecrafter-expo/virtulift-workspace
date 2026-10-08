<#
  build_queue.ps1 — polite batch builder.

  Waits for whatever python build is already running to finish, THEN builds
  every remaining episode (flashcard families + the new story/song pack) via
  build_library.py, which is resumable and delivers straight to the loop
  stream's source folder.

  Why wait: the stream encoder is live on this same machine. Two Playwright
  renders plus ffmpeg is a recipe for dropped frames on the broadcast.

      powershell -File build_queue.ps1
#>

$ErrorActionPreference = 'Continue'
$kids = 'C:\Users\keita\OneDrive\Desktop\FacelessYT\projects\kids'

Write-Host "[queue] waiting for the current build to finish..."
while ($true) {
    # Our own driver is python running build_library/build.py — ffmpeg (the
    # stream) does not count and must keep running.
    $py = Get-Process python -ErrorAction SilentlyContinue
    if (-not $py) { break }
    Start-Sleep -Seconds 60
}

Write-Host "[queue] clear. building the full library (flashcards + stories + songs)."
Set-Location $kids
$env:FACELESS_THEME = 'theme_kids.json'
python build_library.py --confirm

Write-Host "[queue] done. To fold new episodes into the live loop:"
Write-Host "        powershell -File C:\Users\keita\OneDrive\Desktop\yt-loop-live\4_refresh.ps1"
