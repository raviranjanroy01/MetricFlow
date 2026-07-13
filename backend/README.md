# Backend API Module (backend/)

FastAPI server managing API routing, file storage, data flow orchestration, and exporting operations.

## Directory Responsibilities
- Serve as the RESTful API entry point for the frontend application.
- Expose endpoints to ingest files, fetch metrics, query cleaned databases, and trigger report generation.
- Handle uploads securely by validating request formats and temporarily staging raw files.
- Coordinate with the `processing/` modules for processing operations and `database/` modules for persistence.

## File Mapping
- `main.py`: Entry point running the FastAPI server and loading routes.
- `config.py`: Loads system configuration (ports, directories, DB settings).
- `routes/upload_routes.py`: Endpoints accepting file streams, returning upload status.
- `routes/dashboard_routes.py`: Endpoints serving structured metric data and queried records.
- `routes/export_routes.py`: Endpoints returning generated report downloads.
- `services/file_service.py`: Service logic handling raw files, storage paths, and cleaning tasks triggering.
- `services/validation_service.py`: Service logic verifying file headers and basic schema conformity.
- `services/export_service.py`: Service logic orchestrating output CSV, Excel, or PDF report formatting.
- `uploads/`: Temporary local folder used to store uploaded files before processing.
