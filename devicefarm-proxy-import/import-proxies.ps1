<#
Saves a list of proxies to DeviceFarm without anyone typing the logins.
Run by the account owner. Logins are read from a local file and sent only to
DeviceFarm; they are never printed, logged or copied.
See README.md for the list formats.
#>
param(
    [string]$ListPath,
    [int]$Count = 0,
    [ValidateSet('socks5', 'http', 'https')][string]$Type = 'socks5',
    [string]$LabelPrefix = 'Phone',
    [switch]$DryRun,
    [switch]$ResetKey,
    [string]$BaseUrl = 'https://devicefarm.io/api/v1',
    [string]$KeyFile = (Join-Path $HOME '.devicefarm\apikey.dpapi')
)
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

# Never send logins over an unencrypted connection (localhost is for the tests).
if ($BaseUrl -notmatch '^https://' -and $BaseUrl -notmatch '^http://127\.0\.0\.1:\d+(/|$)') {
    throw 'BaseUrl must use https.'
}

function New-ProxyEntry($ProxyType, $HostName, $Port, $User, $Pass) {
    if ([int]$Port -lt 1 -or [int]$Port -gt 65535) { return $null }
    [pscustomobject]@{ type = $ProxyType; host = $HostName; port = [int]$Port; username = $User; password = $Pass }
}

function ConvertTo-ProxyEntry([string]$Line, [string]$DefaultType) {
    $t = $DefaultType
    $s = $Line.Trim()
    $isUrl = $false
    if ($s -match '^(socks5h?|https?)://(.+)$') {
        $t = $Matches[1].ToLower() -replace '^socks5h$', 'socks5'
        $s = $Matches[2].TrimEnd('/')
        $isUrl = $true
    }
    $hostRe = '[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?'
    # user:pass@host:port
    if ($s -match "^([^:]+):(.+)@($hostRe):(\d{1,5})$") {
        $u = $Matches[1]; $p = $Matches[2]; $h = $Matches[3]; $n = $Matches[4]
        if ($isUrl) { $u = [Uri]::UnescapeDataString($u); $p = [Uri]::UnescapeDataString($p) }
        return New-ProxyEntry $t $h $n $u $p
    }
    # host:port:user:pass
    if ($s -match "^($hostRe\.[A-Za-z0-9-]+):(\d{1,5}):([^:]+):(.+)$") {
        return New-ProxyEntry $t $Matches[1] $Matches[2] $Matches[3] $Matches[4]
    }
    # user:pass:host:port
    if ($s -match "^([^:]+):(.+):($hostRe\.[A-Za-z0-9-]+):(\d{1,5})$") {
        return New-ProxyEntry $t $Matches[3] $Matches[4] $Matches[1] $Matches[2]
    }
    return $null
}

function Test-ApiKeyText([string]$Text) { $Text -match '^[\x21-\x7E]{12,}$' }

# A window, not a console prompt: Ctrl+V works in it, the key is visible while you
# check it, and nothing stays behind in the terminal history.
function Read-ApiKeyFromWindow {
    Add-Type -AssemblyName System.Windows.Forms, System.Drawing
    $form = New-Object Windows.Forms.Form -Property @{
        Text = 'DeviceFarm API key'; ClientSize = New-Object Drawing.Size(640, 130)
        StartPosition = 'CenterScreen'; FormBorderStyle = 'FixedDialog'
        MaximizeBox = $false; MinimizeBox = $false; TopMost = $true
    }
    $label = New-Object Windows.Forms.Label -Property @{
        Text = 'Paste your DeviceFarm API key, check it, then click Save.'
        Location = New-Object Drawing.Point(12, 14); AutoSize = $true
    }
    $box = New-Object Windows.Forms.TextBox -Property @{
        Name = 'KeyBox'; Location = New-Object Drawing.Point(12, 40); Width = 616
        Font = New-Object Drawing.Font('Consolas', 11)
    }
    $info = New-Object Windows.Forms.Label -Property @{
        Text = '0 characters'; Location = New-Object Drawing.Point(12, 76); AutoSize = $true
    }
    $save = New-Object Windows.Forms.Button -Property @{
        Name = 'SaveButton'; Text = 'Save'; Enabled = $false; DialogResult = 'OK'
        Location = New-Object Drawing.Point(528, 88); Size = New-Object Drawing.Size(100, 30)
    }
    $box.Add_TextChanged({
        $t = $box.Text.Trim()
        $save.Enabled = Test-ApiKeyText $t
        $info.Text = "$($t.Length) characters"
    })
    $form.Controls.AddRange(@($label, $box, $info, $save))
    $form.AcceptButton = $save
    $form.Add_Shown({ $form.Activate(); $box.Focus() | Out-Null })
    try {
        if ($form.ShowDialog() -ne 'OK') { Write-Host 'No API key was entered. Nothing was saved.'; exit 1 }
        $box.Text.Trim()
    } finally { $form.Dispose() }
}

function Get-ApiKey {
    if ((Test-Path $KeyFile) -and -not $ResetKey) {
        try {
            $secure = (Get-Content $KeyFile -Raw).Trim() | ConvertTo-SecureString
            $stored = (New-Object Net.NetworkCredential('', $secure)).Password
            if (Test-ApiKeyText $stored) { return $stored }
        } catch { }
        Write-Host 'The stored API key is not usable, so please enter it again.' -ForegroundColor Yellow
    }
    Read-ApiKeyFromWindow
}

function Save-ApiKey([string]$Key) {
    New-Item -ItemType Directory -Force (Split-Path $KeyFile) | Out-Null
    # Windows encrypts this for the current user on this computer only.
    ConvertTo-SecureString $Key -AsPlainText -Force | ConvertFrom-SecureString | Out-File $KeyFile -Encoding ascii
}

