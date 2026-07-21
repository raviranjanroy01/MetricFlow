$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$RepositoryRoot = $PSScriptRoot
$BackendDirectory = Join-Path $RepositoryRoot "backend"
$FrontendDirectory = Join-Path $RepositoryRoot "frontend"
$BackendEnvironment = Join-Path $BackendDirectory ".env"
$FrontendEnvironment = Join-Path $FrontendDirectory ".env"
$BackendPython = Join-Path $BackendDirectory ".venv\Scripts\python.exe"

function Read-DotEnv([string]$Path) {
    $values = @{}
    foreach ($line in Get-Content -LiteralPath $Path) {
        $trimmed = $line.Trim()
        if (-not $trimmed -or $trimmed.StartsWith("#") -or -not $trimmed.Contains("=")) {
            continue
        }
        $separator = $trimmed.IndexOf("=")
        $name = $trimmed.Substring(0, $separator).Trim()
        $value = $trimmed.Substring($separator + 1).Trim()
        if ($value.Length -ge 2 -and (($value.StartsWith('"') -and $value.EndsWith('"')) -or ($value.StartsWith("'") -and $value.EndsWith("'")))) {
            $value = $value.Substring(1, $value.Length - 2)
        }
        $values[$name] = $value
    }
    return $values
}

function Assert-PortAvailable([int]$Port, [string]$Service) {
    $listener = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue
    if ($listener) {
        throw "Port $Port is already in use. Stop the existing $Service or configure another port; no process was killed."
    }
}

if (-not (Test-Path -LiteralPath $BackendEnvironment)) {
    throw "backend/.env is missing. Run .\setup.ps1 or copy backend/.env.example first."
}
if (-not (Test-Path -LiteralPath $FrontendEnvironment)) {
    throw "frontend/.env is missing. Run .\setup.ps1 or copy frontend/.env.example first."
}
if (-not (Test-Path -LiteralPath $BackendPython)) {
    throw "backend/.venv is missing. Run .\setup.ps1 first."
}
if (-not (Get-Command "npm" -ErrorAction SilentlyContinue)) {
    throw "npm was not found. Install Node.js LTS first."
}

$backendValues = Read-DotEnv $BackendEnvironment
$databaseBackend = ([string]$backendValues["DB_BACKEND"]).Trim().ToLowerInvariant()
if ($databaseBackend -notin @("sqlite", "postgresql")) {
    throw "DB_BACKEND must be sqlite or postgresql in backend/.env."
}

if ($databaseBackend -eq "sqlite") {
    $sqlitePath = ([string]$backendValues["SQLITE_PATH"]).Trim()
    if (-not $sqlitePath) { throw "SQLITE_PATH is required for SQLite." }
    if ([System.IO.Path]::IsPathRooted($sqlitePath)) {
        $resolvedSqlitePath = [System.IO.Path]::GetFullPath($sqlitePath)
    } else {
        $resolvedSqlitePath = [System.IO.Path]::GetFullPath((Join-Path $BackendDirectory $sqlitePath))
    }
    $sqliteDirectory = Split-Path -Parent $resolvedSqlitePath
    New-Item -ItemType Directory -Force -Path $sqliteDirectory | Out-Null
    Write-Host "Database mode: SQLite"
} else {
    $postgresHost = ([string]$backendValues["POSTGRES_HOST"]).Trim()
    $postgresPortValue = ([string]$backendValues["POSTGRES_PORT"]).Trim()
    $postgresDatabase = ([string]$backendValues["POSTGRES_DB"]).Trim()
    if (-not $postgresHost -or -not $postgresPortValue -or -not $postgresDatabase) {
        throw "POSTGRES_HOST, POSTGRES_PORT and POSTGRES_DB are required."
    }
    $postgresPort = 0
    if (-not [int]::TryParse($postgresPortValue, [ref]$postgresPort)) {
        throw "POSTGRES_PORT must be a number."
    }
    if (-not (Test-NetConnection -ComputerName $postgresHost -Port $postgresPort -InformationLevel Quiet -WarningAction SilentlyContinue)) {
        throw "PostgreSQL is not reachable at $postgresHost`:$postgresPort. Start the PostgreSQL server; pgAdmin alone is not the server."
    }
    Write-Host "Database mode: PostgreSQL ($postgresHost`:$postgresPort/$postgresDatabase)"
}

Push-Location $BackendDirectory
try {
    & $BackendPython -c "from database import check_database_connection; check_database_connection()" 1>$null 2>$null
    if ($LASTEXITCODE -ne 0) {
        if ($databaseBackend -eq "postgresql") {
            throw "PostgreSQL connection failed. Check that the database exists and verify the local credentials in backend/.env."
        }
        throw "SQLite connection failed. Check SQLITE_PATH and directory permissions."
    }
} finally {
    Pop-Location
}

$backendHost = ([string]$backendValues["BACKEND_HOST"]).Trim()
if (-not $backendHost) { $backendHost = "127.0.0.1" }
$backendPort = 8000
$configuredBackendPort = ([string]$backendValues["BACKEND_PORT"]).Trim()
if ($configuredBackendPort -and -not [int]::TryParse($configuredBackendPort, [ref]$backendPort)) {
    throw "BACKEND_PORT must be a number."
}
$frontendPort = 5173

Assert-PortAvailable $backendPort "backend"
Assert-PortAvailable $frontendPort "frontend"

$backendCommand = "& `"$BackendPython`" -m uvicorn app:app --reload --host $backendHost --port $backendPort"
$frontendCommand = "npm run dev -- --host 127.0.0.1 --port $frontendPort"

Start-Process -FilePath "powershell.exe" -WorkingDirectory $BackendDirectory -ArgumentList @("-NoExit", "-Command", $backendCommand)
Start-Process -FilePath "powershell.exe" -WorkingDirectory $FrontendDirectory -ArgumentList @("-NoExit", "-Command", $frontendCommand)

Write-Host "Backend and frontend started in separate visible windows."
Write-Host "Backend: http://$backendHost`:$backendPort"
Write-Host "Frontend: http://127.0.0.1:$frontendPort"
Write-Host "Press Ctrl+C in each window to stop it."
