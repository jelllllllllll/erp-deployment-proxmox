param(
    [string]$SiteName = "frontend",
    [string]$ComposeFile = "d:\erpnext\docker-compose.yml"
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendId = docker compose -f $ComposeFile ps -q backend

if (-not $backendId) {
    throw "Backend container is not running for compose file: $ComposeFile"
}

$assets = @(
    @{ Source = (Join-Path $scriptDir "suncurate-login.html"); Target = "$backendId`:/tmp/suncurate-login.html" },
    @{ Source = (Join-Path $scriptDir "suncurate-hub.html"); Target = "$backendId`:/tmp/suncurate-hub.html" },
    @{ Source = (Join-Path $scriptDir "suncurate-hub.py"); Target = "$backendId`:/tmp/suncurate-hub.py" },
    @{ Source = (Join-Path $scriptDir "suncurate-hub-api.py"); Target = "$backendId`:/tmp/suncurate-hub-api.py" },
    @{ Source = (Join-Path $scriptDir "accurate-original\\bg-login.png"); Target = "$backendId`:/tmp/accurate-bg-login.png" },
    @{ Source = (Join-Path $scriptDir "accurate-original\\banner-1.svg"); Target = "$backendId`:/tmp/accurate-login-illustration.svg" },
    @{ Source = "d:\erpnext\54564e8c-8fee-42c1-ae25-78b6190a084f.png"; Target = "$backendId`:/tmp/suncurate-logo-source.png" },
    @{ Source = "d:\erpnext\deploy\proxmox\branding\suncurate-logo.svg"; Target = "$backendId`:/tmp/suncurate-logo.svg" },
    @{ Source = "d:\erpnext\deploy\proxmox\branding\suncurate-logo-login.svg"; Target = "$backendId`:/tmp/suncurate-logo-login.svg" },
    @{ Source = "d:\erpnext\deploy\proxmox\branding\suncurate-icon.svg"; Target = "$backendId`:/tmp/suncurate-icon.svg" },
    @{ Source = "d:\erpnext\deploy\proxmox\branding\suncurate-favicon.svg"; Target = "$backendId`:/tmp/suncurate-favicon.svg" },
    @{ Source = (Join-Path $scriptDir "apply-suncurate-login-inside.sh"); Target = "$backendId`:/tmp/apply-suncurate-login-inside.sh" }
)

foreach ($asset in $assets) {
    if (-not (Test-Path $asset.Source)) {
        throw "Missing asset: $($asset.Source)"
    }
    docker cp $asset.Source $asset.Target
}

docker compose -f $ComposeFile exec -T backend bash -lc "bash /tmp/apply-suncurate-login-inside.sh '$SiteName'"
