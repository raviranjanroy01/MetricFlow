# Clean Metric Summary Viewer (Group G8)

An automated data cleaning and metric generation tool designed to parse, validate, and transform raw files (`.csv`, `.txt`, `.log`) into actionable insights, displayed via an intuitive dashboard.

## Tech Stack
- **Frontend:** React (TypeScript/JavaScript), Tailwind CSS, Plotly / Matplotlib (via backend rendering or frontend charts)
- **Backend:** FastAPI (Python)
- **Data Engine:** Pandas, NumPy
- **Version Control:** Git, GitHub

## Repository Directory Structure
This repository is organized into independent modules so each team member can work on their specific component without merge conflicts:

- `docs/`: Product Requirements Document (PRD), research, meeting notes, and timeline. (Owned by Team Leader)
- `diagrams/`: Visual design artifacts (use cases, architecture, user flows). (Owned by Team Leader)
- `frontend/`: Responsive user interface built with React. (Owned by Frontend Developer)
- `backend/`: FastAPI server orchestrating routing, upload, and exports. (Owned by Backend Developer)
- `processing/`: Data parsing, validation, cleaning, and metric calculation engine. (Owned by Data Processing Engineer)
- `database/`: SQLite database storage schema and migrations. (Owned by Testing & Database Engineer)
- `sample-data/`: Representative dataset formats for local ingestion. (Owned by Testing & Database Engineer)
- `reports/`: Exportable summary report templates and generated documents. (Owned by QA & Processing)
- `tests/`: Automated unit, integration, and performance test suites. (Owned by Testing & Database Engineer)
- `config/`: Configuration rules for data parsing and cleaning.

For details on each folder's responsibilities and placeholders, check the `README.md` within each folder.
