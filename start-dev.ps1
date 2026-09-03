$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$RepositoryRoot = $PSScriptRoot
$BackendDirectory = Join-Path $RepositoryRoot "backend"
$FrontendDirectory = Join-Path $RepositoryRoot "frontend"
$BackendEnvironment = Join-Path $BackendDirectory ".env"
$FrontendEnvironment = Join-Path $FrontendDirectory ".env"
$BackendPython = Join-Path $BackendDirectory ".venv\Scripts\python.exe"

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

$backendHost = "127.0.0.1"
$backendPort = 4000
$frontendPort = 5173

Assert-PortAvailable $backendPort "backend"
Assert-PortAvailable $frontendPort "frontend"

$backendCommand = "& `"$BackendPython`" app.py"
$frontendCommand = "npm run dev -- --host 127.0.0.1 --port $frontendPort"

Start-Process -FilePath "powershell.exe" -WorkingDirectory $BackendDirectory -ArgumentList @("-NoExit", "-Command", $backendCommand)
Start-Process -FilePath "powershell.exe" -WorkingDirectory $FrontendDirectory -ArgumentList @("-NoExit", "-Command", $frontendCommand)

Write-Host "Backend and frontend started in separate visible windows."
Write-Host "Backend: http://$backendHost`:$backendPort"
Write-Host "Frontend: http://127.0.0.1:$frontendPort"
Write-Host "Press Ctrl+C in each window to stop it."
