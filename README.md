# MetricFlow

MetricFlow is a local-first data quality and preprocessing workspace. Users can register, upload CSV datasets, configure deterministic cleaning operations, inspect a profile and preview, review an audit log, and download the cleaned dataset.

## Highlights

- JWT-protected React workspace with registration, login, logout, profile editing, and password change
- CSV upload with size validation and per-user report history
- Automatic profiling: rows, columns, data types, missing values, duplicates, and unique counts
- Configurable preprocessing: missing-value strategies, duplicate removal, and IQR outlier detection/capping/removal
- Before/after audit log, data preview, basic statistical analysis, correlations, and rule-based insights
- Local-first SQLite default stored outside the repository under `%LOCALAPPDATA%\MetricFlow`
- Alembic migration setup for repeatable schema creation
- Optional Google OAuth entry point, enabled only when Google credentials are configured

## Architecture

```text
React + Vite frontend
        |
FastAPI routes -> services -> SQLAlchemy / SQLite
        |
CSV originals + processed versions in local application storage
```

The backend keeps routes thin. Dataset behavior lives in `backend/services/`, API handlers in `backend/routes/`, and database models in `backend/models.py`.

## Requirements

- Python 3.12 (recommended; Python 3.14 is not supported by the pinned pandas version)
- Node.js 20+ and npm

## Run locally

### 1. Backend

From the project root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
alembic upgrade head
cd backend
uvicorn app:app --reload
```

The API starts at `http://127.0.0.1:8000`.

### 2. Frontend

Open a second terminal:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open the Vite URL shown in the terminal, normally `http://localhost:5173`.

## Demo flow

1. Register an account and sign in.
2. Open **Upload** and choose a CSV file from `sample-data/` or `tests/`.
3. Select missing-value, duplicate, and outlier options.
4. Process the dataset and inspect the audit log, preview, and insights.
5. Download the cleaned CSV or review it later in **Reports**.

## Database migrations

Run migrations from the repository root because `alembic.ini` is located there:

```powershell
alembic upgrade head
```

For a fresh local installation, this creates the SQLite schema. Existing development databases should be backed up before schema migration.

## Optional Google sign-in

Add these values to `backend/.env` after creating a Google Web OAuth client:

```env
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
```

Add the same redirect URI in Google Cloud Console. Without these values, the Google option is safely disabled by the backend.

## Validation

```powershell
python -m unittest tests/test_preprocessing.py
cd frontend
npm.cmd run build
```

## Current scope

MetricFlow is designed as a local demonstration project. It does not yet provide email verification, asynchronous processing for large datasets, cloud/object storage, or a packaged Windows installer.
