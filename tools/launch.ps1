# Desktop launcher for Kingdom of the Never Ending Toll:
# starts the game server (and the Tailscale Funnel) if they are not running, then opens the game in an app window.
$root = Split-Path $PSScriptRoot -Parent
$url = 'https://plantstism.tail453247.ts.net:8443/'
$running = Get-NetTCPConnection -LocalPort 8790 -State Listen -ErrorAction SilentlyContinue
if (-not $running) {
  Start-Process -FilePath node -ArgumentList 'server\server.js' -WorkingDirectory $root -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $root 'server\server.log') -RedirectStandardError (Join-Path $root 'server\server.err.log')
  & tailscale funnel --bg --https=8443 http://127.0.0.1:8790 | Out-Null
  Start-Sleep -Milliseconds 800
}
$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
$chrome = "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
if (Test-Path $chrome) { Start-Process $chrome "--app=$url" }
elseif (Test-Path $edge) { Start-Process $edge "--app=$url" }
else { Start-Process $url }
