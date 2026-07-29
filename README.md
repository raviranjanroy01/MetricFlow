# MetricFlow / Clean Metric Summary Viewer

MetricFlow uses one FastAPI/SQLAlchemy backend and one React/Vite frontend. The same source works with either SQLite or PostgreSQL; each developer selects the database only in the ignored local `backend/.env` file.

## First-time installation

Requirements:

- Windows PowerShell
- Python 3.12 preferred (3.10-3.14 supported by `setup.ps1`)
- Node.js LTS with npm
- PostgreSQL server only when using PostgreSQL

From the repository root:

```powershell
.\setup.ps1
```

The script creates `backend/.venv` only when missing, installs backend and frontend dependencies, and copies each `.env.example` only when the matching `.env` does not already exist.

## Shyam: SQLite

Set these values in `backend/.env`:

```dotenv
DB_BACKEND=sqlite
SQLITE_PATH=./data/metricflow.db
BACKEND_HOST=127.0.0.1
BACKEND_PORT=8000
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Set this value in `frontend/.env`:

```dotenv
VITE_API_BASE_URL=http://127.0.0.1:8000
```

The SQLite path is resolved from the `backend` directory, independent of the terminal's working directory. Its parent directory is created automatically.

## Ravi: PostgreSQL

Install and start the PostgreSQL server, then create an empty database named `metricflow`. pgAdmin is a PostgreSQL management tool; opening pgAdmin does not by itself guarantee that the PostgreSQL server is running.

Set Ravi's local `backend/.env`:

```dotenv
DB_BACKEND=postgresql
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=metricflow
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_local_postgresql_password
BACKEND_HOST=127.0.0.1
BACKEND_PORT=8000
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Do not commit the real password. PostgreSQL configuration errors stop startup; the application never silently switches to SQLite.

## Normal daily startup

From the repository root:

```powershell
.\start-dev.ps1
```

The script validates environment files, database connectivity, and ports 8000/5173. It never kills an existing process. Backend and frontend open in visible PowerShell windows and can be stopped with `Ctrl+C`.

Manual startup, when needed:

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

```powershell
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

Health endpoint:

```text
GET http://127.0.0.1:8000/health
```

It reports only API status, selected database type, and connectivity. It never returns passwords, secrets, or a database URL.

## Pulling Git updates

Preserve or commit your source work before pulling. Local `.env` and database files are ignored and remain on each computer.

```powershell
git status
git pull --ff-only origin member/ravi
.\setup.ps1
```

If `--ff-only` reports divergent history, stop and resolve it with the team instead of force-pushing.

## Common errors

- **PostgreSQL is not reachable:** Start the PostgreSQL Windows service and confirm `POSTGRES_HOST`/`POSTGRES_PORT`. The example port is 5432; no source edit is needed.
- **Database does not exist or credentials are wrong:** Create `metricflow` in PostgreSQL and correct only the local `backend/.env` values.
- **Port 8000 or 5173 is occupied:** Stop the process you recognize or choose a coordinated port. `start-dev.ps1` will not terminate it.
- **CORS preflight fails:** Ensure `frontend/.env` points at the backend and the exact frontend origin is listed in `CORS_ORIGINS`.
- **Virtual environment/import error:** Run `.\setup.ps1`; all backend commands must use `backend\.venv\Scripts\python.exe`.
- **Google sign-in unavailable:** Set the same Google OAuth web client ID in `GOOGLE_CLIENT_ID` (backend) and optionally `VITE_GOOGLE_CLIENT_ID` (frontend).

## Data and schema notes

SQLite and PostgreSQL data are local and are not synchronized through Git. Git shares source code and schema/migration files only. This repository currently has no Alembic setup; SQLAlchemy safely creates missing tables with `Base.metadata.create_all()` and never calls `drop_all()`. Future model changes that alter existing columns require a reviewed migration strategy before deployment.
