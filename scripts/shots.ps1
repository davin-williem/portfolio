# Capture 1280x800 screenshots for the portfolio cards with headless Edge.
# Start each site first (npm run dev, or point at the live Vercel URLs), then:
#   powershell -File scripts\shots.ps1 -Clinic http://localhost:4323 -DocChat http://localhost:4324 -Cafe <url> -Saas <url>
param(
  [string]$Clinic,
  [string]$DocChat,
  [string]$Cafe,
  [string]$Saas
)

$edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") |
  Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $edge) { throw "Microsoft Edge not found" }

$out = Join-Path $PSScriptRoot "..\sites\portfolio\public\shots"
$targets = @{ clinic = $Clinic; docchat = $DocChat; cafe = $Cafe; saas = $Saas }

foreach ($name in $targets.Keys) {
  $url = $targets[$name]
  if (-not $url) { continue }
  $file = Join-Path $out "$name.png"
  Start-Process -FilePath $edge -Wait -WindowStyle Hidden -ArgumentList @(
    '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1280,800',
    '--virtual-time-budget=5000', "--user-data-dir=$env:TEMP\edge-shot", "--screenshot=$file", $url
  )
  Write-Host "saved $file"
}
