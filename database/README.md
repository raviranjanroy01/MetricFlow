# Database Layer (database/)

Handles the local SQLite database schema definition, database updates, and data seeding.

## Directory Responsibilities
- Manage persistent storage schemas for cleaned data, summary stats, and session logs.
- Provide incremental migration scripts to update table structures seamlessly.
- Expose utility pathways to seed sample data easily for local development testing.

## File Mapping
- `schema.sql`: Raw SQL definition of datasets and performance metrics tables.
- `migrations/`: Folder storing version-controlled schema modifications.
- `sample_database.db`: SQLite database file where processed logs/results persist.
