param(
    [Parameter(Mandatory = $true)]
    [string]$HostName,

    [Parameter(Mandatory = $true)]
    [string]$UserName,

    [string]$SshPort = "22",
    [string]$RemoteRoot = "/opt/erpnext",
    [string]$KeyFile = "",
    [string]$BackupFile = ""
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$workspaceRoot = (Resolve-Path (Join-Path $scriptDir "..\..\..")).Path
$deployRoot = Join-Path $workspaceRoot "deploy\proxmox"
$remoteDeployRoot = "$RemoteRoot/deploy"
$remoteBackupRoot = "$RemoteRoot/backups"

if (-not $BackupFile) {
    $latestBackup = Get-ChildItem (Join-Path $deployRoot "exports") -File -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1

    if ($latestBackup) {
        $BackupFile = $latestBackup.FullName
    }
}

$sshArgs = @("-P", $SshPort)
$scpArgs = @("-P", $SshPort)

if ($KeyFile) {
    $sshArgs += @("-i", $KeyFile)
    $scpArgs += @("-i", $KeyFile)
}

$remote = "$UserName@$HostName"

Write-Host ""
Write-Host "Preparing remote directories on $remote"
& ssh @sshArgs $remote "mkdir -p '$RemoteDeployRoot' '$remoteBackupRoot'"
if ($LASTEXITCODE -ne 0) {
    throw "Failed to prepare remote directories."
}

Write-Host ""
Write-Host "Uploading deploy/proxmox folder to $remoteDeployRoot"
& scp @scpArgs -r $deployRoot "$remote:`"$remoteDeployRoot`""
if ($LASTEXITCODE -ne 0) {
    throw "Failed to upload deploy/proxmox folder."
}

if ($BackupFile) {
    if (-not (Test-Path $BackupFile)) {
        throw "Backup file not found: $BackupFile"
    }

    Write-Host ""
    Write-Host "Uploading backup archive to $remoteBackupRoot"
    & scp @scpArgs $BackupFile "$remote:`"$remoteBackupRoot/`""
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to upload backup archive."
    }
}

Write-Host ""
Write-Host "Upload complete."
Write-Host "Next SSH command:"
Write-Host "ssh -p $SshPort $remote"
