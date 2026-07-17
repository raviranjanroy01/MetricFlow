# MetricFlow Project Context

## Project Overview
MetricFlow is a full-stack web application for cleaning raw input files and presenting summary metrics in a dashboard. The repository is organized as a team-style project with separate areas for frontend, backend, processing, database, reports, sample data, and tests.

The root README describes the product as a "Clean Metric Summary Viewer" that ingests files such as `.csv`, `.txt`, and `.log`, then transforms them into actionable insights.

## Tech Stack
- Frontend: React with Vite, React Router, Tailwind CSS, Lucide icons, and Recharts
- Backend: FastAPI with SQLAlchemy, Pydantic, Passlib, and PostgreSQL connectivity
- Python environment: system Python 3.14.3 is configured for the workspace, though a local `.venv/` also exists

## Current Repository Structure
- `frontend/`: React app and UI components
- `backend/`: FastAPI app and database/auth models
- `processing/`: currently empty
- `tests/`: currently empty
- `database/`: present but not yet populated with active logic in the visible files
- `docs/`, `diagrams/`, `reports/`, `sample-data/`, `config/`: present as project folders, mostly scaffolding or documentation-oriented at this stage

## Backend Status
The backend currently has a working FastAPI app in `backend/app.py` with:
- CORS configured for `http://localhost:5173`
- `GET /` returning a backend health-style message
- `GET /hello` returning a simple test message
- `POST /register` for user creation
- `POST /login` for credential verification

Backend implementation details:
- Database connection is defined in `backend/database.py`
- The database URL is hardcoded to a local PostgreSQL instance: `postgresql://postgres:ravi1252@localhost:5555/metricflow`
- `backend/models.py` defines a simple `User` table
- `backend/schemas.py` defines `UserLogin` and `UserCreate`
- `backend/auth.py` uses Passlib with bcrypt for password hashing and verification
- `backend/main.py` is currently documentation-only and does not yet contain executable startup logic

Important backend notes:
- The auth helper function is named `hash_pasword`, which appears to be a typo and may need cleanup later
- The backend currently assumes PostgreSQL is available locally
- The repository has a `backend/requirements.txt` file with the main runtime Python dependencies

## Frontend Status
The frontend exists under `frontend/` and has a Vite React app.

Key files:
- `frontend/src/App.jsx`
- `frontend/src/main.jsx`
- `frontend/src/components/Navbar.jsx`
- `frontend/src/components/Sidebar.jsx`
- `frontend/src/components/Statcard.jsx`
- `frontend/src/pages/Home.jsx`
- `frontend/src/pages/Login.jsx`
- `frontend/src/pages/Register.jsx`
- `frontend/src/pages/Dashboard.jsx`
- `frontend/src/pages/Upload.jsx`
- `frontend/src/pages/Reports.jsx`
- `frontend/src/pages/Profile.jsx`
- `frontend/src/pages/Repoarts.jsx` exists as a likely typo/duplicate of Reports

Frontend implementation details:
- `App.jsx` currently renders a static dashboard shell with a sidebar, navbar, and four stat cards
- React Router is imported, but the current app view is mostly static and not yet routing into the page files
- The UI is styled with Tailwind utility classes
- `Navbar.jsx` currently has a small layout typo in its class list (`justify-betweenpx-6` appears to be missing a space)

Important frontend notes:
- There are duplicate component locations in the repo: `frontend/components/` and `frontend/src/components/`
- The `src` versions are the ones used by the app entry point
- The visible page components are currently very minimal and mostly placeholder content

## Dependency / Setup Notes
- A root `requirements.txt` exists in the repository
- A `backend/requirements.txt` file was added for the backend runtime packages
- The root `.gitignore` was created and now ignores Python caches, virtual environments, Node dependencies, build output, logs, editor files, and `bin/`
- Root `.gitignore` is currently the only modified file in the working tree that was visible from the latest status check

## Known Gaps / Next Likely Work
- Connect the frontend to the backend API with real data instead of static dashboard values
- Implement the processing pipeline in `processing/`
- Populate tests in `tests/`
- Replace hardcoded backend configuration with environment-based settings
- Clean up naming issues such as `hash_pasword` and `Repoarts.jsx`
- Decide whether the root `requirements.txt` or `backend/requirements.txt` should be the canonical Python dependency file

## Short Handoff Summary
MetricFlow is currently an early-stage dashboard app with a working FastAPI auth/database skeleton and a mostly static React UI. The repository has been partially scaffolded for a larger data-cleaning and metric-generation pipeline, but the core processing, testing, and end-to-end data flow are not implemented yet.