# Local Windows packaging

MetricFlow stores its SQLite database and uploaded datasets under
`%LOCALAPPDATA%\MetricFlow` by default, keeping user data outside the installed
application directory.

## Backend

Create the database before packaging:

```powershell
alembic upgrade head
```

Package the FastAPI process with PyInstaller from the project root:

```powershell
pyinstaller --name metricflow-backend --onefile --paths backend backend/app.py
```

## Frontend

Build the React application with `npm.cmd run build` from `frontend`. A Tauri or
Electron shell can then serve the generated `frontend/dist` files and launch the
packaged backend. Creating a signed Windows installer requires the chosen
desktop runtime and Windows installer tooling on the build machine.