function Get-ErrorText($ErrorRecord, $Entry) {
    $text = "$($ErrorRecord.ErrorDetails.Message)"
    if (-not $text -and $ErrorRecord.Exception.Response) {
        # Windows PowerShell does not always hand over the body, so read it directly.
        try {
            $stream = $ErrorRecord.Exception.Response.GetResponseStream()
            if ($stream.CanSeek) { $stream.Position = 0 }
            $text = (New-Object IO.StreamReader($stream)).ReadToEnd()
        } catch { }
    }
    try {
        $parsed = ($text | ConvertFrom-Json).error
        if ($parsed.message) { $text = "$($parsed.code): $($parsed.message)" }
    } catch { }
    if (-not $text) { $text = $ErrorRecord.Exception.Message }
    foreach ($secret in @($Entry.password, $Entry.username)) {
        if ($secret) { $text = $text.Replace($secret, '***') }
    }
    $text
}

if (-not $ListPath) {
    Add-Type -AssemblyName System.Windows.Forms
    $dialog = New-Object Windows.Forms.OpenFileDialog
    $dialog.Title = 'Choose your proxy list'
    $dialog.Filter = 'Text or CSV (*.txt;*.csv)|*.txt;*.csv|All files (*.*)|*.*'
    if ($dialog.ShowDialog() -ne 'OK') { Write-Host 'No file chosen. Nothing was saved.'; exit 1 }
    $ListPath = $dialog.FileName
}

$entries = @()
$bad = 0
$lineNo = 0
foreach ($line in Get-Content -LiteralPath $ListPath) {
    $lineNo++
    if (-not $line.Trim() -or $line.Trim().StartsWith('#')) { continue }
    $entry = ConvertTo-ProxyEntry $line $Type
    if ($entry) { $entries += $entry }
    else { $bad++; Write-Host "Line $lineNo is not in a format I recognise." -ForegroundColor Yellow }
}
if ($bad -gt 0) { Write-Host 'Nothing was saved. Fix those lines and run it again.'; exit 1 }
if ($entries.Count -eq 0) { Write-Host 'The list is empty. Nothing was saved.'; exit 1 }

# One login, many ports: "-Count 10" turns a single line into 10 consecutive ports.
if ($Count -gt 0) {
    if ($entries.Count -eq 1) {
        $first = $entries[0]
        if ($first.port + $Count - 1 -gt 65535) { throw 'That many ports would go past 65535.' }
        $entries = @(0..($Count - 1) | ForEach-Object {
            New-ProxyEntry $first.type $first.host ($first.port + $_) $first.username $first.password
        })
    } else {
        $entries = @($entries | Select-Object -First $Count)
    }
}

Write-Host "`n$($entries.Count) proxies found:"
foreach ($e in $entries) { Write-Host "  $($e.type)  $($e.host):$($e.port)" }
if ($DryRun) { Write-Host "`nDry run: nothing was sent."; exit 0 }

$apiKey = Get-ApiKey
$headers = @{ Authorization = "Bearer $apiKey" }
try {
    $saved = @()
    do {
        $page = Invoke-RestMethod "$BaseUrl/proxies?limit=200&offset=$($saved.Count)" -Headers $headers
        $saved += @($page.data)
    } while (@($page.data).Count -eq 200)
} catch {
    $status = if ($_.Exception.Response) { [int]$_.Exception.Response.StatusCode } else { 0 }
    if ($status -eq 401) {
        if (Test-Path $KeyFile) { Remove-Item -LiteralPath $KeyFile }
        Write-Host 'DeviceFarm did not accept that API key. Nothing was saved.' -ForegroundColor Red
        Write-Host 'Run this again and it will ask for the key again.'
    } else {
        $text = (Get-ErrorText $_ $null).Replace($apiKey, '***')
        Write-Host "Could not read your saved proxies: $text" -ForegroundColor Red
        Write-Host 'Nothing was saved.'
    }
    exit 1
}
Save-ApiKey $apiKey   # only once DeviceFarm has accepted it

# Providers that put the session in the username reuse one host:port, so count
# matches instead of treating every repeat of an address as a duplicate.
$existing = @{}
foreach ($p in $saved) { $existing["$($p.host):$($p.port)"] += 1 }

$ok = 0; $skipped = 0; $failed = 0; $i = 0
Write-Host ''
foreach ($e in $entries) {
    $i++
    $address = "$($e.host):$($e.port)"
    if ($existing[$address] -gt 0) {
        $existing[$address] -= 1; $skipped++
        Write-Host "  already saved  $address"
        continue
    }
    $body = @{
        label = ('{0} {1:00} - {2}' -f $LabelPrefix, $i, $address); type = $e.type
        host = $e.host; port = $e.port; username = $e.username; password = $e.password
    } | ConvertTo-Json
    try {
        $r = Invoke-RestMethod "$BaseUrl/proxies" -Method Post -Headers $headers `
            -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body))
        $ok++
        $place = if ($r.data.country_code) { "$($r.data.city), $($r.data.country_code)" } else { 'location check failed' }
        Write-Host "  saved          $address  ($place)" -ForegroundColor Green
    } catch {
        $failed++
        Write-Host "  FAILED         $address  $(Get-ErrorText $_ $e)" -ForegroundColor Red
    }
    if ($BaseUrl -match '^https') { Start-Sleep -Milliseconds 2200 }   # limit: 30 saves a minute
}
Write-Host "`nSaved $ok, already there $skipped, failed $failed."
if ($failed -gt 0 -and $ok -eq 0) {
    Write-Host 'Every new proxy was refused. If the proxy password was changed, download a fresh list and use that file.' -ForegroundColor Yellow
}
if ($failed -gt 0) { Write-Host 'Running it again only retries the ones that are missing.'; exit 1 }
