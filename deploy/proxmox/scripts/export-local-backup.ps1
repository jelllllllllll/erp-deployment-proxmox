param(
    [string]$SiteName = "frontend",
    [string]$OutputDir = ""
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$stackRoot = Resolve-Path (Join-Path $scriptDir "..\..\..")

if (-not $OutputDir) {
    $OutputDir = Join-Path $scriptDir "..\exports"
}

New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$safeSiteName = ($SiteName -replace "[^A-Za-z0-9.-]", "-")
$tempDir = "$safeSiteName-export-$timestamp"
$outputFile = Join-Path $OutputDir "$tempDir.tar.gz"

$backupCommand = @(
    "rm -rf /tmp/$tempDir",
    "mkdir -p /tmp/$tempDir",
    "bench --site '$SiteName' backup --with-files --compress --backup-path /tmp/$tempDir >/dev/null",
    "tar -C /tmp -czf - '$tempDir'"
) -join " && "

Push-Location $stackRoot
try {
    cmd /c "docker compose exec -T backend bash -lc ""$backupCommand"" > ""$outputFile"""

    if ($LASTEXITCODE -ne 0) {
        throw "Failed to export backup from local Docker stack."
    }

    docker compose exec -T backend bash -lc "rm -rf /tmp/$tempDir" | Out-Null

    Write-Host ""
    Write-Host "Backup archive created:"
    Write-Host $outputFile
}
finally {
    Pop-Location
}
