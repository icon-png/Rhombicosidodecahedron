param(
    [int]$Port = 55432,
    [string]$PgBin = "",
    [switch]$Stop
)

$ErrorActionPreference = "Stop"
$backendRoot = Split-Path -Parent $PSScriptRoot
$dataDir = Join-Path $backendRoot ".pgdata"
$logFile = Join-Path $dataDir "server.log"

function Find-PgBin {
    if ($PgBin) {
        return $PgBin
    }

    $initdb = Get-Command initdb.exe -ErrorAction SilentlyContinue
    if ($initdb) {
        return Split-Path $initdb.Source
    }

    $installRoot = "C:\Program Files\PostgreSQL"
    if (Test-Path $installRoot) {
        $versions = Get-ChildItem $installRoot -Directory | Sort-Object Name -Descending
        foreach ($version in $versions) {
            $candidate = Join-Path $version.FullName "bin"
            if (Test-Path (Join-Path $candidate "initdb.exe")) {
                return $candidate
            }
        }
    }

    throw "PostgreSQL bin not found. Install PostgreSQL or pass -PgBin."
}

$bin = Find-PgBin
$pgCtl = Join-Path $bin "pg_ctl.exe"
$psql = Join-Path $bin "psql.exe"

if ($Stop) {
    if (Test-Path $dataDir) {
        & $pgCtl -D $dataDir -m fast -w stop
    }
    Write-Output "Dev PostgreSQL stopped."
    exit 0
}

if (-not (Test-Path (Join-Path $dataDir "PG_VERSION"))) {
    New-Item -ItemType Directory -Path $dataDir -Force | Out-Null
    & (Join-Path $bin "initdb.exe") -D $dataDir -U postgres -A trust --encoding=UTF8 --locale=C
    if ($LASTEXITCODE -ne 0) {
        throw "initdb failed."
    }
}

$running = $false
$pidFile = Join-Path $dataDir "postmaster.pid"
if (Test-Path $pidFile) {
    $serverPid = Get-Content $pidFile -TotalCount 1
    if (Get-Process -Id $serverPid -ErrorAction SilentlyContinue) {
        $running = $true
    }
}

if (-not $running) {
    & $pgCtl -D $dataDir -o "-p $Port -h 127.0.0.1" -l $logFile -w start
    if ($LASTEXITCODE -ne 0) {
        throw "pg_ctl start failed. See $logFile"
    }
}

$databases = @("rhombicosidodecahedron", "rhombicosidodecahedron_test")
foreach ($database in $databases) {
    $exists = & $psql -h 127.0.0.1 -p $Port -U postgres -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname = '$database'"
    if (-not $exists) {
        & $psql -h 127.0.0.1 -p $Port -U postgres -d postgres -c "CREATE DATABASE $database"
    }
}

Write-Output "Dev PostgreSQL is running on 127.0.0.1:$Port"
Write-Output "DATABASE_URL=postgresql+psycopg://postgres@127.0.0.1:$Port/rhombicosidodecahedron"
Write-Output "Stop it with: powershell -ExecutionPolicy Bypass -File scripts/dev_db.ps1 -Stop"
