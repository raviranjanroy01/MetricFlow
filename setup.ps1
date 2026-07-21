$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$RepositoryRoot = $PSScriptRoot
$BackendDirectory = Join-Path $RepositoryRoot "backend"
$FrontendDirectory = Join-Path $RepositoryRoot "frontend"
$VirtualEnvironment = Join-Path $BackendDirectory ".venv"
$VirtualEnvironmentPython = Join-Path $VirtualEnvironment "Scripts\python.exe"

function Find-SupportedPython {
    $candidates = @(
        @{ Executable = "py"; Arguments = @("-3.12") },
        @{ Executable = "py"; Arguments = @("-3.13") },
        @{ Executable = "py"; Arguments = @("-3.11") },
        @{ Executable = "py"; Arguments = @("-3.10") },
        @{ Executable = "py"; Arguments = @("-3.14") },
        @{ Executable = "python"; Arguments = @() }
    )

    foreach ($candidate in $candidates) {
        if (-not (Get-Command $candidate.Executable -ErrorAction SilentlyContinue)) {
            continue
        }
        & $candidate.Executable @($candidate.Arguments) -c "import sys; raise SystemExit(0 if (3, 10) <= sys.version_info[:2] <= (3, 14) else 1)" 2>$null
        if ($LASTEXITCODE -eq 0) {
            return $candidate
        }
    }
    throw "Python 3.10-3.14 was not found. Install Python 3.12 and run setup.ps1 again."
}

if (-not (Test-Path -LiteralPath $VirtualEnvironmentPython)) {
    $python = Find-SupportedPython
    Write-Host "Creating backend virtual environment..."
    & $python.Executable @($python.Arguments) -m venv $VirtualEnvironment
    if ($LASTEXITCODE -ne 0) { throw "Could not create backend/.venv." }
} else {
    Write-Host "Using existing backend/.venv."
}

Write-Host "Installing backend dependencies..."
& $VirtualEnvironmentPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed." }
& $VirtualEnvironmentPython -m pip install -r (Join-Path $BackendDirectory "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "Backend dependency installation failed." }

if (-not (Get-Command "npm" -ErrorAction SilentlyContinue)) {
    throw "npm was not found. Install Node.js LTS and run setup.ps1 again."
}

Write-Host "Installing frontend dependencies..."
Push-Location $FrontendDirectory
try {
    & npm install
    if ($LASTEXITCODE -ne 0) { throw "Frontend dependency installation failed." }
} finally {
    Pop-Location
}

foreach ($environment in @(
    @{ Example = Join-Path $BackendDirectory ".env.example"; Local = Join-Path $BackendDirectory ".env" },
    @{ Example = Join-Path $FrontendDirectory ".env.example"; Local = Join-Path $FrontendDirectory ".env" }
)) {
    if (-not (Test-Path -LiteralPath $environment.Local)) {
        Copy-Item -LiteralPath $environment.Example -Destination $environment.Local
        Write-Host "Created $($environment.Local)."
    } else {
        Write-Host "Preserved existing $($environment.Local)."
    }
}

Write-Host ""
Write-Host "Setup complete."
Write-Host "1. Edit backend/.env for SQLite or PostgreSQL."
Write-Host "2. Confirm frontend/.env contains VITE_API_BASE_URL=http://127.0.0.1:8000."
Write-Host "3. Run .\start-dev.ps1 from the repository root."
